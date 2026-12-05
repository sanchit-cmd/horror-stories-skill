/**
 * Deterministic 2.5D Stylized Dark Vector Horror Scene Player (HyperFrames hf-seek contract).
 */

import { renderFormatEnvironment } from "./vector_environments.mjs";
import { renderVisualEffectsLayer } from "./lighting_fx.mjs";
import { mulberry32 } from "./math_utils.mjs";

export function mountVectorHorrorScene(container, config) {
  const width = config.width || 1080;
  const height = config.height || 1920;

  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  canvas.style.width = "100%";
  canvas.style.height = "100%";
  canvas.style.display = "block";
  container.innerHTML = "";
  container.appendChild(canvas);
  const ctx = canvas.getContext("2d");

  const shots = config.shots || [];
  const rand = mulberry32(config.seed ?? 1707);
  const motes = Array.from({ length: 64 }, () => ({
    x: rand() * width,
    y: rand() * height,
    r: 1.5 + rand() * 3.0,
    speed: 16 + rand() * 26,
    phase: rand() * Math.PI * 2,
    alpha: 0.14 + rand() * 0.28,
  }));

  function findShot(t) {
    if (shots.length === 0) {
      return {
        shot: { preset: config.environment || "train_corridor_berth", start: 0, end: config.duration || 15 },
        shotTime: t,
        shotDur: config.duration || 15,
      };
    }
    let chosen = shots[shots.length - 1];
    for (const s of shots) {
      if (t >= s.start && t < s.end) {
        chosen = s;
        break;
      }
    }
    const dur = Math.max(0.05, chosen.end - chosen.start);
    const localT = Math.max(0, Math.min(dur, t - chosen.start));
    return { shot: chosen, shotTime: localT, shotDur: dur };
  }

  function renderAt(t) {
    const { shot, shotTime, shotDur } = findShot(t);
    const preset = shot.preset || config.environment || "train_corridor_berth";
    const activeVfx = Array.isArray(shot.vfx) && shot.vfx.length ? shot.vfx : (config.vfx || []);
    const vfxIntensity = shot.vfxIntensity ?? 0.78;
    window.__hfActiveVfx = activeVfx;

    renderFormatEnvironment(ctx, width, height, preset, t, shotTime, shotDur, {
      cameraMovement: shot.cameraMovement || config.cameraMovement || "corridor_push",
      keyLightSide: shot.keyLightSide || config.keyLightSide || "left",
      protagonistActing: shot.protagonistActing || "phone_hold",
      protagonistExpr: shot.protagonistExpr || "uneasy",
      characterStyle: shot.characterStyle || config.characterStyle || "",
      povHands: Boolean(shot.povHands),
      speechBubble: shot.speechBubble || "",
      shadowGlance: Boolean(shot.shadowGlance),
      pauseGuard: Boolean(shot.pauseGuard),
      entityAtDoor: Boolean(shot.entityAtDoor),
      eyeGlowAlpha: shot.eyeGlowAlpha ?? 0.0,
      doorPlaque: shot.doorPlaque || config.doorPlaque || "BERTH 32",
      hoodieColor: config.hoodieColor || "#DDA330",
      glitchWindow: shot.flickerHeavy ? [shot.start, shot.end] : config.glitchWindow,
      showForegroundShock: shot.showForegroundShock !== false,
      vfx: activeVfx,
      vfxIntensity,
    });

    for (const m of motes) {
      const mx = (m.x + t * m.speed * 0.65 + Math.sin(t * 0.9 + m.phase) * 22) % width;
      const my = (m.y - t * m.speed + height * 10) % height;
      ctx.fillStyle = `rgba(218, 230, 248, ${m.alpha})`;
      ctx.beginPath();
      ctx.arc(mx, my, m.r, 0, Math.PI * 2);
      ctx.fill();
    }

    renderVisualEffectsLayer(
      ctx,
      width,
      height,
      t,
      shotDur > 0 ? shotTime / shotDur : 0,
      activeVfx,
      vfxIntensity
    );

    if (shotTime < 0.08 && shot.start > 0.01) {
      const a = 1 - shotTime / 0.08;
      ctx.fillStyle = `rgba(4, 6, 10, ${a * 0.72})`;
      ctx.fillRect(0, 0, width, height);
    }
  }

  window.addEventListener("hf-seek", (e) => {
    renderAt(e?.detail?.time ?? 0);
  });

  renderAt(0);
  return { canvas, renderAt };
}
