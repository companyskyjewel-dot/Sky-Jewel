import Link from "next/link";
import { DiamondMark, Logo } from "@/components/brand/Logo";
import { SITE } from "@/lib/site";

const COLS = [
  { title: "Shop", links: [["All Jewellery", "/collections"], ["Design Your Ring", "/custom"], ["Wishlist", "/wishlist"]] },
  { title: "The House", links: [["Our Story", "/about"], ["Why Lab-Grown", "/about#lab-grown"], ["Certification", "/about#certification"], ["Contact", "/contact"]] },
  { title: "Care", links: [["Track Order", "/account"], ["Lifetime Exchange", "/about#promise"], ["Ring Size Guide", "/custom#size"], ["Book Consultation", "/contact"]] },
];

export default function Footer() {
  return (
    <footer className="relative overflow-hidden border-t border-pearl/8 bg-ink">
      <DiamondMark className="pointer-events-none absolute -right-24 -bottom-40 h-[34rem] w-[34rem] text-navy-800/50" />
      <div className="relative mx-auto max-w-[1500px] px-6 pb-10 pt-20 lg:px-12">
        <div className="grid gap-14 lg:grid-cols-[1.4fr_1fr_1fr_1fr]">
          <div className="max-w-sm">
            <Logo />
            <p className="mt-6 text-sm leading-relaxed text-mist">
              Certified lab-grown diamonds, set by hand in solid gold and platinum. Every piece rendered in real-time 3D
              before it is made for you.
            </p>
            <form className="mt-8 flex border-b border-pearl/20 focus-within:border-champagne-300">
              <input
                type="email"
                required
                placeholder="Join the private list"
                aria-label="Email address"
                className="w-full bg-transparent py-3 text-sm placeholder:text-mist/70 focus:outline-none"
              />
              <button className="eyebrow !text-champagne-200">Join</button>
            </form>
          </div>
          {COLS.map((c) => (
            <div key={c.title}>
              <h3 className="eyebrow mb-6">{c.title}</h3>
              <ul className="space-y-3.5">
                {c.links.map(([label, href]) => (
                  <li key={label}>
                    <Link href={href} className="link-underline text-sm text-pearl/75 hover:text-pearl">
                      {label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
        <div className="hairline my-12" />
        <div className="flex flex-col items-start justify-between gap-4 text-xs text-mist md:flex-row md:items-center">
          <p>© 2026 {SITE.name}. All rights reserved.</p>
          <p className="flex flex-wrap gap-x-6 gap-y-2">
            <span>IGI / GIA certified</span>
            <span>BIS hallmarked</span>
            <span>Insured shipping across India</span>
            <span>Secure payments</span>
          </p>
        </div>
      </div>
    </footer>
  );
}
