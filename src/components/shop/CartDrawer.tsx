"use client";

import { Minus, Plus, ShieldCheck, Truck, X } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useEffect } from "react";
import { getProduct, metalById, shapeById } from "@/lib/catalog";
import { emi, formatINR } from "@/lib/pricing";
import { cartTotal, useShop } from "@/lib/store";

export default function CartDrawer() {
  const open = useShop((s) => s.cartOpen);
  const setOpen = useShop((s) => s.setCartOpen);
  const cart = useShop((s) => s.cart);
  const total = useShop(cartTotal);
  const setQty = useShop((s) => s.setQty);
  const remove = useShop((s) => s.removeFromCart);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [setOpen]);

  return (
    <div className={`fixed inset-0 z-[60] ${open ? "" : "pointer-events-none"}`} aria-hidden={!open}>
      <div
        onClick={() => setOpen(false)}
        className={`absolute inset-0 bg-ink/60 backdrop-blur-sm transition-opacity duration-700 ${open ? "opacity-100" : "opacity-0"}`}
      />
      <aside
        role="dialog"
        aria-label="Shopping bag"
        className={`absolute right-0 top-0 flex h-full w-full max-w-md flex-col bg-navy-950 shadow-2xl transition-transform duration-700 ease-[var(--ease-lux)] ${open ? "translate-x-0" : "translate-x-full"}`}
      >
        <div className="flex items-center justify-between border-b border-pearl/8 px-7 py-6">
          <h2 className="font-display text-3xl">Your Bag</h2>
          <button aria-label="Close bag" onClick={() => setOpen(false)} className="p-2 text-pearl/70 hover:text-pearl">
            <X className="h-5 w-5" strokeWidth={1.3} />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-7 py-4" data-lenis-prevent>
          {cart.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center text-center">
              <p className="font-display text-2xl">Your bag is waiting</p>
              <p className="mt-3 text-sm text-mist">Every SJC piece is made to order in your chosen metal and diamond.</p>
              <Link href="/collections" onClick={() => setOpen(false)} className="btn-gold mt-8">
                Explore Collections
              </Link>
            </div>
          ) : (
            <ul className="divide-y divide-pearl/8">
              {cart.map((item) => {
                const p = getProduct(item.productId);
                if (!p) return null;
                return (
                  <li key={item.key} className="flex gap-4 py-5">
                    <div className="relative h-24 w-24 shrink-0 overflow-hidden bg-navy-900">
                      <Image src={p.thumbnail} alt={p.name} fill sizes="96px" className="object-cover" />
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between gap-2">
                        <p className="font-display text-xl leading-tight">{p.name}</p>
                        <button onClick={() => remove(item.key)} aria-label="Remove" className="text-mist hover:text-pearl">
                          <X className="h-4 w-4" />
                        </button>
                      </div>
                      <p className="mt-1 text-xs leading-relaxed text-mist">
                        {item.config.carat} ct {shapeById(item.config.shape).label} · {metalById(item.config.metal).short} · Size {item.config.size}
                        {item.config.engraving ? ` · “${item.config.engraving}”` : ""}
                      </p>
                      <div className="mt-3 flex items-center justify-between">
                        <div className="flex items-center border border-pearl/15">
                          <button aria-label="Decrease" className="p-1.5" onClick={() => setQty(item.key, item.qty - 1)}>
                            <Minus className="h-3 w-3" />
                          </button>
                          <span className="w-7 text-center text-sm">{item.qty}</span>
                          <button aria-label="Increase" className="p-1.5" onClick={() => setQty(item.key, item.qty + 1)}>
                            <Plus className="h-3 w-3" />
                          </button>
                        </div>
                        <span className="text-sm text-champagne-200">{formatINR(item.unitPrice * item.qty)}</span>
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        {cart.length > 0 && (
          <div className="border-t border-pearl/8 px-7 py-6">
            <div className="mb-1 flex justify-between text-sm">
              <span className="text-mist">Subtotal (incl. GST)</span>
              <span className="font-display text-2xl">{formatINR(total)}</span>
            </div>
            <p className="mb-5 text-right text-xs text-mist">or {formatINR(emi(total))}/month · No-cost EMI</p>
            <Link href="/checkout" onClick={() => setOpen(false)} className="btn-gold w-full">
              Secure Checkout
            </Link>
            <div className="mt-5 flex justify-center gap-6 text-[11px] text-mist">
              <span className="flex items-center gap-1.5"><Truck className="h-3.5 w-3.5" /> Free insured shipping</span>
              <span className="flex items-center gap-1.5"><ShieldCheck className="h-3.5 w-3.5" /> 100% secure</span>
            </div>
          </div>
        )}
      </aside>
    </div>
  );
}
