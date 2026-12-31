import Toybox.Graphics;
import Toybox.Lang;

//! Authentic Casio Module 593 LCD vector renderer.
//! Draws chamfered 7-segment digits, 14-segment day-of-week letters,
//! classic Casio alarm/chime/24H/PM indicators, and slim AMOLED AOD digits.
module F91WSegments {

    // 7-segment bitmask: bit 0=A(top), 1=B(top-right), 2=C(bot-right),
    // 3=D(bot), 4=E(bot-left), 5=F(top-left), 6=G(mid)
    const DIGIT_MASKS as Array<Number> = [
        0x3F, // 0: A B C D E F
        0x06, // 1: B C
        0x5B, // 2: A B D E G
        0x4F, // 3: A B C D G
        0x66, // 4: B C F G
        0x6D, // 5: A C D F G
        0x7D, // 6: A C D E F G
        0x27, // 7: A B C F (authentic Casio F-91W hooked 7!)
        0x7F, // 8: A B C D E F G
        0x6F  // 9: A B C D F G
    ];

    // 14-segment bitmask for authentic Casio weekday letters (SU, MO, TU, WE, TH, FR, SA):
    // 0:A(top) 1:B(TR) 2:C(BR) 3:D(bot) 4:E(BL) 5:F(TL)
    // 6:G1(mid-L) 7:G2(mid-R) 8:H(diag-TL) 9:I(vert-top) 10:J(diag-TR)
    // 11:K(diag-BL) 12:L(vert-bot) 13:M(diag-BR)
    const CHAR_S = (1 << 0) | (1 << 5) | (1 << 6) | (1 << 7) | (1 << 2) | (1 << 3);
    const CHAR_U = (1 << 5) | (1 << 4) | (1 << 3) | (1 << 2) | (1 << 1);
    const CHAR_M = (1 << 5) | (1 << 4) | (1 << 8) | (1 << 10) | (1 << 1) | (1 << 2);
    const CHAR_O = (1 << 0) | (1 << 1) | (1 << 2) | (1 << 3) | (1 << 4) | (1 << 5);
    const CHAR_T = (1 << 0) | (1 << 9) | (1 << 12);
    const CHAR_W = (1 << 5) | (1 << 4) | (1 << 11) | (1 << 13) | (1 << 1) | (1 << 2);
    const CHAR_E = (1 << 0) | (1 << 5) | (1 << 4) | (1 << 3) | (1 << 6) | (1 << 7);
    const CHAR_H = (1 << 5) | (1 << 4) | (1 << 1) | (1 << 2) | (1 << 6) | (1 << 7);
    const CHAR_F = (1 << 0) | (1 << 5) | (1 << 4) | (1 << 6) | (1 << 7);
    const CHAR_R = (1 << 0) | (1 << 5) | (1 << 4) | (1 << 1) | (1 << 6) | (1 << 7) | (1 << 13);
    const CHAR_A = (1 << 0) | (1 << 1) | (1 << 2) | (1 << 4) | (1 << 5) | (1 << 6) | (1 << 7);

    //! Draw a single chamfered Casio 7-segment digit inside (x, y, w, h).
    //! If digit < 0, only ghost segments (when enabled) are rendered.
    function drawDigit(
        dc as Dc,
        digit as Number,
        x as Float,
        y as Float,
        w as Float,
        h as Float,
        thickRatio as Float,
        inkColor as Number,
        ghostColor as Number,
        shadowColor as Number,
        showGhost as Boolean
    ) as Void {
        var mask = (digit >= 0 && digit <= 9) ? DIGIT_MASKS[digit] : 0;

        // 1. Faint unlit LCD ghost segments
        if (showGhost) {
            dc.setColor(ghostColor, Graphics.COLOR_TRANSPARENT);
            drawSevenSegMask(dc, 0x7F & ~mask, x, y, w, h, thickRatio);
        }

        if (mask == 0) {
            return;
        }

        // 2. Subtle LCD drop shadow (1.5px down-right, like real TN LCD reflector depth)
        if (shadowColor >= 0) {
            var sh = (w * 0.045f);
            if (sh < 1.0f) {
                sh = 1.0f;
            }
            dc.setColor(shadowColor, Graphics.COLOR_TRANSPARENT);
            drawSevenSegMask(dc, mask, x + sh, y + sh, w, h, thickRatio);
        }

        // 3. Crisp active LCD segments
        dc.setColor(inkColor, Graphics.COLOR_TRANSPARENT);
        drawSevenSegMask(dc, mask, x, y, w, h, thickRatio);
    }

    //! Internal helper to draw all segments enabled in a 7-bit mask.
    function drawSevenSegMask(
        dc as Dc,
        mask as Number,
        x as Float,
        y as Float,
        w as Float,
        h as Float,
        thickRatio as Float
    ) as Void {
        var t = w * thickRatio;
        var g = t * 0.16f; // crisp inter-segment gap
        if (g < 1.0f) {
            g = 1.0f;
        }
        var midY = y + h * 0.5f;
        var ht = t * 0.5f;

        // Segment A (top horizontal)
        if ((mask & 0x01) != 0) {
            dc.fillPolygon([
                [x + g,           y],
                [x + w - g,       y],
                [x + w - t - g,   y + t],
                [x + t + g,       y + t]
            ]);
        }

        // Segment B (top-right vertical)
        if ((mask & 0x02) != 0) {
            dc.fillPolygon([
                [x + w,           y + g],
                [x + w,           midY - g],
                [x + w - ht,      midY - g],
                [x + w - t,       midY - ht - g],
                [x + w - t,       y + t + g]
            ]);
        }

        // Segment C (bottom-right vertical)
        if ((mask & 0x04) != 0) {
            dc.fillPolygon([
                [x + w - ht,      midY + g],
                [x + w,           midY + g],
                [x + w,           y + h - g],
                [x + w - t,       y + h - t - g],
                [x + w - t,       midY + ht + g]
            ]);
        }

        // Segment D (bottom horizontal)
        if ((mask & 0x08) != 0) {
            dc.fillPolygon([
                [x + t + g,       y + h - t],
                [x + w - t - g,   y + h - t],
                [x + w - g,       y + h],
                [x + g,           y + h]
            ]);
        }

        // Segment E (bottom-left vertical)
        if ((mask & 0x10) != 0) {
            dc.fillPolygon([
                [x,               midY + g],
                [x + ht,          midY + g],
                [x + t,           midY + ht + g],
                [x + t,           y + h - t - g],
                [x,               y + h - g]
            ]);
        }

        // Segment F (top-left vertical)
        if ((mask & 0x20) != 0) {
            dc.fillPolygon([
                [x,               y + g],
                [x + t,           y + t + g],
                [x + t,           midY - ht - g],
                [x + ht,          midY - g],
                [x,               midY - g]
            ]);
        }

        // Segment G (middle horizontal hexagonal bar)
        if ((mask & 0x40) != 0) {
            dc.fillPolygon([
                [x + g + ht * 0.6f,     midY],
                [x + t + g * 0.4f,      midY - ht],
                [x + w - t - g * 0.4f,  midY - ht],
                [x + w - g - ht * 0.6f, midY],
                [x + w - t - g * 0.4f,  midY + ht],
                [x + t + g * 0.4f,      midY + ht]
            ]);
        }
    }

    //! Draw the 2-letter Casio day-of-week (dayOfWeek: 1=SU .. 7=SA) using 14-segment LCD strokes.
    function drawWeekday(
        dc as Dc,
        dayOfWeek as Number,
        x as Float,
        y as Float,
        charW as Float,
        charH as Float,
        gap as Float,
        inkColor as Number,
        ghostColor as Number,
        shadowColor as Number,
        showGhost as Boolean
    ) as Void {
        var c1 = CHAR_S;
        var c2 = CHAR_U;

        if (dayOfWeek == 1) {
            c1 = CHAR_S; c2 = CHAR_U; // SU
        } else if (dayOfWeek == 2) {
            c1 = CHAR_M; c2 = CHAR_O; // MO
        } else if (dayOfWeek == 3) {
            c1 = CHAR_T; c2 = CHAR_U; // TU
        } else if (dayOfWeek == 4) {
            c1 = CHAR_W; c2 = CHAR_E; // WE
        } else if (dayOfWeek == 5) {
            c1 = CHAR_T; c2 = CHAR_H; // TH
        } else if (dayOfWeek == 6) {
            c1 = CHAR_F; c2 = CHAR_R; // FR
        } else {
            c1 = CHAR_S; c2 = CHAR_A; // SA
        }

        drawFourteenSegChar(dc, c1, x, y, charW, charH, inkColor, ghostColor, shadowColor, showGhost);
        drawFourteenSegChar(dc, c2, x + charW + gap, y, charW, charH, inkColor, ghostColor, shadowColor, showGhost);
    }

    function drawFourteenSegChar(
        dc as Dc,
        mask as Number,
        x as Float,
        y as Float,
        w as Float,
        h as Float,
        inkColor as Number,
        ghostColor as Number,
        shadowColor as Number,
        showGhost as Boolean
    ) as Void {
        var pen = (w * 0.16f).toNumber();
        if (pen < 2) {
            pen = 2;
        }
        dc.setPenWidth(pen);

        if (showGhost) {
            dc.setColor(ghostColor, Graphics.COLOR_TRANSPARENT);
            drawFourteenSegStrokes(dc, 0x3FFF & ~mask, x, y, w, h, pen);
        }

        if (shadowColor >= 0) {
            dc.setColor(shadowColor, Graphics.COLOR_TRANSPARENT);
            drawFourteenSegStrokes(dc, mask, x + 1.0f, y + 1.0f, w, h, pen);
        }

        dc.setColor(inkColor, Graphics.COLOR_TRANSPARENT);
        drawFourteenSegStrokes(dc, mask, x, y, w, h, pen);
        dc.setPenWidth(1);
    }

    function drawFourteenSegStrokes(
        dc as Dc,
        mask as Number,
        x as Float,
        y as Float,
        w as Float,
        h as Float,
        pen as Number
    ) as Void {
        var p = pen * 0.5f;
        var x0 = x + p;
        var x1 = x + w - p;
        var xm = x + w * 0.5f;
        var y0 = y + p;
        var y1 = y + h - p;
        var ym = y + h * 0.5f;
        var g = p * 0.7f;

        if ((mask & (1 << 0)) != 0)  { dc.drawLine(x0 + g, y0, x1 - g, y0); }        // A
        if ((mask & (1 << 1)) != 0)  { dc.drawLine(x1, y0 + g, x1, ym - g); }        // B
        if ((mask & (1 << 2)) != 0)  { dc.drawLine(x1, ym + g, x1, y1 - g); }        // C
        if ((mask & (1 << 3)) != 0)  { dc.drawLine(x0 + g, y1, x1 - g, y1); }        // D
        if ((mask & (1 << 4)) != 0)  { dc.drawLine(x0, ym + g, x0, y1 - g); }        // E
        if ((mask & (1 << 5)) != 0)  { dc.drawLine(x0, y0 + g, x0, ym - g); }        // F
        if ((mask & (1 << 6)) != 0)  { dc.drawLine(x0 + g, ym, xm - g * 0.5f, ym); } // G1
        if ((mask & (1 << 7)) != 0)  { dc.drawLine(xm + g * 0.5f, ym, x1 - g, ym); } // G2
        if ((mask & (1 << 8)) != 0)  { dc.drawLine(x0 + g, y0 + g, xm - g * 0.5f, ym - g); } // H
        if ((mask & (1 << 9)) != 0)  { dc.drawLine(xm, y0 + g, xm, ym - g); }        // I
        if ((mask & (1 << 10)) != 0) { dc.drawLine(x1 - g, y0 + g, xm + g * 0.5f, ym - g); } // J
        if ((mask & (1 << 11)) != 0) { dc.drawLine(x0 + g, y1 - g, xm - g * 0.5f, ym + g); } // K
        if ((mask & (1 << 12)) != 0) { dc.drawLine(xm, ym + g, xm, y1 - g); }        // L
        if ((mask & (1 << 13)) != 0) { dc.drawLine(x1 - g, y1 - g, xm + g * 0.5f, ym + g); } // M
    }

    //! Draw the classic Casio square LCD colon between hours and minutes.
    function drawColon(
        dc as Dc,
        cx as Float,
        y as Float,
        h as Float,
        dotSize as Float,
        inkColor as Number,
        shadowColor as Number
    ) as Void {
        var topY = y + h * 0.27f - dotSize * 0.5f;
        var botY = y + h * 0.70f - dotSize * 0.5f;
        var dx = cx - dotSize * 0.5f;

        if (shadowColor >= 0) {
            var sh = 1.5f;
            dc.setColor(shadowColor, Graphics.COLOR_TRANSPARENT);
            dc.fillRectangle(dx + sh, topY + sh, dotSize, dotSize);
            dc.fillRectangle(dx + sh, botY + sh, dotSize, dotSize);
        }

        dc.setColor(inkColor, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(dx, topY, dotSize, dotSize);
        dc.fillRectangle(dx, botY, dotSize, dotSize);
    }

    //! Draw Casio's iconic 5-bar radiating alarm indicator + hourly chime bell icon.
    function drawAlarmAndChimeIcons(
        dc as Dc,
        x as Float,
        y as Float,
        size as Float,
        active as Boolean,
        inkColor as Number,
        ghostColor as Number,
        showGhost as Boolean
    ) as Void {
        if (!active && !showGhost) {
            return;
        }
        var col = active ? inkColor : ghostColor;
        dc.setColor(col, Graphics.COLOR_TRANSPARENT);

        // 1. Classic Casio Alarm bars: 5 horizontal bars radiating taller outward
        var barW = size * 0.10f;
        if (barW < 1.5f) {
            barW = 1.5f;
        }
        var barGap = barW * 1.45f;
        var heights as Array<Float> = [0.45f, 0.72f, 1.0f, 0.72f, 0.45f];
        var cy = y + size * 0.5f;
        for (var i = 0; i < 5; i++) {
            var bh = size * heights[i];
            dc.fillRectangle(x + i * barGap, cy - bh * 0.5f, barW, bh);
        }

        // 2. Classic Casio Chime Bell icon right next to the alarm bars
        var bx = x + 5.6f * barGap + size * 0.25f;
        var bw = size * 0.78f;
        var bh2 = size * 0.85f;
        var by = y + size * 0.08f;

        // Bell dome + flared base + clapper
        dc.fillPolygon([
            [bx + bw * 0.32f, by + bh2 * 0.15f],
            [bx + bw * 0.68f, by + bh2 * 0.15f],
            [bx + bw * 0.82f, by + bh2 * 0.68f],
            [bx + bw,         by + bh2 * 0.82f],
            [bx,              by + bh2 * 0.82f],
            [bx + bw * 0.18f, by + bh2 * 0.68f]
        ]);
        // Bell top knob
        dc.fillRectangle(bx + bw * 0.42f, by, bw * 0.16f, bh2 * 0.18f);
        // Bell clapper
        dc.fillRectangle(bx + bw * 0.40f, by + bh2 * 0.86f, bw * 0.20f, bh2 * 0.16f);
    }

    //! Draw micro-LCD "24H" or "PM" badge using crisp block strokes (no system font clipping).
    function drawModeBadge(
        dc as Dc,
        label as String,
        x as Float,
        y as Float,
        h as Float,
        inkColor as Number
    ) as Void {
        dc.setColor(inkColor, Graphics.COLOR_TRANSPARENT);
        var cw = h * 0.58f;
        var gap = h * 0.22f;
        var pen = (h * 0.16f).toNumber();
        if (pen < 2) {
            pen = 2;
        }
        dc.setPenWidth(pen);

        if (label.equals("24H")) {
            // '2'
            drawMicro2(dc, x, y, cw, h);
            // '4'
            drawMicro4(dc, x + cw + gap, y, cw, h);
            // 'H'
            drawMicroH(dc, x + 2.0f * (cw + gap), y, cw, h);
        } else if (label.equals("PM")) {
            drawMicroP(dc, x, y, cw, h);
            drawMicroM(dc, x + cw + gap, y, cw * 1.15f, h);
        }
        dc.setPenWidth(1);
    }

    function drawMicro2(dc as Dc, x as Float, y as Float, w as Float, h as Float) as Void {
        var ym = y + h * 0.5f;
        dc.drawLine(x, y, x + w, y);
        dc.drawLine(x + w, y, x + w, ym);
        dc.drawLine(x, ym, x + w, ym);
        dc.drawLine(x, ym, x, y + h);
        dc.drawLine(x, y + h, x + w, y + h);
    }

    function drawMicro4(dc as Dc, x as Float, y as Float, w as Float, h as Float) as Void {
        var ym = y + h * 0.52f;
        dc.drawLine(x, y, x, ym);
        dc.drawLine(x, ym, x + w, ym);
        dc.drawLine(x + w, y, x + w, y + h);
    }

    function drawMicroH(dc as Dc, x as Float, y as Float, w as Float, h as Float) as Void {
        var ym = y + h * 0.5f;
        dc.drawLine(x, y, x, y + h);
        dc.drawLine(x + w, y, x + w, y + h);
        dc.drawLine(x, ym, x + w, ym);
    }

    function drawMicroP(dc as Dc, x as Float, y as Float, w as Float, h as Float) as Void {
        var ym = y + h * 0.52f;
        dc.drawLine(x, y, x, y + h);
        dc.drawLine(x, y, x + w, y);
        dc.drawLine(x + w, y, x + w, ym);
        dc.drawLine(x, ym, x + w, ym);
    }

    function drawMicroM(dc as Dc, x as Float, y as Float, w as Float, h as Float) as Void {
        dc.drawLine(x, y + h, x, y);
        dc.drawLine(x, y, x + w * 0.5f, y + h * 0.55f);
        dc.drawLine(x + w * 0.5f, y + h * 0.55f, x + w, y);
        dc.drawLine(x + w, y, x + w, y + h);
    }
}
