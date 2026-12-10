/** Business details - replace the placeholders before launch. */
export const SITE = {
  name: "Sky Jewel Company",
  short: "SJC",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  description:
    "Certified lab-grown diamond jewellery, crafted for a more sustainable tomorrow. Design your ring in real-time 3D.",
  // TODO(owner): real numbers / email / address
  whatsapp: process.env.NEXT_PUBLIC_WHATSAPP ?? "910000000000",
  phone: "+91 00000 00000",
  email: "hello@example.com",
  city: "India",
};

export const whatsappLink = (text: string) =>
  `https://wa.me/${SITE.whatsapp}?text=${encodeURIComponent(text)}`;
