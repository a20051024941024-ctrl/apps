# 第二階段：遊戲規則跟著新地圖調整，輸出測試版 wide.html（讀 map2.js、存檔另一個鍵）
import re,hashlib
s=open('wide_base.html',encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
h=hashlib.md5(open('map2.js','rb').read()).hexdigest()[:10]
s=re.sub(r'<script src="map\.js\?m=[0-9a-f]+"></script>','<script src="map2.js?m='+h+'"></script>',s); assert 'map2.js?m=' in s
# 資源點、野蠻人、城寨的數量跟著地的數量放大
sub("NODE_N = 560, BARB_N = 280, FORT_N = 22,","NODE_N0 = 560, BARB_N0 = 280, FORT_N0 = 22,")
sub("const ALDEF = [","let NODE_N = NODE_N0, BARB_N = BARB_N0, FORT_N = FORT_N0; const scaleN = () => { const k = NP / NP0; NODE_N = Math.round(NODE_N0 * k); BARB_N = Math.round(BARB_N0 * k); FORT_N = Math.round(FORT_N0 * k); };\nconst ALDEF = [")
sub("if (window.MAPDATA) loadMap(window.MAPDATA); else buildMap();","if (window.MAPDATA) loadMap(window.MAPDATA); else buildMap(); scaleN();")
# 聯盟多兩個、電腦多 14 個
sub("['東海盟', '東海', '#8fb6c9', 132, 36]];","['東海盟', '東海', '#8fb6c9', 132, 36], ['南洋商盟', '南洋', '#a8b545', 110, -3], ['東非海岸盟', '東非', '#c98a5e', 34, -8]];")
sub("for (let round = 0; round < 14 && G.PL.length < 61; round++) for (const ci of ord0) { if (G.PL.length >= 61) break;","for (let round = 0; round < 14 && G.PL.length < PLN; round++) for (const ci of ord0) { if (G.PL.length >= PLN) break;")
sub("function newGame(id) {","const PLN = 75; /* 你加 74 個電腦（地圖往南畫之前是 60 個）*/\nfunction newGame(id) {")
# 舊存檔（3153 塊）讀進來：新的地補成空地，再補一些資源點和野蠻人
sub("if (!s || s.v !== 9 || !s.nd || s.n !== NP || !s.o || s.o.length !== NP ||","if (s && s.v === 9 && s.n === NP0 && NP > NP0 && s.o && s.o.length === NP0) { const pad = (a, v) => { a = Array.from(a || []); while (a.length < NP) a.push(v); return a; }; s.o = pad(s.o, -1); s.kd = pad(s.kd, 0); s.d = pad(s.d, 0); s.rsp = pad(s.rsp, 0); s.nd = pad(s.nd, 0); s.nl = pad(s.nl, 0); s.na = pad(s.na, 0); s.bb = pad(s.bb, 0); if (s.pb) s.pb = pad(s.pb, -1); if (s.rd) s.rd = pad(s.rd, 0); s.n = NP; s.grow = 1; while ((s.AL || []).length < 8) s.AL.push({ nm: '', tag: '', col: '#888', fort: [], goal: -1 }); }\n    if (!s || s.v !== 9 || !s.nd || s.n !== NP || !s.o || s.o.length !== NP ||")
sub(" s.n = NP; s.grow = 1; while ((s.AL || []).length < 8) s.AL.push({ nm: '', tag: '', col: '#888', fort: [], goal: -1 }); }"," s.n = NP; s.grow = 1; (s.AL || []).forEach((A, k) => { if (k >= 8) A.mine = 1; }); }")
# 「玩家自己創的聯盟」以前是看編號（8 以後），現在預設聯盟變 10 個，改成看標記
sub("const my = ME().al; if (my < ALDEF.length) return; const A = G.AL[my];","const my = ME().al; if (my < 0 || !G.AL[my].mine) return; const A = G.AL[my];")
sub("const alCap = al => al >= ALDEF.length ? ","const alCap = al => G.AL[al].mine ? ")
sub("G.AL.push({ nm, tag: nm.slice(0, 2), col: '#f0d48a', fort: [], goal: -1, lead: 0,","G.AL.push({ nm, tag: nm.slice(0, 2), col: '#f0d48a', mine: 1, fort: [], goal: -1, lead: 0,")
assert s.count("ALDEF.length")==0, s.count("ALDEF.length")
# 測試版存檔另外放；第一次打開會把正式版那一局複製過來接著玩
sub("const SAVE = 'hegemony_v9';","const SAVE = 'hegemony_v9w', SAVE0 = 'hegemony_v9';")
sub("function load() { try { const s = JSON.parse(localStorage.getItem(SAVE));","function load() { try { const s = JSON.parse(localStorage.getItem(SAVE) || localStorage.getItem(SAVE0));")
sub("function spawn(kind) { for (let k = 0; k < 30; k++) { const p = ri(0, NP - 1);","function spawn(kind, lo) { for (let k = 0; k < 30; k++) { const p = ri(lo || 0, NP - 1);")
sub("hook(); stats(); indexArmies(); return true; } catch","hook(); stats(); indexArmies();\n    if (G.grow) { delete G.grow; for (let p = NP0; p < NP; p++) D[p] = milMax(p); const k = (NP - NP0) / NP0; for (let i = 0; i < NODE_N0 * k; i++) spawn(0, NP0); for (let i = 0; i < BARB_N0 * k; i++) spawn(1, NP0); for (let i = 0; i < FORT_N0 * k; i++) spawn(2, NP0); for (let p = NP0; p < NP; p++) if (BB[p]) D[p] = barbStr(BB[p]); say('地圖往南變大了：南洋和非洲南邊可以去了'); stats(); }\n    return true; } catch")
sub("return true; } catch (e) { return false; } }\n// 開始玩的時候","return true; } catch (e) { window.__loadErr = String(e && e.stack || e); return false; } }\n// 開始玩的時候")
n0=s.count("localStorage.getItem(SAVE)"); s=s.replace("localStorage.getItem(SAVE)","(localStorage.getItem(SAVE) || localStorage.getItem(SAVE0))"); s=s.replace("JSON.parse((localStorage.getItem(SAVE) || localStorage.getItem(SAVE0)) || localStorage.getItem(SAVE0))","JSON.parse(localStorage.getItem(SAVE) || localStorage.getItem(SAVE0))"); print('save reads',n0)
sub('<p class="tera">西元 1096 年　一座主城、一個聯盟、五座名城</p>','<p class="tera">西元 1096 年　一座主城、一個聯盟、五座名城</p><p class="tera" style="color:#f0d48a">大地圖測試版：多了南洋和整個非洲</p>')
open('wide.html','w',encoding='utf-8').write(s); open('wide.js','w').write(s.split('<script>')[-1].split('</script>')[0])
