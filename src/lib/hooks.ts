"use client";

import { useSyncExternalStore } from "react";

const noopSubscribe = () => () => {};

/** false during SSR + hydration, true afterwards (for localStorage-backed UI). */
export function useHydrated() {
  return useSyncExternalStore(noopSubscribe, () => true, () => false);
}

/** Lower 3D quality on small screens / low-core devices. */
export function useRenderQuality(): "high" | "low" {
  return useSyncExternalStore(
    noopSubscribe,
    () => (window.matchMedia("(max-width: 768px)").matches || (navigator.hardwareConcurrency ?? 8) <= 4 ? "low" : "high"),
    () => "high",
  );
}

/** true on touch-first devices (phones, tablets); false during SSR + hydration. */
export function useTouchScreen() {
  return useSyncExternalStore(noopSubscribe, () => window.matchMedia("(pointer: coarse)").matches, () => false);
}
