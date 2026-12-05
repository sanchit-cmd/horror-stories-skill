/**
 * Deterministic math, easing, and seeded PRNG utilities for 2.5D Dark Vector Horror Reels.
 */

export function clamp(val, min, max) {
  return Math.max(min, Math.min(max, val));
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function smoothstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / (edge1 - edge0 || 1), 0, 1);
  return t * t * (3 - 2 * t);
}

export function easeInOutCubic(t) {
  const x = clamp(t, 0, 1);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

export function easeOutCubic(t) {
  const x = clamp(t, 0, 1);
  return 1 - Math.pow(1 - x, 3);
}

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function next() {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function horrorFlicker(t, seedOffset = 0, glitchWindow = null) {
  const s1 = Math.sin((t + seedOffset) * 16.4);
  const s2 = Math.sin((t + seedOffset) * 39.2);
  let val = 0.88 + 0.07 * s1 + 0.04 * s2;
  if (glitchWindow && t >= glitchWindow[0] && t <= glitchWindow[1]) {
    const p = Math.sin((t - glitchWindow[0]) * 48.0);
    val = p > 0.15 ? 0.94 : 0.22;
  }
  return clamp(val, 0.15, 1.0);
}
