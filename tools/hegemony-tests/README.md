# 霸權行軍的測試

`hegemony/index.html` 是唯一的原始檔（以前放在暫存資料夾的工作檔和測試在 2026-12-27 遺失了）。

    cd apps && python3 -m http.server 8765 &
    NODE_PATH=$(npm root -g) node tools/hegemony-tests/smoke.js            # 橫向
    NODE_PATH=$(npm root -g) node tools/hegemony-tests/smoke.js http://localhost:8765/hegemony/index.html portrait
    NODE_PATH=$(npm root -g) node tools/hegemony-tests/smoke.js https://a20051024941024-ctrl.github.io/apps/hegemony/   # 線上

改 index.html 之前先 git pull；改完把 <script> 抽出來跑 node --check，測試全過才推。
