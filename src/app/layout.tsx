import type { Metadata, Viewport } from "next";
import { Cormorant_Garamond, Jost } from "next/font/google";
import AuthSync from "@/components/layout/AuthSync";
import CatalogSync from "@/components/layout/CatalogSync";
import Footer from "@/components/layout/Footer";
import Header from "@/components/layout/Header";
import SmoothScroll from "@/components/layout/SmoothScroll";
import CartDrawer from "@/components/shop/CartDrawer";
import WhatsAppButton from "@/components/shop/WhatsAppButton";
import { loadCatalog } from "@/lib/catalog-db";
import { SITE } from "@/lib/site";
import "./globals.css";

// headings: Cormorant Garamond (client, 2026-12-17: matches the second SJC site; Bodoni's hairlines were too faint)
const display = Cormorant_Garamond({
  variable: "--font-cormorant-display",
  subsets: ["latin"],
  weight: ["300", "400", "500", "600"],
  style: ["normal", "italic"],
});

// body text
const jost = Jost({
  variable: "--font-jost",
  subsets: ["latin"],
});

// only for the "SJC" text logo, which must stay exactly as designed
const logoFont = Cormorant_Garamond({
  variable: "--font-cormorant-logo",
  subsets: ["latin"],
  weight: ["500"],
});

export const metadata: Metadata = {
  metadataBase: new URL(SITE.url),
  title: {
    default: "SJC — Lab-Grown Diamond Jewellery, Redefined | Sky Jewel Company",
    template: "%s | SJC Sky Jewel Company",
  },
  description: SITE.description,
  openGraph: {
    type: "website",
    siteName: SITE.name,
    images: ["/brand/sjc-logo.png"],
    locale: "en_IN",
  },
};

export const viewport: Viewport = {
  themeColor: "#050c22",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en-IN" className={`${display.variable} ${jost.variable} ${logoFont.variable} antialiased`}>
      <body className="min-h-dvh">
        <CatalogData />
        <AuthSync />
        <SmoothScroll />
        <Header />
        <main>{children}</main>
        <Footer />
        <CartDrawer />
        <WhatsAppButton />
      </body>
    </html>
  );
}

/** product text from Supabase (cached), handed to the browser before anything reads the catalogue */
async function CatalogData() {
  const { rows, rate } = await loadCatalog();
  return <CatalogSync rows={rows} rate={rate} />;
}
