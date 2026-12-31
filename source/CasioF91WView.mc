import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;
import Toybox.Weather;

//! Main WatchFace view for Casio F-91W on Garmin Forerunner 570 (42mm & 47mm AMOLED).
class CasioF91WView extends WatchUi.WatchFace {
    private var _config as F91WTheme.Config;
    private var _faceplate as WatchUi.BitmapResource?;
    private var _loadedTheme as Number = -1;
    private var _isSleeping as Boolean = false;

    public function initialize() {
        WatchFace.initialize();
        _config = new F91WTheme.Config();
    }

    public function onLayout(dc as Dc) as Void {
        loadFaceplateIfNeeded();
    }

    public function onShow() as Void {
        _config.reload();
        loadFaceplateIfNeeded();
    }

    public function onSettingsChanged() as Void {
        _config.reload();
        loadFaceplateIfNeeded();
        WatchUi.requestUpdate();
    }

    public function onEnterSleep() as Void {
        _isSleeping = true;
        WatchUi.requestUpdate();
    }

    public function onExitSleep() as Void {
        _isSleeping = false;
        WatchUi.requestUpdate();
    }

    private function loadFaceplateIfNeeded() as Void {
        // Backlight mode reuses the Classic F-91W-1 faceplate artwork
        var bitmapTheme = (_config.theme == F91WTheme.THEME_BACKLIGHT)
            ? F91WTheme.THEME_CLASSIC
            : _config.theme;

        if (_loadedTheme == bitmapTheme && _faceplate != null) {
            return;
        }

        if (bitmapTheme == F91WTheme.THEME_GOLD) {
            _faceplate = WatchUi.loadResource(Rez.Drawables.FaceplateGold) as WatchUi.BitmapResource;
        } else if (bitmapTheme == F91WTheme.THEME_GREEN) {
            _faceplate = WatchUi.loadResource(Rez.Drawables.FaceplateGreen) as WatchUi.BitmapResource;
        } else {
            _faceplate = WatchUi.loadResource(Rez.Drawables.FaceplateClassic) as WatchUi.BitmapResource;
        }
        _loadedTheme = bitmapTheme;
    }

    public function onUpdate(dc as Dc) as Void {
        if (dc has :setAntiAlias) {
            dc.setAntiAlias(true);
        }

        var w = dc.getWidth().toFloat();
        var h = dc.getHeight().toFloat();
        var now = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var devSettings = System.getDeviceSettings();

        // AMOLED Always-On Display (Sleep) mode:
        // Pure black background + slim shifted 7-segment time (<6% lit pixels)
        // to satisfy Garmin FR570 AMOLED burn-in protection.
        if (_isSleeping) {
            drawAodMode(dc, w, h, now, devSettings);
            return;
        }

        loadFaceplateIfNeeded();

        // 1. Draw pure black background + native-resolution Casio F-91W faceplate
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        if (_faceplate != null) {
            dc.drawBitmap(0, 0, _faceplate);
        }

        // 2. Compute exact LCD window rect
        var lx = w * F91WTheme.LCD_X;
        var ly = h * F91WTheme.LCD_Y;
        var lw = w * F91WTheme.LCD_W;
        var lh = h * F91WTheme.LCD_H;

        // 3. Optional Casio Green LED Backlight glow fill inside LCD
        if (_config.isBacklight) {
            drawLedBacklightLcd(dc, lx, ly, lw, lh);
        }

        // 4. Draw authentic Casio Module 593 LCD contents (including optional in-LCD steps)
        drawLcdDisplay(dc, lx, ly, lw, lh, now, devSettings);

        // 5. Subtle outer-bezel Garmin telemetry (Weather top, HR + Battery bottom)
        if (_config.showGarminStats) {
            drawSubtleBezelTelemetry(dc, w, h, devSettings);
        }
    }

    //! Simulates the iconic uneven left-side green LED glow of a real Casio F-91W.
    private function drawLedBacklightLcd(
        dc as Dc,
        lx as Float,
        ly as Float,
        lw as Float,
        lh as Float
    ) as Void {
        var r = (lw * 0.017f).toNumber();
        // Smooth 6-step left-to-right green LED falloff (authentic Casio F-91W single left LED)
        var colors as Array<Number> = [0x3EC95C, 0x48D466, 0x54DF72, 0x62E97E, 0x72F28C, 0x84FA9B];
        var widths as Array<Float>  = [1.00f,    0.78f,    0.58f,    0.40f,    0.25f,    0.13f];
        for (var i = 0; i < colors.size(); i++) {
            dc.setColor(colors[i], Graphics.COLOR_TRANSPARENT);
            dc.fillRoundedRectangle(lx, ly, lw * widths[i], lh, r);
        }
    }

    //! Renders the two-row Casio Module 593 LCD inside (lx, ly, lw, lh).
    private function drawLcdDisplay(
        dc as Dc,
        lx as Float,
        ly as Float,
        lw as Float,
        lh as Float,
        now as Gregorian.Info,
        devSettings as System.DeviceSettings
    ) as Void {
        var padX = lw * 0.048f;
        var padY = lh * 0.075f;
        var innerX = lx + padX;
        var innerY = ly + padY;
        var innerW = lw - padX * 2.0f;
        var innerH = lh - padY * 2.0f;

        var ink = _config.inkColor;
        var ghost = _config.ghostColor;
        var shadow = _config.shadowColor;
        var showGhost = _config.showGhostSegments;

        // ---------------- TOP ROW: Indicators + [Steps] + Weekday + Date ----------------
        var topRowH = innerH * 0.30f;
        var topRowY = innerY;

        // Alarm & Hourly Chime icons (top-left)
        var hasAlarms = _config.showIndicators;
        if (devSettings has :alarmCount && devSettings.alarmCount > 0) {
            hasAlarms = true;
        }
        F91WSegments.drawAlarmAndChimeIcons(
            dc,
            innerX,
            topRowY + topRowH * 0.02f,
            topRowH * 0.44f,
            hasAlarms,
            ink,
            ghost,
            showGhost
        );

        // 24H / PM indicator (below alarm icons on left)
        var is24Hour = devSettings.is24Hour;
        var hour = now.hour;
        var isPm = (hour >= 12);
        var displayHour = hour;
        if (!is24Hour) {
            displayHour = hour % 12;
            if (displayHour == 0) {
                displayHour = 12;
            }
        }

        if (is24Hour) {
            F91WSegments.drawModeBadge(
                dc,
                "24H",
                innerX,
                topRowY + topRowH * 0.56f,
                topRowH * 0.38f,
                ink
            );
        } else if (isPm) {
            F91WSegments.drawModeBadge(
                dc,
                "PM",
                innerX,
                topRowY + topRowH * 0.56f,
                topRowH * 0.38f,
                ink
            );
        }

        // Hybrid mode: Daily Steps rendered in crisp Casio micro 7-segment LCD ink
        // inside the natural top-row gap between 24H/PM and the weekday.
        if (_config.showGarminStats) {
            drawLcdSteps(dc, innerX, topRowY, innerW, topRowH, ink, shadow);
        }

        // Day of Week (2-letter 14-segment LCD: SU, MO, TU, WE, TH, FR, SA)
        var wdCharW = _config.showGarminStats ? (innerW * 0.084f) : (innerW * 0.088f);
        var wdCharH = topRowH * 0.92f;
        var wdGap = innerW * 0.020f;
        var wdX = _config.showGarminStats ? (innerX + innerW * 0.465f) : (innerX + innerW * 0.40f);
        var wdY = topRowY + topRowH * 0.04f;
        var dow = (now.day_of_week instanceof Number) ? (now.day_of_week as Number) : 1;

        F91WSegments.drawWeekday(
            dc,
            dow,
            wdX,
            wdY,
            wdCharW,
            wdCharH,
            wdGap,
            ink,
            ghost,
            shadow,
            showGhost
        );

        // Day of Month (top-right, 2 smaller 7-segment digits, leading zero blanked for 1-9)
        var day = now.day;
        var dayTens = (day >= 10) ? (day / 10) : -1;
        var dayOnes = day % 10;
        var dtW = innerW * 0.088f;
        var dtH = topRowH * 0.96f;
        var dtGap = innerW * 0.022f;
        var dtRightX = innerX + innerW;
        var dtOnesX = dtRightX - dtW;
        var dtTensX = dtOnesX - dtGap - dtW;

        F91WSegments.drawDigit(dc, dayTens, dtTensX, topRowY, dtW, dtH, 0.21f, ink, ghost, shadow, showGhost);
        F91WSegments.drawDigit(dc, dayOnes, dtOnesX, topRowY, dtW, dtH, 0.21f, ink, ghost, shadow, showGhost);

        // ---------------- MAIN ROW: HH : MM  SS ----------------
        var mainY = innerY + innerH * 0.37f;
        var mainH = innerH * 0.62f;

        // Proportions calibrated to Casio Module 593:
        // 4 large digits + colon + 2 smaller baseline-aligned seconds digits
        var bigW = innerW * 0.146f;
        var digitGap = innerW * 0.028f;
        var colonW = innerW * 0.056f;
        var secW = innerW * 0.100f;
        var secH = mainH * 0.67f;
        var secGap = innerW * 0.020f;
        var secOffsetX = innerW * 0.036f;

        var hTens = (displayHour >= 10) ? (displayHour / 10) : (is24Hour ? 0 : -1);
        var hOnes = displayHour % 10;
        var mTens = now.min / 10;
        var mOnes = now.min % 10;
        var sTens = now.sec / 10;
        var sOnes = now.sec % 10;

        var curX = innerX;

        // Hours
        F91WSegments.drawDigit(dc, hTens, curX, mainY, bigW, mainH, 0.22f, ink, ghost, shadow, showGhost);
        curX += bigW + digitGap;
        F91WSegments.drawDigit(dc, hOnes, curX, mainY, bigW, mainH, 0.22f, ink, ghost, shadow, showGhost);
        curX += bigW;

        // Colon
        F91WSegments.drawColon(dc, curX + colonW * 0.5f, mainY, mainH, bigW * 0.22f, ink, shadow);
        curX += colonW;

        // Minutes
        F91WSegments.drawDigit(dc, mTens, curX, mainY, bigW, mainH, 0.22f, ink, ghost, shadow, showGhost);
        curX += bigW + digitGap;
        F91WSegments.drawDigit(dc, mOnes, curX, mainY, bigW, mainH, 0.22f, ink, ghost, shadow, showGhost);
        curX += bigW + secOffsetX;

        // Seconds (smaller, baseline-aligned with HH:MM)
        var secY = mainY + mainH - secH;
        if (_config.showSeconds) {
            F91WSegments.drawDigit(dc, sTens, curX, secY, secW, secH, 0.22f, ink, ghost, shadow, showGhost);
            F91WSegments.drawDigit(dc, sOnes, curX + secW + secGap, secY, secW, secH, 0.22f, ink, ghost, shadow, showGhost);
        } else if (showGhost) {
            F91WSegments.drawDigit(dc, -1, curX, secY, secW, secH, 0.22f, ink, ghost, shadow, true);
            F91WSegments.drawDigit(dc, -1, curX + secW + secGap, secY, secW, secH, 0.22f, ink, ghost, shadow, true);
        }
    }

    //! Draw daily step count as crisp Casio micro 7-segment digits inside the LCD top row.
    private function drawLcdSteps(
        dc as Dc,
        innerX as Float,
        topRowY as Float,
        innerW as Float,
        topRowH as Float,
        ink as Number,
        shadow as Number
    ) as Void {
        var steps = 0;
        var monInfo = ActivityMonitor.getInfo();
        if (monInfo != null && monInfo.steps != null) {
            steps = monInfo.steps;
        }
        if (steps > 99999) {
            steps = 99999;
        }

        // Convert to digit array (1..5 digits)
        var digits as Array<Number> = [];
        if (steps == 0) {
            digits.add(0);
        } else {
            var tmp = steps;
            while (tmp > 0) {
                digits.add(tmp % 10);
                tmp = tmp / 10;
            }
        }

        var count = digits.size();
        var dW = innerW * 0.036f;
        var dH = topRowH * 0.62f;
        var dGap = innerW * 0.011f;
        var totalW = count * dW + (count - 1) * dGap;

        // Center within the natural top-row gap [0.165 .. 0.435]
        var zoneLeft = innerX + innerW * 0.165f;
        var zoneW = innerW * 0.270f;
        var startX = zoneLeft + (zoneW - totalW) * 0.5f;
        var startY = topRowY + topRowH * 0.34f;

        // Subtle tiny footstep/counter underline accent above steps
        dc.setColor(ink, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(startX, topRowY + topRowH * 0.12f, totalW, 1.5f);

        for (var i = 0; i < count; i++) {
            var digit = digits[count - 1 - i];
            F91WSegments.drawDigit(
                dc,
                digit,
                startX + i * (dW + dGap),
                startY,
                dW,
                dH,
                0.22f,
                ink,
                ink,
                shadow,
                false
            );
        }
    }

    //! AMOLED Always-On Display (burn-in safe: <6% lit pixels, shifts every minute).
    private function drawAodMode(
        dc as Dc,
        w as Float,
        h as Float,
        now as Gregorian.Info,
        devSettings as System.DeviceSettings
    ) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();

        // Pixel-shift every minute within [-10px..+10px] to prevent AMOLED burn-in
        var shiftX = (((now.min % 5) - 2) * 5).toFloat();
        var shiftY = ((((now.min / 5) % 5) - 2) * 5).toFloat();

        var col = _config.aodColor;
        var is24Hour = devSettings.is24Hour;
        var displayHour = now.hour;
        if (!is24Hour) {
            displayHour = displayHour % 12;
            if (displayHour == 0) {
                displayHour = 12;
            }
        }

        var hTens = (displayHour >= 10) ? (displayHour / 10) : (is24Hour ? 0 : -1);
        var hOnes = displayHour % 10;
        var mTens = now.min / 10;
        var mOnes = now.min % 10;

        // Slim 7-segment digits centered on screen
        var digitW = w * 0.115f;
        var digitH = h * 0.195f;
        var gap = w * 0.024f;
        var colonW = w * 0.048f;
        var totalW = digitW * 4.0f + gap * 2.0f + colonW;

        var startX = (w - totalW) * 0.5f + shiftX;
        var startY = (h - digitH) * 0.5f + shiftY;

        var x = startX;
        F91WSegments.drawDigit(dc, hTens, x, startY, digitW, digitH, 0.11f, col, col, -1, false);
        x += digitW + gap;
        F91WSegments.drawDigit(dc, hOnes, x, startY, digitW, digitH, 0.11f, col, col, -1, false);
        x += digitW;

        F91WSegments.drawColon(dc, x + colonW * 0.5f, startY, digitH, digitW * 0.14f, col, -1);
        x += colonW;

        F91WSegments.drawDigit(dc, mTens, x, startY, digitW, digitH, 0.11f, col, col, -1, false);
        x += digitW + gap;
        F91WSegments.drawDigit(dc, mOnes, x, startY, digitW, digitH, 0.11f, col, col, -1, false);
    }

    //! Subtle retro-muted telemetry in the pure-black outer margin above & below the octagon:
    //! Top:    Retro Weather abbreviation + temperature (e.g. "SUN 24°")
    //! Bottom: Heart Rate + Battery (e.g. "HR 64  ·  BAT 86%")
    private function drawSubtleBezelTelemetry(
        dc as Dc,
        w as Float,
        h as Float,
        devSettings as System.DeviceSettings
    ) as Void {
        var cx = w * 0.5f;
        dc.setColor(0x6E7680, Graphics.COLOR_TRANSPARENT);

        // Top black arc: Weather (retro abbreviation + temperature)
        var weatherStr = formatWeatherString(devSettings);
        dc.drawText(
            cx,
            h * 0.078f,
            Graphics.FONT_XTINY,
            weatherStr,
            Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER
        );

        // Bottom black arc: Heart Rate + Battery
        var hr = readHeartRate();
        var hrStr = (hr != null) ? ("HR " + hr.format("%d")) : "HR --";
        var battPct = System.getSystemStats().battery.toNumber();
        var bottomStr = hrStr + "  ·  BAT " + battPct.format("%d") + "%";

        dc.drawText(
            cx,
            h * 0.922f,
            Graphics.FONT_XTINY,
            bottomStr,
            Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER
        );
    }

    //! Read current heart rate with automatic fallback to recent HeartRateHistory.
    private function readHeartRate() as Number? {
        var actInfo = Activity.getActivityInfo();
        if (actInfo != null && actInfo.currentHeartRate != null) {
            return actInfo.currentHeartRate;
        }
        if (ActivityMonitor has :getHeartRateHistory) {
            var hrIter = ActivityMonitor.getHeartRateHistory(1, true);
            var sample = hrIter.next();
            if (sample != null && sample.heartRate != ActivityMonitor.INVALID_HR_SAMPLE) {
                return sample.heartRate;
            }
        }
        return null;
    }

    //! Format Garmin Weather conditions into retro Casio abbreviation + temperature.
    private function formatWeatherString(devSettings as System.DeviceSettings) as String {
        if (!(Toybox has :Weather)) {
            return "--°";
        }
        var cond = Weather.getCurrentConditions();
        if (cond == null || cond.temperature == null) {
            return "--°";
        }

        var temp = cond.temperature;
        if (devSettings.temperatureUnits == System.UNIT_STATUTE) {
            temp = Math.round(temp * 9.0f / 5.0f + 32.0f).toNumber();
        } else {
            temp = Math.round(temp).toNumber();
        }

        var code = weatherConditionCode(cond.condition);
        if (code.length() > 0) {
            return code + " " + temp.format("%d") + "°";
        }
        return temp.format("%d") + "°";
    }

    private function weatherConditionCode(c as Number?) as String {
        if (c == null) {
            return "";
        }
        if (c == Weather.CONDITION_CLEAR ||
            c == Weather.CONDITION_FAIR ||
            c == Weather.CONDITION_MOSTLY_CLEAR ||
            c == Weather.CONDITION_PARTLY_CLEAR) {
            return "SUN";
        }
        if (c == Weather.CONDITION_PARTLY_CLOUDY ||
            c == Weather.CONDITION_MOSTLY_CLOUDY ||
            c == Weather.CONDITION_CLOUDY ||
            c == Weather.CONDITION_CLOUDY_CHANCE_OF_RAIN) {
            return "CLD";
        }
        if (c == Weather.CONDITION_RAIN ||
            c == Weather.CONDITION_LIGHT_RAIN ||
            c == Weather.CONDITION_HEAVY_RAIN ||
            c == Weather.CONDITION_SHOWERS ||
            c == Weather.CONDITION_LIGHT_SHOWERS ||
            c == Weather.CONDITION_HEAVY_SHOWERS ||
            c == Weather.CONDITION_SCATTERED_SHOWERS ||
            c == Weather.CONDITION_CHANCE_OF_SHOWERS ||
            c == Weather.CONDITION_DRIZZLE) {
            return "RN";
        }
        if (c == Weather.CONDITION_THUNDERSTORMS ||
            c == Weather.CONDITION_SCATTERED_THUNDERSTORMS ||
            c == Weather.CONDITION_CHANCE_OF_THUNDERSTORMS ||
            c == Weather.CONDITION_TROPICAL_STORM ||
            c == Weather.CONDITION_HURRICANE ||
            c == Weather.CONDITION_SQUALL ||
            c == Weather.CONDITION_TORNADO) {
            return "STM";
        }
        if (c == Weather.CONDITION_SNOW ||
            c == Weather.CONDITION_LIGHT_SNOW ||
            c == Weather.CONDITION_HEAVY_SNOW ||
            c == Weather.CONDITION_WINTRY_MIX ||
            c == Weather.CONDITION_HAIL ||
            c == Weather.CONDITION_SLEET ||
            c == Weather.CONDITION_FREEZING_RAIN ||
            c == Weather.CONDITION_ICE) {
            return "SNW";
        }
        if (c == Weather.CONDITION_FOG ||
            c == Weather.CONDITION_MIST ||
            c == Weather.CONDITION_HAZY ||
            c == Weather.CONDITION_HAZE ||
            c == Weather.CONDITION_SMOKE ||
            c == Weather.CONDITION_DUST ||
            c == Weather.CONDITION_SAND) {
            return "FOG";
        }
        if (c == Weather.CONDITION_WINDY) {
            return "WND";
        }
        return "";
    }
}
