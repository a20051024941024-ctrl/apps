# 霸權行軍：地圖往南畫的產生工具（12-28）

正式版 `hegemony/index.html` + `map.js`（3153 塊）不動；這裡產生 `hegemony/wide.html` + `map2.js`（3550 塊）。
舊的 3153 塊一塊都沒改（編號、形狀一樣），新的 397 塊接在後面，所以高山、關口和舊存檔都還能用。

步驟（在這個資料夾裡做，檔案裡的路徑是 `/home/claude/work/mapgen`，換地方要改）：

1. `ext.js`：從霸權本體 `medieval-game/index.html` 抓國家、城市資料 → `ext.json`。
2. 海岸線 `LAND3.json`：world-atlas 的 land-50m（Natural Earth，公有領域）。北緯 4 度以北沿用舊的 `LAND`，以南用新切的（簡化 0.2 度、丟掉面積小於 0.25 的島、不要澳洲），兩邊接起來。
3. `python3 mods.py`：正式版 index.html → `wide_base.html`（新海岸線、補 10 國 15 城、世界高度 60→100 個緯度、新地區的地形／密度／地名、8 條新渡口）。
4. 把 `wide_base.html` 放到 `hegemony/_wb.html`，開本機伺服器，`node gen.js`：在瀏覽器裡讀舊地圖，執行 `south.js` 的 `buildSouth()`，匯出 `map2.js`。
5. `python3 mods2.py`：→ `wide.html`（讀 map2.js、資源點數量照地的數量放大、多兩個聯盟、電腦 74 個、舊存檔補成新大小、存檔鍵 `hegemony_v9w`，第一次會從正式版那一局接著玩）。

正式版之後有改，重跑 3 和 5 就會帶進來（4 不用重跑，除非動了海岸線、城市或渡口）。
