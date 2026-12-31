#!/usr/bin/env python3
"""
Generate pixel-accurate Casio F-91W faceplate bitmaps and launcher icon
for Garmin Forerunner 570 (42mm: 390x390, 47mm: 454x454).

Uses headless Chromium to render crisp vector SVG artwork at exact native
resolutions so every pinstripe, Casio wordmark, WR badge, and recessed LCD
bevel looks indistinguishable from a real Casio F-91W.
"""

import os
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent

# Shared normalized LCD geometry (must match source/F91WLayout.mc)
LCD_X = 0.148
LCD_Y = 0.342
LCD_W = 0.704
LCD_H = 0.348

THEMES = {
    "classic": {
        "outer_line": "#2274D8",      # Classic F-91W-1 royal blue
        "inner_line": "#2274D8",
        "accent_gold": "#E6BE35",     # ALARM CHRONOGRAPH gold
        "accent_red": "#DF2424",      # WR badge red
        "arrow_color": "#3892F3",
        "lcd_top": "#B5C0AA",         # Classic warm greenish-grey TN LCD
        "lcd_bot": "#A3AE98",
        "label_white": "#F2F4F6",
    },
    "gold": {
        "outer_line": "#D8AD34",      # Classic F-91WG-9 gold trim
        "inner_line": "#C79B2A",
        "accent_gold": "#F0CC55",
        "accent_red": "#DF2424",
        "arrow_color": "#E3BA40",
        "lcd_top": "#C2BE9E",         # Slightly warmer gold-tinted LCD
        "lcd_bot": "#B0AC8B",
        "label_white": "#F5E9C8",
    },
    "green": {
        "outer_line": "#2DA85B",      # Classic F-91W-3 green trim
        "inner_line": "#27914E",
        "accent_gold": "#E6BE35",
        "accent_red": "#DF2424",
        "arrow_color": "#3BC46D",
        "lcd_top": "#B2C0A8",
        "lcd_bot": "#A0AE96",
        "label_white": "#F2F4F6",
    },
}


def octagon_points(cx, cy, hw, hh, chamfer):
    """Return SVG polygon points string for a chamfered octagon."""
    pts = [
        (cx - hw + chamfer, cy - hh),
        (cx + hw - chamfer, cy - hh),
        (cx + hw, cy - hh + chamfer),
        (cx + hw, cy + hh - chamfer),
        (cx + hw - chamfer, cy + hh),
        (cx - hw + chamfer, cy + hh),
        (cx - hw, cy + hh - chamfer),
        (cx - hw, cy - hh + chamfer),
    ]
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def build_faceplate_svg(size: int, theme_key: str) -> str:
    t = THEMES[theme_key]
    s = float(size)
    cx = s / 2.0
    cy = s / 2.0

    # Octagonal crystal faceplate dimensions (fits comfortably inside circular AMOLED)
    hw = s * 0.422
    hh = s * 0.346
    ch = s * 0.112

    outer_case_pts = octagon_points(cx, cy, hw + s * 0.008, hh + s * 0.008, ch + s * 0.004)
    face_pts = octagon_points(cx, cy, hw, hh, ch)
    blue_frame_pts = octagon_points(cx, cy, hw - s * 0.016, hh - s * 0.016, ch - s * 0.007)

    # LCD window coordinates
    lx = s * LCD_X
    ly = s * LCD_Y
    lw = s * LCD_W
    lh = s * LCD_H
    lr = s * 0.012

    # Inner decorative hairline around LCD + header/footer dividers
    top_bar_y = ly - s * 0.078
    bot_bar_y = ly + lh + s * 0.022

    # Scaled font sizes
    casio_fs = s * 0.046
    model_fs = s * 0.031
    chrono_fs = s * 0.0225
    btn_fs = s * 0.020
    wr_text_fs = s * 0.023
    wr_badge_fs = s * 0.0235

    # Horizontal positions (cleanly inset from octagonal chamfered blue border)
    left_edge = cx - hw + s * 0.042
    right_edge = cx + hw - s * 0.042
    top_left_x = cx - hw + ch + s * 0.006
    top_right_x = cx + hw - ch - s * 0.006
    top_text_y = cy - hh + s * 0.072
    sub_top_y = ly - s * 0.024
    sub_bot_y = ly + lh + s * 0.040
    wr_row_y = cy + hh - s * 0.045

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <defs>
    <linearGradient id="faceGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#171A1E"/>
      <stop offset="45%" stop-color="#0E1013"/>
      <stop offset="100%" stop-color="#0A0C0E"/>
    </linearGradient>
    <linearGradient id="bezelRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#363B42"/>
      <stop offset="50%" stop-color="#1B1E22"/>
      <stop offset="100%" stop-color="#282C32"/>
    </linearGradient>
    <linearGradient id="lcdBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['lcd_top']}"/>
      <stop offset="100%" stop-color="{t['lcd_bot']}"/>
    </linearGradient>
    <linearGradient id="lcdTopShadow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="lcdLeftShadow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="crystalSheen" x1="0" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.045"/>
      <stop offset="40%" stop-color="#FFFFFF" stop-opacity="0.0"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.015"/>
    </linearGradient>
    <clipPath id="lcdClip">
      <rect x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{lh:.2f}" rx="{lr:.2f}" ry="{lr:.2f}"/>
    </clipPath>
    <clipPath id="faceClip">
      <polygon points="{face_pts}"/>
    </clipPath>
  </defs>

  <!-- Pure AMOLED black outer background -->
  <rect width="{size}" height="{size}" fill="#000000"/>

  <!-- Subtle dark resin case bevel -->
  <polygon points="{outer_case_pts}" fill="url(#bezelRim)"/>

  <!-- Main octagonal matte-black acrylic faceplate -->
  <polygon points="{face_pts}" fill="url(#faceGrad)"/>

  <!-- Iconic Casio F-91W outer colored octagonal pinstripe -->
  <polygon points="{blue_frame_pts}" fill="none" stroke="{t['outer_line']}" stroke-width="{s * 0.0052:.2f}" stroke-linejoin="miter"/>

  <!-- Secondary thin inner accent line below CASIO / F-91W -->
  <line x1="{lx + s * 0.004:.2f}" y1="{top_bar_y:.2f}" x2="{lx + lw - s * 0.004:.2f}" y2="{top_bar_y:.2f}"
        stroke="{t['inner_line']}" stroke-width="{s * 0.0032:.2f}" opacity="0.9"/>

  <!-- Top Header: CASIO (left) & F-91W (right) -->
  <text x="{top_left_x:.2f}" y="{top_text_y:.2f}"
        fill="{t['label_white']}"
        font-family="Arial Black, DejaVu Sans, Helvetica, sans-serif"
        font-weight="900"
        font-size="{casio_fs:.2f}"
        letter-spacing="{s * 0.0035:.2f}"
        textLength="{s * 0.215:.2f}" lengthAdjust="spacingAndGlyphs">CASIO</text>

  <text x="{top_right_x:.2f}" y="{top_text_y - s * 0.002:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, Helvetica, sans-serif"
        font-weight="700"
        font-size="{model_fs:.2f}"
        letter-spacing="{s * 0.0012:.2f}"
        text-anchor="end">F-91W</text>

  <!-- Upper Sub-header: ◄ LIGHT   ALARM CHRONOGRAPH -->
  <polygon points="{left_edge:.2f},{sub_top_y - s * 0.007:.2f} {left_edge + s * 0.014:.2f},{sub_top_y - s * 0.014:.2f} {left_edge + s * 0.014:.2f},{sub_top_y:.2f}"
           fill="{t['arrow_color']}"/>
  <text x="{left_edge + s * 0.022:.2f}" y="{sub_top_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{btn_fs:.2f}"
        letter-spacing="{s * 0.001:.2f}">LIGHT</text>

  <text x="{cx + s * 0.055:.2f}" y="{sub_top_y:.2f}"
        fill="{t['accent_gold']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{chrono_fs:.2f}"
        letter-spacing="{s * 0.0018:.2f}"
        text-anchor="middle">ALARM CHRONOGRAPH</text>

  <!-- Recessed LCD Window Outer Bevel & Metallic Rim -->
  <rect x="{lx - s * 0.009:.2f}" y="{ly - s * 0.009:.2f}"
        width="{lw + s * 0.018:.2f}" height="{lh + s * 0.018:.2f}"
        rx="{lr + s * 0.004:.2f}" ry="{lr + s * 0.004:.2f}"
        fill="none" stroke="{t['accent_gold']}" stroke-width="{s * 0.0032:.2f}" opacity="0.92"/>
  <rect x="{lx - s * 0.0035:.2f}" y="{ly - s * 0.0035:.2f}"
        width="{lw + s * 0.007:.2f}" height="{lh + s * 0.007:.2f}"
        rx="{lr + s * 0.001:.2f}" ry="{lr + s * 0.001:.2f}"
        fill="#232825" stroke="#5A615E" stroke-width="{s * 0.0022:.2f}"/>

  <!-- Reflective Greenish-Grey TN LCD Surface -->
  <rect x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{lh:.2f}"
        rx="{lr:.2f}" ry="{lr:.2f}" fill="url(#lcdBg)"/>

  <!-- Realistic Recessed Inner LCD Shadow (top + left edges) -->
  <g clip-path="url(#lcdClip)">
    <rect x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{s * 0.018:.2f}" fill="url(#lcdTopShadow)"/>
    <rect x="{lx:.2f}" y="{ly:.2f}" width="{s * 0.014:.2f}" height="{lh:.2f}" fill="url(#lcdLeftShadow)"/>
  </g>

  <!-- Lower Sub-header: ◄ MODE    ALARM ON·OFF/24HR ► -->
  <polygon points="{left_edge:.2f},{sub_bot_y - s * 0.007:.2f} {left_edge + s * 0.014:.2f},{sub_bot_y - s * 0.014:.2f} {left_edge + s * 0.014:.2f},{sub_bot_y:.2f}"
           fill="{t['arrow_color']}"/>
  <text x="{left_edge + s * 0.022:.2f}" y="{sub_bot_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{btn_fs:.2f}"
        letter-spacing="{s * 0.001:.2f}">MODE</text>

  <text x="{right_edge - s * 0.022:.2f}" y="{sub_bot_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{btn_fs * 0.92:.2f}"
        letter-spacing="{s * 0.0006:.2f}"
        text-anchor="end">ALARM ON&#xB7;OFF/24HR</text>
  <polygon points="{right_edge:.2f},{sub_bot_y - s * 0.007:.2f} {right_edge - s * 0.014:.2f},{sub_bot_y - s * 0.014:.2f} {right_edge - s * 0.014:.2f},{sub_bot_y:.2f}"
           fill="{t['arrow_color']}"/>

  <!-- Bottom Row: WATER [WR] RESIST -->
  <text x="{cx - s * 0.052:.2f}" y="{wr_row_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{wr_text_fs:.2f}"
        letter-spacing="{s * 0.0022:.2f}"
        text-anchor="end">WATER</text>

  <!-- Iconic Red WR Badge -->
  <rect x="{cx - s * 0.042:.2f}" y="{wr_row_y - s * 0.027:.2f}"
        width="{s * 0.084:.2f}" height="{s * 0.034:.2f}"
        rx="{s * 0.006:.2f}" ry="{s * 0.006:.2f}"
        fill="none" stroke="{t['accent_red']}" stroke-width="{s * 0.0042:.2f}"/>
  <text x="{cx:.2f}" y="{wr_row_y - s * 0.0015:.2f}"
        fill="{t['accent_red']}"
        font-family="Arial Black, DejaVu Sans, sans-serif"
        font-weight="900"
        font-style="italic"
        font-size="{wr_badge_fs:.2f}"
        letter-spacing="{s * 0.001:.2f}"
        text-anchor="middle">WR</text>

  <text x="{cx + s * 0.052:.2f}" y="{wr_row_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{wr_text_fs:.2f}"
        letter-spacing="{s * 0.0022:.2f}"
        text-anchor="start">RESIST</text>

  <!-- Subtle acrylic crystal sheen -->
  <polygon points="{face_pts}" fill="url(#crystalSheen)"/>
</svg>
'''
    return svg


def build_launcher_icon_svg(size: int = 60) -> str:
    s = float(size)
    cx = s / 2.0
    cy = s / 2.0
    pts = octagon_points(cx, cy, s * 0.44, s * 0.38, s * 0.12)
    inner = octagon_points(cx, cy, s * 0.39, s * 0.33, s * 0.10)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <rect width="{size}" height="{size}" fill="#000000"/>
  <polygon points="{pts}" fill="#121418" stroke="#2274D8" stroke-width="2.2"/>
  <polygon points="{inner}" fill="none" stroke="#E6BE35" stroke-width="1"/>
  <rect x="{s*0.18:.1f}" y="{s*0.33:.1f}" width="{s*0.64:.1f}" height="{s*0.34:.1f}" rx="2" fill="#AEB9A3"/>
  <text x="{cx:.1f}" y="{s*0.56:.1f}" fill="#161A16" font-family="monospace" font-weight="900" font-size="{s*0.20:.1f}" text-anchor="middle">91W</text>
</svg>'''


def render_svg_to_png(svg_str: str, out_path: Path, width: int, height: int):
    """Render SVG to PNG via headless Google Chrome at exact pixel dimensions."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "render.html"
        raw_png = Path(tmpdir) / "raw.png"
        html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: #000; }}
svg {{ display: block; width: {width}px; height: {height}px; }}
</style></head>
<body>{svg_str}</body>
</html>"""
        html_path.write_text(html, encoding="utf-8")

        cmd = [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--screenshot={raw_png}",
            f"file://{html_path}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Ensure exact dimensions & optimize PNG for Connect IQ
        img = Image.open(raw_png).convert("RGB")
        if img.size != (width, height):
            img = img.crop((0, 0, width, height))
        img.save(out_path, format="PNG", optimize=True)


def main():
    targets = [
        (454, REPO_ROOT / "resources-round-454x454" / "drawables"),
        (390, REPO_ROOT / "resources-round-390x390" / "drawables"),
        (454, REPO_ROOT / "resources" / "drawables"),
    ]

    for size, out_dir in targets:
        for theme_key in THEMES:
            svg = build_faceplate_svg(size, theme_key)
            out_file = out_dir / f"faceplate_{theme_key}.png"
            render_svg_to_png(svg, out_file, size, size)
            print(f"Generated {out_file.relative_to(REPO_ROOT)} ({size}x{size})")

    launcher_out = REPO_ROOT / "resources" / "drawables" / "launcher_icon.png"
    render_svg_to_png(build_launcher_icon_svg(60), launcher_out, 60, 60)
    print(f"Generated {launcher_out.relative_to(REPO_ROOT)} (60x60)")


if __name__ == "__main__":
    main()
