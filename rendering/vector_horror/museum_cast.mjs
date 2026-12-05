/**
 * Refined Minimalist @onelightleft12-Style Vector Characters & Statues
 * - Pure lineless smooth geometric silhouettes (no cluttered micro-pockets or heavy black ink lines)
 * - Larger clean spherical heads with smooth radial falloff + optional 50/50 chiaroscuro split-shadow
 * - Iconic peaked security cap with gold diamond crest (@onelightleft12 Night Bus driver style)
 * - 3 distinct sculptural stone statue silhouettes + Statue #18 matching uniform reveal
 */

import { drawLightCone } from "./lighting_fx.mjs";
import { clamp, lerp, smoothstep } from "./math_utils.mjs";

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

export function drawFloorCastShadow(ctx, x, footY, dirX = 1.0, len = 140, width = 34, alpha = 0.36) {
  ctx.save();
  const endY = footY + Math.max(22, Math.abs(len) * 0.38);
  const sGrad = ctx.createRadialGradient(x, footY + 6, 4, x + dirX * len * 0.55, (footY + endY) * 0.5, Math.max(40, Math.abs(len) * 0.95));
  sGrad.addColorStop(0, `rgba(4, 6, 11, ${alpha})`);
  sGrad.addColorStop(0.65, `rgba(4, 6, 11, ${alpha * 0.35})`);
  sGrad.addColorStop(1, "rgba(4, 6, 11, 0)");
  ctx.fillStyle = sGrad;
  ctx.beginPath();
  ctx.ellipse(x + dirX * len * 0.42, (footY + endY) * 0.5, Math.max(width, Math.abs(len) * 0.65), Math.max(12, Math.abs(len) * 0.16), Math.atan2(endY - footY, dirX * len) * 0.35, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

/**
 * Clean lineless @onelightleft12 peaked cap with gold diamond crest emblem (step_6.png Night Bus style).
 */
function drawSecurityCap(ctx, facing = 1, keySide = 1) {
  ctx.save();
  const capGrad = ctx.createLinearGradient(keySide * 30, -44, -keySide * 30, -10);
  capGrad.addColorStop(0, "#394D6B");
  capGrad.addColorStop(0.65, "#253349");
  capGrad.addColorStop(1, "#141D2B");

  // Clean wide flared cap crown (zero outline clutter!)
  ctx.fillStyle = capGrad;
  ctx.beginPath();
  ctx.moveTo(-29, -15);
  ctx.lineTo(-35, -34);
  ctx.quadraticCurveTo(0, -46, 35, -34);
  ctx.lineTo(29, -15);
  ctx.closePath();
  ctx.fill();

  // Dark cap band
  ctx.fillStyle = "#101622";
  ctx.fillRect(-30, -18, 60, 6);

  // Gold diamond crest centered on front of cap
  const gx = 3 * facing;
  const gy = -29;
  ctx.fillStyle = "#F4C542";
  ctx.beginPath();
  ctx.moveTo(gx, gy - 7);
  ctx.lineTo(gx + 6, gy);
  ctx.lineTo(gx, gy + 7);
  ctx.lineTo(gx - 6, gy);
  ctx.closePath();
  ctx.fill();

  // Sleek curved visor brim
  ctx.fillStyle = "#182233";
  ctx.beginPath();
  ctx.ellipse(7 * facing, -13, 27, 5.5, 0, Math.PI, Math.PI * 2, true);
  ctx.quadraticCurveTo(7 * facing, -7, -20 + 14 * facing, -13);
  ctx.fill();

  // Soft overhead rim edge glint along cap peak
  ctx.strokeStyle = "rgba(180, 208, 245, 0.35)";
  ctx.lineWidth = 1.8;
  ctx.beginPath();
  ctx.moveTo(-32, -33);
  ctx.quadraticCurveTo(0, -44, 32, -33);
  ctx.stroke();
  ctx.restore();
}

export function drawStickGuard(ctx, x, y, scale = 1.0, opts = {}) {
  const t = opts.time ?? 0;
  const norm = opts.shotNorm ?? 0.5;
  const pose = opts.pose || "walk"; // walk | run | idle | handover | pause_back | look_up | fear
  const facing = opts.facing ?? 1;
  const keySide = opts.keySide ?? facing;
  const shadowDir = opts.shadowDir ?? -facing;
  const splitShadow = Boolean(opts.splitShadow);
  const rimCol = opts.rimColor || "rgba(185, 215, 250, 0.45)";
  const skinTone = "#DCE1EA";

  const speed = pose === "run" ? 13.0 : pose === "walk" ? 6.0 : 0;
  const stride = speed ? Math.sin(t * speed) : 0.14;
  const bounce = speed ? Math.abs(Math.sin(t * speed)) * (pose === "run" ? 9 : 4) : Math.sin(t * 2.0) * 1.5;
  const lean = pose === "run" ? 0.15 * facing : pose === "look_up" ? -0.05 : 0;

  ctx.save();
  drawFloorCastShadow(ctx, x, y + 146 * scale, shadowDir * scale, 145 * scale, 32 * scale, 0.54);

  ctx.translate(x, y - bounce);
  ctx.scale(scale, scale);
  ctx.rotate(lean);

  // Smooth ground contact puddle shadow
  ctx.fillStyle = "rgba(2, 4, 8, 0.62)";
  ctx.beginPath();
  ctx.ellipse(0, 148 + bounce * 0.4, 42, 10, 0, 0, Math.PI * 2);
  ctx.fill();

  // Clean Lineless Rounded Cylindrical Stick Legs (@onelightleft12 style — ZERO black borders!)
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  const legSpread = pose === "run" ? 40 : pose === "walk" ? 24 : 13;
  const lFootX = -legSpread * stride - (speed ? 0 : 10);
  const rFootX = legSpread * stride + (speed ? 0 : 10);

  ctx.strokeStyle = "#C6CDD9";
  ctx.lineWidth = 10.5;
  ctx.beginPath();
  ctx.moveTo(-6, 52);
  ctx.lineTo(lFootX, 144);
  ctx.moveTo(6, 52);
  ctx.lineTo(rFootX, 144);
  ctx.stroke();

  // Back slender rounded arm
  const armSwing = speed ? stride * 24 : 0;
  ctx.strokeStyle = "#B8C0CF";
  ctx.lineWidth = 8.5;
  ctx.beginPath();
  ctx.moveTo(-18 * facing, -30);
  ctx.lineTo(-30 * facing - armSwing * 0.5, 22);
  ctx.stroke();

  // Sleek tapered domed-bell uniform torso (matches Night Bus PART 5 / PART 6 clean coat silhouette!)
  const gx0 = keySide > 0 ? 34 : -34;
  const shirtGrad = ctx.createLinearGradient(gx0, -48, -gx0, 62);
  shirtGrad.addColorStop(0, "#364A6B");
  shirtGrad.addColorStop(0.55, "#23324A");
  shirtGrad.addColorStop(1, "#121A28");
  ctx.fillStyle = shirtGrad;
  ctx.beginPath();
  ctx.moveTo(-29, 58);
  ctx.quadraticCurveTo(-30, -34, 0, -46);
  ctx.quadraticCurveTo(30, -34, 29, 58);
  ctx.closePath();
  ctx.fill();

  // Soft collar fold + tiny crisp gold uniform buttons & shield badge (clean minimal visual cues!)
  ctx.fillStyle = "#141D2C";
  ctx.beginPath();
  ctx.ellipse(0, -44, 17, 6, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#E8BC4A";
  for (const by of [-16, 4, 24]) {
    ctx.beginPath();
    ctx.arc(2 * facing, by, 3.0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Soft rim glint on light-facing shoulder
  ctx.strokeStyle = rimCol;
  ctx.lineWidth = 2.2;
  ctx.beginPath();
  if (keySide >= 0) {
    ctx.moveTo(26, 46);
    ctx.quadraticCurveTo(28, -28, 6, -44);
  } else {
    ctx.moveTo(-26, 46);
    ctx.quadraticCurveTo(-28, -28, -6, -44);
  }
  ctx.stroke();

  // Clean belt line (subtle dark shadow band)
  ctx.fillStyle = "#0F141E";
  ctx.fillRect(-29, 36, 58, 7);
  ctx.fillStyle = "#E8BC4A";
  ctx.fillRect(-5, 36, 10, 7);

  // Front arm + flashlight beam
  const aimAngle = pose === "handover" ? -0.42 * facing : pose === "fear" ? -0.82 : 0.14 * facing;
  const fx = 20 * facing + Math.cos(aimAngle) * 44 * facing;
  const fy = -18 + Math.sin(aimAngle) * 44;

  ctx.strokeStyle = skinTone;
  ctx.lineWidth = 8.5;
  ctx.beginPath();
  ctx.moveTo(18 * facing, -26);
  ctx.lineTo(fx, fy);
  ctx.stroke();

  if (opts.flashlight !== false) {
    ctx.save();
    ctx.translate(fx, fy);
    ctx.rotate(aimAngle);
    ctx.fillStyle = "#5D697E";
    ctx.beginPath();
    ctx.roundRect(-4, -5, 22 * facing, 10, 3);
    ctx.fill();
    ctx.fillStyle = "#FFF4C2";
    ctx.fillRect(16 * facing, -4, 4 * facing, 8);
    const beamLen = opts.beamLen ?? 340;
    const beamSpread = opts.beamSpread ?? 150;
    drawLightCone(
      ctx,
      20 * facing,
      0,
      20 * facing + beamLen * facing,
      pose === "look_up" ? -70 : 12,
      10,
      beamSpread,
      "rgba(255, 234, 170, 0.36)",
    );
    ctx.restore();
  }

  // Slender lineless neck + large expressive circular shaded head (key @onelightleft12 head-to-body ratio!)
  ctx.fillStyle = "#C6CDD9";
  roundedPath(ctx, -6, -66, 12, 26, 6);
  ctx.fill();

  const headTilt = pose === "look_up" ? lerp(0, -0.22, smoothstep(0.15, 0.75, norm)) : 0;
  ctx.save();
  ctx.translate(0, -94);
  ctx.rotate(headTilt);

  const headGrad = ctx.createRadialGradient(11 * keySide, -10, 7, 0, 0, 38);
  headGrad.addColorStop(0, "#F3F5F9");
  headGrad.addColorStop(0.75, "#D6DCE6");
  headGrad.addColorStop(1, "#9CA5B5");
  ctx.fillStyle = headGrad;
  ctx.beginPath();
  ctx.arc(0, 0, 33, 0, Math.PI * 2);
  ctx.fill();

  // Soft natural 1-tone-lower crescent shadow shading (NO harsh pure-black vertical split block!)
  if (splitShadow) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, 33, 0, Math.PI * 2);
    ctx.clip();
    const sCurve = ctx.createRadialGradient(-16 * keySide, -2, 6, -10 * keySide, 0, 44);
    sCurve.addColorStop(0, "rgba(42, 52, 74, 0.34)");
    sCurve.addColorStop(0.6, "rgba(42, 52, 74, 0.16)");
    sCurve.addColorStop(1, "rgba(42, 52, 74, 0)");
    ctx.fillStyle = sCurve;
    ctx.fillRect(-36, -36, 72, 72);
    ctx.restore();
  }

  // Lineless peaked security cap with gold diamond crest
  drawSecurityCap(ctx, facing, keySide);

  if (opts.showFace !== false && pose !== "pause_back") {
    const ex = 5 * facing;
    if (pose === "fear") {
      // Classic @onelightleft12 shocked white sclera circles + worried diagonal brows + sweat drop!
      for (const s of [-1, 1]) {
        ctx.fillStyle = "#F8F9FB";
        ctx.strokeStyle = "#191C24";
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.arc(ex + s * 11, 4, 6.8, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "#11141B";
        ctx.beginPath();
        ctx.arc(ex + s * 11, 4, 2.5, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.strokeStyle = "#191C24";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(ex - 16, -6);
      ctx.lineTo(ex - 6, -3);
      ctx.moveTo(ex + 6, -3);
      ctx.lineTo(ex + 16, -6);
      ctx.stroke();
      ctx.fillStyle = "#191C24";
      ctx.beginPath();
      ctx.ellipse(ex, 18, 4.2, 5.2, 0, 0, Math.PI * 2);
      ctx.fill();
      // Cold sweat drop
      ctx.fillStyle = "rgba(155, 210, 248, 0.85)";
      ctx.beginPath();
      ctx.moveTo(ex + 22, -8);
      ctx.quadraticCurveTo(ex + 27, 1, ex + 22, 4);
      ctx.quadraticCurveTo(ex + 17, 1, ex + 22, -8);
      ctx.fill();
    } else {
      ctx.fillStyle = "#181B22";
      for (const s of [-1, 1]) {
        ctx.beginPath();
        ctx.arc(ex + s * 10, 4, 3.6, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }
  ctx.restore();
  ctx.restore();
}

export function drawStickManager(ctx, x, y, scale = 1.0, opts = {}) {
  const t = opts.time ?? 0;
  const pose = opts.pose || "authoritative";
  const facing = opts.facing ?? -1;
  const keySide = opts.keySide ?? facing;
  const shadowDir = opts.shadowDir ?? -facing;
  const rimCol = opts.rimColor || "rgba(255, 222, 152, 0.45)";
  const breath = Math.sin(t * 2.0) * 1.4;

  ctx.save();
  drawFloorCastShadow(ctx, x, y + 156 * scale, shadowDir * scale, 148 * scale, 32 * scale, 0.54);

  ctx.translate(x, y - breath);
  ctx.scale(scale, scale);

  ctx.fillStyle = "rgba(2, 4, 8, 0.62)";
  ctx.beginPath();
  ctx.ellipse(0, 158, 42, 10, 0, 0, Math.PI * 2);
  ctx.fill();

  // Smooth lineless pale-grey stick legs
  ctx.lineCap = "round";
  ctx.strokeStyle = "#C6CDD9";
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.moveTo(-6, 56);
  ctx.lineTo(-15, 154);
  ctx.moveTo(6, 56);
  ctx.lineTo(15, 154);
  ctx.stroke();

  // Domed tailored suit coat silhouette (@onelightleft12 step_36_shot_5 grey suit style!)
  const gx0 = keySide > 0 ? 34 : -34;
  const coatGrad = ctx.createLinearGradient(gx0, -54, -gx0, 62);
  coatGrad.addColorStop(0, "#5F6675");
  coatGrad.addColorStop(0.55, "#424854");
  coatGrad.addColorStop(1, "#242831");
  ctx.fillStyle = coatGrad;
  ctx.beginPath();
  ctx.moveTo(-32, 62);
  ctx.quadraticCurveTo(-34, -38, 0, -54);
  ctx.quadraticCurveTo(34, -38, 32, 62);
  ctx.closePath();
  ctx.fill();

  // Deep V suit lapels + crisp crimson tie
  ctx.fillStyle = "#181C24";
  ctx.beginPath();
  ctx.moveTo(-13, -52);
  ctx.lineTo(13, -52);
  ctx.lineTo(0, -10);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#D4323F";
  ctx.beginPath();
  ctx.moveTo(-3.5, -50);
  ctx.lineTo(3.5, -50);
  ctx.lineTo(4.5, -16);
  ctx.lineTo(0, -8);
  ctx.lineTo(-4.5, -16);
  ctx.closePath();
  ctx.fill();

  ctx.strokeStyle = rimCol;
  ctx.lineWidth = 2.0;
  ctx.beginPath();
  if (keySide >= 0) {
    ctx.moveTo(29, 50);
    ctx.quadraticCurveTo(31, -30, 6, -50);
  } else {
    ctx.moveTo(-29, 50);
    ctx.quadraticCurveTo(-31, -30, -6, -50);
  }
  ctx.stroke();

  const extX = pose === "handover" ? 56 * facing : pose === "count" ? 54 * facing : 22 * facing;
  const extY = pose === "handover" ? -4 : pose === "count" ? -34 : 18;
  ctx.strokeStyle = "#DCE1EA";
  ctx.lineWidth = 8.5;
  ctx.beginPath();
  ctx.moveTo(18 * facing, -34);
  ctx.lineTo(extX, extY);
  ctx.moveTo(-18 * facing, -34);
  ctx.lineTo(-26 * facing, 26);
  ctx.stroke();

  if (pose === "handover") {
    ctx.fillStyle = "#EAE3CA";
    ctx.save();
    ctx.translate(extX + 6 * facing, extY - 8);
    ctx.rotate(-0.15);
    ctx.fillRect(-10, -14, 24, 30);
    ctx.restore();
    ctx.strokeStyle = "#F0C34B";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(extX + 10 * facing, extY + 14, 7, 0, Math.PI * 2);
    ctx.stroke();
  }

  ctx.fillStyle = "#C6CDD9";
  roundedPath(ctx, -6, -72, 12, 24, 6);
  ctx.fill();

  const hGrad = ctx.createRadialGradient(10 * keySide, -108, 6, 0, -100, 36);
  hGrad.addColorStop(0, "#F3F5F9");
  hGrad.addColorStop(0.75, "#D6DCE6");
  hGrad.addColorStop(1, "#9BA4B5");
  ctx.fillStyle = hGrad;
  ctx.beginPath();
  ctx.arc(0, -100, 33, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#181B22";
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.arc(4 * facing + s * 10, -98, 3.4, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();
}

export function drawMuseumStatue(ctx, x, y, scale = 1.0, opts = {}) {
  const headTurn = clamp(opts.headTurn ?? 0, -1, 1);
  const uniform = Boolean(opts.guardUniform);
  const eyeGlow = opts.eyeGlow ?? 0.0;
  const shadowDir = opts.shadowDir ?? 0.85;
  const keySide = opts.keySide ?? -shadowDir;
  const variant = opts.variant ?? 0; // 0 = classical upright, 1 = crossed robe pose, 2 = contemplative tilt
  const splitShadow = Boolean(opts.splitShadow);
  const rimCol = opts.rimColor || "rgba(215, 228, 248, 0.36)";

  ctx.save();
  const floorFootY = y + (opts.onPlinth !== false ? 216 * scale : 146 * scale);
  drawFloorCastShadow(ctx, x, floorFootY, shadowDir * scale, 135 * scale, (opts.onPlinth !== false ? 48 : 34) * scale, 0.52);

  ctx.translate(x, y);
  ctx.scale(scale, scale);

  if (opts.onPlinth !== false) {
    const pGrad = ctx.createLinearGradient(keySide * 46, 85, -keySide * 46, 220);
    pGrad.addColorStop(0, "#313849");
    pGrad.addColorStop(1, "#12151E");
    ctx.fillStyle = pGrad;
    ctx.fillRect(-44, 88, 88, 128);
    ctx.fillStyle = "#8C97AB";
    ctx.fillRect(-54, 76, 108, 14);
    ctx.fillStyle = "#7D6538";
    ctx.fillRect(-20, 114, 40, 12);
    ctx.fillStyle = "#3E4759";
    ctx.fillRect(-54, 206, 108, 14);
  } else {
    ctx.fillStyle = "rgba(2, 4, 8, 0.72)";
    ctx.beginPath();
    ctx.ellipse(0, 148, 52, 13, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  const bodyBottom = opts.onPlinth !== false ? 80 : 146;
  const sGrad = ctx.createLinearGradient(keySide * 32, -85, -keySide * 32, bodyBottom);
  if (uniform) {
    sGrad.addColorStop(0, "#3A5073");
    sGrad.addColorStop(0.55, "#23324A");
    sGrad.addColorStop(1, "#121A28");
  } else {
    sGrad.addColorStop(0, "#CBD3E2");
    sGrad.addColorStop(0.55, "#8C96A8");
    sGrad.addColorStop(1, "#495060");
  }

  // Draped columnar lower marble toga or legs
  if (!uniform && variant === 1) {
    ctx.fillStyle = "#7B8496";
    ctx.beginPath();
    ctx.moveTo(-24, 10);
    ctx.lineTo(24, 10);
    ctx.lineTo(32, bodyBottom);
    ctx.lineTo(-32, bodyBottom);
    ctx.closePath();
    ctx.fill();
  } else {
    ctx.fillStyle = uniform ? "#485164" : "#80899B";
    roundedPath(ctx, -20, 24, 14, bodyBottom - 22, 7);
    ctx.fill();
    roundedPath(ctx, 6, 24, 14, bodyBottom - 22, 7);
    ctx.fill();
  }

  // Smooth domed-shoulder torso (matches Guard uniform seamlessly if Statue #18!)
  ctx.fillStyle = sGrad;
  ctx.beginPath();
  ctx.moveTo(-31, 44);
  ctx.quadraticCurveTo(-32, -46, 0, -58);
  ctx.quadraticCurveTo(32, -46, 31, 44);
  ctx.closePath();
  ctx.fill();

  ctx.strokeStyle = rimCol;
  ctx.lineWidth = 1.8;
  ctx.beginPath();
  if (keySide >= 0) {
    ctx.moveTo(28, 36);
    ctx.quadraticCurveTo(30, -40, 6, -56);
  } else {
    ctx.moveTo(-28, 36);
    ctx.quadraticCurveTo(-30, -40, -6, -56);
  }
  ctx.stroke();

  if (uniform) {
    ctx.fillStyle = "#141D2C";
    ctx.beginPath();
    ctx.ellipse(0, -54, 17, 6, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#E8BC4A";
    for (const by of [-26, -6, 14]) {
      ctx.beginPath();
      ctx.arc(0, by, 3.2, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = "#0F141E";
    ctx.fillRect(-31, 28, 62, 8);
    ctx.fillStyle = "#E8BC4A";
    ctx.fillRect(-6, 28, 12, 8);

    ctx.fillStyle = "#5D697E";
    ctx.fillRect(-40, 18, 10, 26);
  } else {
    ctx.strokeStyle = "rgba(65, 74, 92, 0.42)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(-22, -44);
    ctx.quadraticCurveTo(0, -10, 24, 18);
    ctx.stroke();
  }

  // Arms matching statue variant
  ctx.fillStyle = uniform ? "#2B3C58" : "#9BA5B8";
  if (variant === 2 && !uniform) {
    roundedPath(ctx, -40, -44, 13, 66, 6);
    ctx.fill();
    ctx.save();
    ctx.translate(28, -40);
    ctx.rotate(0.45);
    roundedPath(ctx, -6, 0, 12, 54, 6);
    ctx.fill();
    ctx.restore();
  } else {
    roundedPath(ctx, -40, -44, 12, 78, 6);
    ctx.fill();
    roundedPath(ctx, 28, -44, 12, 78, 6);
    ctx.fill();
  }

  ctx.fillStyle = "#8C96A8";
  ctx.fillRect(-8, -78, 16, 26);

  const headTilt = variant === 2 && !uniform ? 0.08 : 0;
  ctx.save();
  ctx.translate(0, -106);
  ctx.rotate(headTilt);

  const headGrad = ctx.createRadialGradient(12 * keySide, -10, 6, 0, 0, 38);
  headGrad.addColorStop(0, "#DAE2F0");
  headGrad.addColorStop(0.75, "#8E98AA");
  headGrad.addColorStop(1, "#49505E");
  ctx.fillStyle = headGrad;
  ctx.beginPath();
  ctx.arc(0, 0, 32, 0, Math.PI * 2);
  ctx.fill();

  if (splitShadow) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(0, 0, 32, 0, Math.PI * 2);
    ctx.clip();
    const stShad = ctx.createRadialGradient(-15 * keySide, -2, 6, -8 * keySide, 0, 44);
    stShad.addColorStop(0, "rgba(26, 32, 46, 0.36)");
    stShad.addColorStop(0.6, "rgba(26, 32, 46, 0.16)");
    stShad.addColorStop(1, "rgba(26, 32, 46, 0)");
    ctx.fillStyle = stShad;
    ctx.fillRect(-36, -36, 72, 72);
    ctx.restore();
  }

  if (uniform) {
    drawSecurityCap(ctx, 1, keySide);
  }

  const exShift = headTurn * 10;
  ctx.fillStyle = eyeGlow > 0.05 ? `rgba(235, 242, 255, ${eyeGlow})` : "#1E222B";
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(exShift + s * 10, 2, 4.2, 3.2, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.strokeStyle = "rgba(28, 32, 40, 0.55)";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(exShift, 4);
  ctx.lineTo(exShift - 2, 13);
  ctx.moveTo(exShift - 9, 20);
  ctx.lineTo(exShift + 9, 20);
  ctx.stroke();

  if (uniform) {
    ctx.strokeStyle = "rgba(18, 22, 28, 0.72)";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(-14, -14);
    ctx.lineTo(-8, -2);
    ctx.lineTo(-12, 8);
    ctx.stroke();
  }

  ctx.restore();
  ctx.restore();
}
