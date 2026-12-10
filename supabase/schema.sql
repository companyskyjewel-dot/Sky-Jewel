-- SJC store schema (Supabase / Postgres). Run in the Supabase SQL editor.
-- Row Level Security is ON for every table; the storefront only reads
-- active products, customers only see their own rows, admins see all.

create extension if not exists "pgcrypto";

-- ------------------------------------------------------------------ profiles
create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  full_name text,
  phone text,
  is_admin boolean not null default false,
  created_at timestamptz not null default now()
);

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select is_admin from public.profiles where id = auth.uid()), false)
$$;

-- ------------------------------------------------------------------ catalogue
create table if not exists public.products (
  id text primary key,                       -- matches 3D model id (public/models/rings/<id>-<shape>.glb)
  name text not null,
  category text not null default 'rings',
  collection text,
  tagline text,
  description text,
  default_shape text not null default 'round',
  setting_price integer not null,            -- INR, 14K, excl. centre stone & GST
  params jsonb not null default '{}',        -- generator parameters (pave, halo, prongs...)
  active boolean not null default true,
  sort integer not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.product_images (
  id uuid primary key default gen_random_uuid(),
  product_id text not null references public.products on delete cascade,
  url text not null,
  alt text,
  sort integer not null default 0
);

-- ------------------------------------------------------------------ orders
create type public.order_status as enum
  ('pending_payment', 'paid', 'in_production', 'quality_check', 'shipped', 'delivered', 'cancelled', 'refunded');

create table if not exists public.orders (
  id uuid primary key default gen_random_uuid(),
  number bigint generated always as identity,
  user_id uuid references auth.users on delete set null,
  email text not null,
  phone text not null,
  shipping jsonb not null,                   -- name, address, city, state, pincode
  subtotal integer not null,                 -- INR incl. GST
  gst integer not null,
  total integer not null,
  status public.order_status not null default 'pending_payment',
  payment_provider text,                     -- razorpay / stripe / ... (to be decided)
  payment_ref text,
  tracking_number text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.order_items (
  id uuid primary key default gen_random_uuid(),
  order_id uuid not null references public.orders on delete cascade,
  product_id text not null references public.products,
  config jsonb not null,                     -- {shape, carat, metal, size, engraving}
  unit_price integer not null,
  qty integer not null check (qty > 0)
);

create table if not exists public.order_events (
  id bigint generated always as identity primary key,
  order_id uuid not null references public.orders on delete cascade,
  status public.order_status not null,
  note text,
  created_at timestamptz not null default now()
);

create table if not exists public.wishlists (
  user_id uuid not null references auth.users on delete cascade,
  product_id text not null references public.products on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, product_id)
);

-- ------------------------------------------------------------------ RLS
alter table public.profiles enable row level security;
alter table public.products enable row level security;
alter table public.product_images enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;
alter table public.order_events enable row level security;
alter table public.wishlists enable row level security;

create policy "own profile" on public.profiles for select using (id = auth.uid() or public.is_admin());
create policy "update own profile" on public.profiles for update using (id = auth.uid())
  with check (id = auth.uid() and is_admin = (select is_admin from public.profiles where id = auth.uid()));

create policy "public reads active products" on public.products for select using (active or public.is_admin());
create policy "admin writes products" on public.products for all using (public.is_admin()) with check (public.is_admin());
create policy "public reads images" on public.product_images for select using (true);
create policy "admin writes images" on public.product_images for all using (public.is_admin()) with check (public.is_admin());

-- orders are created by the server (service role) after price re-validation;
-- customers can only read their own.
create policy "read own orders" on public.orders for select using (user_id = auth.uid() or public.is_admin());
create policy "admin updates orders" on public.orders for update using (public.is_admin());
create policy "read own items" on public.order_items for select
  using (exists (select 1 from public.orders o where o.id = order_id and (o.user_id = auth.uid() or public.is_admin())));
create policy "read own events" on public.order_events for select
  using (exists (select 1 from public.orders o where o.id = order_id and (o.user_id = auth.uid() or public.is_admin())));
create policy "admin writes events" on public.order_events for insert with check (public.is_admin());

create policy "own wishlist" on public.wishlists for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- new auth user -> profile row
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, phone) values (new.id, new.phone) on conflict do nothing;
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();
