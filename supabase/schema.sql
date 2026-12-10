-- SJC store schema (Supabase / Postgres).
-- Run in Supabase -> SQL Editor -> Run (or scripts/db-apply.mjs). Safe to run again: every
-- statement is "if not exists" / "or replace" / drop-then-create.
--
-- Row Level Security is ON for every table:
--   * anyone can read active products and their images
--   * customers see only their own profile, orders and wishlist
--   * admins (profiles.is_admin) see and edit everything
--   * orders and enquiries are written by the site's server (secret key) after validation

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
-- one row per product: the photographed pieces (kind 'piece') and the 3D ring designs (kind 'ring')
create table if not exists public.products (
  id text primary key,                       -- slug, matches src/data/pieces.json + public/models/pieces/<id>.glb
  kind text not null default 'piece' check (kind in ('piece', 'ring')),
  name text not null,
  category text not null check (category in ('rings', 'earrings', 'necklaces', 'bracelets', 'brooches')),
  collection text,
  tagline text,
  description text,
  metal text,                                -- e.g. 'Yellow gold'
  stones text,                               -- e.g. 'Round lab-grown diamonds'
  specs jsonb not null default '{}',         -- product / diamond / metal details shown on the page
  price integer,                             -- INR incl. GST; null = 'Price on request'
  matching text references public.products on delete set null,  -- 'complete the set'
  photos text[] not null default '{}',       -- source photo ids (DSC…)
  shoot integer,                             -- which photo shoot it came from
  params jsonb not null default '{}',        -- ring generator parameters (rings only)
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
create index if not exists product_images_product on public.product_images (product_id, sort);

create or replace function public.touch_updated_at() returns trigger language plpgsql as $$
begin new.updated_at = now(); return new; end $$;
drop trigger if exists products_touch on public.products;
create trigger products_touch before update on public.products
  for each row execute function public.touch_updated_at();

-- ------------------------------------------------------------------ enquiries (leads)
-- every "Enquire on WhatsApp" / "video call" / contact request, so no lead is lost
create table if not exists public.enquiries (
  id uuid primary key default gen_random_uuid(),
  number bigint generated always as identity,
  kind text not null default 'whatsapp' check (kind in ('whatsapp', 'video_call', 'contact', 'custom')),
  product_id text references public.products on delete set null,
  user_id uuid references auth.users on delete set null,
  name text,
  phone text,
  email text,
  message text,
  status text not null default 'new' check (status in ('new', 'contacted', 'quoted', 'won', 'lost')),
  source text,                               -- page path / campaign
  created_at timestamptz not null default now()
);
create index if not exists enquiries_created on public.enquiries (created_at desc);

-- ------------------------------------------------------------------ orders
do $$ begin
  create type public.order_status as enum
    ('pending_payment', 'paid', 'in_production', 'quality_check', 'shipped', 'delivered', 'cancelled', 'refunded');
exception when duplicate_object then null; end $$;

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
  payment_provider text,                     -- to be decided (razorpay / …)
  payment_ref text,
  tracking_number text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
drop trigger if exists orders_touch on public.orders;
create trigger orders_touch before update on public.orders
  for each row execute function public.touch_updated_at();

create table if not exists public.order_items (
  id uuid primary key default gen_random_uuid(),
  order_id uuid not null references public.orders on delete cascade,
  product_id text not null references public.products,
  config jsonb not null default '{}',        -- {size, metal, engraving, …}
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
alter table public.enquiries enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;
alter table public.order_events enable row level security;
alter table public.wishlists enable row level security;

drop policy if exists "own profile" on public.profiles;
create policy "own profile" on public.profiles for select using (id = auth.uid() or public.is_admin());
drop policy if exists "update own profile" on public.profiles;
create policy "update own profile" on public.profiles for update using (id = auth.uid())
  with check (id = auth.uid() and is_admin = (select p.is_admin from public.profiles p where p.id = auth.uid()));

drop policy if exists "public reads active products" on public.products;
create policy "public reads active products" on public.products for select using (active or public.is_admin());
drop policy if exists "admin writes products" on public.products;
create policy "admin writes products" on public.products for all using (public.is_admin()) with check (public.is_admin());
drop policy if exists "public reads images" on public.product_images;
create policy "public reads images" on public.product_images for select using (true);
drop policy if exists "admin writes images" on public.product_images;
create policy "admin writes images" on public.product_images for all using (public.is_admin()) with check (public.is_admin());

-- enquiries: inserted by the server; customers see their own, admins manage all
drop policy if exists "read own enquiries" on public.enquiries;
create policy "read own enquiries" on public.enquiries for select using (user_id = auth.uid() or public.is_admin());
drop policy if exists "admin updates enquiries" on public.enquiries;
create policy "admin updates enquiries" on public.enquiries for update using (public.is_admin());

drop policy if exists "read own orders" on public.orders;
create policy "read own orders" on public.orders for select using (user_id = auth.uid() or public.is_admin());
drop policy if exists "admin updates orders" on public.orders;
create policy "admin updates orders" on public.orders for update using (public.is_admin());
drop policy if exists "read own items" on public.order_items;
create policy "read own items" on public.order_items for select
  using (exists (select 1 from public.orders o where o.id = order_id and (o.user_id = auth.uid() or public.is_admin())));
drop policy if exists "read own events" on public.order_events;
create policy "read own events" on public.order_events for select
  using (exists (select 1 from public.orders o where o.id = order_id and (o.user_id = auth.uid() or public.is_admin())));
drop policy if exists "admin writes events" on public.order_events;
create policy "admin writes events" on public.order_events for insert with check (public.is_admin());

drop policy if exists "own wishlist" on public.wishlists;
create policy "own wishlist" on public.wishlists for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- ------------------------------------------------------------------ new user -> profile row
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, phone) values (new.id, new.phone) on conflict do nothing;
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- ------------------------------------------------------------------ table privileges
-- new projects don't expose tables to the API roles automatically; grant only what each needs
-- (RLS policies above still decide WHICH rows)
grant usage on schema public to anon, authenticated, service_role;
grant select on public.products, public.product_images to anon, authenticated;
grant select, update on public.profiles to authenticated;
grant select on public.orders, public.order_items, public.order_events, public.enquiries to authenticated;
grant select, insert, delete on public.wishlists to authenticated;
grant insert, update on public.products, public.product_images to authenticated;   -- admins only, via RLS
grant update on public.orders, public.enquiries to authenticated;                  -- admins only, via RLS
grant insert on public.order_events to authenticated;                              -- admins only, via RLS
-- the site's server (secret key): full access, bypasses RLS
grant all on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;
grant execute on function public.is_admin() to anon, authenticated, service_role;
