# Casio F-91W Watch Face for Garmin Forerunner 570

專為 **Garmin Forerunner 570（42mm / 47mm AMOLED）** 設計的高還原度 **Casio F-91W** 復古電子錶面（Garmin Connect IQ / Monkey C）。

![Casio F-91W Garmin FR570 Preview](docs/preview.png)

> 左至右：經典藍框 `F-91W-1` · 復古綠色 LED 背光 · 經典金框 `F-91WG-9` · AMOLED Always-On Display 休眠模式

## 設計特色

- **高度還原 Casio F-91W-1 原錶外觀**：
  - 八角形霧黑錶盤配經典藍色外框線、金色內框、`CASIO` / `F-91W` 字樣、`ALARM CHRONOGRAPH`、`◄ LIGHT`、`◄ MODE`、`ALARM ON·OFF/24HR ►` 及紅色 `WR` 標誌。
  - 內凹 LCD 螢幕配立體陰影邊框，純黑外圍無縫融入 Forerunner 570 圓形 AMOLED 錶圈。
- **原味 Module 593 液晶顯示**：
  - 以 Monkey C 向量繪製真實 Casio 切角 7 段數碼管（含經典帶勾 `7`）、14 段星期字母（`SU`/`MO`/`TU`/`WE`/`TH`/`FR`/`SA`）、右上日期、`24H`/`PM`、鬧鐘及整點報時小圖示。
  - 內建 **LCD 暗格殘影（Ghost Segments）** 與立體微陰影效果，望落真係似實體 TN 液晶螢幕。
- **多款經典配色（可於 Connect IQ App 設定）**：
  - `F-91W-1` 經典藍框（預設）
  - `F-91WG-9` 經典金框
  - `F-91W-3` 經典綠框
  - `F-91W-1` 綠色 LED 側發光背光模式
- **AMOLED 燒屏保護（Always-On Display）**：
  - 進入休眠時自動切換為純黑底極簡幼線 7 段時間（點亮像素 <6%），每分鐘自動微移座標防止燒屏。
- **混合式低調 Garmin 數據（預設開啟，可於設定一鍵關閉還原 100% 純 F-91W）**：
  - **LCD 內部**：喺上排 `24H` 同星期之間自然空位，以同款 Casio 細字 7 段液晶顯示 **今日步數**（例如 `8420`），唔改動原本 F-91W LCD 比例。
  - **上方純黑邊**：低調暗灰復古字顯示 **天氣縮寫 + 氣溫**（例如 `SUN 24°`、`CLD 21°`、`RN 19°`，使用 Garmin 內置 `Toybox.Weather` 並自動跟 °C/°F 設定）。
  - **下方純黑邊**：低調暗灰復古字顯示 **即時心率 + 電量**（例如 `HR 64 · BAT 86%`，含 `HeartRateHistory` 自動後備讀取）。
- **原生雙尺寸適配**：
  - `fr57042mm`（390 × 390 AMOLED）
  - `fr57047mm`（454 × 454 AMOLED）

---

## 瀏覽器互動預覽

直接喺瀏覽器打開 [`preview/index.html`](preview/index.html) 即可 1:1 預覽實時效果，並切換 42mm / 47mm、各款配色、LED 背光、AOD 休眠模式及 Garmin 數據開關。

---

## 編譯及安裝到 Garmin Forerunner 570

### 1. 安裝環境

1. 安裝 **Java 17+**（如 `brew install openjdk@21` 或對應系統 JDK）。
2. 下載並安裝 [Garmin Connect IQ SDK Manager](https://developer.garmin.com/connect-iq/sdk/)。
3. 開啟 SDK Manager 登入 Garmin 帳號，下載最新 **SDK** 以及裝置檔案：**Forerunner 570 42mm** 及/或 **Forerunner 570 47mm**。
4. （建議）喺 VS Code 安裝官方 **Monkey C** 擴充套件。

### 2. 建立開發者簽名金鑰（只需做一次）

```bash
mkdir -p ~/.garmin
openssl genrsa -out ~/.garmin/developer_key.pem 4096
openssl pkcs8 -topk8 -inform PEM -outform DER \
  -in ~/.garmin/developer_key.pem \
  -out ~/.garmin/developer_key.der -nocrypt
```

### 3. 編譯 `.prg` 錶面檔

**Forerunner 570 47mm (`fr57047mm`)：**

```bash
monkeyc -d fr57047mm \
  -f monkey.jungle \
  -o bin/CasioF91W_47mm.prg \
  -y ~/.garmin/developer_key.der \
  -l 2 -w
```

**Forerunner 570 42mm (`fr57042mm`)：**

```bash
monkeyc -d fr57042mm \
  -f monkey.jungle \
  -o bin/CasioF91W_42mm.prg \
  -y ~/.garmin/developer_key.der \
  -l 2 -w
```

亦可以用模擬器測試：

```bash
connectiq &
monkeydo bin/CasioF91W_47mm.prg fr57047mm
```

### 4. Sideload 傳入手錶

1. 將 Forerunner 570 透過原裝 USB 線接駁電腦（確保手錶 `設定 → 系統 → USB 模式` 為 `MTP`）。
2. 將編譯好的 `.prg` 複製到手錶內的 `/GARMIN/Apps/` 資料夾：
   - **Windows**：直接喺檔案總管複製入 `Forerunner 570\Internal Storage\GARMIN\Apps\`。
   - **macOS**：可用 [OpenMTP](https://openmtp.ganeshrvel.com/) 或 `brew install libmtp` 後執行：
     ```bash
     mtp-sendfile bin/CasioF91W_47mm.prg /GARMIN/Apps
     ```
3. 拔線後喺手錶長按 `UP` → `錶面`，即可選擇 **Casio F-91W**！

---

## 專案結構

```text
├── manifest.xml                          # Connect IQ 設定（fr57042mm / fr57047mm）
├── monkey.jungle                         # 建置配置
├── source/
│   ├── CasioF91WApp.mc                   # App 進入點與設定更新回呼
│   ├── CasioF91WView.mc                  # 主錶面渲染、LED 背光、AMOLED AOD
│   ├── F91WSegments.mc                   # Casio Module 593 7段/14段 LCD 向量引擎
│   └── F91WTheme.mc                      # 主題配色與 Properties 讀取
├── resources/                            # 預設資源、圖示、設定與字串
├── resources-zht/                        # 繁體中文設定介面字串
├── resources-round-390x390/              # FR570 42mm 原生解像度錶盤底圖
├── resources-round-454x454/              # FR570 47mm 原生解像度錶盤底圖
├── scripts/
│   ├── generate_assets.py                # SVG → 原生解像度錶盤 PNG 生成腳本
│   └── generate_preview.py               # 互動預覽網頁及展示圖生成腳本
├── preview/index.html                    # 離線 1:1 互動預覽器
└── docs/preview.png                      # 展示預覽圖
```

## 免責聲明

本專案為個人興趣製作的開源 Garmin Connect IQ 錶面，與 Casio Computer Co., Ltd. 及 Garmin Ltd. 無任何官方關聯。所有商標均屬各自擁有者所有。

## License

MIT
