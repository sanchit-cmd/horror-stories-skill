/**
 * Procedural texture patterns, volumetric light cones, camera rig transforms,
 * and 35mm organic grain/vignette post-processing for 2.5D Dark Vector Horror.
 */

import { clamp, lerp, mulberry32 } from "./math_utils.mjs";

const _patternCache = new Map();

/**
 * Generate a cached, deterministic tileable noise/patina CanvasPattern.
 */
export function getPatinaPattern(ctx, kind = "steel", seed = 404) {
  const key = `${kind}_${seed}`;
  if (_patternCache.has(key)) return _patternCache.get(key);

  const size = kind === "grain" ? 192 : 256;
  const off = document.createElement("canvas");
  off.width = size;
  off.height = size;
  const octx = off.getContext("2d");
  const rand = mulberry32(seed);

  if (kind === "grain") {
    octx.clearRect(0, 0, size, size);
    // Subtle atmospheric film texture (soft 2px blotches, gentle alpha so H.264 stays compact)
    for (let i = 0; i < 420; i++) {
      const lum = rand() > 0.5 ? 235 : 8;
      const a = (0.015 + rand() * 0.028).toFixed(3);
      octx.fillStyle = `rgba(${lum}, ${lum}, ${lum}, ${a})`;
      octx.fillRect(rand() * size, rand() * size, 2, 2);
    }
  } else if (kind === "steel") {
    octx.clearRect(0, 0, size, size);
    // Horizontal brushed metal scratches & subtle corrosion pits
    for (let i = 0; i < 160; i++) {
      const y = rand() * size;
      const x = rand() * size;
      const len = 18 + rand() * 88;
      const bright = rand() > 0.55;
      octx.strokeStyle = bright ? "rgba(180, 200, 230, 0.045)" : "rgba(4, 6, 10, 0.14)";
      octx.lineWidth = 0.8 + rand() * 1.4;
      octx.beginPath();
      octx.moveTo(x, y);
      octx.lineTo(x + len, y + (rand() - 0.5) * 2);
      octx.stroke();
    }
    for (let i = 0; i < 40; i++) {
      octx.fillStyle = "rgba(8, 10, 16, 0.16)";
      octx.beginPath();
      octx.arc(rand() * size, rand() * size, 1.5 + rand() * 5, 0, Math.PI * 2);
      octx.fill();
    }
  } else if (kind === "wood" || kind === "floor") {
    octx.clearRect(0, 0, size, size);
    for (let i = 0; i < 95; i++) {
      const x = rand() * size;
      const y = rand() * size;
      octx.strokeStyle = rand() > 0.5 ? "rgba(0, 0, 0, 0.18)" : "rgba(130, 155, 195, 0.03)";
      octx.lineWidth = 1 + rand() * 2;
      octx.beginPath();
      octx.moveTo(x, y);
      octx.lineTo(x + (rand() - 0.5) * 14, y + 32 + rand() * 80);
      octx.stroke();
    }
  } else {
    // Wall speckle / grime
    for (let i = 0; i < 220; i++) {
      octx.fillStyle = rand() > 0.5 ? "rgba(2, 4, 8, 0.12)" : "rgba(190, 210, 235, 0.025)";
      octx.beginPath();
      octx.arc(rand() * size, rand() * size, 0.8 + rand() * 2.5, 0, Math.PI * 2);
      octx.fill();
    }
  }

  const pat = ctx.createPattern(off, "repeat");
  _patternCache.set(key, pat);
  return pat;
}

export function fillPatternOverlay(ctx, pattern, alpha = 1.0, offsetX = 0, offsetY = 0) {
  if (!pattern) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(offsetX, offsetY);
  ctx.fillStyle = pattern;
  ctx.fillRect(-offsetX - 60, -offsetY - 60, 1200, 2040);
  ctx.restore();
}

/**
 * Volumetric beam/cone light gradient for corridor lamps, flashlights, door cracks.
 */
export function drawLightCone(ctx, x0, y0, x1, y1, halfW0, halfW1, innerRgba, outerRgba = "rgba(0,0,0,0)") {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, innerRgba);
  g.addColorStop(0.55, innerRgba.replace(/[\d.]+\)$/, (m) => `${parseFloat(m) * 0.35})`));
  g.addColorStop(1, outerRgba);

  const dx = x1 - x0;
  const dy = y1 - y0;
  const len = Math.max(1, Math.hypot(dx, dy));
  const nx = -dy / len;
  const ny = dx / len;

  ctx.save();
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(x0 - nx * halfW0, y0 - ny * halfW0);
  ctx.lineTo(x0 + nx * halfW0, y0 + ny * halfW0);
  ctx.lineTo(x1 + nx * halfW1, y1 + ny * halfW1);
  ctx.lineTo(x1 - nx * halfW1, y1 - ny * halfW1);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

/**
 * Compute continuous cinematic 2D camera transform matrix parameters (zoom, pan, roll, handheld sway).
 */
export function computeCameraState(movement, u, t, W, H, opts = {}) {
  const mode = movement || "corridor_push";
  const intensity = opts.intensity ?? 1.0;

  let zoom = 1.0;
  let panX = 0;
  let panY = 0;
  let roll = 0;
  let shakeAmp = 2.0;

  if (mode === "aerial_drift") {
    zoom = lerp(0.95, 1.24, u);
    panX = lerp(42, -52, u);
    panY = lerp(-24, 18, u);
    roll = lerp(-0.025, 0.014, u);
    shakeAmp = 1.4;
  } else if (mode === "tight_slide") {
    zoom = lerp(0.94, 1.26, u);
    panX = lerp(-26, 22, u);
    panY = lerp(18, -16, u);
    roll = lerp(-0.018, 0.012, u);
    shakeAmp = 2.6;
  } else if (mode === "slow_push_in") {
    zoom = lerp(1.0, 1.32, u);
    panX = lerp(12, -8, u);
    panY = lerp(34, -22, u);
    roll = lerp(0.0, 0.032 * intensity, u);
    shakeAmp = lerp(2.0, 6.2, u);
  } else if (mode === "whip_pan_left" || mode === "lookback_tilt") {
    zoom = lerp(1.04, 1.28, u);
    panX = lerp(-46, 28, u);
    panY = lerp(16, -12, u);
    roll = lerp(-0.035, 0.024, u);
    shakeAmp = 3.8;
  } else {
    // corridor_push / moody handheld dolly-in
    zoom = lerp(0.98, 1.26, u);
    panX = lerp(-28, 20, u);
    panY = lerp(22, -18, u);
    roll = lerp(-0.014, 0.022, u);
    shakeAmp = 2.8;
  }

  const activeVfx = opts.vfx || (typeof window !== "undefined" ? window.__hfActiveVfx || [] : []);
  const hasShake = activeVfx.includes("camera_shake") || activeVfx.includes("tremor");
  const shakeBoost = hasShake ? 3.8 * (opts.vfxIntensity ?? 0.8) : 1.0;

  // Organic handheld micro-drift (or high-frequency horror tremor when camera_shake is active!)
  const freqMul = hasShake ? 5.8 : 1.0;
  const driftX = Math.sin(t * 1.45 * freqMul) * shakeAmp * shakeBoost + Math.sin(t * 3.1 * freqMul) * (shakeAmp * 0.45 * shakeBoost);
  const driftY = Math.cos(t * 1.18 * freqMul) * (shakeAmp * 0.9 * shakeBoost) + Math.sin(t * 2.7 * freqMul) * (shakeAmp * 0.35 * shakeBoost);
  const driftRot = Math.sin(t * 0.85 * freqMul) * (hasShake ? 0.011 : 0.004);

  return {
    zoom,
    panX: panX + driftX,
    panY: panY + driftY,
    roll: roll + driftRot,
  };
}

export function applyCameraTransform(ctx, W, H, cam, parallaxFactor = 1.0) {
  ctx.translate(W / 2 + cam.panX * parallaxFactor, H / 2 + cam.panY * parallaxFactor);
  const effectiveZoom = 1 + (cam.zoom - 1) * parallaxFactor;
  ctx.scale(effectiveZoom, effectiveZoom);
  ctx.rotate(cam.roll * (0.4 + 0.6 * parallaxFactor));
  ctx.translate(-W / 2, -H / 2);
}

/**
 * Draw 35mm organic film grain, directional vignette, and subtle crimson dread bleed.
 */
export function applyPostAtmosphericGrade(ctx, W, H, t, opts = {}) {
  const grain = getPatinaPattern(ctx, "grain", 909);
  if (grain) {
    // Low-frequency organic texture drift preserves H.264 inter-frame compressibility (~15-22 MB reels)
    const gx = Math.floor((Math.sin(t * 0.7) * 0.5 + 0.5) * 16);
    const gy = Math.floor((Math.cos(t * 0.5) * 0.5 + 0.5) * 16);
    fillPatternOverlay(ctx, grain, opts.grainAlpha ?? 0.45, gx, gy);
  }

  // Strong vertical vignette framing top-left editorial HUD and lower-third captions (@onelightleft12 style)
  const topVig = ctx.createLinearGradient(0, 0, 0, H * 0.34);
  topVig.addColorStop(0, "rgba(4, 6, 10, 0.92)");
  topVig.addColorStop(0.55, "rgba(4, 6, 10, 0.42)");
  topVig.addColorStop(1, "rgba(4, 6, 10, 0)");
  ctx.fillStyle = topVig;
  ctx.fillRect(0, 0, W, H * 0.34);

  const botVig = ctx.createLinearGradient(0, H * 0.62, 0, H);
  botVig.addColorStop(0, "rgba(4, 6, 10, 0)");
  botVig.addColorStop(0.45, "rgba(4, 6, 10, 0.48)");
  botVig.addColorStop(1, "rgba(4, 6, 10, 0.94)");
  ctx.fillStyle = botVig;
  ctx.fillRect(0, H * 0.62, W, H * 0.38);

  // Subtle radial optical lens vignette
  const vig = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.28, W * 0.5, H * 0.5, H * 0.72);
  vig.addColorStop(0, "rgba(0, 0, 0, 0)");
  vig.addColorStop(0.7, "rgba(5, 7, 12, 0.24)");
  vig.addColorStop(1, "rgba(2, 3, 6, 0.78)");
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  if ((opts.crimsonBleed ?? 0) > 0.01) {
    const bleed = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.3, W * 0.5, H * 0.5, H * 0.72);
    bleed.addColorStop(0, "rgba(185, 22, 34, 0)");
    bleed.addColorStop(1, `rgba(185, 22, 34, ${clamp(opts.crimsonBleed, 0, 0.38)})`);
    ctx.fillStyle = bleed;
    ctx.fillRect(0, 0, W, H);
  }
}

/**
 * Modular Cinema Visual Effects Overlay Layer driven by ShotSpec.vfx flags:
 * - rain: Multi-plane diagonal storm rain streaks + subtle surface mist splash
 * - light_flicker: Voltage-drop bulb flutter & deep shadow pulse
 * - cctv_glitch: CRT horizontal scanline rolling tear + glitch slice shift
 * - vignette_burn: Smoldering amber/crimson film-burn edge flare & rising ash embers
 * - dust_embers: Illuminated floating dust & warm ember flecks inside light cones
 * - red_pulse: Sub-second crimson shock pulse around edges on jump cuts
 */
export function renderVisualEffectsLayer(ctx, W, H, t, norm, vfxList = [], intensity = 0.75) {
  if (!Array.isArray(vfxList) || vfxList.length === 0) return;

  // 1. Storm Rain Streaks (near fast streaks + far misty drizzle)
  if (vfxList.includes("rain")) {
    const rand = mulberry32(731);
    ctx.save();
    ctx.lineCap = "round";
    for (let i = 0; i < 85; i++) {
      const baseX = rand() * (W + 300) - 100;
      const baseY = rand() * H;
      const speed = 1350 + rand() * 850;
      const len = 34 + rand() * 52;
      const x = ((baseX - t * speed * 0.24) % (W + 200) + (W + 200)) % (W + 200) - 100;
      const y = (baseY + t * speed) % (H + 120) - 60;
      ctx.strokeStyle = i % 3 === 0 ? `rgba(195, 220, 250, ${0.26 * intensity})` : `rgba(155, 188, 232, ${0.15 * intensity})`;
      ctx.lineWidth = i % 3 === 0 ? 2.1 : 1.2;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x - len * 0.24, y + len);
      ctx.stroke();
    }
    ctx.restore();
  }

  // 2. Dust / Glowing Embers
  if (vfxList.includes("dust_embers") || vfxList.includes("vignette_burn")) {
    const isBurn = vfxList.includes("vignette_burn");
    const rand = mulberry32(419);
    ctx.save();
    for (let i = 0; i < 42; i++) {
      const bx = rand() * W;
      const by = rand() * H;
      const drift = 42 + rand() * 56;
      const ex = (bx + Math.sin(t * 1.3 + i) * 26 + W) % W;
      const ey = (by - t * drift + H * 20) % H;
      const r = 1.4 + rand() * 2.6;
      ctx.fillStyle = isBurn ? `rgba(255, 162, 68, ${0.42 * intensity})` : `rgba(245, 224, 178, ${0.28 * intensity})`;
      ctx.beginPath();
      ctx.arc(ex, ey, r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // 3. Voltage Drop / Bulb Flicker
  if (vfxList.includes("light_flicker")) {
    const p = Math.sin(t * 29.0) * Math.sin(t * 47.0);
    if (p > 0.58) {
      ctx.fillStyle = `rgba(3, 5, 9, ${0.38 * intensity})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  // 4. CCTV Scanlines & Tracking Glitch Tear
  if (vfxList.includes("cctv_glitch")) {
    ctx.save();
    ctx.fillStyle = `rgba(110, 235, 255, ${0.035 * intensity})`;
    for (let y = 0; y < H; y += 8) {
      ctx.fillRect(0, y, W, 2);
    }
    // Rolling tracking distortion bar
    const barY = (t * 360) % (H + 140) - 70;
    const barGrad = ctx.createLinearGradient(0, barY - 40, 0, barY + 40);
    barGrad.addColorStop(0, "rgba(120, 240, 255, 0)");
    barGrad.addColorStop(0.5, `rgba(140, 240, 255, ${0.14 * intensity})`);
    barGrad.addColorStop(1, "rgba(120, 240, 255, 0)");
    ctx.fillStyle = barGrad;
    ctx.fillRect(0, barY - 40, W, 80);

    // Subtle REC corner glint
    if (Math.sin(t * 6.0) > -0.2) {
      ctx.fillStyle = "rgba(175, 245, 235, 0.45)";
      ctx.font = "bold 18px monospace";
      ctx.textAlign = "right";
      ctx.fillText("LIVE FEED · CH04", W - 64, 245);
    }
    ctx.restore();
  }

  // 5. Organic Film Burn / Scorch Edge Flare
  if (vfxList.includes("vignette_burn")) {
    const pulse = 0.72 + 0.28 * Math.sin(t * 9.5);
    const bx = W * (0.86 + Math.sin(t * 1.8) * 0.06);
    const by = H * (0.28 + Math.cos(t * 1.4) * 0.14);
    const burnG = ctx.createRadialGradient(bx, by, 20, bx, by, 540);
    burnG.addColorStop(0, `rgba(255, 165, 58, ${0.26 * intensity * pulse})`);
    burnG.addColorStop(0.45, `rgba(218, 46, 36, ${0.18 * intensity * pulse})`);
    burnG.addColorStop(1, "rgba(120, 12, 12, 0)");
    ctx.fillStyle = burnG;
    ctx.fillRect(0, 0, W, H);
  }

  // 6. Climax Dread Crimson Pulse
  if (vfxList.includes("red_pulse")) {
    const beat = Math.pow(Math.max(0, Math.sin(t * 5.2)), 2);
    if (beat > 0.05) {
      const rp = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.25, W * 0.5, H * 0.5, H * 0.72);
      rp.addColorStop(0, "rgba(210, 24, 34, 0)");
      rp.addColorStop(1, `rgba(210, 24, 34, ${0.30 * beat * intensity})`);
      ctx.fillStyle = rp;
      ctx.fillRect(0, 0, W, H);
    }
  }
}
