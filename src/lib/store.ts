"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Config } from "./catalog";

export interface CartItem {
  key: string;
  productId: string;
  config: Config;
  unitPrice: number;
  qty: number;
}

interface ShopState {
  cart: CartItem[];
  wishlist: string[];
  cartOpen: boolean;
  addToCart: (productId: string, config: Config, unitPrice: number) => void;
  removeFromCart: (key: string) => void;
  setQty: (key: string, qty: number) => void;
  clearCart: () => void;
  toggleWishlist: (productId: string) => void;
  setCartOpen: (open: boolean) => void;
}

const keyFor = (productId: string, c: Config) =>
  [productId, c.shape, c.carat, c.metal, c.size, c.engraving ?? ""].join("|");

export const useShop = create<ShopState>()(
  persist(
    (set) => ({
      cart: [],
      wishlist: [],
      cartOpen: false,
      addToCart: (productId, config, unitPrice) =>
        set((s) => {
          const key = keyFor(productId, config);
          const existing = s.cart.find((i) => i.key === key);
          const cart = existing
            ? s.cart.map((i) => (i.key === key ? { ...i, qty: i.qty + 1 } : i))
            : [...s.cart, { key, productId, config, unitPrice, qty: 1 }];
          return { cart, cartOpen: true };
        }),
      removeFromCart: (key) => set((s) => ({ cart: s.cart.filter((i) => i.key !== key) })),
      setQty: (key, qty) =>
        set((s) => ({
          cart: qty <= 0 ? s.cart.filter((i) => i.key !== key) : s.cart.map((i) => (i.key === key ? { ...i, qty } : i)),
        })),
      clearCart: () => set({ cart: [] }),
      toggleWishlist: (id) =>
        set((s) => ({
          wishlist: s.wishlist.includes(id) ? s.wishlist.filter((w) => w !== id) : [...s.wishlist, id],
        })),
      setCartOpen: (cartOpen) => set({ cartOpen }),
    }),
    { name: "sjc-shop", partialize: (s) => ({ cart: s.cart, wishlist: s.wishlist }) },
  ),
);

export const cartCount = (s: ShopState) => s.cart.reduce((n, i) => n + i.qty, 0);
export const cartTotal = (s: ShopState) => s.cart.reduce((n, i) => n + i.qty * i.unitPrice, 0);
