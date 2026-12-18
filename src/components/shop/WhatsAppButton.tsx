"use client";

import { logEnquiry } from "@/app/actions";
import { whatsappLink } from "@/lib/site";

export default function WhatsAppButton() {
  return (
    <a
      onClick={() => void logEnquiry("whatsapp", null, window.location.pathname).catch(() => {})}
      href={whatsappLink("Hey, I would like to get my diamond jewellery customised.")}
      target="_blank"
      rel="noopener noreferrer"
      aria-label="Chat with a diamond expert on WhatsApp"
      data-whatsapp-float
      className="group fixed bottom-6 right-6 z-40 flex items-center gap-3 rounded-full border border-champagne-300/30 bg-navy-900/80 py-3 pl-3 pr-3 backdrop-blur-xl transition-all duration-500 hover:pr-5"
    >
      <svg viewBox="0 0 24 24" className="h-6 w-6 fill-champagne-200" aria-hidden>
        <path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21c5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2Zm5.8 14.06c-.24.68-1.42 1.3-1.95 1.35-.52.05-1.01.24-3.4-.71-2.87-1.13-4.69-4.07-4.83-4.26-.14-.19-1.15-1.53-1.15-2.92 0-1.39.73-2.07.99-2.36.26-.28.57-.35.76-.35l.54.01c.17.01.41-.07.64.49.24.57.8 1.96.87 2.1.07.14.12.31.02.5-.09.19-.14.31-.28.47l-.42.49c-.14.14-.29.29-.12.57.17.28.73 1.2 1.57 1.95 1.08.96 1.99 1.26 2.27 1.4.28.14.45.12.61-.07.17-.19.71-.83.9-1.11.19-.28.38-.24.64-.14.26.09 1.65.78 1.93.92.28.14.47.21.54.33.07.12.07.68-.17 1.35Z" />
      </svg>
      <span className="max-w-0 overflow-hidden whitespace-nowrap text-sm text-pearl transition-all duration-500 group-hover:max-w-40">
        Talk to an expert
      </span>
    </a>
  );
}
