#!/usr/bin/env python3
"""
Generate photorealistic, pixel-accurate Casio F-91W faceplate bitmaps and
launcher icon for Garmin Forerunner 570 (42mm: 390x390, 47mm: 454x454).

Craft details modeled on a physical Casio F-91W-1 (Module 593):
- Matte black resin case lip with subtle chamfered edge catch-light
- Exact F-91W-1 pinstripe hierarchy: outer royal-blue octagonal border,
  inner white/silver accent framing, and warm gold LCD trim
- Custom geometric wide vector CASIO wordmark & crisp F-91W designation
- Authentic red WR emblem flanked by WATER / RESIST
- Recessed TN LCD reflector with subtle micro-grain, directional metallic
  sheen, and physical multi-layer top/left inner crystal cast shadow
- Delicate diagonal acrylic crystal reflection across the dark faceplate
"""

import random
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent

# Shared normalized LCD geometry (must match source/F91WTheme.mc)
LCD_X = 0.148
LCD_Y = 0.342
LCD_W = 0.704
LCD_H = 0.348

THEMES = {
    "classic": {
        "outer_line": "#1D6FD8",      # Iconic F-91W-1 royal blue
        "inner_line": "#DCE2EA",      # Crisp white/silver inner framing line
        "lcd_trim": "#DFB834",        # Classic warm gold LCD frame
        "accent_gold": "#E6BE36",     # ALARM CHRONOGRAPH gold
        "accent_red": "#E02424",      # WR badge red
        "arrow_color": "#2D85F0",
        "lcd_tl": "#B9C3AC",          # Warm olive-silver reflective TN LCD (top-left lit)
        "lcd_mid": "#AEB8A1",
        "lcd_br": "#9FA992",          # Subtle directional metallic falloff
        "label_white": "#EFF2F6",
    },
    "gold": {
        "outer_line": "#D8AD34",      # Classic F-91WG-9 gold trim
        "inner_line": "#E8D38A",
        "lcd_trim": "#C99A28",
        "accent_gold": "#F0CC55",
        "accent_red": "#E02424",
        "arrow_color": "#E3BA40",
        "lcd_tl": "#C7C2A2",          # Warm gold-tinted reflective LCD
        "lcd_mid": "#BBB695",
        "lcd_br": "#ACA786",
        "label_white": "#F4E8C6",
    },
    "green": {
        "outer_line": "#28A458",      # Classic F-91W-3 green trim
        "inner_line": "#D8E4DC",
        "lcd_trim": "#DFB834",
        "accent_gold": "#E6BE36",
        "accent_red": "#E02424",
        "arrow_color": "#38C26C",
        "lcd_tl": "#B6C3AA",
        "lcd_mid": "#AAB79E",
        "lcd_br": "#9CA990",
        "label_white": "#EFF2F6",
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


def casio_wordmark_svg(x: float, y: float, height: float, color: str) -> str:
    """
    Build a crisp geometric vector CASIO wordmark modeled on Casio's
    real wide squared-off Eurostile/Microgramma-style logotype.
    `y` is the baseline; letters rise upward by `height`.
    """
    # Designed on a 100-tall coordinate grid, scaled to `height`
    sc = height / 100.0
    ty = y - height
    return f'''<g transform="translate({x:.2f},{ty:.2f}) scale({sc:.5f})" fill="{color}">
      <!-- C -->
      <path d="M 16,0 H 78 V 22 H 26 V 78 H 78 V 100 H 16 Q 0,100 0,84 V 16 Q 0,0 16,0 Z"/>
      <!-- A -->
      <path d="M 122,0 H 152 L 194,100 H 166 L 157,78 H 117 L 108,100 H 82 Z M 137,24 L 124,58 H 150 Z"/>
      <!-- S -->
      <path d="M 218,0 H 284 V 21 H 228 V 39 H 272 Q 288,39 288,55 V 84 Q 288,100 272,100 H 204 V 79 H 262 V 60 H 218 Q 202,60 202,44 V 16 Q 202,0 218,0 Z"/>
      <!-- I -->
      <rect x="308" y="0" width="26" height="100"/>
      <!-- O -->
      <path d="M 372,0 H 432 Q 448,0 448,16 V 84 Q 448,100 432,100 H 372 Q 356,100 356,84 V 16 Q 356,0 372,0 Z M 382,22 V 78 H 422 V 22 Z"/>
    </g>'''


def build_faceplate_svg(size: int, theme_key: str) -> str:
    t = THEMES[theme_key]
    s = float(size)
    cx = s / 2.0
    cy = s / 2.0

    # Octagonal crystal faceplate dimensions (fits cleanly inside circular AMOLED)
    hw = s * 0.422
    hh = s * 0.346
    ch = s * 0.112

    outer_lip_pts = octagon_points(cx, cy, hw + s * 0.011, hh + s * 0.011, ch + s * 0.005)
    case_bevel_pts = octagon_points(cx, cy, hw + s * 0.005, hh + s * 0.005, ch + s * 0.0025)
    face_pts = octagon_points(cx, cy, hw, hh, ch)
    blue_frame_pts = octagon_points(cx, cy, hw - s * 0.015, hh - s * 0.015, ch - s * 0.0065)

    # LCD window coordinates
    lx = s * LCD_X
    ly = s * LCD_Y
    lw = s * LCD_W
    lh = s * LCD_H
    lr = s * 0.011

    # Inner framing coordinates (between outer blue frame and LCD)
    top_bar_y = ly - s * 0.077
    bot_bar_y = ly + lh + s * 0.068

    # Scaled font sizes
    casio_h = s * 0.0385
    model_fs = s * 0.0305
    chrono_fs = s * 0.022
    btn_fs = s * 0.0195
    wr_text_fs = s * 0.0225
    wr_badge_fs = s * 0.023

    # Horizontal positions
    left_edge = cx - hw + s * 0.040
    right_edge = cx + hw - s * 0.040
    top_left_x = cx - hw + ch + s * 0.005
    top_right_x = cx + hw - ch - s * 0.005
    top_text_y = cy - hh + s * 0.072
    sub_top_y = ly - s * 0.025
    sub_bot_y = ly + lh + s * 0.039
    wr_row_y = cy + hh - s * 0.043

    casio_svg = casio_wordmark_svg(top_left_x, top_text_y, casio_h, t["label_white"])

    # Delicate diagonal acrylic crystal reflection polygon
    glint_pts = (
        f"{cx - hw:.1f},{cy - hh:.1f} "
        f"{cx + hw * 0.25:.1f},{cy - hh:.1f} "
        f"{cx - hw * 0.55:.1f},{cy + hh:.1f} "
        f"{cx - hw:.1f},{cy + hh:.1f}"
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <defs>
    <!-- Matte-black acrylic dial surface with subtle studio falloff -->
    <linearGradient id="faceGrad" x1="0.1" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="#191C21"/>
      <stop offset="40%" stop-color="#0E1013"/>
      <stop offset="100%" stop-color="#080A0C"/>
    </linearGradient>

    <!-- Matte resin case outer lip -->
    <linearGradient id="resinOuter" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#3E444D"/>
      <stop offset="35%" stop-color="#22262C"/>
      <stop offset="75%" stop-color="#15181C"/>
      <stop offset="100%" stop-color="#2B3037"/>
    </linearGradient>

    <!-- Inner recessed crystal step -->
    <linearGradient id="resinInner" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#090B0D"/>
      <stop offset="100%" stop-color="#1F2329"/>
    </linearGradient>

    <!-- Reflective metallic TN LCD foil (subtle top-left light direction) -->
    <linearGradient id="lcdBg" x1="0.12" y1="0" x2="0.88" y2="1">
      <stop offset="0%" stop-color="{t['lcd_tl']}"/>
      <stop offset="52%" stop-color="{t['lcd_mid']}"/>
      <stop offset="100%" stop-color="{t['lcd_br']}"/>
    </linearGradient>

    <!-- Multi-layer physical recessed LCD cast shadow (top + left edges) -->
    <linearGradient id="lcdTopShadow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0A0E0A" stop-opacity="0.42"/>
      <stop offset="38%" stop-color="#0A0E0A" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0A0E0A" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="lcdLeftShadow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0A0E0A" stop-opacity="0.32"/>
      <stop offset="45%" stop-color="#0A0E0A" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#0A0E0A" stop-opacity="0.0"/>
    </linearGradient>
    <!-- Subtle bottom-right inner bezel bounce highlight -->
    <linearGradient id="lcdBotHighlight" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>
    </linearGradient>

    <!-- Subtle acrylic crystal glass reflection -->
    <linearGradient id="crystalGlint" x1="0" y1="0" x2="1" y2="0.8">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.055"/>
      <stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.015"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>
    </linearGradient>

    <clipPath id="lcdClip">
      <rect x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{lh:.2f}" rx="{lr:.2f}" ry="{lr:.2f}"/>
    </clipPath>
    <clipPath id="faceClip">
      <polygon points="{face_pts}"/>
    </clipPath>
  </defs>

  <!-- Pure AMOLED black outer background (melts seamlessly into FR570 bezel) -->
  <rect width="{size}" height="{size}" fill="#000000"/>

  <!-- Physical resin bezel lip & chamfered step -->
  <polygon points="{outer_lip_pts}" fill="url(#resinOuter)"/>
  <polygon points="{case_bevel_pts}" fill="url(#resinInner)"/>

  <!-- Main octagonal matte-black acrylic faceplate -->
  <polygon points="{face_pts}" fill="url(#faceGrad)"/>

  <!-- Iconic Casio F-91W outer colored octagonal pinstripe -->
  <polygon points="{blue_frame_pts}" fill="none" stroke="{t['outer_line']}" stroke-width="{s * 0.0056:.2f}" stroke-linejoin="miter"/>

  <!-- Crisp inner white/silver horizontal divider below CASIO / F-91W -->
  <line x1="{lx - s * 0.004:.2f}" y1="{top_bar_y:.2f}" x2="{lx + lw + s * 0.004:.2f}" y2="{top_bar_y:.2f}"
        stroke="{t['inner_line']}" stroke-width="{s * 0.0024:.2f}" opacity="0.82"/>

  <!-- Subtle lower inner accent hairline above WATER WR RESIST -->
  <line x1="{lx + s * 0.020:.2f}" y1="{bot_bar_y:.2f}" x2="{lx + lw - s * 0.020:.2f}" y2="{bot_bar_y:.2f}"
        stroke="{t['outer_line']}" stroke-width="{s * 0.0022:.2f}" opacity="0.55"/>

  <!-- Top Header: Authentic Geometric CASIO wordmark (left) & F-91W (right) -->
  {casio_svg}

  <text x="{top_right_x:.2f}" y="{top_text_y - s * 0.001:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, Helvetica, sans-serif"
        font-weight="700"
        font-size="{model_fs:.2f}"
        letter-spacing="{s * 0.0014:.2f}"
        text-anchor="end">F-91W</text>

  <!-- Upper Sub-header: ◄ LIGHT   ALARM CHRONOGRAPH -->
  <polygon points="{left_edge:.2f},{sub_top_y - s * 0.0068:.2f} {left_edge + s * 0.0135:.2f},{sub_top_y - s * 0.0136:.2f} {left_edge + s * 0.0135:.2f},{sub_top_y:.2f}"
           fill="{t['arrow_color']}"/>
  <text x="{left_edge + s * 0.0205:.2f}" y="{sub_top_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{btn_fs:.2f}"
        letter-spacing="{s * 0.0008:.2f}">LIGHT</text>

  <text x="{cx + s * 0.056:.2f}" y="{sub_top_y:.2f}"
        fill="{t['accent_gold']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{chrono_fs:.2f}"
        letter-spacing="{s * 0.0018:.2f}"
        text-anchor="middle">ALARM CHRONOGRAPH</text>

  <!-- Recessed LCD Window Outer Gold Pinstripe & Dark Beveled Aperture -->
  <rect x="{lx - s * 0.010:.2f}" y="{ly - s * 0.010:.2f}"
        width="{lw + s * 0.020:.2f}" height="{lh + s * 0.020:.2f}"
        rx="{lr + s * 0.0045:.2f}" ry="{lr + s * 0.0045:.2f}"
        fill="none" stroke="{t['lcd_trim']}" stroke-width="{s * 0.0034:.2f}" opacity="0.94"/>
  <!-- Physical dark aperture step around the LCD glass -->
  <rect x="{lx - s * 0.0045:.2f}" y="{ly - s * 0.0045:.2f}"
        width="{lw + s * 0.009:.2f}" height="{lh + s * 0.009:.2f}"
        rx="{lr + s * 0.0015:.2f}" ry="{lr + s * 0.0015:.2f}"
        fill="#161A17" stroke="#4D5450" stroke-width="{s * 0.0018:.2f}"/>

  <!-- Reflective Olive-Silver TN LCD Surface -->
  <rect x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{lh:.2f}"
        rx="{lr:.2f}" ry="{lr:.2f}" fill="url(#lcdBg)"/>

  <!-- Deep Physical Recessed LCD Shadows & Bottom Rim Bounce -->
  <g clip-path="url(#lcdClip)">
    <rect x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{s * 0.026:.2f}" fill="url(#lcdTopShadow)"/>
    <rect x="{lx:.2f}" y="{ly:.2f}" width="{s * 0.020:.2f}" height="{lh:.2f}" fill="url(#lcdLeftShadow)"/>
    <rect x="{lx:.2f}" y="{ly + lh - s * 0.009:.2f}" width="{lw:.2f}" height="{s * 0.009:.2f}" fill="url(#lcdBotHighlight)"/>
    <!-- Crisp hairline inner edge -->
    <rect x="{lx + 0.5:.2f}" y="{ly + 0.5:.2f}" width="{lw - 1.0:.2f}" height="{lh - 1.0:.2f}"
          rx="{lr:.2f}" ry="{lr:.2f}" fill="none" stroke="#101410" stroke-opacity="0.35" stroke-width="1"/>
  </g>

  <!-- Lower Sub-header: ◄ MODE    ALARM ON·OFF/24HR ► -->
  <polygon points="{left_edge:.2f},{sub_bot_y - s * 0.0068:.2f} {left_edge + s * 0.0135:.2f},{sub_bot_y - s * 0.0136:.2f} {left_edge + s * 0.0135:.2f},{sub_bot_y:.2f}"
           fill="{t['arrow_color']}"/>
  <text x="{left_edge + s * 0.0205:.2f}" y="{sub_bot_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{btn_fs:.2f}"
        letter-spacing="{s * 0.0008:.2f}">MODE</text>

  <text x="{right_edge - s * 0.0205:.2f}" y="{sub_bot_y:.2f}"
        fill="{t['label_white']}"
        font-family="DejaVu Sans, Arial, sans-serif"
        font-weight="700"
        font-size="{btn_fs * 0.90:.2f}"
        letter-spacing="{s * 0.0005:.2f}"
        text-anchor="end">ALARM ON&#xB7;OFF/24HR</text>
  <polygon points="{right_edge:.2f},{sub_bot_y - s * 0.0068:.2f} {right_edge - s * 0.0135:.2f},{sub_bot_y - s * 0.0136:.2f} {right_edge - s * 0.0135:.2f},{sub_bot_y:.2f}"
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
  <rect x="{cx - s * 0.041:.2f}" y="{wr_row_y - s * 0.0255:.2f}"
        width="{s * 0.082:.2f}" height="{s * 0.032:.2f}"
        rx="{s * 0.0055:.2f}" ry="{s * 0.0055:.2f}"
        fill="none" stroke="{t['accent_red']}" stroke-width="{s * 0.0044:.2f}"/>
  <text x="{cx - s * 0.001:.2f}" y="{wr_row_y - s * 0.001:.2f}"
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

  <!-- Subtle diagonal acrylic crystal reflection (clipped to faceplate) -->
  <g clip-path="url(#faceClip)">
    <polygon points="{glint_pts}" fill="url(#crystalGlint)"/>
  </g>
</svg>
'''
    return svg


def apply_lcd_micrograin(img: Image.Image, size: int) -> Image.Image:
    """
    Add ultra-subtle metallic reflector micro-grain strictly inside the LCD
    window so the reflective TN LCD surface feels physically tangible on AMOLED
    instead of a flat digital fill.
    """
    rng = random.Random(91)  # deterministic for reproducible builds
    px = img.load()
    x0 = int(size * LCD_X) + 3
    y0 = int(size * LCD_Y) + 3
    x1 = int(size * (LCD_X + LCD_W)) - 3
    y1 = int(size * (LCD_Y + LCD_H)) - 3

    for y in range(y0, y1):
        # Very subtle horizontal polarizer micro-banding (+/- 1)
        row_bias = 1 if (y % 3 == 0) else 0
        for x in range(x0, x1):
            r, g, b = px[x, y]
            delta = rng.randint(-2, 2) + row_bias
            px[x, y] = (
                max(0, min(255, r + delta)),
                max(0, min(255, g + delta)),
                max(0, min(255, b + delta)),
            )
    return img


def build_launcher_icon_svg(size: int = 60) -> str:
    s = float(size)
    cx = s / 2.0
    cy = s / 2.0
    pts = octagon_points(cx, cy, s * 0.44, s * 0.38, s * 0.12)
    inner = octagon_points(cx, cy, s * 0.39, s * 0.33, s * 0.10)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <rect width="{size}" height="{size}" fill="#000000"/>
  <polygon points="{pts}" fill="#121418" stroke="#1D6FD8" stroke-width="2.2"/>
  <polygon points="{inner}" fill="none" stroke="#E6BE36" stroke-width="1"/>
  <rect x="{s*0.18:.1f}" y="{s*0.33:.1f}" width="{s*0.64:.1f}" height="{s*0.34:.1f}" rx="2" fill="#AEB8A1"/>
  <text x="{cx:.1f}" y="{s*0.56:.1f}" fill="#141814" font-family="monospace" font-weight="900" font-size="{s*0.20:.1f}" text-anchor="middle">91W</text>
</svg>'''


def render_svg_to_png(svg_str: str, out_path: Path, width: int, height: int, add_grain: bool = False):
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

        img = Image.open(raw_png).convert("RGB")
        if img.size != (width, height):
            img = img.crop((0, 0, width, height))
        if add_grain:
            img = apply_lcd_micrograin(img, width)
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
            render_svg_to_png(svg, out_file, size, size, add_grain=True)
            print(f"Generated {out_file.relative_to(REPO_ROOT)} ({size}x{size})")

    launcher_out = REPO_ROOT / "resources" / "drawables" / "launcher_icon.png"
    render_svg_to_png(build_launcher_icon_svg(60), launcher_out, 60, 60, add_grain=False)
    print(f"Generated {launcher_out.relative_to(REPO_ROOT)} (60x60)")


if __name__ == "__main__":
    main()
