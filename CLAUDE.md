# memory-flip-3d — 立體記憶翻牌

樂齡 3D 記憶翻牌。純靜態，推到 `master` 由 GitHub Actions 部署。和 `nostalgia-memory-game`（猜謎）不同：這裡是翻牌配對。

## 架構
- `blender/build_models.py`：用 Blender（或 `pip install bpy`）建 24 個模型，輸出 `models.glb`、`models.blend`。頂點色上色，只有霧面／亮面兩種材質；正面朝 -y、底部 z=0、約 1 公尺高。
- `tools/pack.py`：把 glb 包成 `models.js`（base64），`file://` 才能載入。`tools/make_thumbs.py`：產生 `thumbs/` 與 `icons/`。
- **改模型的順序**：build_models.py → pack.py → make_thumbs.py → `CACHE_NAME` +1。
- `data.js`：卡片名稱與「聊一聊」題目（只問生活經驗，不放需要查證的史實）。id 要和模型名稱相同。
- `scene.js`（`MFScene`）：畫面、翻牌動畫、相機取景（自動選最適合螢幕的排法）。`app.js`：規則與介面。
- 點牌用蓋在 3D 上的真按鈕（`#hit`），所以鍵盤與螢幕報讀器都能用；平面模式用同一組按鈕加縮圖。
- `lib/three.bundle.js`：`npx esbuild tools/three_entry.js --bundle --minify --format=iife --global-name=THREE --outfile=lib/three.bundle.js`。

## RWD（三種版面，斷點都在 `index.html` 的 @media）
- 預設：左選單、右牌桌。直放且寬 ≤900（或寬 ≤560）：上下排，「開始玩」黏在底部，旁邊放意見回饋（浮動鈕隱藏，避免蓋住選項）。
- 橫放且高 ≤500（手機）：玩的時候按鈕與訊息移到右側欄（`rail()`），牌桌用滿高度。
- 排牌欄數由 `layout()`（立體）與 `place()`（平面）自動算；排不滿的排法要讓牌大 12% 以上才採用。
- 改版面後跑 `python3 tools/rwd_check.py [截圖資料夾]`。

## 設計原則
- 不計時、不扣分，翻錯文案不可有失敗感。提示與再看一遍不限次數。
- 不可宣稱能檢測、預防或治療失智症。
- 文字 18px 以上、按鈕約 56px 以上。畫風是紅花布卡背＋藍綠桌面。
- 模型不可出現品牌標誌。

## localStorage（前綴 `mflip3d.`，github.io 共用空間，不可和其他工具重複）
`cfg`、`seen`（最近出過的牌）、`last`、`day`、`warnSeen`、`fsize`、`fold`、`marquee`。

## 標準五件套＋意見回饋
跑馬燈（每秒 90px、最短 10 秒）、⚙ 設定、首訪警語、`manual.html`、PWA＋訪客計數（`m255525.memoryflip3d`）。`feedback.js` 右下角浮動鈕，玩的時候隱藏以免擋牌。改版要把 `service-worker.js` 的 `CACHE_NAME` +1。

## 測試
`python3 tools/e2e.py [截圖資料夾]`（Playwright＋軟體 WebGL）。
