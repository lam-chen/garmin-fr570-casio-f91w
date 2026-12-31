import Toybox.Application;
import Toybox.Application.Properties;
import Toybox.Graphics;
import Toybox.Lang;

//! Settings and color palette definitions for the Casio F-91W watch face.
module F91WTheme {
    const THEME_CLASSIC   = 0;
    const THEME_GOLD      = 1;
    const THEME_GREEN     = 2;
    const THEME_BACKLIGHT = 3;

    const AOD_GREEN = 0;
    const AOD_GRAY  = 1;

    // Shared normalized LCD window geometry (must match scripts/generate_assets.py)
    const LCD_X = 0.148f;
    const LCD_Y = 0.342f;
    const LCD_W = 0.704f;
    const LCD_H = 0.348f;

    class Config {
        public var theme as Number = THEME_CLASSIC;
        public var showSeconds as Boolean = true;
        public var showGhostSegments as Boolean = true;
        public var showIndicators as Boolean = true;
        public var showGarminStats as Boolean = true;
        public var aodStyle as Number = AOD_GREEN;

        // Derived LCD colors for active mode
        public var inkColor as Number = 0x141814;
        public var ghostColor as Number = 0x9CA792;
        public var shadowColor as Number = 0x8F9A85;
        public var isBacklight as Boolean = false;
        public var aodColor as Number = 0x4E8E58;

        public function initialize() {
            reload();
        }

        public function reload() as Void {
            theme = readNumber("theme", THEME_CLASSIC);
            showSeconds = readBoolean("showSeconds", true);
            showGhostSegments = readBoolean("showGhostSegments", true);
            showIndicators = readBoolean("showIndicators", true);
            showGarminStats = readBoolean("showGarminStats", true);
            aodStyle = readNumber("aodStyle", AOD_GREEN);

            if (theme == THEME_GOLD) {
                inkColor = 0x161510;
                ghostColor = 0xB0AB8C;
                shadowColor = 0x9F9A7C;
                isBacklight = false;
            } else if (theme == THEME_GREEN) {
                inkColor = 0x121712;
                ghostColor = 0x9DA992;
                shadowColor = 0x8D9982;
                isBacklight = false;
            } else if (theme == THEME_BACKLIGHT) {
                // Classic Casio green LED backlight look
                inkColor = 0x09200E;
                ghostColor = 0x3AC258;
                shadowColor = 0x2EA649;
                isBacklight = true;
            } else {
                // Classic F-91W-1 olive-silver TN LCD optics
                inkColor = 0x131712;
                ghostColor = 0xA1AB94;
                shadowColor = 0x919B84;
                isBacklight = false;
            }

            aodColor = (aodStyle == AOD_GRAY) ? 0x7A8288 : 0x489A58;
        }

        private function readNumber(key as String, fallback as Number) as Number {
            try {
                var val = Properties.getValue(key);
                if (val instanceof Number) {
                    return val;
                }
            } catch (ex) {
                // Fall back to default
            }
            return fallback;
        }

        private function readBoolean(key as String, fallback as Boolean) as Boolean {
            try {
                var val = Properties.getValue(key);
                if (val instanceof Boolean) {
                    return val;
                }
            } catch (ex) {
                // Fall back to default
            }
            return fallback;
        }
    }
}
