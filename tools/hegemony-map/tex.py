# 從正式版 index.html 產生「地面有質感」的試看版 tex.html（另一個存檔，不會動到正式版的進度）
import re
s = open('/home/claude/apps/hegemony/index.html', encoding='utf-8').read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
sub("const SAVE = 'hegemony_v9';", "const SAVE = 'hegemony_tex1';")
sub("<title>", "<meta name=\"robots\" content=\"noindex\"><title>")
# 質感：每種地形一張 512 的小圖，重複鋪。TEXW＝一張圖在地圖上佔多寬（地圖單位）
sub("function resize() {", """const TEXN = ['plain', 'forest', 'steppe', 'hills', 'desert', 'peak', 'hills'], TEXP = [], TEXW = +(new URLSearchParams(location.search).get('tw')) || 64; let TEXSEA = null;
if (new URLSearchParams(location.search).get('tex') !== '0') [...new Set(TEXN), 'sea'].forEach(n => { const im = new Image(); im.onload = () => { const p = document.createElement('canvas').getContext('2d').createPattern(im, 'repeat'); p.setTransform(new DOMMatrix().scale((n === 'sea' ? TEXW * 2 : TEXW) / im.width)); if (n === 'sea') TEXSEA = p; TEXN.forEach((m, i) => { if (m === n) TEXP[i] = p; }); mapDirty = true; }; im.src = 'tex/ter_' + n + '.webp'; });
function resize() {""")
# 塗地：先照地形鋪質感，再把有主的地蓋一層半透明的聯盟顏色
sub("{ const by = new Map(); for (const P of vis) { const o = O[P.id], f = fillOf(o < 0 && CT[P.id] >= 0 ? alOf(CT[P.id]) : o, P.ter); let q = by.get(f); if (!q) by.set(f, q = new Path2D()); q.addPath(P.path); } by.forEach((q, f) => { cx.fillStyle = f; cx.fill(q); }); }",
    "{ const byT = new Map(), byO = new Map(); for (const P of vis) { const o0 = O[P.id], o = o0 < 0 && CT[P.id] >= 0 ? alOf(CT[P.id]) : o0; let q = byT.get(P.ter); if (!q) byT.set(P.ter, q = new Path2D()); q.addPath(P.path); if (o >= 0) { let r = byO.get(o); if (!r) byO.set(o, r = new Path2D()); r.addPath(P.path); } } byT.forEach((q, t) => { cx.fillStyle = TEXP[t] || TERC[t]; cx.fill(q); }); byO.forEach((q, o) => { const me = G && o === ME().al; cx.globalAlpha = me ? .6 : .58; cx.fillStyle = me ? MYCOL : alCol(o); cx.fill(q); }); cx.globalAlpha = 1; }")
# 海
sub("sea.addPath(lp); cx.fillStyle = '#1d4259'; cx.fill(sea, 'evenodd'); }", "sea.addPath(lp); cx.fillStyle = TEXSEA || '#1d4259'; cx.fill(sea, 'evenodd'); }")
# 放大時原本每塊地會畫三個小圖示代表地形，有質感之後不用了（高山和關口的圖示留著）
sub("if (z >= 2.6) for (const P of vis) { if (!P.ter || P.ter >= 5) continue;", "if (z >= 2.6 && !TEXP[1]) for (const P of vis) { if (!P.ter || P.ter >= 5) continue;")
open('/home/claude/apps/hegemony/tex.html', 'w', encoding='utf-8').write(s)
print('tex.html', len(s))
