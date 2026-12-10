export function DiamondMark({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 26 26" fill="none" className={className} aria-hidden>
      <path d="M2.5 13 L14.5 2.5 L23.5 7 L23.5 19 L14.5 23.5 Z" stroke="currentColor" strokeWidth="1.3" strokeLinejoin="round" />
      <path d="M7.8 13 L15 6.6 L19.6 8.9 L19.6 17.1 L15 19.4 Z" stroke="currentColor" strokeWidth="1.1" strokeLinejoin="round" />
    </svg>
  );
}

export function Logo({ className = "" }: { className?: string }) {
  return (
    <span className={`inline-flex items-center gap-1.5 text-pearl ${className}`}>
      <span className="font-logo text-[1.9rem] leading-none tracking-[-0.04em]" style={{ fontWeight: 500 }}>
        SJC
      </span>
      <DiamondMark className="h-7 w-7" />
      <span className="sr-only">Sky Jewel Company</span>
    </span>
  );
}
