/**
 * Cinematic @onelightleft12-Grade 2.5D Museum Environments for "The Museum Night Shift"
 * - Smooth lineless airbrushed architectural depth (eliminating harsh CAD grid lines)
 * - Shallow-DOF blurred backgrounds (`ctx.filter`) with vaulted arches, domes, vitrines, sconces, & hanging chandeliers
 * - Dramatic 50/50 chiaroscuro split lighting, volumetric moonlight shafts, carpet haze, and morning sunbeams
 */

import {
  applyCameraTransform,
  applyPostAtmosphericGrade,
  computeCameraState,
  drawLightCone,
  fillPatternOverlay,
  getPatinaPattern,
} from "./lighting_fx.mjs";
import { clamp, easeInOutCubic, horrorFlicker, lerp, smoothstep } from "./math_utils.mjs";
import { drawMuseumStatue, drawStickGuard, drawStickManager } from "./museum_cast.mjs";
import { drawRadialGlow } from "./vector_cast.mjs";

/**
 * Rich, softly blurred museum hall backdrop creating shallow-DOF atmospheric context behind sharp subjects.
 */
function drawBlurredMuseumBackdrop(ctx, W, H, t, cam, opts = {}) {
  const mode = opts.mode || "night_gallery"; // night_gallery | crimson_hall | security_office | morning_gallery
  const blurPx = opts.blurPx ?? 6;
  const isMorning = mode === "morning_gallery";

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 0.48);
  ctx.filter = `blur(${blurPx}px)`;

  // Rich soft plaster upper wall -> deep lower slate shadow
  const wallG = ctx.createLinearGradient(0, 0, 0, 1020);
  if (isMorning) {
    wallG.addColorStop(0, "#1D283B");
    wallG.addColorStop(0.55, "#364866");
    wallG.addColorStop(1, "#1D2638");
  } else if (mode === "security_office") {
    wallG.addColorStop(0, "#101722");
    wallG.addColorStop(1, "#1A2538");
  } else {
    wallG.addColorStop(0, "#0F1624");
    wallG.addColorStop(0.5, "#1E2B42");
    wallG.addColorStop(1, "#111826");
  }
  ctx.fillStyle = wallG;
  ctx.fillRect(-160, -160, W + 320, 1200);

  // Dark mahogany/stone lower wainscoting + gilded museum trim rail
  ctx.fillStyle = isMorning ? "#1C2230" : "#0D121C";
  ctx.fillRect(-160, 745, W + 320, 320);
  ctx.fillStyle = isMorning ? "#755F40" : "#3E3427";
  ctx.fillRect(-160, 740, W + 320, 8);

  if (mode === "night_gallery" || mode === "morning_gallery") {
    // Vaulted ceiling ribs + hanging blurred museum gallery chandelier silhouette
    ctx.fillStyle = isMorning ? "#242F42" : "#121A29";
    ctx.beginPath();
    ctx.ellipse(W / 2, 160, 520, 140, 0, 0, Math.PI, true);
    ctx.fill();
    drawRadialGlow(ctx, W / 2, 230, 260, isMorning ? "rgba(255, 224, 165, 0.14)" : "rgba(135, 178, 232, 0.10)");

    // Tall curved mullioned gallery windows + soft light shafts + deep colonnade pillars
    for (const ax of [195, 540, 885]) {
      const winGrad = ctx.createLinearGradient(ax, 230, ax, 660);
      winGrad.addColorStop(0, isMorning ? "#6985AB" : "#22395E");
      winGrad.addColorStop(1, isMorning ? "#3E5270" : "#132038");
      ctx.fillStyle = winGrad;
      ctx.beginPath();
      ctx.roundRect(ax - 92, 240, 184, 420, [92, 92, 0, 0]);
      ctx.fill();

      // Subtle window mullion bars
      ctx.fillStyle = isMorning ? "#2C394E" : "#111A2B";
      ctx.fillRect(ax - 3, 240, 6, 420);
      ctx.fillRect(ax - 92, 430, 184, 6);

      // Soft fluted marble colonnade pillars between bays
      ctx.fillStyle = isMorning ? "#283244" : "#141D2D";
      ctx.fillRect(ax - 155, 150, 44, 880);
    }

    // Framed museum oil paintings (warm muted golds/umber tones + overhead brass picture-lamps)
    for (const [px, tint] of [[118, "#2C394C"], [375, "#362B24"], [705, "#28363B"], [962, "#352A2C"]]) {
      ctx.fillStyle = "#5B4A2E";
      ctx.fillRect(px - 26, 458, 52, 6);
      drawRadialGlow(ctx, px, 515, 92, isMorning ? "rgba(255, 224, 155, 0.24)" : "rgba(248, 198, 96, 0.18)");
      ctx.fillStyle = "#3E3224";
      ctx.fillRect(px - 52, 475, 104, 145);
      ctx.fillStyle = tint;
      ctx.fillRect(px - 42, 485, 84, 125);
    }

    // Distant illuminated glass vitrine cases along gallery perimeter
    for (const vx of [255, 825]) {
      ctx.fillStyle = isMorning ? "rgba(180, 215, 245, 0.16)" : "rgba(108, 162, 218, 0.13)";
      ctx.fillRect(vx - 58, 615, 116, 215);
      ctx.fillStyle = "#222938";
      ctx.fillRect(vx - 64, 830, 128, 165);
    }
  } else if (mode === "crimson_hall") {
    // Deep arched vault doorway glow & warm blurred side sconces along hallway
    drawRadialGlow(ctx, W / 2, 680, 380, "rgba(218, 174, 96, 0.12)");
    for (const wx of [125, 955]) {
      ctx.fillStyle = "#332820";
      ctx.fillRect(wx - 68, 415, 136, 210);
      drawRadialGlow(ctx, wx, 330, 160, "rgba(245, 185, 76, 0.24)");
      ctx.fillStyle = "#F5C663";
      ctx.beginPath();
      ctx.arc(wx, 330, 15, 0, Math.PI * 2);
      ctx.fill();
    }
  } else if (mode === "security_office") {
    // Observation glass peering into shadowy gallery arches + wall corkboard + gear lockers
    ctx.fillStyle = "#121E32";
    ctx.fillRect(120, 215, 450, 260);
    ctx.fillStyle = "#0B111C";
    ctx.fillRect(675, 190, 275, 520);
    ctx.fillStyle = "#403629";
    ctx.fillRect(710, 255, 200, 135);
    ctx.fillStyle = "#D4CEB4";
    ctx.fillRect(735, 280, 52, 68);
    ctx.fillRect(808, 290, 58, 54);
  }

  ctx.filter = "none";
  // Soft airbrushed mist band along floor horizon so midground/background separate smoothly
  const haze = ctx.createLinearGradient(0, 620, 0, 1080);
  haze.addColorStop(0, "rgba(10, 14, 22, 0)");
  haze.addColorStop(0.55, isMorning ? "rgba(38, 48, 66, 0.24)" : "rgba(14, 20, 32, 0.42)");
  haze.addColorStop(1, "rgba(8, 10, 16, 0.72)");
  ctx.fillStyle = haze;
  ctx.fillRect(-160, 620, W + 320, 460);
  ctx.restore();
}

/**
 * Out-of-focus foreground architectural framing at 1.55x camera parallax for 3-plane 2.5D depth.
 */
function drawForegroundParallaxEdge(ctx, W, H, cam, mode = "night") {
  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.55);
  ctx.filter = "blur(9px)";
  const darkCol = mode === "crimson" ? "rgba(18, 8, 12, 0.88)" : mode === "morning" ? "rgba(18, 24, 34, 0.72)" : "rgba(7, 10, 16, 0.86)";
  ctx.fillStyle = darkCol;
  // Softly blurred foreground gallery pilaster silhouettes framing outer extreme edges
  ctx.fillRect(-130, 140, 168, H - 180);
  ctx.fillRect(W - 38, 140, 168, H - 180);
  // Subtle close foreground velvet stanchion post silhouette bottom-left / bottom-right
  ctx.beginPath();
  ctx.arc(38, 1140, 22, 0, Math.PI * 2);
  ctx.arc(W - 38, 1140, 22, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillRect(28, 1140, 20, H - 1100);
  ctx.fillRect(W - 48, 1140, 20, H - 1100);
  ctx.restore();
}

/**
 * Painterly airbrushed floor with subtle blurred reflections (zero harsh wireframe lines!).
 */
function drawAtmosphericMuseumFloor(ctx, W, H, topY = 990, opts = {}) {
  const morning = Boolean(opts.morning);
  const horizonX = opts.horizonX ?? 540;

  const fGrad = ctx.createLinearGradient(0, topY, 0, H);
  if (morning) {
    fGrad.addColorStop(0, "#1D2432");
    fGrad.addColorStop(0.45, "#262F40");
    fGrad.addColorStop(1, "#0F131C");
  } else {
    fGrad.addColorStop(0, "#0C111C");
    fGrad.addColorStop(0.5, "#151D2E");
    fGrad.addColorStop(1, "#090C14");
  }
  ctx.fillStyle = fGrad;
  ctx.fillRect(-160, topY, W + 320, H - topY + 160);

  // Faint softly blurred specular marble sheen lines (barely visible atmospheric depth, NOT CAD grids)
  ctx.save();
  ctx.filter = "blur(2px)";
  ctx.strokeStyle = morning ? "rgba(255, 232, 185, 0.08)" : "rgba(135, 175, 228, 0.06)";
  ctx.lineWidth = 2;
  for (let i = -5; i <= 5; i++) {
    ctx.beginPath();
    ctx.moveTo(horizonX + i * 70, topY);
    ctx.lineTo(horizonX + i * 320, H + 60);
    ctx.stroke();
  }
  ctx.restore();

  // Warm soft floor baseboard shadow lip
  const seam = ctx.createLinearGradient(0, topY - 4, 0, topY + 26);
  seam.addColorStop(0, "rgba(4, 6, 10, 0.78)");
  seam.addColorStop(1, "rgba(4, 6, 10, 0)");
  ctx.fillStyle = seam;
  ctx.fillRect(-160, topY - 4, W + 320, 30);
}

function drawVelvetStanchion(ctx, x1, x2, y, scale = 1.0) {
  ctx.save();
  for (const px of [x1, x2]) {
    ctx.fillStyle = "#B88C34";
    ctx.fillRect(px - 3.5 * scale, y - 82 * scale, 7 * scale, 82 * scale);
    ctx.fillStyle = "#E4BC5C";
    ctx.beginPath();
    ctx.arc(px, y - 84 * scale, 7.5 * scale, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#6E521A";
    ctx.beginPath();
    ctx.ellipse(px, y, 15 * scale, 5 * scale, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.strokeStyle = "#8C222D";
  ctx.lineWidth = 5.5 * scale;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(x1, y - 72 * scale);
  ctx.quadraticCurveTo((x1 + x2) / 2, y - 42 * scale, x2, y - 72 * scale);
  ctx.stroke();
  ctx.restore();
}

function drawWallClock(ctx, x, y, r, hourDeg, minDeg, digitalText = "") {
  ctx.save();
  ctx.translate(x, y);
  drawRadialGlow(ctx, 0, 0, r * 2.3, "rgba(240, 200, 120, 0.16)");

  // Ornate carved wooden outer clock case & brass pendulum recess below
  ctx.fillStyle = "#261E18";
  ctx.beginPath();
  ctx.roundRect(-r - 22, -r - 28, (r + 22) * 2, (r + 28) * 2 + 52, 26);
  ctx.fill();

  ctx.fillStyle = "#222938";
  ctx.strokeStyle = "#C49B45";
  ctx.lineWidth = 9;
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = "#EAE3CE";
  ctx.beginPath();
  ctx.arc(0, 0, r - 11, 0, Math.PI * 2);
  ctx.fill();

  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
    ctx.strokeStyle = "#1B1E26";
    ctx.lineWidth = i % 3 === 0 ? 4.5 : 2;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * (r - 24), Math.sin(a) * (r - 24));
    ctx.lineTo(Math.cos(a) * (r - 13), Math.sin(a) * (r - 13));
    ctx.stroke();
  }

  ctx.strokeStyle = "#14161C";
  ctx.lineWidth = 6.5;
  ctx.lineCap = "round";
  const hr = (hourDeg * Math.PI) / 180 - Math.PI / 2;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(Math.cos(hr) * (r * 0.48), Math.sin(hr) * (r * 0.48));
  ctx.stroke();

  ctx.lineWidth = 4.5;
  const mn = (minDeg * Math.PI) / 180 - Math.PI / 2;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(Math.cos(mn) * (r * 0.72), Math.sin(mn) * (r * 0.72));
  ctx.stroke();

  if (digitalText) {
    ctx.fillStyle = "#0F131B";
    ctx.fillRect(-56, r + 14, 112, 34);
    ctx.fillStyle = "#FF4757";
    ctx.font = "bold 22px monospace";
    ctx.textAlign = "center";
    ctx.fillText(digitalText, 0, r + 38);
  }
  ctx.restore();
}

export function renderMuseumExterior(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState("aerial_drift", u, t, W, H);

  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, "#060914");
  sky.addColorStop(0.55, "#15233E");
  sky.addColorStop(1, "#0B0F18");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  // Soft curved pine forest ridges + museum dome halo + moonbeam shaft
  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 0.35);
  ctx.filter = "blur(6px)";
  ctx.fillStyle = "#0A111D";
  for (let px = -140; px <= W + 140; px += 85) {
    ctx.beginPath();
    ctx.arc(px, 680, 75 + ((px * 31) % 55), Math.PI, Math.PI * 2);
    ctx.fill();
  }
  ctx.filter = "none";
  drawRadialGlow(ctx, 810, 390, 420, "rgba(165, 208, 250, 0.24)");
  ctx.fillStyle = "#E5EFFB";
  ctx.beginPath();
  ctx.arc(810, 390, 74, 0, Math.PI * 2);
  ctx.fill();
  drawLightCone(ctx, 790, 410, 340, 1450, 70, 360, "rgba(135, 185, 240, 0.11)");
  ctx.restore();

  // Sharp foreground Neoclassical Museum Dome + Pediment + Columns + Iron Gate + Streetlamps
  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  // Rooftop Rotunda Dome rising above Pediment
  const domeG = ctx.createRadialGradient(500, 360, 40, 540, 420, 220);
  domeG.addColorStop(0, "#2E3C56");
  domeG.addColorStop(1, "#121926");
  ctx.fillStyle = domeG;
  ctx.beginPath();
  ctx.arc(540, 465, 195, Math.PI, Math.PI * 2);
  ctx.fill();

  const facG = ctx.createLinearGradient(110, 560, 970, 1125);
  facG.addColorStop(0, "#1E283D");
  facG.addColorStop(1, "#111724");
  ctx.fillStyle = facG;
  ctx.fillRect(110, 560, 860, 565);

  ctx.fillStyle = "#26334D";
  ctx.beginPath();
  ctx.moveTo(65, 565);
  ctx.lineTo(540, 405);
  ctx.lineTo(1015, 565);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = "#ECE3CC";
  ctx.font = "bold 28px serif";
  ctx.textAlign = "center";
  ctx.fillText("MUSEUM OF ANTIQUITIES", 540, 535);

  for (const cx of [165, 295, 425, 655, 785, 915]) {
    const colG = ctx.createLinearGradient(cx - 26, 560, cx + 26, 560);
    colG.addColorStop(0, "#4B5B78");
    colG.addColorStop(0.55, "#2D384E");
    colG.addColorStop(1, "#161D2B");
    ctx.fillStyle = colG;
    ctx.fillRect(cx - 24, 565, 48, 560);
  }

  // Glowing golden glass foyer doors spilling warm light down steps
  drawRadialGlow(ctx, 540, 960, 340, "rgba(255, 198, 86, 0.36)");
  ctx.fillStyle = "#4A3519";
  ctx.fillRect(468, 845, 144, 280);
  ctx.fillStyle = "rgba(255, 210, 108, 0.88)";
  ctx.fillRect(482, 862, 52, 190);
  ctx.fillRect(546, 862, 52, 190);
  drawLightCone(ctx, 540, 1060, 540, 1420, 68, 220, "rgba(255, 200, 96, 0.16)");

  for (const lx of [395, 685]) {
    ctx.fillStyle = "#161B26";
    ctx.fillRect(lx - 4, 960, 8, 165);
    drawRadialGlow(ctx, lx, 955, 120, "rgba(255, 205, 98, 0.36)");
    ctx.fillStyle = "#FFE5A3";
    ctx.beginPath();
    ctx.arc(lx, 955, 13, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.fillStyle = "#161E2E";
  ctx.fillRect(0, 1125, W, H - 1050);
  for (let s = 0; s < 4; s++) {
    ctx.fillStyle = s % 2 === 0 ? "#38445C" : "#273145";
    ctx.fillRect(160 - s * 40, 1125 + s * 32, 760 + s * 80, 32);
    // Wet rain-slicked amber foyer & blue moonlight step highlights
    ctx.fillStyle = "rgba(255, 208, 112, 0.14)";
    ctx.fillRect(465 - s * 10, 1125 + s * 32, 150 + s * 20, 8);
  }
  // Wet cobblestone rain puddles catching cool moonlit specular sheen
  ctx.save();
  ctx.filter = "blur(4px)";
  ctx.fillStyle = "rgba(140, 185, 240, 0.13)";
  ctx.beginPath();
  ctx.ellipse(320, 1345, 135, 16, 0, 0, Math.PI * 2);
  ctx.ellipse(760, 1390, 155, 18, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  drawStickGuard(ctx, lerp(340, 515, u), lerp(1195, 1085, u), lerp(1.05, 0.85, u), {
    time: t,
    pose: "walk",
    facing: 1,
    keySide: 1,
    shadowDir: -1.15,
    rimColor: "rgba(255, 214, 136, 0.72)",
    beamLen: 260,
  });
  drawRadialGlow(ctx, lerp(510, 640, u), lerp(1190, 1080, u), 150, "rgba(255, 228, 162, 0.28)");
  drawRadialGlow(ctx, lerp(320, 740, u), 1240, 540, "rgba(145, 185, 232, 0.14)");
  ctx.restore();

  drawForegroundParallaxEdge(ctx, W, H, cam, "night");
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.4 });
}

export function renderMuseumGalleryStatues(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState("corridor_push", u, t, W, H);

  ctx.fillStyle = "#080B12";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "night_gallery", blurPx: 5 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  for (const ax of [195, 540, 885]) {
    drawLightCone(ctx, ax, 350, ax + 140, 1280, 75, 230, "rgba(138, 192, 250, 0.14)");
  }
  drawAtmosphericMuseumFloor(ctx, W, H, 990);

  const placements = [
    [130, 820, 0.65, 1], [320, 800, 0.6, 2], [760, 800, 0.6, 0], [950, 820, 0.65, 1],
    [220, 930, 0.85, 0], [540, 880, 0.76, 2], [860, 930, 0.85, 1],
  ];
  for (const [sx, sy, sc, varIdx] of placements) {
    drawMuseumStatue(ctx, sx, sy, sc, {
      headTurn: 0,
      onPlinth: true,
      variant: varIdx,
      shadowDir: sx < 540 ? -0.95 : 0.95,
      keySide: sx < 540 ? 1 : -1,
      rimColor: "rgba(165, 208, 250, 0.45)",
    });
  }
  drawVelvetStanchion(ctx, 130, 310, 1025, 0.85);
  drawVelvetStanchion(ctx, 770, 950, 1025, 0.85);

  drawRadialGlow(ctx, lerp(480, 710, u), 1085, 190, "rgba(255, 228, 160, 0.26)");
  drawStickGuard(ctx, lerp(180, 410, u), 1070, 0.95, {
    time: t,
    pose: "walk",
    facing: 1,
    keySide: 1,
    shadowDir: -1.1,
    rimColor: "rgba(185, 218, 255, 0.62)",
    beamLen: 420,
  });

  ctx.restore();
  drawForegroundParallaxEdge(ctx, W, H, cam, "night");
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.4 });
}

export function renderMuseumManagerHandover(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState("tight_slide", u, t, W, H);

  ctx.fillStyle = "#090C14";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "night_gallery", blurPx: 6 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 1020);

  // Rich Mahogany Reception Counter + Wall Brass Key Cabinet
  const deskG = ctx.createLinearGradient(180, 860, 180, 1020);
  deskG.addColorStop(0, "#382C22");
  deskG.addColorStop(1, "#1D1611");
  ctx.fillStyle = deskG;
  ctx.fillRect(180, 860, 720, 160);
  ctx.fillStyle = "#5B4836";
  ctx.fillRect(172, 854, 736, 12);

  drawLightCone(ctx, 540, 260, 540, 1260, 24, 340, "rgba(248, 194, 82, 0.28)");
  drawRadialGlow(ctx, 540, 520, 220, "rgba(248, 200, 96, 0.24)");

  // Deep arched gallery corridor behind foyer revealing distant misty statue
  ctx.fillStyle = "#080B12";
  ctx.beginPath();
  ctx.roundRect(465, 560, 150, 295, [75, 75, 0, 0]);
  ctx.fill();
  drawMuseumStatue(ctx, 540, 745, 0.54, { onPlinth: false, variant: 1 });

  drawStickManager(ctx, 360, 955, 1.25, {
    time: t,
    pose: "handover",
    facing: 1,
    keySide: 1,
    shadowDir: -1.2,
    rimColor: "rgba(255, 218, 142, 0.65)",
  });
  drawStickGuard(ctx, 705, 970, 1.18, {
    time: t,
    pose: "handover",
    facing: -1,
    keySide: -1,
    shadowDir: 1.2,
    rimColor: "rgba(255, 218, 142, 0.65)",
    flashlight: false,
  });

  ctx.restore();
  drawForegroundParallaxEdge(ctx, W, H, cam, "night");
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.42 });
}

export function renderMuseumMidnightClock(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const cam = computeCameraState("slow_push_in", norm, t, W, H);

  ctx.fillStyle = "#070910";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "night_gallery", blurPx: 7 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 995);

  drawMuseumStatue(ctx, 210, 845, 0.92, { onPlinth: true, variant: 1, shadowDir: -0.9, keySide: 1 });
  drawMuseumStatue(ctx, 870, 845, 0.92, { onPlinth: true, variant: 2, shadowDir: 0.9, keySide: -1 });
  drawVelvetStanchion(ctx, 130, 290, 1020, 0.9);
  drawVelvetStanchion(ctx, 790, 950, 1020, 0.9);

  const minDeg = lerp(344, 360, smoothstep(0.15, 0.65, norm));
  drawWallClock(ctx, 540, 610, 162, 0, minDeg, "12:00 AM");

  drawStickGuard(ctx, 540, 1020, 1.05, {
    time: t,
    pose: "idle",
    facing: 1,
    keySide: 1,
    shadowDir: -1.0,
    beamLen: 220,
  });

  ctx.restore();
  drawForegroundParallaxEdge(ctx, W, H, cam, "night");
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.42 });
}

export function renderGallery4Corridor(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const u = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const flicker = horrorFlicker(t, 1.9, opts.glitchWindow);
  const cam = computeCameraState(opts.cameraMovement || "corridor_push", u, t, W, H);

  ctx.fillStyle = "#070910";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "crimson_hall", blurPx: 5 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);

  const vx = 540;
  const vy = 720;
  const ew = 165;
  const topY = vy - 240;
  const botY = vy + 220;

  // Lineless @onelightleft12 airbrushed corridor atmosphere
  const floorG = ctx.createLinearGradient(0, botY, 0, H);
  floorG.addColorStop(0, "#1A2233");
  floorG.addColorStop(1, "#0E131D");
  ctx.fillStyle = floorG;
  ctx.beginPath();
  ctx.moveTo(0, H);
  ctx.lineTo(vx - ew, botY);
  ctx.lineTo(vx + ew, botY);
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fill();

  const carpG = ctx.createLinearGradient(0, botY, 0, H);
  carpG.addColorStop(0, "#38121B");
  carpG.addColorStop(1, "#6E1C2B");
  ctx.fillStyle = carpG;
  ctx.beginPath();
  ctx.moveTo(140, H);
  ctx.lineTo(vx - 110, botY);
  ctx.lineTo(vx + 110, botY);
  ctx.lineTo(940, H);
  ctx.closePath();
  ctx.fill();

  const floorPat = getPatinaPattern(ctx, "floor", 512);
  fillPatternOverlay(ctx, floorPat, 0.35);

  // Softly airbrushed perspective gallery side walls (no hard wireframe lines!)
  ctx.fillStyle = "rgba(25, 34, 52, 0.85)";
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(vx - ew, topY);
  ctx.lineTo(vx - ew, botY);
  ctx.lineTo(0, H);
  ctx.closePath();
  ctx.fill();

  ctx.fillStyle = "rgba(20, 27, 42, 0.85)";
  ctx.beginPath();
  ctx.moveTo(W, 0);
  ctx.lineTo(vx + ew, topY);
  ctx.lineTo(vx + ew, botY);
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fill();

  for (const d of [0.22, 0.56]) {
    const lx1 = lerp(30, vx - ew, d), lx2 = lerp(165, vx - ew, d + 0.14);
    const yt = lerp(380, topY + 60, d), yb = lerp(740, botY - 80, d);
    ctx.fillStyle = "#4A3A28";
    ctx.fillRect(lx1, yt, lx2 - lx1, yb - yt);
    ctx.fillStyle = "#1B2538";
    ctx.fillRect(lx1 + 8, yt + 8, Math.max(8, lx2 - lx1 - 16), Math.max(8, yb - yt - 16));
  }

  for (const d of [0.22, 0.56, 0.86]) {
    const ly = lerp(110, topY - 25, d);
    drawLightCone(ctx, vx, ly, vx, lerp(1420, botY + 30, d), 16, lerp(250, 90, d), `rgba(245, 190, 82, ${0.20 * flicker})`);
    ctx.fillStyle = `rgba(255, 224, 148, ${flicker})`;
    ctx.beginPath();
    ctx.ellipse(vx, ly, lerp(30, 12, d), lerp(12, 5, d), 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Far misty archway with glowing GALLERY 4 plaque & creeping shadow
  drawRadialGlow(ctx, vx, vy, 280, "rgba(245, 185, 76, 0.12)");
  ctx.fillStyle = "rgba(26, 34, 52, 0.85)";
  ctx.fillRect(vx - ew, topY, ew * 2, botY - topY);

  ctx.fillStyle = "#A3222E";
  ctx.fillRect(vx - 88, topY + 26, 176, 30);
  ctx.fillStyle = "#F4F1EA";
  ctx.font = "bold 18px monospace";
  ctx.textAlign = "center";
  ctx.fillText("GALLERY 4", vx, topY + 47);

  if (opts.shadowGlance || u > 0.45) {
    const sa = clamp((u - 0.45) * 2.2, 0, 0.72);
    ctx.fillStyle = `rgba(4, 6, 10, ${sa})`;
    const sx = lerp(vx - 65, vx + 45, clamp((u - 0.45) * 1.8, 0, 1));
    ctx.beginPath();
    ctx.ellipse(sx, vy + 35, 28, 115, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  drawStickGuard(ctx, vx, lerp(1030, 930, u), lerp(1.22, 0.96, u), {
    time: t,
    pose: opts.pauseGuard ? "pause_back" : "walk",
    facing: 1,
    showFace: false,
    keySide: 1,
    shadowDir: -0.9,
    rimColor: "rgba(255, 212, 128, 0.52)",
    beamLen: 360,
  });

  ctx.restore();
  drawForegroundParallaxEdge(ctx, W, H, cam, "crimson");
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.42 });
}

export function renderEmptyPlinthClose(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const flicker = horrorFlicker(t, 2.8, [0, 999]);
  const cam = computeCameraState("slow_push_in", norm, t, W, H);

  ctx.fillStyle = "#06080E";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "night_gallery", blurPx: 7 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 995);

  drawLightCone(ctx, 540, 120, 540, 1450, 42, 340, `rgba(225, 238, 252, ${0.26 * flicker})`);

  const pG = ctx.createLinearGradient(340, 740, 740, 1480);
  pG.addColorStop(0, "#2F384A");
  pG.addColorStop(1, "#141924");
  ctx.fillStyle = pG;
  ctx.fillRect(365, 790, 350, 680);

  ctx.fillStyle = "#98A4B8";
  ctx.fillRect(340, 758, 400, 34);

  // Subtle shattered/open vitrine rim reflections
  ctx.strokeStyle = "rgba(165, 215, 248, 0.28)";
  ctx.lineWidth = 2.5;
  ctx.strokeRect(368, 470, 344, 288);

  ctx.fillStyle = "rgba(18, 22, 30, 0.65)";
  ctx.beginPath();
  ctx.ellipse(495, 758, 34, 9, 0, 0, Math.PI * 2);
  ctx.ellipse(585, 758, 34, 9, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#D4A846";
  ctx.fillRect(430, 880, 220, 52);
  ctx.fillStyle = "#16181F";
  ctx.font = "bold 20px monospace";
  ctx.textAlign = "center";
  ctx.fillText("EXHIBIT #17 · MISSING", 540, 913);

  drawStickGuard(ctx, lerp(165, 125, norm), 1030, 1.15, {
    time: t,
    pose: "idle",
    facing: 1,
    keySide: 1,
    shadowDir: -1.15,
    rimColor: "rgba(220, 235, 255, 0.62)",
    beamLen: 380,
  });
  drawRadialGlow(ctx, 410, 945, 210, "rgba(255, 232, 168, 0.34)");

  ctx.restore();
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.44 });
}

export function renderSecurityRoom(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const flicker = horrorFlicker(t, 4.5, [0, 999]);
  const cam = computeCameraState("slow_push_in", norm, t, W, H);

  ctx.fillStyle = "#06080D";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "security_office", blurPx: 5 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 1080);

  ctx.fillStyle = "#192233";
  ctx.fillRect(90, 420, 900, 520);

  const cams = [
    [135, 455, "CAM 01 · LOBBY", false],
    [555, 455, "CAM 02 · HALL A", false],
    [135, 690, "CAM 03 · WING B", false],
    [555, 690, "CAM 04 · PLINTH 17", true],
  ];
  for (const [mx, my, label, isEmptyAlert] of cams) {
    ctx.fillStyle = "#0A0F18";
    ctx.fillRect(mx, my, 385, 210);

    ctx.fillStyle = isEmptyAlert ? `rgba(22, 54, 62, ${0.95 * flicker})` : `rgba(18, 38, 48, ${0.88 * flicker})`;
    ctx.fillRect(mx + 10, my + 10, 365, 190);
    for (let sy = my + 14; sy < my + 195; sy += 6) {
      ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
      ctx.fillRect(mx + 10, sy, 365, 2);
    }

    if (isEmptyAlert) {
      drawLightCone(ctx, mx + 195, my + 20, mx + 195, my + 195, 18, 82, "rgba(148, 240, 255, 0.28)");
      ctx.fillStyle = "#6F8B9B";
      ctx.fillRect(mx + 150, my + 125, 90, 65);
      ctx.fillStyle = "#FF4757";
      ctx.font = "bold 17px monospace";
      ctx.textAlign = "right";
      ctx.fillText("ALERT: EMPTY", mx + 362, my + 34);
    } else {
      drawMuseumStatue(ctx, mx + 190, my + 125, 0.36, { onPlinth: true });
    }

    ctx.fillStyle = "#B5F2E6";
    ctx.font = "bold 16px monospace";
    ctx.textAlign = "left";
    ctx.fillText(label, mx + 20, my + 34);
  }

  drawRadialGlow(ctx, 540, 760, 460, `rgba(110, 215, 248, ${0.26 * flicker})`);
  ctx.fillStyle = "#222B3B";
  ctx.fillRect(40, 940, 1000, 140);
  const deskShad = ctx.createLinearGradient(0, 1080, 0, 1290);
  deskShad.addColorStop(0, "rgba(2, 4, 9, 0.85)");
  deskShad.addColorStop(1, "rgba(2, 4, 9, 0)");
  ctx.fillStyle = deskShad;
  ctx.fillRect(40, 1080, 1000, 210);

  // @onelightleft12 chiaroscuro 50/50 split-shadow across Guard's cyan-lit face!
  drawStickGuard(ctx, 320, 1020, 1.25, {
    time: t,
    shotNorm: norm,
    pose: norm > 0.58 ? "look_up" : "idle",
    facing: 1,
    keySide: 1,
    splitShadow: true,
    shadowDir: -1.25,
    rimColor: "rgba(125, 232, 255, 0.78)",
    flashlight: false,
  });

  ctx.restore();
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.44 });
}

export function renderStatueApproachCut(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = clamp(shotTime / Math.max(0.01, shotDur), 0, 1);
  const stage = opts.approachStage || "far";
  const cam = computeCameraState(stage === "near" ? "slow_push_in" : "corridor_push", norm, t, W, H);

  ctx.fillStyle = "#05070C";
  ctx.fillRect(0, 0, W, H);

  if (stage === "blink_mid" && norm >= 0.14 && norm <= 0.38) {
    ctx.fillStyle = "#030407";
    ctx.fillRect(0, 0, W, H);
    return;
  }

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, {
    mode: "night_gallery",
    blurPx: stage === "near" ? 9 : 6,
  });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 960);

  const flk = horrorFlicker(t, 3.3, [0, 999]);
  drawLightCone(ctx, 540, 140, 540, 1380, 24, 310, `rgba(225, 238, 252, ${0.24 * flk})`);

  const stScale = stage === "far" ? 0.65 : stage === "blink_mid" ? 1.15 : 2.15;
  const stY = stage === "far" ? 865 : stage === "blink_mid" ? 910 : 940;
  drawMuseumStatue(ctx, 540, stY, stScale, {
    onPlinth: false,
    variant: 1,
    splitShadow: stage === "near",
    shadowDir: 0.45,
    keySide: -1,
    eyeGlow: stage === "near" ? 0.42 : 0.0,
    headTurn: 0,
    rimColor: stage === "near" ? "rgba(255, 118, 112, 0.55)" : "rgba(255, 230, 168, 0.5)",
  });

  if (stage !== "near") {
    drawRadialGlow(ctx, 540, stY - 20, 185, "rgba(255, 230, 168, 0.28)");
    drawStickGuard(ctx, 270, 1060, 1.15, {
      time: t,
      pose: "fear",
      facing: 1,
      keySide: 1,
      shadowDir: -1.1,
      rimColor: "rgba(220, 235, 255, 0.62)",
      beamLen: 460,
    });
  }

  ctx.restore();
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45, crimsonBleed: stage === "near" ? 0.25 : 0.05 });
}

export function renderMuseumEscapeRun(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = clamp(shotTime / Math.max(0.01, shotDur), 0, 1);
  const isWideStop = norm > 0.48;
  const cam = computeCameraState(isWideStop ? "slow_push_in" : "whip_pan_left", norm, t, W, H);

  ctx.fillStyle = "#06080E";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, { mode: "night_gallery", blurPx: 5 });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 960);

  ctx.fillStyle = "#192234";
  ctx.fillRect(425, 495, 230, 390);
  ctx.fillStyle = "#0C1524";
  ctx.fillRect(445, 520, 88, 220);
  ctx.fillRect(547, 520, 88, 220);

  drawRadialGlow(ctx, 540, 440, 310, "rgba(232, 38, 48, 0.44)");
  ctx.fillStyle = "#C6202B";
  ctx.fillRect(462, 415, 156, 52);
  ctx.fillStyle = "#F7F8FA";
  ctx.font = "bold 32px sans-serif";
  ctx.textAlign = "center";
  ctx.fillText("EXIT", 540, 453);

  const turnAmt = smoothstep(0.12, 0.55, norm);
  const ring = [
    [135, 845, 0.85, 1, 0],
    [295, 795, 0.72, 1, 1],
    [785, 795, 0.72, -1, 2],
    [945, 845, 0.85, -1, 0],
    [185, 975, 1.05, 1, 2],
    [895, 975, 1.05, -1, 1],
  ];
  for (const [sx, sy, sc, dir, varIdx] of ring) {
    drawMuseumStatue(ctx, sx, sy, sc, {
      onPlinth: true,
      variant: varIdx,
      headTurn: dir * turnAmt,
      eyeGlow: 0.28 * turnAmt,
      shadowDir: sx < 540 ? -1.1 : 1.1,
      keySide: sx < 540 ? 1 : -1,
      rimColor: "rgba(255, 120, 116, 0.58)",
    });
  }

  if (!isWideStop) {
    drawStickGuard(ctx, lerp(160, 520, norm / 0.48), 1030, 1.08, {
      time: t,
      pose: "run",
      facing: 1,
      keySide: 1,
      shadowDir: -1.1,
      rimColor: "rgba(255, 130, 122, 0.65)",
      beamLen: 380,
    });
  } else {
    drawStickGuard(ctx, 540, 1020, 1.12, {
      time: t,
      pose: "fear",
      facing: 1,
      keySide: 1,
      shadowDir: -0.9,
      rimColor: "rgba(255, 130, 122, 0.72)",
      beamLen: 260,
    });
  }

  ctx.restore();
  drawForegroundParallaxEdge(ctx, W, H, cam, "crimson");
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.45, crimsonBleed: 0.22 });
}

export function renderMorningAndUniformReveal(ctx, W, H, t, shotTime, shotDur, opts = {}) {
  const norm = easeInOutCubic(shotTime / Math.max(0.01, shotDur));
  const isCloseReveal = Boolean(opts.uniformReveal);
  const cam = computeCameraState("slow_push_in", norm, t, W, H);

  if (isCloseReveal && norm > 0.86) {
    ctx.fillStyle = "#020305";
    ctx.fillRect(0, 0, W, H);
    return;
  }

  ctx.fillStyle = "#101624";
  ctx.fillRect(0, 0, W, H);

  drawBlurredMuseumBackdrop(ctx, W, H, t, cam, {
    mode: "morning_gallery",
    blurPx: isCloseReveal ? 8 : 5,
  });

  ctx.save();
  applyCameraTransform(ctx, W, H, cam, 1.0);
  drawAtmosphericMuseumFloor(ctx, W, H, 990, { morning: true });

  drawLightCone(ctx, 220, 180, 680, 1380, 75, 320, "rgba(255, 228, 175, 0.22)");

  if (!isCloseReveal) {
    drawMuseumStatue(ctx, 220, 860, 0.88, { onPlinth: true, variant: 1, shadowDir: 1.3, keySide: -1, rimColor: "rgba(255, 228, 175, 0.55)" });
    drawMuseumStatue(ctx, 510, 840, 0.85, { onPlinth: true, variant: 2, shadowDir: 1.3, keySide: -1, rimColor: "rgba(255, 228, 175, 0.55)" });
    drawMuseumStatue(ctx, 815, 860, 0.92, { onPlinth: true, guardUniform: true, shadowDir: 1.3, keySide: -1, rimColor: "rgba(255, 228, 175, 0.65)" });
    drawVelvetStanchion(ctx, 135, 305, 1025, 0.85);
    drawStickManager(ctx, lerp(280, 480, norm), 1010, 1.15, {
      time: t,
      pose: "count",
      facing: 1,
      keySide: -1,
      shadowDir: 1.3,
      rimColor: "rgba(255, 228, 175, 0.65)",
    });
  } else {
    drawRadialGlow(ctx, 540, 720, 440, "rgba(255, 228, 178, 0.28)");
    drawMuseumStatue(ctx, 540, 920, lerp(1.95, 2.55, norm), {
      onPlinth: true,
      guardUniform: true,
      splitShadow: true,
      headTurn: 0,
      eyeGlow: 0.0,
      shadowDir: 1.4,
      keySide: -1,
      rimColor: "rgba(255, 232, 185, 0.72)",
    });
  }

  ctx.restore();
  if (!isCloseReveal) {
    drawForegroundParallaxEdge(ctx, W, H, cam, "morning");
  }
  applyPostAtmosphericGrade(ctx, W, H, t, { grainAlpha: 0.42 });
}
