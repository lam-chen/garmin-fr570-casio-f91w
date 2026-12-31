#!/usr/bin/env python3
"""
Generate a tactile, studio-grade interactive 1:1 preview workbench
(preview/index.html) and static 4-way showcase (docs/preview.png) for the
Garmin Forerunner 570 Casio F-91W watch face.
"""

import base64
import subprocess
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent


def b64_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_interactive_html() -> str:
    classic_454 = b64_png(REPO_ROOT / "resources-round-454x454/drawables/faceplate_classic.png")
    gold_454 = b64_png(REPO_ROOT / "resources-round-454x454/drawables/faceplate_gold.png")
    green_454 = b64_png(REPO_ROOT / "resources-round-454x454/drawables/faceplate_green.png")

    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Casio F-91W · Garmin Forerunner 570</title>
<style>
  :root {{
    --bg: #0a0c10;
    --surface: #12161e;
    --surface-raised: #1a202c;
    --line: rgba(255, 255, 255, 0.09);
    --text: #edf1f7;
    --muted: #939eb0;
    --accent: #1d6fd8;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans TC", sans-serif;
    font-variant-numeric: tabular-nums;
    background: radial-gradient(circle at 50% 12%, #171e2b 0%, var(--bg) 68%);
    color: var(--text);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 20px 16px 28px;
    gap: 20px;
  }}

  .topbar {{
    text-align: center;
  }}
  .topbar h1 {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.25;
  }}
  .topbar p {{
    font-size: 13px;
    color: var(--muted);
    margin-top: 4px;
  }}

  /* Realistic Garmin Forerunner 570 anodized aluminum housing */
  .watch-stage {{
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 6px 0;
  }}
  .fr570-case {{
    position: relative;
    padding: 18px;
    border-radius: 50%;
    background: conic-gradient(
      from 215deg,
      #1b1f26 0deg,
      #3d4450 55deg,
      #1d2128 130deg,
      #101318 220deg,
      #2e343e 305deg,
      #1b1f26 360deg
    );
    box-shadow:
      0 28px 64px rgba(0, 0, 0, 0.78),
      0 4px 14px rgba(0, 0, 0, 0.55),
      inset 0 1.5px 2px rgba(255, 255, 255, 0.24),
      inset 0 -2px 5px rgba(0, 0, 0, 0.75);
  }}
  .fr570-bezel {{
    position: relative;
    padding: 9px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 25%, #16191f 0%, #060709 65%);
    box-shadow:
      inset 0 0 0 1.5px rgba(255, 255, 255, 0.08),
      inset 0 3px 10px rgba(0, 0, 0, 0.9);
  }}
  .screen-wrap {{
    position: relative;
    border-radius: 50%;
    overflow: hidden;
    background: #000;
    line-height: 0;
  }}
  /* Delicate curved Gorilla Glass rim specular reflection */
  .screen-wrap::after {{
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 50%;
    pointer-events: none;
    background: radial-gradient(
      115% 95% at 24% 14%,
      rgba(255, 255, 255, 0.07) 0%,
      rgba(255, 255, 255, 0.015) 36%,
      rgba(255, 255, 255, 0) 60%
    );
    box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.07);
  }}
  canvas {{
    display: block;
    border-radius: 50%;
    max-width: 76vw;
    max-height: 76vw;
  }}

  /* Garmin 5-button tactile pushers */
  .pusher {{
    position: absolute;
    width: 7px;
    height: 30px;
    background: linear-gradient(90deg, #474f5c, #1e232b);
    border-radius: 3px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.65);
  }}
  .pusher.tl {{ left: -5px; top: 25%; transform: rotate(-28deg); }}
  .pusher.ml {{ left: -7px; top: 46%; }}
  .pusher.bl {{ left: -5px; top: 67%; transform: rotate(28deg); }}
  .pusher.tr {{
    right: -5px;
    top: 27%;
    transform: rotate(28deg);
    background: linear-gradient(90deg, #2a83f2, #154e98);
  }}
  .pusher.br {{ right: -5px; top: 66%; transform: rotate(-28deg); }}

  /* Clean workbench control rail (segmented controls + toggle switches) */
  .workbench {{
    width: 100%;
    max-width: 520px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    padding-top: 14px;
    border-top: 1px solid var(--line);
  }}

  .seg-row {{
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
  }}

  .segmented {{
    display: inline-flex;
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 3px;
    gap: 2px;
  }}
  .segmented.editions {{
    flex: 1 1 320px;
  }}
  .segmented label {{
    flex: 1;
    position: relative;
    cursor: pointer;
    text-align: center;
  }}
  .segmented input {{
    position: absolute;
    opacity: 0;
    pointer-events: none;
  }}
  .segmented span {{
    display: block;
    padding: 7px 10px;
    border-radius: 7px;
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    white-space: nowrap;
    transition: background-color 180ms var(--ease), color 180ms var(--ease);
  }}
  .segmented input:checked + span {{
    background: var(--accent);
    color: #fff;
  }}
  .segmented label:hover span {{
    color: var(--text);
  }}

  .switches {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px 18px;
  }}
  .switch-item {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 13px;
    color: var(--text);
    cursor: pointer;
    user-select: none;
    padding: 4px 0;
  }}
  .switch-item input {{
    appearance: none;
    -webkit-appearance: none;
    width: 38px;
    height: 22px;
    border-radius: 999px;
    background: var(--surface-raised);
    border: 1px solid var(--line);
    position: relative;
    cursor: pointer;
    flex-shrink: 0;
    transition: background-color 180ms var(--ease), border-color 180ms var(--ease);
  }}
  .switch-item input::after {{
    content: "";
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #d5dce6;
    transition: transform 180ms var(--ease), background-color 180ms var(--ease);
  }}
  .switch-item input:checked {{
    background: var(--accent);
    border-color: rgba(255, 255, 255, 0.22);
  }}
  .switch-item input:checked::after {{
    transform: translateX(16px);
    background: #fff;
  }}

  @media (max-width: 440px) {{
    .switches {{ grid-template-columns: 1fr; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::after {{ transition: none !important; }}
  }}
</style>
</head>
<body>
  <header class="topbar">
    <h1>Casio F-91W · Garmin Forerunner 570</h1>
    <p id="meta">47mm (454×454 AMOLED) · 1:1 Monkey C 實物光學預覽</p>
  </header>

  <main class="watch-stage">
    <div class="fr570-case">
      <div class="pusher tl"></div>
      <div class="pusher ml"></div>
      <div class="pusher bl"></div>
      <div class="pusher tr"></div>
      <div class="pusher br"></div>
      <div class="fr570-bezel">
        <div class="screen-wrap">
          <canvas id="watch" width="454" height="454" style="width:340px;height:340px;"></canvas>
        </div>
      </div>
    </div>
  </main>

  <section class="workbench" aria-label="Watch face controls">
    <div class="seg-row">
      <div class="segmented editions" role="radiogroup" aria-label="Edition">
        <label><input type="radio" name="theme" value="0" checked><span>經典藍</span></label>
        <label><input type="radio" name="theme" value="1"><span>經典金</span></label>
        <label><input type="radio" name="theme" value="2"><span>經典綠</span></label>
        <label><input type="radio" name="theme" value="3"><span>LED 背光</span></label>
      </div>
      <div class="segmented" role="radiogroup" aria-label="Watch size">
        <label><input type="radio" name="size" value="454" checked><span>47mm</span></label>
        <label><input type="radio" name="size" value="390"><span>42mm</span></label>
      </div>
    </div>

    <div class="switches">
      <label class="switch-item">
        <span>步數 / 天氣 / 心率</span>
        <input type="checkbox" id="swStats" checked>
      </label>
      <label class="switch-item">
        <span>LCD 暗格殘影</span>
        <input type="checkbox" id="swGhost" checked>
      </label>
      <label class="switch-item">
        <span>AOD 休眠模式</span>
        <input type="checkbox" id="swAod">
      </label>
      <label class="switch-item">
        <span>24 小時制</span>
        <input type="checkbox" id="sw24h" checked>
      </label>
    </div>
  </section>

<script>
const FACEPLATES = {{
  0: "{classic_454}",
  1: "{gold_454}",
  2: "{green_454}",
}};

const images = {{}};
let loadedCount = 0;
for (const [k, src] of Object.entries(FACEPLATES)) {{
  const img = new Image();
  img.onload = () => {{ loadedCount++; if (loadedCount === 3) draw(); }};
  img.src = src;
  images[k] = img;
}}

const state = {{
  theme: 0,
  size: 454,
  aod: false,
  ghost: true,
  stats: true,
  is24h: true,
  fixedTime: null,
}};

const params = new URLSearchParams(location.search);
if (params.has("theme")) state.theme = parseInt(params.get("theme"), 10) || 0;
if (params.has("aod")) state.aod = params.get("aod") === "1";
if (params.has("stats")) state.stats = params.get("stats") === "1";
if (params.has("time")) {{
  const parts = params.get("time").split(":").map(Number);
  state.fixedTime = {{ h: parts[0] || 10, m: parts[1] || 58, s: parts[2] || 50, dow: 1, day: 30 }};
}}

const LCD_X = 0.148, LCD_Y = 0.342, LCD_W = 0.704, LCD_H = 0.348;
const DIGIT_MASKS = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x27, 0x7F, 0x6F];

const CHAR_S = (1<<0)|(1<<5)|(1<<6)|(1<<7)|(1<<2)|(1<<3);
const CHAR_U = (1<<5)|(1<<4)|(1<<3)|(1<<2)|(1<<1);
const CHAR_M = (1<<5)|(1<<4)|(1<<8)|(1<<10)|(1<<1)|(1<<2);
const CHAR_O = (1<<0)|(1<<1)|(1<<2)|(1<<3)|(1<<4)|(1<<5);
const CHAR_T = (1<<0)|(1<<9)|(1<<12);
const CHAR_W = (1<<5)|(1<<4)|(1<<11)|(1<<13)|(1<<1)|(1<<2);
const CHAR_E = (1<<0)|(1<<5)|(1<<4)|(1<<3)|(1<<6)|(1<<7);
const CHAR_H = (1<<5)|(1<<4)|(1<<1)|(1<<2)|(1<<6)|(1<<7);
const CHAR_F = (1<<0)|(1<<5)|(1<<4)|(1<<6)|(1<<7);
const CHAR_R = (1<<0)|(1<<5)|(1<<4)|(1<<1)|(1<<6)|(1<<7)|(1<<13);
const CHAR_A = (1<<0)|(1<<1)|(1<<2)|(1<<4)|(1<<5)|(1<<6)|(1<<7);
const DOW_MAP = [
  [CHAR_S, CHAR_U], [CHAR_M, CHAR_O], [CHAR_T, CHAR_U], [CHAR_W, CHAR_E],
  [CHAR_T, CHAR_H], [CHAR_F, CHAR_R], [CHAR_S, CHAR_A],
];

const canvas = document.getElementById("watch");
const ctx = canvas.getContext("2d");

function fillPoly(pts) {{
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.closePath();
  ctx.fill();
}}

function drawSevenSegMask(mask, x, y, w, h, thickRatio) {{
  const t = w * thickRatio;
  const g = Math.max(1.0, t * 0.16);
  const midY = y + h * 0.5;
  const ht = t * 0.5;
  if (mask & 0x01) fillPoly([[x+g,y],[x+w-g,y],[x+w-t-g,y+t],[x+t+g,y+t]]);
  if (mask & 0x02) fillPoly([[x+w,y+g],[x+w,midY-g],[x+w-ht,midY-g],[x+w-t,midY-ht-g],[x+w-t,y+t+g]]);
  if (mask & 0x04) fillPoly([[x+w-ht,midY+g],[x+w,midY+g],[x+w,y+h-g],[x+w-t,y+h-t-g],[x+w-t,midY+ht+g]]);
  if (mask & 0x08) fillPoly([[x+t+g,y+h-t],[x+w-t-g,y+h-t],[x+w-g,y+h],[x+g,y+h]]);
  if (mask & 0x10) fillPoly([[x,midY+g],[x+ht,midY+g],[x+t,midY+ht+g],[x+t,y+h-t-g],[x,y+h-g]]);
  if (mask & 0x20) fillPoly([[x,y+g],[x+t,y+t+g],[x+t,midY-ht-g],[x+ht,midY-g],[x,midY-g]]);
  if (mask & 0x40) fillPoly([
    [x+g+ht*0.6,midY],[x+t+g*0.4,midY-ht],[x+w-t-g*0.4,midY-ht],
    [x+w-g-ht*0.6,midY],[x+w-t-g*0.4,midY+ht],[x+t+g*0.4,midY+ht]
  ]);
}}

function drawDigit(digit, x, y, w, h, thickRatio, ink, ghost, shadow, showGhost) {{
  const mask = (digit >= 0 && digit <= 9) ? DIGIT_MASKS[digit] : 0;
  if (showGhost) {{
    ctx.fillStyle = ghost;
    drawSevenSegMask(0x7F & ~mask, x, y, w, h, thickRatio);
  }}
  if (!mask) return;
  if (shadow) {{
    const sh = Math.max(1.0, w * 0.045);
    ctx.fillStyle = shadow;
    drawSevenSegMask(mask, x + sh, y + sh, w, h, thickRatio);
  }}
  ctx.fillStyle = ink;
  drawSevenSegMask(mask, x, y, w, h, thickRatio);
}}

function drawLine(x1, y1, x2, y2) {{
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
}}

function drawFourteenSegStrokes(mask, x, y, w, h, pen) {{
  const p = pen * 0.5;
  const x0 = x + p, x1 = x + w - p, xm = x + w * 0.5;
  const y0 = y + p, y1 = y + h - p, ym = y + h * 0.5;
  const g = p * 0.7;
  if (mask & (1<<0)) drawLine(x0+g, y0, x1-g, y0);
  if (mask & (1<<1)) drawLine(x1, y0+g, x1, ym-g);
  if (mask & (1<<2)) drawLine(x1, ym+g, x1, y1-g);
  if (mask & (1<<3)) drawLine(x0+g, y1, x1-g, y1);
  if (mask & (1<<4)) drawLine(x0, ym+g, x0, y1-g);
  if (mask & (1<<5)) drawLine(x0, y0+g, x0, ym-g);
  if (mask & (1<<6)) drawLine(x0+g, ym, xm-g*0.5, ym);
  if (mask & (1<<7)) drawLine(xm+g*0.5, ym, x1-g, ym);
  if (mask & (1<<8)) drawLine(x0+g, y0+g, xm-g*0.5, ym-g);
  if (mask & (1<<9)) drawLine(xm, y0+g, xm, ym-g);
  if (mask & (1<<10)) drawLine(x1-g, y0+g, xm+g*0.5, ym-g);
  if (mask & (1<<11)) drawLine(x0+g, y1-g, xm-g*0.5, ym+g);
  if (mask & (1<<12)) drawLine(xm, ym+g, xm, y1-g);
  if (mask & (1<<13)) drawLine(x1-g, y1-g, xm+g*0.5, ym+g);
}}

function drawFourteenSegChar(mask, x, y, w, h, ink, ghost, shadow, showGhost) {{
  const pen = Math.max(2, Math.floor(w * 0.16));
  ctx.lineWidth = pen;
  ctx.lineCap = "butt";
  if (showGhost) {{
    ctx.strokeStyle = ghost;
    drawFourteenSegStrokes(0x3FFF & ~mask, x, y, w, h, pen);
  }}
  if (shadow) {{
    ctx.strokeStyle = shadow;
    drawFourteenSegStrokes(mask, x + 1, y + 1, w, h, pen);
  }}
  ctx.strokeStyle = ink;
  drawFourteenSegStrokes(mask, x, y, w, h, pen);
}}

function drawColon(cx, y, h, dotSize, ink, shadow) {{
  const topY = y + h * 0.27 - dotSize * 0.5;
  const botY = y + h * 0.70 - dotSize * 0.5;
  const dx = cx - dotSize * 0.5;
  if (shadow) {{
    ctx.fillStyle = shadow;
    ctx.fillRect(dx + 1.5, topY + 1.5, dotSize, dotSize);
    ctx.fillRect(dx + 1.5, botY + 1.5, dotSize, dotSize);
  }}
  ctx.fillStyle = ink;
  ctx.fillRect(dx, topY, dotSize, dotSize);
  ctx.fillRect(dx, botY, dotSize, dotSize);
}}

function drawAlarmAndChime(x, y, size, ink) {{
  ctx.fillStyle = ink;
  const barW = Math.max(1.5, size * 0.10);
  const barGap = barW * 1.45;
  const heights = [0.45, 0.72, 1.0, 0.72, 0.45];
  const cy = y + size * 0.5;
  for (let i = 0; i < 5; i++) {{
    const bh = size * heights[i];
    ctx.fillRect(x + i * barGap, cy - bh * 0.5, barW, bh);
  }}
  const bx = x + 5.6 * barGap + size * 0.25;
  const bw = size * 0.78, bh2 = size * 0.85, by = y + size * 0.08;
  fillPoly([
    [bx+bw*0.32, by+bh2*0.15],[bx+bw*0.68, by+bh2*0.15],
    [bx+bw*0.82, by+bh2*0.68],[bx+bw, by+bh2*0.82],
    [bx, by+bh2*0.82],[bx+bw*0.18, by+bh2*0.68]
  ]);
  ctx.fillRect(bx+bw*0.42, by, bw*0.16, bh2*0.18);
  ctx.fillRect(bx+bw*0.40, by+bh2*0.86, bw*0.20, bh2*0.16);
}}

function drawModeBadge(label, x, y, h, ink) {{
  ctx.strokeStyle = ink;
  ctx.lineWidth = Math.max(2, Math.floor(h * 0.16));
  const cw = h * 0.58, gap = h * 0.22;
  const m2 = (ox) => {{ const ym = y+h*0.5; drawLine(ox,y,ox+cw,y); drawLine(ox+cw,y,ox+cw,ym); drawLine(ox,ym,ox+cw,ym); drawLine(ox,ym,ox,y+h); drawLine(ox,y+h,ox+cw,y+h); }};
  const m4 = (ox) => {{ const ym = y+h*0.52; drawLine(ox,y,ox,ym); drawLine(ox,ym,ox+cw,ym); drawLine(ox+cw,y,ox+cw,y+h); }};
  const mH = (ox) => {{ const ym = y+h*0.5; drawLine(ox,y,ox,y+h); drawLine(ox+cw,y,ox+cw,y+h); drawLine(ox,ym,ox+cw,ym); }};
  const mP = (ox) => {{ const ym = y+h*0.52; drawLine(ox,y,ox,y+h); drawLine(ox,y,ox+cw,y); drawLine(ox+cw,y,ox+cw,ym); drawLine(ox,ym,ox+cw,ym); }};
  const mM = (ox) => {{ const w2 = cw*1.15; drawLine(ox,y+h,ox,y); drawLine(ox,y,ox+w2*0.5,y+h*0.55); drawLine(ox+w2*0.5,y+h*0.55,ox+w2,y); drawLine(ox+w2,y,ox+w2,y+h); }};
  if (label === "24H") {{ m2(x); m4(x+cw+gap); mH(x+2*(cw+gap)); }}
  else if (label === "PM") {{ mP(x); mM(x+cw+gap); }}
}}

function roundRect(x, y, w, h, r) {{
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.fill();
}}

function draw() {{
  const w = canvas.width, h = canvas.height;
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, w, h);

  const d = new Date();
  const hour = state.fixedTime ? state.fixedTime.h : d.getHours();
  const min = state.fixedTime ? state.fixedTime.m : d.getMinutes();
  const sec = state.fixedTime ? state.fixedTime.s : d.getSeconds();
  const dow = state.fixedTime ? state.fixedTime.dow : d.getDay();
  const day = state.fixedTime ? state.fixedTime.day : d.getDate();

  let displayHour = hour;
  const isPm = hour >= 12;
  if (!state.is24h) {{
    displayHour = hour % 12;
    if (displayHour === 0) displayHour = 12;
  }}

  if (state.aod) {{
    const col = "#489A58";
    const digitW = w * 0.115, digitH = h * 0.195, gap = w * 0.024, colonW = w * 0.048;
    const totalW = digitW * 4 + gap * 2 + colonW;
    let x = (w - totalW) * 0.5;
    const y = (h - digitH) * 0.5;
    const hT = displayHour >= 10 ? Math.floor(displayHour / 10) : (state.is24h ? 0 : -1);
    drawDigit(hT, x, y, digitW, digitH, 0.11, col, col, null, false); x += digitW + gap;
    drawDigit(displayHour % 10, x, y, digitW, digitH, 0.11, col, col, null, false); x += digitW;
    drawColon(x + colonW * 0.5, y, digitH, digitW * 0.14, col, null); x += colonW;
    drawDigit(Math.floor(min / 10), x, y, digitW, digitH, 0.11, col, col, null, false); x += digitW + gap;
    drawDigit(min % 10, x, y, digitW, digitH, 0.11, col, col, null, false);
    return;
  }}

  const bmpTheme = state.theme === 3 ? 0 : state.theme;
  if (images[bmpTheme]) ctx.drawImage(images[bmpTheme], 0, 0, w, h);

  const lx = w * LCD_X, ly = h * LCD_Y, lw = w * LCD_W, lh = h * LCD_H;

  let ink = "#131712", ghost = "#A1AB94", shadow = "#919B84";
  if (state.theme === 1) {{ ink = "#161510"; ghost = "#B0AB8C"; shadow = "#9F9A7C"; }}
  else if (state.theme === 2) {{ ink = "#121712"; ghost = "#9DA992"; shadow = "#8D9982"; }}
  else if (state.theme === 3) {{
    ink = "#09200E"; ghost = "#3AC258"; shadow = "#2EA649";
    const r = lw * 0.017;
    const cols = ["#3EC95C", "#48D466", "#54DF72", "#62E97E", "#72F28C", "#84FA9B"];
    const wids = [1.00, 0.78, 0.58, 0.40, 0.25, 0.13];
    for (let i = 0; i < cols.length; i++) {{
      ctx.fillStyle = cols[i];
      roundRect(lx, ly, lw * wids[i], lh, r);
    }}
  }}

  const padX = lw * 0.048, padY = lh * 0.075;
  const innerX = lx + padX, innerY = ly + padY;
  const innerW = lw - padX * 2, innerH = lh - padY * 2;

  const topRowH = innerH * 0.30, topRowY = innerY;
  drawAlarmAndChime(innerX, topRowY + topRowH * 0.02, topRowH * 0.44, ink);
  if (state.is24h) drawModeBadge("24H", innerX, topRowY + topRowH * 0.56, topRowH * 0.38, ink);
  else if (isPm) drawModeBadge("PM", innerX, topRowY + topRowH * 0.56, topRowH * 0.38, ink);

  if (state.stats) {{
    const stepDigits = [8, 4, 2, 0];
    const count = stepDigits.length;
    const dW = innerW * 0.036, dH = topRowH * 0.62, dGap = innerW * 0.011;
    const totalW = count * dW + (count - 1) * dGap;
    const zoneLeft = innerX + innerW * 0.175, zoneW = innerW * 0.260;
    const startX = zoneLeft + (zoneW - totalW) * 0.5;
    const startY = topRowY + topRowH * 0.30;
    for (let i = 0; i < count; i++) {{
      drawDigit(stepDigits[i], startX + i * (dW + dGap), startY, dW, dH, 0.22, ink, ink, shadow, false);
    }}
  }}

  const [c1, c2] = DOW_MAP[dow];
  const wdW = state.stats ? innerW * 0.084 : innerW * 0.088;
  const wdH = topRowH * 0.92, wdGap = innerW * 0.020;
  const wdX = state.stats ? innerX + innerW * 0.465 : innerX + innerW * 0.40;
  drawFourteenSegChar(c1, wdX, topRowY + topRowH * 0.04, wdW, wdH, ink, ghost, shadow, state.ghost);
  drawFourteenSegChar(c2, wdX + wdW + wdGap, topRowY + topRowH * 0.04, wdW, wdH, ink, ghost, shadow, state.ghost);

  const dtW = innerW * 0.088, dtH = topRowH * 0.96, dtGap = innerW * 0.022;
  const dtOnesX = innerX + innerW - dtW;
  const dtTensX = dtOnesX - dtGap - dtW;
  drawDigit(day >= 10 ? Math.floor(day / 10) : -1, dtTensX, topRowY, dtW, dtH, 0.21, ink, ghost, shadow, state.ghost);
  drawDigit(day % 10, dtOnesX, topRowY, dtW, dtH, 0.21, ink, ghost, shadow, state.ghost);

  const mainY = innerY + innerH * 0.37, mainH = innerH * 0.62;
  const bigW = innerW * 0.146, digitGap = innerW * 0.028, colonW = innerW * 0.056;
  const secW = innerW * 0.100, secH = mainH * 0.67, secGap = innerW * 0.020, secOff = innerW * 0.036;

  let curX = innerX;
  const hT = displayHour >= 10 ? Math.floor(displayHour / 10) : (state.is24h ? 0 : -1);
  drawDigit(hT, curX, mainY, bigW, mainH, 0.22, ink, ghost, shadow, state.ghost); curX += bigW + digitGap;
  drawDigit(displayHour % 10, curX, mainY, bigW, mainH, 0.22, ink, ghost, shadow, state.ghost); curX += bigW;
  drawColon(curX + colonW * 0.5, mainY, mainH, bigW * 0.22, ink, shadow); curX += colonW;
  drawDigit(Math.floor(min / 10), curX, mainY, bigW, mainH, 0.22, ink, ghost, shadow, state.ghost); curX += bigW + digitGap;
  drawDigit(min % 10, curX, mainY, bigW, mainH, 0.22, ink, ghost, shadow, state.ghost); curX += bigW + secOff;

  const secY = mainY + mainH - secH;
  drawDigit(Math.floor(sec / 10), curX, secY, secW, secH, 0.22, ink, ghost, shadow, state.ghost);
  drawDigit(sec % 10, curX + secW + secGap, secY, secW, secH, 0.22, ink, ghost, shadow, state.ghost);

  if (state.stats) {{
    ctx.fillStyle = "#6E7680";
    ctx.font = `600 ${{Math.round(w * 0.034)}}px -apple-system, sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("SUN 24°", w * 0.5, h * 0.078);
    ctx.fillText("HR 64  ·  BAT 86%", w * 0.5, h * 0.922);
  }}
}}

// Wire segmented radios & toggle switches
document.querySelectorAll('input[name="theme"]').forEach(el => {{
  el.addEventListener("change", () => {{
    state.theme = parseInt(el.value, 10);
    state.aod = false;
    document.getElementById("swAod").checked = false;
    draw();
  }});
}});

document.querySelectorAll('input[name="size"]').forEach(el => {{
  el.addEventListener("change", () => {{
    state.size = parseInt(el.value, 10);
    canvas.width = state.size;
    canvas.height = state.size;
    canvas.style.width = state.size === 454 ? "340px" : "296px";
    canvas.style.height = state.size === 454 ? "340px" : "296px";
    document.getElementById("meta").textContent =
      `${{state.size === 454 ? "47mm (454×454" : "42mm (390×390"}} AMOLED) · 1:1 Monkey C 實物光學預覽`;
    draw();
  }});
}});

document.getElementById("swStats").addEventListener("change", (e) => {{ state.stats = e.target.checked; draw(); }});
document.getElementById("swGhost").addEventListener("change", (e) => {{ state.ghost = e.target.checked; draw(); }});
document.getElementById("swAod").addEventListener("change", (e) => {{ state.aod = e.target.checked; draw(); }});
document.getElementById("sw24h").addEventListener("change", (e) => {{ state.is24h = e.target.checked; draw(); }});

if (!state.fixedTime) {{
  setInterval(draw, 250);
}}
</script>
</body>
</html>
'''


def render_static_showcase(preview_html: Path, out_png: Path):
    """Render 4 watch variants into a clean horizontal showcase PNG for README."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    shots = [
        ("classic", "theme=0&time=10:58:50"),
        ("backlight", "theme=3&time=10:58:50"),
        ("gold", "theme=1&time=10:58:50"),
        ("aod", "theme=0&aod=1&time=10:58:50"),
    ]
    tiles = []
    for name, query in shots:
        tmp = out_png.parent / f"_tile_{name}.png"
        cmd = [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--window-size=480,620",
            f"--screenshot={tmp}",
            f"file://{preview_html}?{query}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        img = Image.open(tmp).convert("RGB")
        tile = img.crop((20, 74, 460, 514))
        tiles.append(tile)
        tmp.unlink()

    banner = Image.new("RGB", (440 * 4, 440), (10, 12, 16))
    for i, t in enumerate(tiles):
        banner.paste(t, (i * 440, 0))
    banner.save(out_png, format="PNG", optimize=True)
    print(f"Generated {out_png.relative_to(REPO_ROOT)} ({banner.size[0]}x{banner.size[1]})")


def main():
    preview_path = REPO_ROOT / "preview" / "index.html"
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    preview_path.write_text(build_interactive_html(), encoding="utf-8")
    print(f"Generated {preview_path.relative_to(REPO_ROOT)}")

    render_static_showcase(preview_path, REPO_ROOT / "docs" / "preview.png")


if __name__ == "__main__":
    main()
