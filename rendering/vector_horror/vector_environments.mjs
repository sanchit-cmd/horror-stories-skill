/**
 * Multi-plane 2.5D Stylized Dark Vector Horror Environments
 * Faithfully matching @onelightleft12 airbrushed haze gradients, sleek lineless architectural perspective,
 * diegetic speech bubbles, rearview mirror inserts, stained documents, and heavy top/bottom vignettes.
 */

import {
  applyCameraTransform,
  applyPostAtmosphericGrade,
  computeCameraState,
  drawLightCone,
  fillPatternOverlay,
  getPatinaPattern,
} from "./lighting_fx.mjs";
import {
  drawHoodieProtagonist,
  drawPOVGripHands,
  drawRadialGlow,
  drawStickSilhouette,
  drawVectorHandAction,
  drawVoidEntity,
} from "./vector_cast.mjs";
import { clamp, easeInOutCubic, easeOutCubic, horrorFlicker, lerp, mulberry32, smoothstep } from "./math_utils.mjs";
import {
  renderEmptyPlinthClose,
  renderGallery4Corridor,
  renderMorningAndUniformReveal,
  renderMuseumEscapeRun,
  renderMuseumExterior,
  renderMuseumGalleryStatues,
  renderMuseumManagerHandover,
  renderMuseumMidnightClock,
  renderSecurityRoom,
  renderStatueApproachCut,
} from "./museum_environments.mjs";

function drawPineLayer(ctx, width, baseY, count, color, heightRange, seed, swayX = 0) {
  const rand = mulberry32(seed);
  ctx.fillStyle = color;
  for (let i = 0; i < count; i++) {
    const cx = (i / Math.max(1, count - 1)) * (width + 260) - 130 + (rand() - 0.5) * 90 + swayX;
    const h = heightRange[0] + rand() * (heightRange[1] - heightRange[0]);
    const w = 72 + rand() * 68;
    ctx.beginPath();
    ctx.moveTo(cx, baseY - h);
    ctx.lineTo(cx - w * 0.36, baseY - h * 0.42);
    ctx.lineTo(cx - w * 0.22, baseY - h * 0.44);
    ctx.lineTo(cx - w * 0.52, baseY);
    ctx.lineTo(cx + w * 0.52, baseY);
    ctx.lineTo(cx + w * 0.22, baseY - h * 0.44);
    ctx.lineTo(cx + w * 0.36, baseY - h * 0.42);
    ctx.closePath();
    ctx.fill();
  }
}

function drawSpeechBubble(ctx, x, y, text) {
  if (!text) return;
  ctx.save();
  ctx.font = "700 34px 'StudioSans', sans-serif";
  const w = Math.max(240, ctx.measureText(text).width + 76);
  const h = 76;
  ctx.fillStyle = "#141822";
  ctx.strokeStyle = "#E4E8F0";
  ctx.lineWidth = 3.5;
  ctx.beginPath();
  ctx.roundRect(x - w / 2, y - h / 2, w, h, 24);
  ctx.fill();
  ctx.stroke();

  // Downward pointer notch
  ctx.fillStyle = "#141822";
  ctx.beginPath();
  ctx.moveTo(x - 16, y + h / 2 - 2);
  ctx.lineTo(x, y + h / 2 + 22);
  ctx.lineTo(x + 16, y + h / 2 - 2);
  ctx.closePath();
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(x - 16, y + h / 2);
  ctx.lineTo(x, y + h / 2 + 22);
  ctx.lineTo(x + 16, y + h / 2);
  ctx.stroke();

  ctx.fillStyle = "#F4F5F8";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, x, y + 1);
  ctx.restore();
}

function drawMoonAndFog(ctx, W, H, t, moonX = 790, moonY = 390, seed = 77) {
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, "#050811");
  sky.addColorStop(0.42, "#0E1728");
  sky.addColorStop(0.75, "#0B111E");
  sky.addColorStop(1, "#06080E");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  const starRand = mulberry32(seed);
  for (let i = 0; i < 42; i++) {
    const sx = starRand() * W;
    const sy = starRand() * (H * 0.42);
    const tw = 0.2 + 0.35 * Math.abs(Math.sin(t * 0.9 + i));
    ctx.fillStyle = `rgba(210, 228, 250, ${tw})`;
    ctx.fillRect(sx, sy, 2, 2);
  }

  drawRadialGlow(ctx, moonX, moonY, 410, "rgba(165, 204, 248, 0.18)");
  drawLightCone(ctx, moonX - 30, moonY + 20, moonX - 480, H * 0.85, 78, 380, "rgba(150, 192, 238, 0.10)");
  ctx.fillStyle = "#E1EEFC";
  ctx.beginPath();
  ctx.arc(moonX, moonY, 82, 0, Math.PI * 2);
  ctx.fill();

  for (let i = 0; i < 5; i++) {
    const fy = 540 + i * 240;
    const fx = Math.sin(t * 0.28 + i * 1.9) * 75;
    drawRadialGlow(ctx, W / 2 + fx, fy, 680, "rgba(105, 145, 192, 0.08)");
  }
}

export function renderTrainForestAerial(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState(opts.cameraMovement || "aerial_drift", u, t, W, H);

  drawMoonAndFog(ctx, W, H, t, lerp(830, 745, u), lerp(400, 355, u));
  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 0.35);
  drawPineLayer(ctx, W, 1210, 18, "#0B1320", [260, 480], 101, -t * 14);
  drawPineLayer(ctx, W, 1360, 15, "#070D16", [300, 560], 202, -t * 28);
  ctx.restore();

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  const trainTrackShift = (t * 78) % 180;
  ctx.translate(W / 2, H * 0.56);
  ctx.rotate(-0.17);

  ctx.fillStyle = "#0B0F18";
  for (let px = -760; px <= 760; px += 380) {
    ctx.fillRect(px - trainTrackShift * 0.15, 200, 58, 720);
  }

  ctx.fillStyle = "#101624";
  ctx.fillRect(-1050, 95, 2100, 122);
  ctx.fillStyle = "#2A3448";
  for (let rx = -1020; rx <= 1020; rx += 42) {
    ctx.fillRect(rx - ((t * 60) % 42), 104, 15, 86);
  }
  ctx.fillStyle = "#7D91B2";
  ctx.fillRect(-1050, 118, 2100, 5);
  ctx.fillRect(-1050, 168, 2100, 5);

  drawLightCone(ctx, -690, 28, -1260, 28, 24, 210, "rgba(255, 224, 148, 0.34)");

  for (let s = 0; s < 10; s++) {
    const sx = -540 + s * 145 + ((t * 55 + s * 40) % 110);
    const sy = -112 - Math.sin(t * 1.4 + s) * 16 - s * 4;
    drawRadialGlow(ctx, sx, sy, 68 + s * 5, "rgba(130, 160, 198, 0.10)");
  }

  const flicker = horrorFlicker(t, 0.5, opts.glitchWindow);
  const steelPat = getPatinaPattern(ctx, "steel", 311);
  for (const cx of [-470, 80, 630]) {
    const carGrad = ctx.createLinearGradient(cx, -82, cx, 120);
    carGrad.addColorStop(0, "#253147");
    carGrad.addColorStop(1, "#121825");
    ctx.fillStyle = carGrad;
    ctx.beginPath();
    ctx.roundRect(cx - 255, -75, 510, 195, 18);
    ctx.fill();
    if (steelPat) {
      ctx.save();
      ctx.clip();
      ctx.fillStyle = steelPat;
      ctx.fillRect(cx - 255, -75, 510, 195);
      ctx.restore();
    }

    ctx.fillStyle = "#2D3B55";
    ctx.fillRect(cx - 245, -88, 490, 19);

    ctx.fillStyle = "#0B0F17";
    ctx.fillRect(cx + 253, -55, 42, 155);

    for (let w = 0; w < 5; w++) {
      const wx = cx - 200 + w * 90;
      const isDarkWin = cx === 630 || (cx === 80 && w === 3);
      ctx.fillStyle = isDarkWin ? "#0C121D" : `rgba(248, 192, 82, ${0.88 * flicker})`;
      ctx.beginPath();
      ctx.roundRect(wx, -34, 62, 68, 8);
      ctx.fill();
      if (!isDarkWin) {
        drawRadialGlow(ctx, wx + 31, 0, 96, `rgba(245, 188, 76, ${0.24 * flicker})`);
        drawLightCone(ctx, wx + 31, 34, wx + 31, 170, 26, 52, `rgba(245, 188, 76, ${0.14 * flicker})`);
      }
      if (cx === 80 && w === 1) {
        ctx.fillStyle = "#8C6115";
        ctx.beginPath();
        ctx.arc(wx + 31, -2, 13, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillRect(wx + 18, 10, 26, 24);
      }
    }
  }
  drawRadialGlow(ctx, 882, -26, 75, "rgba(220, 38, 46, 0.42)");
  ctx.fillStyle = "#E53935";
  ctx.beginPath();
  ctx.arc(882, -26, 7, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.85);
  const poleX = ((1250 - t * 240) % 1450) - 180;
  ctx.fillStyle = "#04060A";
  ctx.fillRect(poleX, 320, 24, H);
  ctx.fillRect(poleX - 54, 410, 132, 12);
  ctx.strokeStyle = "rgba(38, 48, 66, 0.55)";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-200, 415);
  ctx.quadraticCurveTo(poleX / 2, 470, poleX, 415);
  ctx.quadraticCurveTo(poleX + 420, 480, W + 200, 415);
  ctx.stroke();

  drawPineLayer(ctx, W, H + 55, 9, "#04060A", [400, 720], 303, -t * 95);
  ctx.restore();

  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45 });
}

export function renderOnePointCorridor(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const flicker = horrorFlicker(t, 1.8, opts.glitchWindow);
  const cam = computeCameraState(opts.cameraMovement || "corridor_push", u, t, W, H);

  ctx.fillStyle = "#070910";
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  const vx = 540;
  const vy = 755;
  const halfEndW = 195;
  const topEndY = vy - 265;
  const botEndY = vy + 245;

  // Airbrushed @onelightleft12 corridor atmosphere (lineless smooth depth fade!)
  const floorGrad = ctx.createLinearGradient(0, botEndY, 0, H);
  floorGrad.addColorStop(0, "#121722");
  floorGrad.addColorStop(1, "#0B0E15");
  ctx.fillStyle = floorGrad;
  ctx.beginPath();
  ctx.moveTo(0, H);
  ctx.lineTo(vx - halfEndW, botEndY);
  ctx.lineTo(vx + halfEndW, botEndY);
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fill();

  const floorPat = getPatinaPattern(ctx, "floor", 512);
  fillPatternOverlay(ctx, floorPat, 0.55);

  const ceilGrad = ctx.createLinearGradient(0, 0, 0, topEndY);
  ceilGrad.addColorStop(0, "#0A0D14");
  ceilGrad.addColorStop(1, "#202736");
  ctx.fillStyle = ceilGrad;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(vx - halfEndW, topEndY);
  ctx.lineTo(vx + halfEndW, topEndY);
  ctx.lineTo(W, 0);
  ctx.closePath();
  ctx.fill();

  const wallLGrad = ctx.createLinearGradient(0, 0, vx - halfEndW, 0);
  wallLGrad.addColorStop(0, "#1D2433");
  wallLGrad.addColorStop(1, "#2B3242");
  ctx.fillStyle = wallLGrad;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(vx - halfEndW, topEndY);
  ctx.lineTo(vx - halfEndW, botEndY);
  ctx.lineTo(0, H);
  ctx.closePath();
  ctx.fill();

  const wallRGrad = ctx.createLinearGradient(vx + halfEndW, 0, W, 0);
  wallRGrad.addColorStop(0, "#2B3242");
  wallRGrad.addColorStop(1, "#181E2B");
  ctx.fillStyle = wallRGrad;
  ctx.beginPath();
  ctx.moveTo(W, 0);
  ctx.lineTo(vx + halfEndW, topEndY);
  ctx.lineTo(vx + halfEndW, botEndY);
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fill();

  const steelPat = getPatinaPattern(ctx, "steel", 612);
  fillPatternOverlay(ctx, steelPat, 0.5);

  // Soft amber mist glowing down corridor vanishing point (signature @onelightleft12 glow)
  drawRadialGlow(ctx, vx, vy - 25, 420, `rgba(218, 178, 96, ${0.26 * flicker})`);

  // Left-wall outer foggy windows with moving dark pines
  for (const depth of [0.16, 0.48, 0.76]) {
    const x1 = lerp(0, vx - halfEndW, depth);
    const x2 = lerp(0, vx - halfEndW, depth + 0.16);
    const yt1 = lerp(280, topEndY + 75, depth);
    const yt2 = lerp(280, topEndY + 75, depth + 0.16);
    const yb1 = lerp(920, vy + 20, depth);
    const yb2 = lerp(920, vy + 20, depth + 0.16);

    ctx.fillStyle = "rgba(42, 56, 78, 0.45)";
    ctx.beginPath();
    ctx.moveTo(x1, yt1);
    ctx.lineTo(x2, yt2);
    ctx.lineTo(x2, yb2);
    ctx.lineTo(x1, yb1);
    ctx.closePath();
    ctx.fill();

    drawLightCone(ctx, (x1 + x2) / 2, (yb1 + yb2) / 2, lerp(480, vx, depth), lerp(1650, botEndY + 10, depth), 24, 90, "rgba(116, 174, 232, 0.08)");
  }

  // Symmetrical sleeper benches / transit seats on both sides with thin amber top edge trim (@onelightleft12 Night Bus detail!)
  for (const depth of [0.14, 0.34, 0.54, 0.72]) {
    const sTop = lerp(1280, botEndY - 35, depth);
    const sH = lerp(310, 62, depth);
    const inset = lerp(70, 125, depth);
    const sW = lerp(340, 88, depth);

    for (const side of [-1, 1]) {
      const sx = side < 0 ? vx - halfEndW * lerp(2.2, 0.88, depth) - inset * 0.2 : vx + halfEndW * lerp(2.2, 0.88, depth) - sW + inset * 0.2;
      const sxClamped = side < 0 ? lerp(28, vx - 145, depth) : lerp(W - 368, vx + 55, depth);
      const seatGrad = ctx.createLinearGradient(sxClamped, sTop, sxClamped, sTop + sH);
      seatGrad.addColorStop(0, "#414D69");
      seatGrad.addColorStop(1, "#1C2334");
      ctx.fillStyle = seatGrad;
      ctx.beginPath();
      ctx.roundRect(sxClamped, sTop, sW, sH, lerp(18, 6, depth));
      ctx.fill();

      // Thin warm gold seat trim line
      ctx.fillStyle = "rgba(224, 176, 72, 0.72)";
      ctx.fillRect(sxClamped + 8, sTop + 4, sW - 16, lerp(6, 2, depth));
    }
  }

  // Overhead central grab rail + rearview mirror rectangle (when mirror framing)
  ctx.fillStyle = "rgba(190, 200, 218, 0.32)";
  ctx.beginPath();
  ctx.moveTo(vx - 8, 0);
  ctx.lineTo(vx + 8, 0);
  ctx.lineTo(vx + 3, topEndY + 95);
  ctx.lineTo(vx - 3, topEndY + 95);
  ctx.closePath();
  ctx.fill();

  ctx.strokeStyle = "rgba(155, 165, 185, 0.38)";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(vx - 78, topEndY + 95, 156, 48, 12);
  ctx.stroke();

  // End door silhouette + glowing crimson plaque
  ctx.fillStyle = "rgba(26, 32, 46, 0.75)";
  ctx.fillRect(vx - halfEndW, topEndY, halfEndW * 2, botEndY - topEndY);
  if (opts.entityAtDoor) {
    drawVoidEntity(ctx, vx, vy - 55, 0.56, { time: t, eyeGlowAlpha: opts.eyeGlowAlpha ?? 0.25 });
  }
  ctx.fillStyle = "#C92A35";
  ctx.beginPath();
  ctx.roundRect(vx - 88, vy - 236, 176, 32, 6);
  ctx.fill();
  ctx.fillStyle = "#F4F1EA";
  ctx.font = "bold 18px monospace";
  ctx.textAlign = "center";
  ctx.fillText(opts.doorPlaque || "BERTH 32", vx, vy - 214);

  // Sleek overhead volumetric tungsten cone
  drawLightCone(ctx, vx, 90, vx, botEndY + 120, 24, 240, `rgba(248, 194, 84, ${0.22 * flicker})`);

  // Character selection: sleek @onelightleft12 stick silhouette for walking/aisle beats, domed bust/protagonist for tense reactions
  const norm = shotTime / Math.max(0.01, shotDur);
  if (opts.characterStyle === "stick" || opts.protagonistActing === "walk_away") {
    drawStickSilhouette(ctx, lerp(510, 540, u), lerp(1030, 895, u), lerp(1.38, 0.96, u), {
      time: t,
      shotNorm: norm,
      walking: true,
      holdingPhone: opts.protagonistActing === "phone_hold",
    });
  } else {
    drawHoodieProtagonist(ctx, lerp(340, 365, u), lerp(875, 845, u), 1.24, {
      time: t,
      shotNorm: norm,
      acting: opts.protagonistActing || "phone_hold",
      expression: opts.protagonistExpr || "uneasy",
      keyLightSide: opts.keyLightSide || "left",
      coatColor: opts.hoodieColor || "#D69A28",
    });
  }

  // Optional @onelightleft12 diegetic speech bubble ("have a nice day." / "don't turn around.")
  if (opts.speechBubble) {
    drawSpeechBubble(ctx, vx, topEndY - 35, opts.speechBubble);
  }

  ctx.restore();
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45 });
}

export function renderDoorLatchInsert(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = clamp(shotTime / Math.max(0.01, shotDur), 0, 1);
  const flicker = horrorFlicker(t, 2.4, opts.glitchWindow);
  const cam = computeCameraState(opts.cameraMovement || "tight_slide", easeInOutCubic(norm), t, W, H);

  ctx.fillStyle = "#080B12";
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  const leftFrame = ctx.createLinearGradient(0, 0, 460, 0);
  leftFrame.addColorStop(0, "#121826");
  leftFrame.addColorStop(1, "#1A2336");
  ctx.fillStyle = leftFrame;
  ctx.fillRect(-100, -100, 560, H + 200);

  // Frosted barred window with lurking entity outside
  ctx.fillStyle = "#0D1A2D";
  ctx.beginPath();
  ctx.roundRect(44, 340, 364, 520, 18);
  ctx.fill();
  ctx.save();
  ctx.clip();
  const scroll = (t * 210) % 240;
  ctx.fillStyle = "#050A12";
  for (let px = -120 - scroll; px < 520; px += 76) {
    ctx.fillRect(px, 320, 34, 560);
  }
  drawVoidEntity(ctx, 225, 670, 0.92, { time: t, eyeGlowAlpha: 0.35 * norm });
  drawRadialGlow(ctx, 225, 580, 260, "rgba(130, 182, 240, 0.16)");
  ctx.restore();
  ctx.fillStyle = "#2E394E";
  ctx.fillRect(44, 595, 364, 18);

  // Glowing golden vertical doorway slit
  drawLightCone(ctx, 456, 0, 456, H, 10, 46, `rgba(245, 175, 62, ${0.28 * flicker})`);
  ctx.fillStyle = `rgba(255, 198, 92, ${0.58 * flicker})`;
  ctx.fillRect(452, -40, 10, H + 80);

  const doorGrad = ctx.createLinearGradient(462, 0, W + 80, 0);
  doorGrad.addColorStop(0, "#242E42");
  doorGrad.addColorStop(0.5, "#1A2233");
  doorGrad.addColorStop(1, "#111722");
  ctx.fillStyle = doorGrad;
  ctx.fillRect(462, -60, 720, H + 120);

  const steelPat = getPatinaPattern(ctx, "steel", 715);
  fillPatternOverlay(ctx, steelPat, 0.85);

  drawRadialGlow(ctx, 560, 900, 520, `rgba(248, 188, 72, ${0.24 * flicker})`);

  // Latch housing plate
  const plateGrad = ctx.createLinearGradient(350, 740, 730, 1060);
  plateGrad.addColorStop(0, "#5B677F");
  plateGrad.addColorStop(1, "#323A4B");
  ctx.fillStyle = plateGrad;
  ctx.beginPath();
  ctx.roundRect(350, 740, 380, 320, 18);
  ctx.fill();

  ctx.fillStyle = "#202736";
  for (const [rx, ry] of [[390, 780], [690, 780], [390, 1020], [690, 1020]]) {
    ctx.beginPath();
    ctx.arc(rx, ry, 14, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.fillStyle = "#121621";
  ctx.fillRect(468, 882, 224, 36);

  const slideOffset = smoothstep(0.18, 0.72, norm) * 145;
  const brassGrad = ctx.createLinearGradient(475 - slideOffset, 862, 475 - slideOffset, 938);
  brassGrad.addColorStop(0, "#F3CA68");
  brassGrad.addColorStop(0.5, "#D49B2A");
  brassGrad.addColorStop(1, "#8A6012");
  ctx.fillStyle = brassGrad;
  ctx.beginPath();
  ctx.roundRect(475 - slideOffset, 862, 240, 76, 16);
  ctx.fill();

  ctx.fillStyle = "#F7D37A";
  ctx.beginPath();
  ctx.arc(635 - slideOffset, 900, 26, 0, Math.PI * 2);
  ctx.fill();

  if (opts.povHands) {
    drawPOVGripHands(ctx, W, H, t, norm, 540 - slideOffset * 0.4, 920);
  } else {
    drawVectorHandAction(ctx, 640 - slideOffset, 915, 1.35, norm, opts.hoodieColor || "#DDA330");
  }
  ctx.restore();

  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45 });
}

export function renderMirrorReveal(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  // @onelightleft12 iconic Rearview / Compartment Mirror Reveal (step_81_shot_5)
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState(opts.cameraMovement || "slow_push_in", norm, t, W, H);

  const bg = ctx.createRadialGradient(W * 0.5, H * 0.44, 60, W * 0.5, H * 0.44, 780);
  bg.addColorStop(0, "#585A64");
  bg.addColorStop(0.55, "#2C2F39");
  bg.addColorStop(1, "#0B0D14");
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  // Vertical mounting rod down from ceiling
  ctx.fillStyle = "#0F1219";
  ctx.fillRect(W / 2 - 12, -80, 24, 760);

  // Rounded horizontal mirror housing
  const mw = 680;
  const mh = 230;
  const mx = (W - mw) / 2;
  const my = 670;

  ctx.fillStyle = "#C9CDD6";
  ctx.strokeStyle = "#161922";
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.roundRect(mx, my, mw, mh, 26);
  ctx.fill();
  ctx.save();
  ctx.clip();

  // Reflected hooded watcher inside mirror with sinister squinting crescent eyes
  ctx.fillStyle = "#2E252D";
  ctx.beginPath();
  ctx.ellipse(W / 2, my + 240, 220, 210, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#DCDFE6";
  ctx.beginPath();
  ctx.arc(W / 2, my + 175, 118, 0, Math.PI * 2);
  ctx.fill();

  // Eerie squinting upward crescent eyes (step_81_shot_5)
  ctx.strokeStyle = "#12141A";
  ctx.lineWidth = 10;
  ctx.lineCap = "round";
  const squintShift = smoothstep(0.25, 0.85, norm) * 6;
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.arc(W / 2 + side * 46, my + 168 - squintShift, 22, Math.PI * 1.15, Math.PI * 1.85);
    ctx.stroke();
  }

  // Diagonal reflection sheen across mirror glass
  ctx.fillStyle = "rgba(255, 255, 255, 0.14)";
  ctx.beginPath();
  ctx.moveTo(mx + 60, my);
  ctx.lineTo(mx + 220, my);
  ctx.lineTo(mx + 90, my + mh);
  ctx.lineTo(mx - 60, my + mh);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
  ctx.stroke();

  ctx.restore();
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.42 });
}

export function renderDocumentProp(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  // @onelightleft12 Stained Manifest / Document Prop Insert (step_103_shot_10)
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState("tight_slide", norm, t, W, H);

  ctx.fillStyle = "#080A0F";
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  const px = 225;
  const py = 240;
  const pw = 630;
  const ph = 1480;

  ctx.fillStyle = "#D4CEB0";
  ctx.beginPath();
  ctx.moveTo(px, py);
  ctx.lineTo(px + pw - 42, py);
  ctx.lineTo(px + pw, py + 42);
  ctx.lineTo(px + pw, py + ph);
  ctx.lineTo(px, py + ph);
  ctx.closePath();
  ctx.fill();

  // Horizontal ledger ruling lines
  ctx.strokeStyle = "rgba(95, 98, 86, 0.35)";
  ctx.lineWidth = 2;
  for (let ly = py + 150; ly < py + ph - 40; ly += 36) {
    ctx.beginPath();
    ctx.moveTo(px + 28, ly);
    ctx.lineTo(px + pw - 28, ly);
    ctx.stroke();
  }

  ctx.fillStyle = "#1F221C";
  ctx.font = "bold 40px monospace";
  ctx.textAlign = "left";
  ctx.fillText(opts.doorPlaque || "NIGHT EXPRESS", px + 34, py + 76);
  ctx.font = "bold 24px monospace";
  ctx.fillStyle = "#484C3F";
  ctx.fillText("PASSENGER LOG", px + 34, py + 118);
  ctx.textAlign = "right";
  ctx.fillText("03:17 AM", px + pw - 34, py + 118);

  // Highlighted passenger role tags + inked bars
  ctx.textAlign = "left";
  const tags = ["CONDUCTOR", "BERTH 30", "BERTH 31", "UNKNOWN", "YOU"];
  for (let i = 0; i < tags.length; i++) {
    const ty = py + 235 + i * 240;
    const isLast = i === tags.length - 1;
    ctx.fillStyle = isLast ? "#C94848" : "#9EC682";
    ctx.fillRect(px + 34, ty - 24, tags[i].length * 15 + 24, 34);
    ctx.fillStyle = "#161A14";
    ctx.font = "bold 22px monospace";
    ctx.fillText(tags[i], px + 46, ty);

    ctx.fillStyle = "#7D7F6E";
    for (let l = 0; l < 3; l++) {
      ctx.fillRect(px + 34, ty + 32 + l * 36, 280 + ((i * 57 + l * 93) % 210), 14);
    }
  }

  // Translucent water / stain blots
  for (const [sx, sy, sr] of [[690, 610, 56], [560, 980, 68], [760, 1290, 82]]) {
    ctx.fillStyle = "rgba(130, 118, 92, 0.24)";
    ctx.beginPath();
    ctx.arc(sx, sy, sr, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();

  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45 });
}

export function renderDreadSymbol(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  // @onelightleft12 Glowing Crimson Mystery Interlude (step_81_shot_6)
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  ctx.fillStyle = "#080A0F";
  ctx.fillRect(0, 0, W, H);

  const pulse = 0.85 + 0.15 * Math.sin(t * 7.5);
  drawRadialGlow(ctx, W / 2, H * 0.44, 420 * pulse, "rgba(215, 42, 52, 0.36)");

  ctx.save();
  ctx.translate(W / 2, H * 0.44);
  const sc = lerp(0.92, 1.08, norm);
  ctx.scale(sc, sc);
  ctx.fillStyle = "#E4404A";
  ctx.strokeStyle = "#090B10";
  ctx.lineWidth = 14;
  ctx.font = "900 320px 'StudioBlack', 'StudioSans', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.strokeText("?", 0, 0);
  ctx.fillText("?", 0, 0);
  ctx.restore();

  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45 });
}

export function renderDoorRevealClose(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = easeOutCubic(shotTime / Math.max(0.01, shotDur));
  const flicker = horrorFlicker(t, 4.1, [0, 999]);
  const cam = computeCameraState(opts.cameraMovement || "slow_push_in", norm, t, W, H, { intensity: 1.15 });

  ctx.fillStyle = "#04060A";
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  const crackW = lerp(165, 430, smoothstep(0.08, 0.75, norm));

  drawRadialGlow(ctx, 540, 740, 560, `rgba(188, 26, 36, ${lerp(0.22, 0.52, norm) * flicker})`);
  ctx.fillStyle = "#06070C";
  ctx.fillRect(540 - crackW / 2, 160, crackW, 1380);

  drawLightCone(ctx, 540, 540, 540, H + 100, crackW * 0.45, crackW * 1.35, `rgba(195, 32, 42, ${lerp(0.20, 0.36, norm) * flicker})`);

  // Either @onelightleft12 close-up horror bust morph OR hooded Void Entity looming in crack
  if (opts.protagonistExpr === "grin_horror" || opts.characterStyle === "bust_morph") {
    drawHoodieProtagonist(ctx, 540, 940, 1.85, {
      time: t,
      shotNorm: norm,
      bustMode: true,
      coatColor: "#484D5C",
      coatShadow: "#1D202A",
      acting: "shocked",
      expression: "grin_horror",
      rimColor: "rgba(255, 92, 82, 0.55)",
    });
  } else {
    drawVoidEntity(ctx, 540, lerp(920, 860, norm), lerp(1.68, 2.08, norm), {
      time: t,
      eyeGlowAlpha: smoothstep(0.5, 0.88, norm) * 0.88,
      rimColor: "rgba(255, 92, 82, 0.65)",
    });

    const panelGradL = ctx.createLinearGradient(0, 0, 540 - crackW / 2, 0);
    panelGradL.addColorStop(0, "#101521");
    panelGradL.addColorStop(1, "#1D2638");
    ctx.fillStyle = panelGradL;
    ctx.fillRect(-100, -100, 640 - crackW / 2, H + 200);

    const panelGradR = ctx.createLinearGradient(540 + crackW / 2, 0, W, 0);
    panelGradR.addColorStop(0, "#1D2638");
    panelGradR.addColorStop(1, "#0E131E");
    ctx.fillStyle = panelGradR;
    ctx.fillRect(540 + crackW / 2, -100, W - (540 + crackW / 2) + 100, H + 200);

    const steelPat = getPatinaPattern(ctx, "steel", 821);
    fillPatternOverlay(ctx, steelPat, 0.72);

    ctx.fillStyle = "#2A3650";
    ctx.fillRect(540 - crackW / 2 - 24, -40, 24, H + 80);
    ctx.fillRect(540 + crackW / 2, -40, 24, H + 80);

    ctx.strokeStyle = "#E5B44A";
    ctx.lineWidth = 7;
    const sag = lerp(52, 6, smoothstep(0.1, 0.7, norm));
    ctx.beginPath();
    ctx.moveTo(540 - crackW / 2 - 12, 540);
    ctx.quadraticCurveTo(540, 540 + sag, 540 + crackW / 2 + 12, 540);
    ctx.stroke();

    if (opts.showForegroundShock !== false) {
      drawHoodieProtagonist(ctx, 215, 1470, 1.48, {
        time: t,
        shotNorm: norm,
        acting: "shocked",
        expression: "shocked",
        keyLightSide: "right",
        coatColor: opts.hoodieColor || "#DDA330",
        rimColor: "rgba(255, 118, 98, 0.72)",
      });
    }
  }

  ctx.restore();
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.48, crimsonBleed: 0.24 * norm });
}

export function renderMountainFogRoad(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState(opts.cameraMovement || "corridor_push", u, t, W, H);
  drawMoonAndFog(ctx, W, H, t, 780, 360, 555);

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 0.7);
  drawPineLayer(ctx, W, 1180, 18, "#0A1118", [280, 500], 505, -t * 18);
  ctx.restore();

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  const roadGrad = ctx.createLinearGradient(0, 920, 0, H);
  roadGrad.addColorStop(0, "#0E131D");
  roadGrad.addColorStop(1, "#182030");
  ctx.fillStyle = roadGrad;
  ctx.beginPath();
  ctx.moveTo(465, 920);
  ctx.lineTo(615, 920);
  ctx.lineTo(W + 220, H);
  ctx.lineTo(-220, H);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = "#D4A138";
  for (let d = 0; d < 6; d++) {
    const p = (d / 6 + t * 0.22) % 1;
    const py = lerp(935, H, p * p);
    const h = lerp(14, 75, p * p);
    ctx.fillRect(536 - p * 4, py, 8 + p * 8, h);
  }

  drawLightCone(ctx, 540, H + 40, 420, 920, 180, 360, "rgba(255, 224, 152, 0.22)");
  ctx.fillStyle = "#3B4558";
  ctx.beginPath();
  ctx.roundRect(745, 950, 92, 165, 20);
  ctx.fill();
  ctx.fillStyle = "#D92B2B";
  ctx.font = "bold 26px monospace";
  ctx.textAlign = "center";
  ctx.fillText("KM 14", 791, 1018);

  drawVoidEntity(ctx, lerp(375, 455, u), 980, lerp(0.76, 1.08, u), {
    time: t,
    eyeGlowAlpha: 0.48 * u,
    rimColor: "rgba(255, 220, 145, 0.62)",
  });
  ctx.restore();

  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.46 });
}

export function renderFormatEnvironment(ctx, W, H, preset, t, shotTime, shotDur, opts = {}) {
  if (preset === "museum_exterior") {
    return renderMuseumExterior(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "museum_gallery_statues") {
    return renderMuseumGalleryStatues(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "museum_manager_handover") {
    return renderMuseumManagerHandover(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "museum_midnight_clock") {
    return renderMuseumMidnightClock(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "museum_gallery4_corridor" || preset === "museum_footsteps_246") {
    return renderGallery4Corridor(ctx, W, H, t, shotTime, shotDur, {
      ...opts,
      pauseGuard: preset === "museum_footsteps_246" || Boolean(opts.pauseGuard),
    });
  }
  if (preset === "museum_empty_plinth") {
    return renderEmptyPlinthClose(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "museum_security_room") {
    return renderSecurityRoom(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "statue_blink_far") {
    return renderStatueApproachCut(ctx, W, H, t, shotTime, shotDur, { ...opts, approachStage: "far" });
  }
  if (preset === "statue_blink_mid") {
    return renderStatueApproachCut(ctx, W, H, t, shotTime, shotDur, { ...opts, approachStage: "blink_mid" });
  }
  if (preset === "statue_blink_near") {
    return renderStatueApproachCut(ctx, W, H, t, shotTime, shotDur, { ...opts, approachStage: "near" });
  }
  if (preset === "museum_escape_run") {
    return renderMuseumEscapeRun(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "museum_morning_count") {
    return renderMorningAndUniformReveal(ctx, W, H, t, shotTime, shotDur, { ...opts, uniformReveal: false });
  }
  if (preset === "statue_uniform_reveal") {
    return renderMorningAndUniformReveal(ctx, W, H, t, shotTime, shotDur, { ...opts, uniformReveal: true });
  }
  if (preset === "train_forest_aerial") {
    return renderTrainForestAerial(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "train_latch_macro") {
    return renderDoorLatchInsert(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "mirror_reveal") {
    return renderMirrorReveal(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "document_prop") {
    return renderDocumentProp(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "dread_symbol") {
    return renderDreadSymbol(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "train_door_reveal") {
    return renderDoorRevealClose(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "mountain_fog_road") {
    return renderMountainFogRoad(ctx, W, H, t, shotTime, shotDur, opts);
  }
  if (preset === "metro_concourse_b3" || preset === "archive_study_desk") {
    return renderOnePointCorridor(ctx, W, H, t, shotTime, shotDur, {
      ...opts,
      doorPlaque: preset === "metro_concourse_b3" ? "LEVEL B3" : "ROOM 04",
    });
  }
  return renderOnePointCorridor(ctx, W, H, t, shotTime, shotDur, opts);
}
