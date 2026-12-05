/**
 * Stylized 2D/2.5D Dark Vector Horror Character & POV Hand Renderer
 * Modeled on @onelightleft12 minimalist geometric stick/domed-bust horror style:
 * - Sleek lineless stick silhouettes for wide corridors & exteriors
 * - Shaded spherical pale heads + domed coat/jacket silhouettes for close-ups
 * - Crisp expressive eyes, sweat drops, nightmare grin morphs, and POV hands
 */

import { drawLightCone } from "./lighting_fx.mjs";
import { clamp, lerp, smoothstep } from "./math_utils.mjs";

export function drawRadialGlow(ctx, x, y, r, innerRgba, outerRgba = "rgba(0,0,0,0)") {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, innerRgba);
  g.addColorStop(1, outerRgba);
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
}

function roundedPath(ctx, x, y, w, h, r) {
  const rad = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rad, y);
  ctx.lineTo(x + w - rad, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
  ctx.lineTo(x + w, y + h - rad);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
  ctx.lineTo(x + rad, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
  ctx.lineTo(x, y + rad);
  ctx.quadraticCurveTo(x, y, x + rad, y);
  ctx.closePath();
}

/**
 * Sleek minimalist geometric stick silhouette (for wide aisles, beaches, night roads).
 */
export function drawStickSilhouette(ctx, x, y, scale = 1.0, opts = {}) {
  const t = opts.time ?? 0;
  const norm = opts.shotNorm ?? 0.5;
  const walking = opts.walking !== false;
  const tone = opts.tone || "#D8DCE4";
  const stride = walking ? Math.sin(t * 6.2) : 0.25;
  const bob = walking ? Math.abs(Math.sin(t * 6.2)) * 4 : Math.sin(t * 2.0) * 2;

  ctx.save();
  ctx.translate(x, y - bob);
  ctx.scale(scale, scale);

  // Subtle floor shadow
  ctx.fillStyle = "rgba(3, 5, 10, 0.42)";
  ctx.beginPath();
  ctx.ellipse(0, 128, 36, 9, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = tone;
  ctx.fillStyle = tone;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  // Legs
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.moveTo(-2, 48);
  ctx.lineTo(-22 - stride * 24, 122);
  ctx.moveTo(2, 48);
  ctx.lineTo(22 + stride * 24, 122);
  ctx.stroke();

  // Slender torso
  ctx.lineWidth = 12;
  ctx.beginPath();
  ctx.moveTo(0, -34);
  ctx.lineTo(0, 50);
  ctx.stroke();

  // Arms
  ctx.lineWidth = 9;
  const armReach = opts.holdingPhone ? -16 : stride * 18;
  ctx.beginPath();
  ctx.moveTo(0, -18);
  ctx.lineTo(-24 + stride * 14, 24);
  ctx.moveTo(0, -18);
  ctx.lineTo(26, 20 + armReach);
  ctx.stroke();

  if (opts.holdingPhone) {
    drawLightCone(ctx, 28, 22 + armReach, 75, -160, 8, 95, "rgba(128, 210, 255, 0.30)");
  }

  // Smooth shaded spherical head (lineless look)
  const hGrad = ctx.createRadialGradient(-8, -68, 6, 0, -60, 34);
  hGrad.addColorStop(0, "#E4E8F0");
  hGrad.addColorStop(1, "#A8AFBC");
  ctx.fillStyle = hGrad;
  ctx.beginPath();
  ctx.arc(0, -62, 32, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore();
}

/**
 * Domed bell-coat minimalist vector bust/character (@onelightleft12 close-up & mid style).
 */
export function drawHoodieProtagonist(ctx, x, y, scale = 1.0, opts = {}) {
  const t = opts.time ?? 0;
  const norm = opts.shotNorm ?? 0.5;
  const mode = opts.acting || "phone_hold";
  const expr = opts.expression || (mode === "shocked" ? "shocked" : "uneasy");
  const isBust = opts.bustMode === true;
  const hoodieColor = opts.hoodieColor || "#D69A28";
  const hoodieDark = opts.hoodieShadow || "#6E4A10";
  const coatSlate = opts.coatColor || (isBust ? "#373A47" : hoodieColor);
  const coatDark = opts.coatShadow || (isBust ? "#1E202A" : hoodieDark);
  const keySide = opts.keyLightSide || "left";
  const rimRgba = opts.rimColor || "rgba(255, 220, 148, 0.42)";
  const breath = Math.sin(t * 2.2) * 3.0;
  const sway = Math.sin(t * 1.1) * 0.014;

  ctx.save();
  ctx.translate(x, y + breath);
  ctx.scale(scale, scale);
  ctx.rotate(sway);

  if (!isBust) {
    // Ground shadow & slim lineless stick-legs
    ctx.fillStyle = "rgba(3, 5, 10, 0.48)";
    ctx.beginPath();
    ctx.ellipse(0, 212, 74, 15, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#191E2A";
    roundedPath(ctx, -30, 82, 22, 126, 11);
    ctx.fill();
    roundedPath(ctx, 8, 82, 22, 126, 11);
    ctx.fill();
  }

  const leanX = mode === "look_back" ? lerp(0, -8, smoothstep(0.1, 0.7, norm)) : 0;
  ctx.save();
  ctx.translate(leanX, 0);

  // Domed bell-coat torso (@onelightleft12 lineless airbrushed silhouette!)
  const torsoGrad = ctx.createRadialGradient(keySide === "left" ? -35 : 35, -35, 16, 0, 28, 175);
  torsoGrad.addColorStop(0, coatSlate);
  torsoGrad.addColorStop(1, coatDark);
  ctx.fillStyle = torsoGrad;

  if (isBust) {
    ctx.beginPath();
    ctx.moveTo(-148, 220);
    ctx.quadraticCurveTo(-142, -55, 0, -68);
    ctx.quadraticCurveTo(142, -55, 148, 220);
    ctx.closePath();
    ctx.fill();
  } else {
    ctx.beginPath();
    ctx.moveTo(-78, 106);
    ctx.quadraticCurveTo(-76, -58, 0, -72);
    ctx.quadraticCurveTo(76, -58, 78, 106);
    ctx.closePath();
    ctx.fill();
  }

  // Collar ring
  ctx.fillStyle = coatDark;
  ctx.beginPath();
  ctx.ellipse(0, -64, isBust ? 48 : 38, 14, 0, 0, Math.PI * 2);
  ctx.fill();

  // Volumetric phone / flashlight glow for standing shots
  if (!isBust && mode === "phone_hold") {
    ctx.save();
    ctx.translate(44, -22);
    ctx.rotate(-0.5);
    ctx.fillStyle = "#151924";
    roundedPath(ctx, -10, -24, 18, 30, 4);
    ctx.fill();
    ctx.fillStyle = "#9EE2FF";
    ctx.fillRect(-7, -20, 12, 22);
    drawLightCone(ctx, -1, -10, -45, -240, 10, 128, "rgba(130, 212, 255, 0.32)");
    ctx.restore();
  }

  // Slender pale-grey neck
  ctx.fillStyle = "#C6CBD4";
  roundedPath(ctx, -9, -102, 18, 42, 8);
  ctx.fill();

  // Perfectly circular lineless shaded head (distinct @onelightleft12 head ratio)
  const headTurn = mode === "look_back" ? lerp(0, 12, smoothstep(0.15, 0.65, norm)) : 0;
  const hx = headTurn * 0.25;
  const hy = -132;
  const hr = isBust ? 64 : 50;

  const faceGrad = ctx.createRadialGradient(hx - hr * 0.2, hy - hr * 0.15, hr * 0.2, hx, hy, hr * 1.08);
  faceGrad.addColorStop(0, "#E3E6ED");
  faceGrad.addColorStop(0.76, "#CBD0DA");
  faceGrad.addColorStop(1, "#9EA5B2");
  ctx.fillStyle = faceGrad;
  ctx.beginPath();
  ctx.arc(hx, hy, hr, 0, Math.PI * 2);
  ctx.fill();

  // Optional hair / hoodie rim if Amber hoodie protagonist
  if (!isBust && opts.showHood !== false) {
    ctx.strokeStyle = coatSlate;
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.arc(hx, hy, hr + 1, Math.PI * 0.88, Math.PI * 2.12);
    ctx.stroke();
  }

  // Soft light rim arc on head edge
  ctx.strokeStyle = rimRgba;
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.arc(hx, hy, hr - 1, Math.PI * 1.05, Math.PI * 1.75);
  ctx.stroke();

  // Expressive Eyes + Horror Morphs
  if (mode !== "walk_away") {
    const ex = hx + headTurn * 0.55;
    const eyeY = hy - 2;
    const eyeSpread = isBust ? 21 : 16;

    if (expr === "grin_horror") {
      // @onelightleft12 Nightmare Nurse Grin Morph (step_91_shot_7)
      const grin = smoothstep(0.2, 0.85, norm);
      for (const side of [-1, 1]) {
        ctx.fillStyle = "#16181F";
        ctx.beginPath();
        ctx.ellipse(ex + side * eyeSpread, eyeY - 12, 7.5, 9.5, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      const mw = lerp(22, 48, grin);
      const mh = lerp(4, 19, grin);
      ctx.fillStyle = "#08090D";
      ctx.beginPath();
      ctx.moveTo(ex - mw, hy + 18);
      ctx.quadraticCurveTo(ex, hy + 20 + mh, ex + mw, hy + 18);
      ctx.quadraticCurveTo(ex, hy + 20 - mh * 0.25, ex - mw, hy + 18);
      ctx.closePath();
      ctx.fill();
      if (grin > 0.35) {
        ctx.strokeStyle = "#DCDFE6";
        ctx.lineWidth = 1.8;
        for (let tx = -mw + 8; tx <= mw - 8; tx += 8) {
          ctx.beginPath();
          ctx.moveTo(ex + tx, hy + 19);
          ctx.lineTo(ex + tx, hy + 22 + mh * 0.45);
          ctx.stroke();
        }
      }
    } else if (expr === "shocked" || expr === "scared") {
      // Crisp white sclera circles with dark pupils + worried slanted brows + sweat drop (step_19_shot_1)
      const er = isBust ? 14 : 10.5;
      for (const side of [-1, 1]) {
        ctx.fillStyle = "#F7F8FA";
        ctx.strokeStyle = "#1B1E26";
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.arc(ex + side * eyeSpread, eyeY - 2, er, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "#0C0E14";
        ctx.beginPath();
        ctx.arc(ex + side * eyeSpread + (mode === "look_back" ? 3 : -2), eyeY - 1, er * 0.38, 0, Math.PI * 2);
        ctx.fill();

        // Slanted anxious brow
        ctx.strokeStyle = "#1B1E26";
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.moveTo(ex + side * (eyeSpread - 8), eyeY - er - 9);
        ctx.lineTo(ex + side * (eyeSpread + 10), eyeY - er - 4);
        ctx.stroke();
      }
      // Small startled 'o' mouth
      ctx.fillStyle = "#161820";
      ctx.beginPath();
      ctx.ellipse(ex, hy + 20, 6.5, 8.5, 0, 0, Math.PI * 2);
      ctx.fill();

      // Translucent cold blue sweat bead
      ctx.fillStyle = "rgba(155, 208, 245, 0.86)";
      ctx.beginPath();
      ctx.moveTo(ex + hr * 0.56, hy - hr * 0.42);
      ctx.quadraticCurveTo(ex + hr * 0.68, hy - hr * 0.18, ex + hr * 0.56, hy - hr * 0.12);
      ctx.quadraticCurveTo(ex + hr * 0.44, hy - hr * 0.18, ex + hr * 0.56, hy - hr * 0.42);
      ctx.fill();
    } else {
      for (const side of [-1, 1]) {
        ctx.fillStyle = "#151820";
        ctx.beginPath();
        ctx.ellipse(ex + side * eyeSpread, eyeY, 5.2, 6.8, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      if (mode === "phone_hold") {
        drawRadialGlow(ctx, 20, hy + 25, 110, "rgba(120, 205, 255, 0.36)");
      }
    }
  }

  ctx.restore();
  ctx.restore();
}

export function drawVoidEntity(ctx, x, y, scale = 1.0, opts = {}) {
  const t = opts.time ?? 0;
  const sway = Math.sin(t * 1.6) * 4;
  const tilt = Math.sin(t * 0.9) * 0.04;
  const glowAlpha = opts.eyeGlowAlpha ?? 0.0;
  const rimRgba = opts.rimColor || "rgba(215, 58, 62, 0.45)";

  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.rotate(tilt);

  drawRadialGlow(ctx, 0, -40, 220, "rgba(175, 22, 34, 0.18)");

  const coatGrad = ctx.createLinearGradient(0, -170, 0, 240);
  coatGrad.addColorStop(0, "#38121B");
  coatGrad.addColorStop(0.55, "#170A10");
  coatGrad.addColorStop(1, "#040407");
  ctx.fillStyle = coatGrad;

  ctx.beginPath();
  ctx.moveTo(-48, -92);
  ctx.quadraticCurveTo(-84, 20, -98 + sway, 238);
  ctx.lineTo(98 + sway, 238);
  ctx.quadraticCurveTo(84, 20, 48, -92);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = "#2A0F16";
  ctx.beginPath();
  ctx.ellipse(0, -124, 56, 66, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = rimRgba;
  ctx.lineWidth = 2.8;
  ctx.beginPath();
  ctx.arc(0, -124, 55, Math.PI * 1.1, Math.PI * 1.85, false);
  ctx.stroke();

  ctx.fillStyle = "#020205";
  ctx.beginPath();
  ctx.ellipse(0, -118, 38, 49, 0, 0, Math.PI * 2);
  ctx.fill();

  if (glowAlpha > 0.02) {
    drawRadialGlow(ctx, -14, -122, 24, `rgba(255, 202, 102, ${glowAlpha * 0.45})`);
    drawRadialGlow(ctx, 14, -122, 24, `rgba(255, 202, 102, ${glowAlpha * 0.45})`);
    ctx.fillStyle = `rgba(255, 218, 128, ${glowAlpha})`;
    for (const side of [-1, 1]) {
      ctx.beginPath();
      ctx.ellipse(side * 14, -122, 5.2, 3.0, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  ctx.restore();
}

/**
 * First-person POV dual pale-grey forearms reaching up from bottom corners (@onelightleft12 style).
 */
export function drawPOVGripHands(ctx, W, H, t, progress = 0.5, targetX = 540, targetY = 900) {
  const tremor = Math.sin(t * 22.0) * 2.5;
  const reach = smoothstep(0.08, 0.72, progress);
  const gap = lerp(170, 56, reach);

  ctx.save();
  ctx.fillStyle = "#D4D8E0";
  ctx.strokeStyle = "rgba(8, 10, 16, 0.35)";
  ctx.lineWidth = 3;

  for (const side of [-1, 1]) {
    const startX = W * 0.5 + side * 420;
    const startY = H + 80;
    const endX = targetX + side * gap + tremor * side * 0.4;
    const endY = targetY + tremor * 0.3;

    const dx = endX - startX;
    const dy = endY - startY;
    const angle = Math.atan2(dy, dx);
    const dist = Math.hypot(dx, dy);

    ctx.save();
    ctx.translate(startX, startY);
    ctx.rotate(angle);
    roundedPath(ctx, 0, -24, dist - 14, 48, 22);
    ctx.fill();

    // Rounded palm + fingers gripping forward
    ctx.beginPath();
    ctx.arc(dist - 10, 0, 34, 0, Math.PI * 2);
    ctx.fill();
    for (let f = -2; f <= 1; f++) {
      roundedPath(ctx, dist + 6, f * 15 - 6, 36, 13, 6);
      ctx.fill();
    }
    ctx.restore();
  }
  ctx.restore();
}

export function drawVectorHandAction(ctx, x, y, scale = 1.0, progress = 0.5, hoodieColor = "#DDA330") {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);

  const reachX = lerp(-155, 16, smoothstep(0.05, 0.72, progress));
  const reachY = lerp(65, -6, smoothstep(0.05, 0.72, progress));
  ctx.translate(reachX, reachY);

  ctx.fillStyle = "rgba(4, 6, 10, 0.45)";
  ctx.save();
  ctx.translate(10, 18);
  ctx.rotate(-0.35);
  roundedPath(ctx, -290, -28, 250, 74, 24);
  ctx.fill();
  ctx.restore();

  const sleeveGrad = ctx.createLinearGradient(-290, -35, -40, 45);
  sleeveGrad.addColorStop(0, "#7E5614");
  sleeveGrad.addColorStop(0.6, hoodieColor);
  sleeveGrad.addColorStop(1, "#E8B84E");
  ctx.fillStyle = sleeveGrad;
  ctx.save();
  ctx.rotate(-0.35);
  roundedPath(ctx, -290, -28, 250, 74, 24);
  ctx.fill();

  ctx.fillStyle = "#D4D8E0";
  roundedPath(ctx, -50, -24, 92, 64, 22);
  ctx.fill();
  roundedPath(ctx, 18, -18, 52, 22, 10);
  ctx.fill();
  roundedPath(ctx, 14, 6, 46, 20, 10);
  ctx.fill();
  ctx.restore();

  ctx.restore();
}
