/** shown the instant a product is tapped, while its page arrives */
export default function Loading() {
  return (
    <div className="grid min-h-[100svh] lg:grid-cols-[1.25fr_1fr]">
      <div className="relative flex min-h-[60svh] flex-col items-center justify-center gap-4 bg-[radial-gradient(ellipse_at_50%_40%,#17306a_0%,#08142f_55%,#030817_100%)] lg:min-h-0">
        <div className="h-px w-40 overflow-hidden bg-white/10">
          <div className="h-full w-1/3 animate-[loadbar_1.1s_ease-in-out_infinite] bg-champagne-300" />
        </div>
        <span className="eyebrow">Polishing facets</span>
      </div>
      <div className="space-y-6 px-6 pt-10 lg:px-14 lg:pt-32">
        <div className="h-3 w-32 animate-pulse bg-pearl/10" />
        <div className="h-12 w-3/4 animate-pulse bg-pearl/10" />
        <div className="h-5 w-2/3 animate-pulse bg-pearl/10" />
        <div className="h-8 w-40 animate-pulse bg-champagne-300/15" />
      </div>
    </div>
  );
}
