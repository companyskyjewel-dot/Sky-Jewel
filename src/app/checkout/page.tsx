import type { Metadata } from "next";
import Checkout from "@/components/shop/Checkout";

export const metadata: Metadata = { title: "Secure Checkout", robots: { index: false } };

export default function CheckoutPage() {
  return (
    <div className="theme-light">
      <Checkout />
    </div>
  );
}
