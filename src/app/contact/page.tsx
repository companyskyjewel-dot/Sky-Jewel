import { Mail, MessageCircle, Phone, Video } from "lucide-react";
import type { Metadata } from "next";
import { SITE, whatsappLink } from "@/lib/site";

export const metadata: Metadata = { title: "Contact & Consultations" };

export default function ContactPage() {
  const ways = [
    { icon: MessageCircle, title: "WhatsApp a specialist", text: "Fastest replies, 10am – 8pm IST.", href: whatsappLink("Hey, I would like to get my diamond jewellery customised."), cta: "Start chat" },
    { icon: Video, title: "Video consultation", text: "See any design live, on a call.", href: whatsappLink("I'd like to book a video consultation."), cta: "Book a slot" },
    { icon: Phone, title: "Call us", text: SITE.phone, href: `tel:${SITE.phone.replace(/\s/g, "")}`, cta: "Call now" },
    { icon: Mail, title: SITE.emailLabel, text: SITE.email, href: `mailto:${SITE.email}`, cta: "Write to us" },
  ];
  return (
    <div className="theme-light">
    <section className="mx-auto max-w-[1300px] px-6 pb-28 pt-44 lg:px-12">
      <p className="eyebrow">Contact</p>
      <h1 className="mt-4 max-w-3xl font-display text-6xl font-light leading-[1.02]">
        We&apos;re here to <em className="text-gold">help you choose.</em>
      </h1>
      <div className="mt-16 grid gap-5 sm:grid-cols-2">
        {ways.map(({ icon: Icon, title, text, href, cta }) => (
          <a key={title} href={href} target={href.startsWith("http") ? "_blank" : undefined} rel="noopener noreferrer" className="glass group p-9 transition-colors hover:border-champagne-300/40">
            <Icon className="h-7 w-7 text-champagne-300" strokeWidth={1.1} />
            <h2 className="mt-6 font-display text-3xl">{title}</h2>
            <p className="mt-2 text-sm text-mist">{text}</p>
            <span className="mt-6 inline-block text-xs tracking-[0.2em] text-champagne-200">{cta.toUpperCase()} →</span>
          </a>
        ))}
      </div>
    </section>
    </div>
  );
}
