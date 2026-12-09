# 小工具 App

- `shift/` 接班記帳本
- `shop/` 伺服器市集
- `paiban/` 排班小幫手
- `roomfish/` 房間釣魚（遊戲，第一版 12-07；three.js 放在 `roomfish/lib/`）
- `evo/` 演化地球（遊戲，12-07；第一版是小島，第二版換成會漂移的地球：plates.png 是 Natural Earth 現在的板塊圖，各年代的擺法寫在 index.html 的 PL.K；three.js 放在 `evo/lib/`）
- `dino/` 塑膠恐龍大戰（遊戲，12-08；第三版改成卡牌出兵：手上 4 張卡、蛋當費用、放下去的恐龍自己打，three.js 放在 `dino/lib/`；`window.__dino` 可以讓電腦打電腦測試）

- `apt/` 禁區公寓（守門點擊射擊、18 關、商店；12-09 第三版；`window.__apt` 可以測試）

從 tide-village 搬出來（2026-12-07），這樣每個 App 才能各自安裝到手機。
改版後跑 `python3 tools/bump_ver.py shift`（有 version.txt 的 App 才需要）。
