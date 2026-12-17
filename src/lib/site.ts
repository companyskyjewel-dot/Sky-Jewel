/** Business details - replace the placeholders before launch. */
export const SITE = {
  name: "Sky Jewel Company",
  short: "SJC",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  description:
    "Certified lab-grown diamond jewellery, crafted for a more sustainable tomorrow. Design your ring in real-time 3D.",
  // WhatsApp + phone: +91 91000 91050 (wa.me needs country code + number, digits only)
  whatsapp: process.env.NEXT_PUBLIC_WHATSAPP || "919100091050",
  phone: "+91 91000 91050",
  email: "sidhya@skyjewelcompany.com",
  emailLabel: "SJC enquiries",
  city: "India",
};

export const whatsappLink = (text: string) =>
  `https://wa.me/${SITE.whatsapp}?text=${encodeURIComponent(text)}`;
