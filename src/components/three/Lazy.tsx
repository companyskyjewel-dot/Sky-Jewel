"use client";

import dynamic from "next/dynamic";

/** Client-only, code-split entry points for the WebGL scenes. */
export const HeroCanvas = dynamic(() => import("./HeroScene"), { ssr: false });
export const ProductViewerLazy = dynamic(() => import("./ProductViewer"), { ssr: false });
export const PieceViewerLazy = dynamic(() => import("./PieceViewer"), { ssr: false });
