"use client";

import { Heart, Menu, Search, ShoppingBag, User, X } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useHydrated } from "@/lib/hooks";
import { cartCount, useShop } from "@/lib/store";

const NAV = [
  { href: "/", label: "Home" },
  { href: "/collections", label: "Collections" },
  { href: "/custom", label: "Custom Jewellery" },
  { href: "/about", label: "About" },
  { href: "/contact", label: "Contact" },
];

export default function Header() {
  const pathname = usePathname();
  const router = useRouter();
  const count = useShop(cartCount);
  const wish = useShop((s) => s.wishlist.length);
  const setCartOpen = useShop((s) => s.setCartOpen);
  const [scrolled, setScrolled] = useState(false);
  const [menu, setMenu] = useState(false);
  const [search, setSearch] = useState(false);
  const [q, setQ] = useState("");
  const mounted = useHydrated();

  useEffect(() => {
    const on = () => setScrolled(window.scrollY > 24);
    const id = requestAnimationFrame(on);
    window.addEventListener("scroll", on, { passive: true });
    return () => {
      cancelAnimationFrame(id);
      window.removeEventListener("scroll", on);
    };
  }, []);

  const isActive = (href: string) => (href === "/" ? pathname === "/" : pathname.startsWith(href));

  return (
    <>
    <header
      className={`fixed inset-x-0 top-0 z-50 transition-all duration-700 ease-[var(--ease-lux)] ${
        scrolled ? "bg-navy-950/90 py-3 backdrop-blur-xl shadow-[0_1px_0_rgb(201_206_214/0.08)]" : pathname === "/" ? "py-6" : "bg-navy-950 py-6"
      }`}
    >
      <div className="flex items-center justify-between px-6 lg:px-[5.4vw]">
        <Link href="/" aria-label="SJC — Sky Jewel Company home" className="shrink-0">
          <Image
            src="/brand/sjc-logo-white.png"
            alt="SJC"
            width={531}
            height={286}
            preload
            className={`w-auto transition-all duration-700 ${scrolled ? "h-9" : "h-11 lg:h-[3.4rem]"}`}
          />
        </Link>

        <nav className="hidden items-center gap-[clamp(2rem,3.9vw,4.4rem)] lg:flex" aria-label="Main">
          {NAV.map((n) => (
            <Link
              key={n.href}
              href={n.href}
              aria-current={isActive(n.href) ? "page" : undefined}
              className="relative pb-2 text-[clamp(0.95rem,1.15vw,1.2rem)] font-medium text-white/90 transition-colors after:absolute after:inset-x-0 after:-bottom-0.5 after:h-[2px] after:origin-left after:scale-x-0 after:bg-white after:transition-transform after:duration-500 hover:text-white hover:after:scale-x-100 aria-[current=page]:text-white aria-[current=page]:after:scale-x-100"
            >
              {n.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-1 sm:gap-[clamp(0.5rem,1.6vw,1.6rem)]">
          <IconBtn label="Search" onClick={() => setSearch((s) => !s)}>
            <Search className="h-[clamp(1.25rem,1.6vw,1.75rem)] w-[clamp(1.25rem,1.6vw,1.75rem)]" strokeWidth={1.6} />
          </IconBtn>
          <IconLink label={mounted && wish > 0 ? `Wishlist, ${wish} saved` : "Wishlist"} href="/wishlist">
            <Heart className="h-[clamp(1.25rem,1.6vw,1.75rem)] w-[clamp(1.25rem,1.6vw,1.75rem)]" strokeWidth={1.6} />
            {mounted && wish > 0 && <Badge n={wish} />}
          </IconLink>
          <IconLink label="My account" href="/account">
            <User className="h-[clamp(1.25rem,1.6vw,1.75rem)] w-[clamp(1.25rem,1.6vw,1.75rem)]" strokeWidth={1.6} />
          </IconLink>
          <IconBtn label="Shopping bag" onClick={() => setCartOpen(true)}>
            <ShoppingBag className="h-[clamp(1.25rem,1.6vw,1.75rem)] w-[clamp(1.25rem,1.6vw,1.75rem)]" strokeWidth={1.6} />
            {mounted && count > 0 && <Badge n={count} />}
          </IconBtn>
          <IconBtn label="Menu" className="lg:hidden" onClick={() => setMenu(true)}>
            <Menu className="h-5 w-5" strokeWidth={1.4} />
          </IconBtn>
        </div>
      </div>

      {/* search bar */}
      <div
        className={`overflow-hidden transition-[max-height,opacity] duration-700 ease-[var(--ease-lux)] ${search ? "max-h-28 opacity-100" : "max-h-0 opacity-0"}`}
      >
        <form
          className="mx-auto mt-4 flex max-w-3xl items-center gap-3 border-b border-pearl/20 px-6 pb-3"
          onSubmit={(e) => {
            e.preventDefault();
            setSearch(false);
            router.push(`/collections?q=${encodeURIComponent(q)}`);
          }}
        >
          <Search className="h-4 w-4 text-mist" />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search rings, shapes, collections…"
            className="w-full bg-transparent py-2 font-display text-2xl text-pearl placeholder:text-mist/60 focus:outline-none"
          />
        </form>
      </div>

    </header>

      {/* mobile menu: outside <header>, whose backdrop blur would otherwise trap this full-screen layer inside the bar */}
      <div
        className={`fixed inset-0 z-50 bg-navy-950/98 backdrop-blur-2xl transition-opacity duration-700 lg:hidden ${menu ? "opacity-100" : "pointer-events-none opacity-0"}`}
      >
        <div className="flex items-center justify-between px-6 py-6">
          <Image src="/brand/sjc-logo-white.png" alt="SJC" width={531} height={286} className="h-10 w-auto" />
          <IconBtn label="Close menu" onClick={() => setMenu(false)}>
            <X className="h-6 w-6" strokeWidth={1.2} />
          </IconBtn>
        </div>
        <nav className="mt-10 flex flex-col gap-6 px-8">
          {[...NAV, { href: "/wishlist", label: "Wishlist" }, { href: "/account", label: "Account" }].map((n, i) => (
            <Link
              key={n.href}
              href={n.href}
              onClick={() => setMenu(false)}
              className="font-display text-4xl text-pearl"
              style={{ transition: `all .8s var(--ease-lux) ${i * 60}ms`, opacity: menu ? 1 : 0, transform: menu ? "none" : "translateY(20px)" }}
            >
              {n.label}
            </Link>
          ))}
        </nav>
      </div>
    </>
  );
}

function IconBtn({ children, label, onClick, className = "" }: { children: React.ReactNode; label: string; onClick: () => void; className?: string }) {
  return (
    <button aria-label={label} onClick={onClick} className={`relative p-2.5 text-pearl/85 transition-colors hover:text-champagne-200 ${className}`}>
      {children}
    </button>
  );
}

function IconLink({ children, label, href }: { children: React.ReactNode; label: string; href: string }) {
  return (
    <Link href={href} aria-label={label} className="relative p-2.5 text-pearl/85 transition-colors hover:text-champagne-200">
      {children}
    </Link>
  );
}

function Badge({ n }: { n: number }) {
  return (
    <span className="absolute right-0.5 top-0.5 grid h-4 min-w-4 place-items-center rounded-full bg-champagne-300 px-1 text-[10px] font-bold text-navy-950">
      {n}
    </span>
  );
}
