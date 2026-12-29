# 從正式版 index.html 產生「地面有質感」的試看版 tex.html（另一個存檔，不會動到正式版的進度）
import re
s = open('/home/claude/apps/hegemony/index.html', encoding='utf-8').read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
sub("const SAVE = 'hegemony_v9';", "const SAVE = 'hegemony_v9t';")
sub("<title>", "<meta name=\"robots\" content=\"noindex\"><title>")
# 質感：每種地形一張 512 的小圖，重複鋪。TEXW＝一張圖在地圖上佔多寬（地圖單位）
sub("function resize() {", """const TEXN = ['plain', 'forest', 'steppe', 'hills', 'desert', 'peak', 'hills'], TEXP = [], TEXW = +(new URLSearchParams(location.search).get('tw')) || 64; let TEXSEA = null;
if (new URLSearchParams(location.search).get('tex') !== '0') [...new Set(TEXN), 'sea'].forEach(n => { const im = new Image(); im.onload = () => { const p = document.createElement('canvas').getContext('2d').createPattern(im, 'repeat'); p.setTransform(new DOMMatrix().scale((n === 'sea' ? TEXW * 2 : TEXW) / im.width)); if (n === 'sea') TEXSEA = p; TEXN.forEach((m, i) => { if (m === n) TEXP[i] = p; }); mapDirty = true; }; im.src = 'tex/ter_' + n + '.webp'; });
function resize() {""")
# 塗地：先照地形鋪質感，再把有主的地蓋一層半透明的聯盟顏色
sub("{ const by = new Map(); for (const P of vis) { const o = O[P.id], f = fillOf(o < 0 && CT[P.id] >= 0 ? alOf(CT[P.id]) : o, P.ter); let q = by.get(f); if (!q) by.set(f, q = new Path2D()); q.addPath(P.path); } by.forEach((q, f) => { cx.fillStyle = f; cx.fill(q); }); }",
    "{ const byT = new Map(), byO = new Map(); for (const P of vis) { const o0 = O[P.id], o = o0 < 0 && CT[P.id] >= 0 ? alOf(CT[P.id]) : o0; let q = byT.get(P.ter); if (!q) byT.set(P.ter, q = new Path2D()); q.addPath(P.path); if (o >= 0) { let r = byO.get(o); if (!r) byO.set(o, r = new Path2D()); r.addPath(P.path); } } { const base = !!TEXP[0], soft = base && !lq && z >= .9, edge = new Map(); if (base) { cx.fillStyle = TEXP[0]; cx.fill(lp); } /* 只描「兩種地形交界」的那幾段邊，不是每塊地都描，才不會慢 */ if (soft) for (const P of vis) { if (!P.ter) continue; P.segs.forEach((s, b) => { if (PR[b].ter === P.ter) return; let e = edge.get(P.ter); if (!e) edge.set(P.ter, e = new Path2D()); for (let k = 0; k < s.length; k += 4) { e.moveTo(s[k], s[k + 1]); e.lineTo(s[k + 2], s[k + 3]); } }); } [...byT.keys()].sort((a, b) => a - b).forEach(t => { if (base && !t) return; const q = byT.get(t), f = TEXP[t] || TERC[t], e = edge.get(t); if (e) { cx.strokeStyle = f; cx.lineCap = 'round'; cx.globalAlpha = .32; cx.lineWidth = 8; cx.stroke(e); cx.globalAlpha = .55; cx.lineWidth = 4; cx.stroke(e); cx.globalAlpha = 1; } cx.fillStyle = f; cx.fill(q); }); } byO.forEach((q, o) => { const me = G && o === ME().al; cx.globalAlpha = me ? .6 : .58; cx.fillStyle = me ? MYCOL : alCol(o); cx.fill(q); }); cx.globalAlpha = 1; }")
# 海
sub("sea.addPath(lp); cx.fillStyle = '#1d4259'; cx.fill(sea, 'evenodd'); }", "sea.addPath(lp); cx.fillStyle = TEXSEA || SEAC; cx.fill(sea, 'evenodd'); if (TEXSEA && !lq) { cx.save(); cx.clip(sea, 'evenodd'); cx.lineJoin = 'round'; cx.strokeStyle = '#8fe3df'; cx.globalAlpha = .16; cx.lineWidth = 9; cx.stroke(lp); cx.globalAlpha = .26; cx.lineWidth = 4.5; cx.stroke(lp); cx.globalAlpha = .8; cx.translate(0, 1.5); cx.fillStyle = '#5a4127'; cx.fill(lp); cx.translate(0, -1.5); cx.restore(); cx.globalAlpha = 1; } }")
sub("cx.strokeStyle = '#0b151dbb'; cx.lineWidth = Math.min(.6, 1 / z); cx.stroke(lp);", "cx.strokeStyle = TEXSEA ? '#f6e7b4' : '#0b151dbb'; cx.lineWidth = TEXSEA ? Math.min(.9, 1.4 / z) : Math.min(.6, 1 / z); cx.stroke(lp);")
# 放大時原本每塊地會畫三個小圖示代表地形，有質感之後不用了（高山和關口的圖示留著）
sub("if (z >= 2.6) for (const P of vis) { if (!P.ter || P.ter >= 5) continue;", "if (z >= 2.6 && !TEXP[1]) for (const P of vis) { if (!P.ter || P.ter >= 5) continue;")

# ---- 第二批：擺在地上的小圖（城、要塞、旗、營地、資源點、山、樹、關口） ----
sub("function resize() {", """const SPR = {}; if (new URLSearchParams(location.search).get('tex') !== '0' && new URLSearchParams(location.search).get('spr') !== '0') ['castle', 'holycity', 'town', 'fort', 'flag', 'camp', 'stockade', 'farm', 'lumber', 'quarry', 'goldmine', 'mountain', 'trees', 'pass'].forEach(n => { const im = new Image(); im.onload = () => { SPR[n] = im; mapDirty = true; }; im.src = 'tex/spr_' + n + '.webp'; });
// 畫一張小圖：r 是半個寬度；ring 有給就在腳下畫一圈那個顏色（看得出是誰的）。圖還沒載好回傳 false，呼叫的地方就照舊畫
function spr(n, x, y, r, ring, line) { const im = SPR[n]; if (!im) return false; cx.fillStyle = '#00000038'; cx.beginPath(); cx.ellipse(x, y + r * .6, r * .95, r * .34, 0, 0, 7); cx.fill(); if (ring) { cx.fillStyle = ring; cx.strokeStyle = line || '#0b151d'; cx.lineWidth = r * .09; cx.beginPath(); cx.ellipse(x, y + r * .52, r * 1.08, r * .46, 0, 0, 7); cx.fill(); cx.stroke(); } cx.drawImage(im, x - r, y - r * 1.15, r * 2, r * 2); return true; }
// 旗子：白旗染成聯盟的顏色（只染白色的布，旗桿和石頭不染），每種顏色做一次存起來
const FLAGC = {}; function flagSpr(col) { let c = FLAGC[col]; if (c) return c; const im = SPR.flag; if (!im) return null; c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 128, 128); try { g.fillStyle = col; g.fillRect(0, 0, 1, 1); const k = g.getImageData(0, 0, 1, 1).data, R = k[0], Gn = k[1], B = k[2]; g.clearRect(0, 0, 1, 1); g.drawImage(im, 0, 0, im.width / 128, im.height / 128, 0, 0, 1, 1); const d = g.getImageData(0, 0, 128, 128), a = d.data; for (let i = 0; i < a.length; i += 4) { const mx = Math.max(a[i], a[i + 1], a[i + 2]), mn = Math.min(a[i], a[i + 1], a[i + 2]); if (mn > 120 && mx - mn < 46) { a[i] = a[i] * R / 255; a[i + 1] = a[i + 1] * Gn / 255; a[i + 2] = a[i + 2] * B / 255; } } g.putImageData(d, 0, 0); } catch (e) {} return FLAGC[col] = c; }
function resize() {""")
sub("function castle(x, y, s, fill, line) {", "function castle(x, y, s, fill, line, k) { if (k && spr(k, x, y, s * (k === 'holycity' ? 1.9 : k === 'town' ? 1.5 : 1.6), k === 'castle' ? fill : null, line)) return;")
sub("castle(x, y, s, pl === 0 ? '#ffffff' : plCol(pl), pl === 0 ? '#f0d48a' : '#0b151d'); if (pl === 0) {", "castle(x, y, s, pl === 0 ? '#ffffff' : plCol(pl), pl === 0 ? '#f0d48a' : '#0b151d', 'castle'); if (SPR.castle) {} else if (pl === 0) {")
sub("x, y - s - Math.max(1.2, Math.min(6, 10 / z)) * .75,", "x, y - s * (SPR.castle ? 2 : 1) - Math.max(1.2, Math.min(6, 10 / z)) * .75,")
sub("castle(x, y, s, c.holy ? '#f0d48a' : c.lv === 1 ? '#d9d2bb' : '#f4efe0', '#1b1608');", "castle(x, y, s, c.holy ? '#f0d48a' : c.lv === 1 ? '#d9d2bb' : '#f4efe0', '#1b1608', c.holy ? 'holycity' : 'town');")
sub("x, y - s - Math.max(1.2, Math.min(7, (c.holy ? 11.5 : 10) / z)) * .7,", "x, y - s * (SPR.town ? (c.holy ? 2.3 : 1.9) : 1) - Math.max(1.2, Math.min(7, (c.holy ? 11.5 : 10) / z)) * .7,")
# 資源點、野蠻人
sub("if (ND[p]) { cx.fillStyle = RCOL[ND[p] - 1]; cx.beginPath(); cx.rect(x - s, y - s, s * 2, s * 2); cx.fill(); cx.stroke(); cx.fillStyle = '#10202b'; cx.font = '700 ' + s * 1.35 + 'px system-ui'; cx.fillText(RCH[ND[p] - 1], x, y + s * .1); }",
    "if (ND[p]) { if (!spr(['farm', 'lumber', 'quarry', 'goldmine'][ND[p] - 1], x, y, s * (z < 2.2 ? 1.12 : 1.5))) { cx.fillStyle = RCOL[ND[p] - 1]; cx.beginPath(); cx.rect(x - s, y - s, s * 2, s * 2); cx.fill(); cx.stroke(); cx.fillStyle = '#10202b'; cx.font = '700 ' + s * 1.35 + 'px system-ui'; cx.fillText(RCH[ND[p] - 1], x, y + s * .1); } }")
sub("else { cx.fillStyle = fort ? '#6e1f1f' : '#b23a30'; cx.beginPath(); cx.arc(x, y, s * 1.1, 0, 7); cx.fill(); cx.stroke(); cx.fillStyle = '#fff'; cx.font = '700 ' + s * 1.3 + 'px system-ui'; cx.fillText(fort ? '寨' : '蠻', x, y + s * .1); }",
    "else if (!spr(fort ? 'stockade' : 'camp', x, y, s * (z < 2.2 ? 1.15 : 1.55), '#c0392bd9')) { cx.fillStyle = fort ? '#6e1f1f' : '#b23a30'; cx.beginPath(); cx.arc(x, y, s * 1.1, 0, 7); cx.fill(); cx.stroke(); cx.fillStyle = '#fff'; cx.font = '700 ' + s * 1.3 + 'px system-ui'; cx.fillText(fort ? '寨' : '蠻', x, y + s * .1); }")
sub("cx.fillRect(x - w / 2, y + s * 1.25, w, fs * 1.2); cx.fillStyle = '#fff'; cx.fillText(t, x, y + s * 1.25 + fs * .64);", "{ const ly = y + s * (SPR.camp ? 1.5 : 1.25); cx.fillRect(x - w / 2, ly, w, fs * 1.2); cx.fillStyle = '#fff'; cx.fillText(t, x, ly + fs * .64); }")
# 聯盟要塞
sub("cx.fillStyle = alCol(O[p]); cx.strokeStyle = '#0b151d'; cx.lineWidth = s * .16; cx.beginPath(); cx.moveTo(x - s * .8, y + s * .8);",
    "if (spr('fort', x, y, s * 1.5, alCol(O[p]))) { if (z >= 2) label(G.AL[O[p]].nm + '要塞', x, y - s * 2.2, Math.max(1.2, Math.min(5.5, 9 / z)), '#fff'); } else { cx.fillStyle = alCol(O[p]); cx.strokeStyle = '#0b151d'; cx.lineWidth = s * .16; cx.beginPath(); cx.moveTo(x - s * .8, y + s * .8);")
sub("label(G.AL[O[p]].nm + '要塞', x, y - s * 1.7, Math.max(1.2, Math.min(5.5, 9 / z)), '#fff'); }", "label(G.AL[O[p]].nm + '要塞', x, y - s * 1.7, Math.max(1.2, Math.min(5.5, 9 / z)), '#fff'); } }")
# 聯盟旗子
sub("cx.strokeStyle = mf ? '#ffffff' : '#0b151d'; cx.lineWidth = s * .22; cx.beginPath(); cx.moveTo(x - s * .5, y + s);",
    "const fc = flagSpr(alCol(O[p])); if (fc) { const r = s * 1.5; cx.fillStyle = '#00000038'; cx.beginPath(); cx.ellipse(x - r * .3, y + r * .78, r * .5, r * .18, 0, 0, 7); cx.fill(); cx.drawImage(fc, x - r, y - r * 1.15, r * 2, r * 2); } else { cx.strokeStyle = mf ? '#ffffff' : '#0b151d'; cx.lineWidth = s * .22; cx.beginPath(); cx.moveTo(x - s * .5, y + s);")
sub("cx.lineTo(x - s * .5, y); cx.closePath(); cx.fill(); cx.stroke(); } }", "cx.lineTo(x - s * .5, y); cx.closePath(); cx.fill(); cx.stroke(); } } }")
# 高山、關口、樹叢
sub("function terGlyph(t, x, y, u) { if (t === 5) {", "function terGlyph(t, x, y, u) { if (t === 5 && spr('mountain', x, y, u * 2.3)) return; if (t === 5) {")
sub("if (z >= 2.6 && !TEXP[1]) for (const P of vis) {", """if (SPR.pass && z >= 1.2) for (const P of vis) if (P.ter === 6 && KD[P.id] !== 4 && CT[P.id] < 0 && !cityOf(P.id)) spr('pass', P.x, P.y, Math.max(1.8, Math.min(P.x1 - P.x0, P.y1 - P.y0) * .3));
  if (SPR.trees && z >= 1.8) for (const P of vis) if (P.ter === 1 && !ND[P.id] && !BB[P.id] && CT[P.id] < 0 && !cityOf(P.id) && KD[P.id] !== 2) { const bw = P.x1 - P.x0, bh = P.y1 - P.y0, u = Math.min(bw, bh) * .17; spr('trees', P.x + bw * .2, P.y - bh * .16, u * .85); spr('trees', P.x - bw * .2, P.y + bh * .1, u); }
  if (z >= 2.6 && !TEXP[1]) for (const P of vis) {""")
# 每塊地之間的線弄淡，地面才會連成一片
sub("cx.strokeStyle = '#00000038'; for (const P of vis) cx.stroke(P.path);", "cx.strokeStyle = TEXP[0] ? '#0000000e' : '#00000038'; if (!TEXP[0] || z >= 3.2) for (const P of vis) cx.stroke(P.path);")
# 拉遠時不要擠成一團：資源點和小營地放大到 2.5 倍以上才出現，等級數字 3 倍以上才出現；城、要塞、城寨照舊
sub("if (z >= 1.5 && (ND[p] || BB[p])) {", "if (z >= (SPR.camp && !(BB[p] >= 100) ? 2.5 : 1.5) && (ND[p] || BB[p])) {")
sub("if (z >= 2.2) { const t = fort ? '城寨' :", "if (z >= (SPR.camp && !fort ? 3 : 2.2)) { const t = fort ? '城寨' :")
# 海的底色（圖還沒載好、或畫面外面露出來的地方）跟新的海一樣
sub("function resize() {", "const SEAC = '#1f7391';\nfunction resize() {")
sub("cx.fillStyle = '#1d4259'; cx.fillRect(0, 0, w, h);", "cx.fillStyle = SEAC; cx.fillRect(0, 0, w, h);")
sub("cx.fillStyle = '#1d4259'; cx.fillRect(0, 0, VW, VH);", "cx.fillStyle = SEAC; cx.fillRect(0, 0, VW, VH);")
# 光：左上角一片暖黃的光、四個角暗一點，跟武將頁傍晚的光同一個方向。蓋在地圖上面、按鈕下面，不擋手指
sub("#mapwrap{position:relative;flex:1;min-height:150px;overflow:hidden;background:var(--sea)}", "#mapwrap{position:relative;flex:1;min-height:150px;overflow:hidden;background:#1f7391}#cv+#glow,#glow{position:absolute;inset:0;pointer-events:none;background:radial-gradient(120% 130% at 12% 0%,rgba(255,206,120,.22) 0,rgba(255,190,110,.08) 38%,rgba(0,0,0,0) 60%),radial-gradient(130% 120% at 50% 45%,rgba(0,0,0,0) 55%,rgba(45,18,30,.34) 100%)}")
sub('<div id="mapwrap"><canvas id="cv"></canvas>', '<div id="mapwrap"><canvas id="cv"></canvas><div id="glow"></div>')

# ---- 拉遠變成古地圖：放大倍率小於 1.7 時，畫成羊皮紙上的手繪地圖；放大之後紙的顏色慢慢退掉，變成立體的 ----
sub("function resize() {", """let PAPER = false, PAPT = null; const PAPERON = new URLSearchParams(location.search).get('paper') !== '0', PZ = 1.7, PLAND = '#ead8ad', PSEA = '#c5cdb4', PINK = '#3f2b18', PWASH = [null, '#6f9a4e', '#c2c46a', '#a8855c', '#e2bb5c', '#8a8078', '#a8855c'];
// 紙的質感：一小張有斑點和纖維的半透明圖，重複蓋在陸地和海上
{ const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 2600; i++) { g.fillStyle = rnd() < .5 ? 'rgba(90,60,25,' + (rnd() * .07).toFixed(3) + ')' : 'rgba(255,248,225,' + (rnd() * .09).toFixed(3) + ')'; const r = rnd() * 2.2 + .3; g.fillRect(rnd() * 256, rnd() * 256, r, r); } g.strokeStyle = 'rgba(90,60,25,.05)'; g.lineWidth = .6; for (let i = 0; i < 90; i++) { const x = rnd() * 256, y = rnd() * 256, a = rnd() * 6.3, l = 6 + rnd() * 18; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } PAPT = g.createPattern(c, 'repeat'); PAPT.setTransform(new DOMMatrix().scale(.22)); }
// 海上的羅盤和放射線（古航海圖的畫法）。位置用整張地圖的比例定，畫在大西洋、印度洋、太平洋
let PDECO = null; function paperDeco(x0, y0, x1, y1, z) { if (!PDECO) { let ax = 1e9, bx = -1e9, ay = 1e9, by = -1e9; for (const P of PR) { if (P.x0 < ax) ax = P.x0; if (P.x1 > bx) bx = P.x1; if (P.y0 < ay) ay = P.y0; if (P.y1 > by) by = P.y1; } const W = bx - ax, H = by - ay; PDECO = [[.035, .52, 1], [.50, .93, .8], [.93, .62, 1], [.30, .05, .7]].map(([u, v, k]) => [ax + W * u, ay + H * v, k * H * .035]); }
  for (const [X, Y, R] of PDECO) { if (X < x0 - 260 || X > x1 + 260 || Y < y0 - 260 || Y > y1 + 260) continue; cx.strokeStyle = PINK; cx.globalAlpha = .13; cx.lineWidth = Math.max(.25, .5 / z); cx.beginPath(); for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8; cx.moveTo(X + Math.cos(a) * R * 1.15, Y + Math.sin(a) * R * 1.15); cx.lineTo(X + Math.cos(a) * R * 16, Y + Math.sin(a) * R * 16); } cx.stroke();
    cx.globalAlpha = .8; cx.lineWidth = R * .05; cx.beginPath(); cx.arc(X, Y, R * 1.12, 0, 7); cx.stroke(); cx.beginPath(); cx.arc(X, Y, R * .98, 0, 7); cx.stroke();
    for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 - Math.PI / 2, L = i % 2 ? R * .55 : R * .95, b = Math.PI / (i % 2 ? 9 : 7); cx.fillStyle = i % 2 ? '#8a6a3c' : (i === 0 ? '#9b2c1f' : PINK); cx.beginPath(); cx.moveTo(X + Math.cos(a) * L, Y + Math.sin(a) * L); cx.lineTo(X + Math.cos(a - b) * R * .22, Y + Math.sin(a - b) * R * .22); cx.lineTo(X, Y); cx.closePath(); cx.fill(); cx.fillStyle = '#ead8ad'; cx.beginPath(); cx.moveTo(X + Math.cos(a) * L, Y + Math.sin(a) * L); cx.lineTo(X + Math.cos(a + b) * R * .22, Y + Math.sin(a + b) * R * .22); cx.lineTo(X, Y); cx.closePath(); cx.fill(); cx.stroke(); } cx.globalAlpha = 1; } }
function resize() {""")
sub("LY = { x: cam.x, y: cam.y, z, w, h, lq: !!lq }; cx = layerCx; cx.setTransform(LD, 0, 0, LD, 0, 0); cx.fillStyle = SEAC;", "LY = { x: cam.x, y: cam.y, z, w, h, lq: !!lq }; PAPER = PAPERON && !!TEXP[0] && z < PZ; cx = layerCx; cx.setTransform(LD, 0, 0, LD, 0, 0); cx.fillStyle = PAPER ? PSEA : SEAC;")
sub("{ const base = !!TEXP[0], soft = base && !lq && z >= .9, edge = new Map();", "if (PAPER) { cx.fillStyle = PLAND; cx.fill(lp); cx.fillStyle = PAPT; cx.fill(lp); byT.forEach((q, t) => { if (!t) return; cx.globalAlpha = .36; cx.fillStyle = PWASH[t]; cx.fill(q); }); cx.globalAlpha = 1; } else { const base = !!TEXP[0], soft = base && !lq && z >= .9, edge = new Map();")
sub("cx.fillStyle = f; cx.fill(q); }); } byO.forEach", "cx.fillStyle = f; cx.fill(q); }); } /* 剛放大的時候，紙的顏色慢慢退掉 */ if (!PAPER && PAPERON && TEXP[0] && z < PZ + .9) { cx.globalAlpha = (PZ + .9 - z) / .9 * .45; cx.fillStyle = PLAND; cx.fill(lp); cx.globalAlpha = 1; } byO.forEach")
sub("cx.globalAlpha = me ? .6 : .58;", "cx.globalAlpha = PAPER ? .42 : me ? .6 : .58;")
sub("sea.addPath(lp); cx.fillStyle = TEXSEA || SEAC; cx.fill(sea, 'evenodd'); if (TEXSEA && !lq) {", "sea.addPath(lp); cx.fillStyle = PAPER ? PSEA : TEXSEA || SEAC; cx.fill(sea, 'evenodd'); if (PAPER) { cx.fillStyle = PAPT; cx.fill(sea, 'evenodd'); if (!lq) { /* 岸邊一圈一圈往外淡掉的墨線 */ cx.save(); cx.clip(sea, 'evenodd'); cx.strokeStyle = '#5a4127'; cx.lineJoin = 'round'; for (const [wd, al] of [[12, .06], [8, .08], [4.8, .11], [2.2, .16]]) { cx.globalAlpha = al; cx.lineWidth = wd; cx.stroke(lp); } cx.restore(); cx.globalAlpha = 1; paperDeco(x0, y0, x1, y1, z); } } else if (TEXSEA && !lq) {")
sub("cx.strokeStyle = TEXSEA ? '#f6e7b4' : '#0b151dbb'; cx.lineWidth = TEXSEA ? Math.min(.9, 1.4 / z) : Math.min(.6, 1 / z);", "cx.strokeStyle = PAPER ? PINK : TEXSEA ? '#f6e7b4' : '#0b151dbb'; cx.lineWidth = PAPER ? Math.min(1.2, 1.3 / z) : TEXSEA ? Math.min(.9, 1.4 / z) : Math.min(.6, 1 / z);")
sub("const im = SPR[n]; if (!im) return false;", "const im = SPR[n]; if (!im || PAPER) return false;")
sub("function flagSpr(col) { let c = FLAGC[col];", "function flagSpr(col) { if (PAPER) return null; let c = FLAGC[col];")
sub("if (SPR.castle) {} else if (pl === 0) {", "if (SPR.castle && !PAPER) {} else if (pl === 0) {")
sub("y - s * (SPR.castle ? 2 : 1) -", "y - s * (SPR.castle && !PAPER ? 2 : 1) -")
sub("y - s * (SPR.town ? (c.holy ? 2.3 : 1.9) : 1) -", "y - s * (SPR.town && !PAPER ? (c.holy ? 2.3 : 1.9) : 1) -")
# 古地圖上的字：襯線字（像毛筆、像印刷的古書），深褐色的墨，外面一圈紙的顏色
sub("function label(t, x, y, fs, col) { cx.font = '700 ' + fs + 'px system-ui';", "function label(t, x, y, fs, col) { if (PAPER) { cx.font = '700 ' + fs * 1.05 + 'px \"Noto Serif TC\",\"Noto Serif CJK TC\",\"Songti TC\",\"PMingLiU\",serif'; cx.lineWidth = fs * .3; cx.strokeStyle = '#f1e2bdee'; cx.strokeText(t, x, y); cx.fillStyle = col === '#f0d48a' || col === '#ffd166' ? '#8a1f14' : PINK; cx.fillText(t, x, y); return; } cx.font = '700 ' + fs + 'px system-ui';")
open('/home/claude/apps/hegemony/tex.html', 'w', encoding='utf-8').write(s)
print('tex.html', len(s))
