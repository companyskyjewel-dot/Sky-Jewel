"use client";

import { Lock, ShieldCheck, Truck } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useHydrated } from "@/lib/hooks";
import { getProduct, metalById, shapeById } from "@/lib/catalog";
import { emi, formatINR, GST_RATE } from "@/lib/pricing";
import { whatsappLink } from "@/lib/site";
import { cartTotal, useShop } from "@/lib/store";

const STATES = [
  "Andhra Pradesh", "Assam", "Bihar", "Chhattisgarh", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
  "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Odisha", "Punjab", "Rajasthan",
  "Tamil Nadu", "Telangana", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Other",
];

/**
 * Checkout. The payment step is provider-agnostic: once the gateway is chosen,
 * `startPayment` will call /api/checkout to create the order in Supabase and
 * open the provider's hosted payment flow.
 */
export default function Checkout() {
  const cart = useShop((s) => s.cart);
  const total = useShop(cartTotal);
  const mounted = useHydrated();
  const [submitted, setSubmitted] = useState(false);
  if (!mounted) return <div className="h-screen" />;

  if (!cart.length)
    return (
      <section className="flex min-h-[80vh] flex-col items-center justify-center px-6 pt-32 text-center">
        <h1 className="font-display text-5xl font-light">Your bag is empty</h1>
        <Link href="/collections" className="btn-gold mt-8">Explore Collections</Link>
      </section>
    );

  const gst = total - total / (1 + GST_RATE);
  const summary = cart
    .map((i) => `${getProduct(i.productId)?.name} — ${i.config.carat}ct ${i.config.shape}, ${metalById(i.config.metal).short}, size ${i.config.size} ×${i.qty}`)
    .join("\n");

  return (
    <section className="mx-auto grid max-w-[1300px] gap-14 px-6 pb-28 pt-36 lg:grid-cols-[1.3fr_1fr] lg:px-12">
      <form
        className="space-y-10"
        onSubmit={(e) => {
          e.preventDefault();
          setSubmitted(true);
        }}
      >
        <div>
          <p className="eyebrow flex items-center gap-2"><Lock className="h-3.5 w-3.5" /> Secure checkout</p>
          <h1 className="mt-4 font-display text-5xl font-light">Delivery details</h1>
        </div>
        <fieldset className="grid gap-5 sm:grid-cols-2">
          <Field label="Full name" name="name" autoComplete="name" className="sm:col-span-2" />
          <Field label="Mobile number" name="phone" type="tel" autoComplete="tel" pattern="[0-9+ ]{10,14}" />
          <Field label="Email" name="email" type="email" autoComplete="email" />
          <Field label="Address" name="address" autoComplete="street-address" className="sm:col-span-2" />
          <Field label="City" name="city" autoComplete="address-level2" />
          <Field label="PIN code" name="pincode" inputMode="numeric" pattern="[0-9]{6}" autoComplete="postal-code" />
          <label className="sm:col-span-2">
            <span className="text-xs uppercase tracking-[0.2em] text-mist">State</span>
            <select required name="state" className="mt-2 w-full border-b border-pearl/20 bg-navy-950 py-3 focus:border-champagne-300 focus:outline-none">
              {STATES.map((s) => <option key={s}>{s}</option>)}
            </select>
          </label>
        </fieldset>

        <div>
          <h2 className="font-display text-3xl">Payment</h2>
          <p className="mt-2 text-sm text-mist">UPI · Cards · Net banking · No-cost EMI · all secured by our payment partner.</p>
        </div>

        {submitted ? (
          <div className="border border-champagne-300/30 bg-champagne-300/5 p-6 text-sm leading-relaxed">
            <p className="font-display text-2xl text-champagne-200">Online payment is launching shortly.</p>
            <p className="mt-2 text-pearl/75">
              Our payment gateway is being connected. Meanwhile, a diamond specialist can confirm your order and share a
              secure payment link on WhatsApp.
            </p>
            <a
              href={whatsappLink(`Hi SJC, I'd like to place this order:\n${summary}\nTotal: ${formatINR(total)}`)}
              target="_blank"
              rel="noopener noreferrer"
              className="btn-gold mt-5"
            >
              Confirm on WhatsApp
            </a>
          </div>
        ) : (
          <button className="btn-gold w-full">Pay {formatINR(total)} securely</button>
        )}
      </form>

      <aside className="glass h-fit p-8 lg:sticky lg:top-28">
        <h2 className="font-display text-3xl">Order summary</h2>
        <ul className="mt-6 divide-y divide-pearl/8">
          {cart.map((i) => {
            const p = getProduct(i.productId)!;
            return (
              <li key={i.key} className="flex gap-4 py-4">
                <div className="relative h-20 w-20 shrink-0 overflow-hidden bg-navy-900">
                  <Image src={p.thumbnail} alt={p.name} fill sizes="80px" className="object-cover" />
                </div>
                <div className="flex-1 text-sm">
                  <p className="font-display text-lg">{p.name} <span className="text-mist">×{i.qty}</span></p>
                  <p className="text-xs text-mist">{i.config.carat} ct {shapeById(i.config.shape).label} · {metalById(i.config.metal).short} · Size {i.config.size}</p>
                </div>
                <span className="text-sm">{formatINR(i.unitPrice * i.qty)}</span>
              </li>
            );
          })}
        </ul>
        <dl className="mt-6 space-y-2.5 border-t border-pearl/10 pt-6 text-sm">
          <div className="flex justify-between"><dt className="text-mist">Insured shipping</dt><dd className="text-champagne-200">Free</dd></div>
          <div className="flex justify-between"><dt className="text-mist">Includes GST (3%)</dt><dd>{formatINR(gst)}</dd></div>
          <div className="flex items-baseline justify-between pt-3"><dt className="font-display text-xl">Total</dt><dd className="font-display text-3xl text-champagne-200">{formatINR(total)}</dd></div>
          <p className="text-right text-xs text-mist">or {formatINR(emi(total))}/month · no-cost EMI</p>
        </dl>
        <div className="mt-6 flex justify-around text-[11px] text-mist">
          <span className="flex items-center gap-1.5"><ShieldCheck className="h-4 w-4 text-champagne-300" /> Certified</span>
          <span className="flex items-center gap-1.5"><Truck className="h-4 w-4 text-champagne-300" /> Insured</span>
          <span className="flex items-center gap-1.5"><Lock className="h-4 w-4 text-champagne-300" /> Encrypted</span>
        </div>
      </aside>
    </section>
  );
}

function Field({ label, className = "", ...props }: React.InputHTMLAttributes<HTMLInputElement> & { label: string }) {
  return (
    <label className={className}>
      <span className="text-xs uppercase tracking-[0.2em] text-mist">{label}</span>
      <input required {...props} className="mt-2 w-full border-b border-pearl/20 bg-transparent py-3 focus:border-champagne-300 focus:outline-none" />
    </label>
  );
}
