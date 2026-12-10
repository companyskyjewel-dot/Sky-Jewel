import type { ShapeId } from "@/lib/catalog";

const PATHS: Record<ShapeId, React.ReactNode> = {
  round: (
    <>
      <circle cx="20" cy="20" r="15" />
      <polygon points="20,9 28,14 28,26 20,31 12,26 12,14" />
      <path d="M20 5v4M20 31v4M5 20h7M28 20h7M9.4 9.4l2.6 4.6M30.6 9.4L28 14M9.4 30.6l2.6-4.6M30.6 30.6L28 26" />
    </>
  ),
  oval: (
    <>
      <ellipse cx="20" cy="20" rx="11" ry="16" />
      <polygon points="20,8 26,13 26,27 20,32 14,27 14,13" />
      <path d="M20 4v4M20 32v4M9 20h5M26 20h5" />
    </>
  ),
  cushion: (
    <>
      <rect x="5" y="5" width="30" height="30" rx="9" />
      <rect x="12" y="12" width="16" height="16" rx="3" />
      <path d="M7 7l5 5M33 7l-5 5M7 33l5-5M33 33l-5-5" />
    </>
  ),
  princess: (
    <>
      <rect x="6" y="6" width="28" height="28" />
      <path d="M6 6l28 28M34 6L6 34M20 6v28M6 20h28" />
    </>
  ),
  pear: (
    <>
      <path d="M20 4 C 29 14, 32 20, 32 25 A 12 11 0 0 1 8 25 C 8 20, 11 14, 20 4 Z" />
      <path d="M20 12 L26 22 L20 31 L14 22 Z" />
    </>
  ),
  emerald: (
    <>
      <polygon points="13,4 27,4 32,9 32,31 27,36 13,36 8,31 8,9" />
      <polygon points="15,9 25,9 27,11 27,29 25,31 15,31 13,29 13,11" />
      <path d="M8 9l5 2M32 9l-5 2M8 31l5-2M32 31l-5-2" />
    </>
  ),
};

export default function ShapeIcon({ shape, className = "" }: { shape: ShapeId; className?: string }) {
  return (
    <svg viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="0.9" className={className} aria-hidden>
      {PATHS[shape]}
    </svg>
  );
}
