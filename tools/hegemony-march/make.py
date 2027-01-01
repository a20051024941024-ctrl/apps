# 從正式版 hegemony/index.html 產生試看頁 hegemony/march.html：大地圖上的小兵（行軍、紮營、圍城）和打城的火、煙。
# 用法：在 apps 資料夾裡跑 python3 tools/hegemony-march/make.py。正式版不會被改。
import re, sys, pathlib
src = pathlib.Path('hegemony/index.html').read_text(encoding='utf8')
def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:60], s.count(a))
    return s.replace(a, b)
s = src
s = rep(s, '<title>列國會盟</title>', '<title>列國會盟（行軍試看）</title>')
s = rep(s, 'hegemony_v9', 'hegemony_v9r')          # 存檔跟正式版分開

FX = r'''
// ================= 試看：大地圖上的小兵 =================
// 拉近（MZ 以上）才畫。每支部隊畫幾個小兵代表：走路時在頭像後面排成兩排，停著時圍一圈，交戰時圍著那塊地。
// 小兵只是畫出來看的，不影響任何計算，也不存進存檔。
const MZ = 3, MZ_FAR = 4, MDIR = new WeakMap(), SMK = new Map(), SPR = new Map(); let SGP = new Set(), MST = { armies: 0, sols: 0, fires: 0, smokes: 0 };
// 小小的、一大群：100 人畫 9 個、500 人 20 個、1500 人 35 個，最多 40 個（不相干的部隊最多 14 個）
const solN = n => Math.max(8, Math.min(40, Math.round(Math.sqrt(n) * .9)));
// 每一種小兵（兵種、顏色、朝向、動作）只畫一次存成小圖，之後用貼的，人多也不會慢
const SPU = 16, SPF = [[0, 1, 0], [Math.PI / 2, 1, 0], [Math.PI, 1, 0], [Math.PI * 1.5, 1, 0], [0, 0, 0], [0, 0, .85]];
function spr(ty, col, face, fr, flag) { const k = ty + col + face + fr + (flag ? 'f' : ''); let c = SPR.get(k); if (c) return c; c = document.createElement('canvas'); c.width = c.height = SPU * 6; const keep = cx; cx = c.getContext('2d'); const f = SPF[fr]; drawSol(SPU * 3, SPU * 3.7, SPU, ty, col, face, f[0], flag, f[1], f[2]); cx = keep; SPR.set(k, c); return c; }
const mrnd = (i, k) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
function drawSol(px, py, s, ty, col, face, ph, flag, walk, lunge) {
  const bob = walk ? -Math.abs(Math.sin(ph)) * s * .2 : 0, sw = walk ? Math.sin(ph) * s * .32 : 0, y = py + bob, lw = Math.max(.12, s * .16);
  cx.fillStyle = 'rgba(8,16,22,.28)'; cx.beginPath(); cx.ellipse(px, py + s * .95, s * (ty === 2 ? 1.05 : .55), s * .22, 0, 0, 7); cx.fill();
  cx.lineCap = 'round'; cx.lineWidth = lw; cx.strokeStyle = '#1a2129';
  if (ty === 2) { // 騎兵：馬＋人
    cx.strokeStyle = '#3d2a18'; cx.beginPath(); cx.moveTo(px - s * .55, y + s * .35); cx.lineTo(px - s * .55 - sw, py + s * .95); cx.moveTo(px + s * .55, y + s * .35); cx.lineTo(px + s * .55 + sw, py + s * .95); cx.stroke();
    cx.fillStyle = '#7a5231'; cx.beginPath(); cx.ellipse(px, y + s * .25, s * .95, s * .42, 0, 0, 7); cx.fill(); cx.beginPath(); cx.arc(px + face * s * .95, y - s * .12, s * .3, 0, 7); cx.fill();
    cx.fillStyle = col; cx.fillRect(px - s * .3, y - s * .75, s * .6, s * .75); cx.strokeStyle = '#1a2129'; cx.lineWidth = lw * .7; cx.strokeRect(px - s * .3, y - s * .75, s * .6, s * .75);
    cx.fillStyle = '#e8c9a0'; cx.beginPath(); cx.arc(px, y - s * 1.0, s * .27, 0, 7); cx.fill(); cx.fillStyle = '#9aa3ab'; cx.beginPath(); cx.arc(px, y - s * 1.05, s * .29, Math.PI, 0); cx.fill();
    cx.strokeStyle = '#d9d2bb'; cx.lineWidth = lw * .8; cx.beginPath(); cx.moveTo(px + face * s * .2, y - s * .3); cx.lineTo(px + face * s * (1.3 + (lunge || 0)), y - s * (.9 - (lunge || 0) * .5)); cx.stroke();
  } else {
    cx.beginPath(); cx.moveTo(px - s * .15, y + s * .35); cx.lineTo(px - s * .15 - sw, py + s * .95); cx.moveTo(px + s * .15, y + s * .35); cx.lineTo(px + s * .15 + sw, py + s * .95); cx.stroke();
    cx.fillStyle = col; cx.fillRect(px - s * .36, y - s * .4, s * .72, s * .8); cx.lineWidth = lw * .7; cx.strokeRect(px - s * .36, y - s * .4, s * .72, s * .8);
    cx.fillStyle = '#e8c9a0'; cx.beginPath(); cx.arc(px, y - s * .68, s * .3, 0, 7); cx.fill(); cx.fillStyle = '#9aa3ab'; cx.beginPath(); cx.arc(px, y - s * .74, s * .32, Math.PI, 0); cx.fill();
    if (ty === 0) { cx.strokeStyle = '#d9d2bb'; cx.lineWidth = lw * .8; cx.beginPath(); cx.moveTo(px + face * s * .45, y + s * .4); cx.lineTo(px + face * s * (.45 + (lunge || 0) * .8), y - s * (1.25 - (lunge || 0) * .7)); cx.stroke();
      cx.fillStyle = '#d9d2bb'; cx.beginPath(); cx.arc(px + face * s * .3, y + s * .02, s * .3, 0, 7); cx.fill(); cx.strokeStyle = '#1a2129'; cx.lineWidth = lw * .6; cx.stroke(); cx.fillStyle = col; cx.beginPath(); cx.arc(px + face * s * .3, y + s * .02, s * .12, 0, 7); cx.fill(); }
    else { cx.strokeStyle = '#6b4322'; cx.lineWidth = lw; cx.beginPath(); cx.arc(px + face * s * .3, y - s * .05, s * .55, -Math.PI / 2 + (face > 0 ? 0 : Math.PI) - .2, Math.PI / 2 + (face > 0 ? 0 : Math.PI) + .2, face < 0); cx.stroke(); }
  }
  if (flag) { cx.strokeStyle = '#2a2018'; cx.lineWidth = lw * .8; cx.beginPath(); cx.moveTo(px - face * s * .4, y + s * .3); cx.lineTo(px - face * s * .4, y - s * 2.3); cx.stroke(); const w = Math.sin(ph * .7) * s * .12;
    cx.fillStyle = col; cx.beginPath(); cx.moveTo(px - face * s * .4, y - s * 2.3); cx.lineTo(px - face * s * (.4 + 1.1), y - s * 2.05 + w); cx.lineTo(px - face * s * .4, y - s * 1.65); cx.closePath(); cx.fill(); cx.strokeStyle = '#1a2129'; cx.lineWidth = lw * .5; cx.stroke(); }
}
function marchDraw(z, now, x0, x1, y0, y1) {
  MST.armies = 0; MST.sols = 0; if (z < MZ) return; const r0 = tokR(), s = r0 * .27, pad = r0 * 9, list = [], W = s * 6;
  for (const a of G.A) { if (a.dead) continue; const rel = relOf(a), close = a.o === 0 || rel === 1 || rel === 2; if (z < (close ? MZ : MZ_FAR)) continue;
    const [x, y] = tokPos(a); if (x < x0 - pad || x > x1 + pad || y < y0 - pad || y > y1 + pad) continue; const nT = tot(a.n); if (nT <= 0) continue;
    const cnt = Math.min(solN(nT), close ? 40 : 14), col = a.o === 0 && alOf(0) < 0 ? '#dfe7ee' : plCol(a.o), ty = []; for (let k = 0; k < 3; k++) { const c = Math.round(cnt * a.n[k] / nT); for (let i = 0; i < c; i++) ty.push(k); } while (ty.length < cnt) ty.push(domOf(a.n)); ty.length = cnt;
    const moving = a.to >= 0 || a.path.length > 0, fight = a.st === 'fight' || a.st === 'duel', id = a.id || 0, fl = i => i % 12 === 0; MST.armies++;
    if (moving) { const T = PR[a.to >= 0 ? a.to : a.path[0]]; let dx = T.x - x, dy = T.y - y; const L = Math.hypot(dx, dy); if (L > .05) { dx /= L; dy /= L; MDIR.set(a, [dx, dy]); } else { const o = MDIR.get(a) || [1, 0]; dx = o[0]; dy = o[1]; }
      const face = dx >= 0 ? 1 : -1, wide = cnt > 24 ? 5 : cnt > 12 ? 4 : 3; for (let i = 0; i < cnt; i++) { const row = Math.floor(i / wide), sd = (i % wide) - (wide - 1) / 2, b = r0 * 1.5 + row * s * 2.0 + (mrnd(i, id) - .5) * s * .7, lat = sd * s * 1.7 + (mrnd(i, id + 7) - .5) * s * .6;
        list.push([x - dx * b - dy * lat, y - dy * b + dx * lat + r0 * .3, ty[i], col, face, Math.floor(now / 130 + i * .9 + id) % 4, fl(i)]); } }
    else if (fight) { const C = PR[a.at], base = (id * 2.399) % 6.283; for (let i = 0; i < cnt; i++) { const arch = ty[i] === 1, ang = base + (mrnd(i, id) - .5) * 3.4, lg = Math.sin(now / 170 + i * 1.7 + id) > .3, R = r0 * ((arch ? 3.3 : 1.9) + mrnd(i, id + 3) * (arch ? 1.1 : 1.2)), px = C.x + Math.cos(ang) * R, py = C.y + Math.sin(ang) * R * .7, face = px <= C.x ? 1 : -1;
        list.push([px, py, ty[i], col, face, arch ? 4 : lg ? 5 : 4, fl(i)]);
        if (arch && i % 2 === 0) { const t = (now / 650 + i * .37 + id * .11) % 1, t2 = Math.min(1, t + .07), hgt = r0 * 1.1; list.push([px + (C.x - px) * t, py + (C.y - py) * t - Math.sin(t * Math.PI) * hgt, px + (C.x - px) * t2, py + (C.y - py) * t2 - Math.sin(t2 * Math.PI) * hgt, 'arrow']); } } }
    else { const bld = building(a), wide = cnt > 24 ? 8 : cnt > 12 ? 6 : 5; for (let i = 0; i < cnt; i++) { const row = Math.floor(i / wide), sd = (i % wide) - (wide - 1) / 2, px = x + sd * s * 1.9 + (mrnd(i, id) - .5) * s * .8, py = y + r0 * 1.9 + row * s * 1.5 + (mrnd(i, id + 5) - .5) * s * .5; list.push([px, py, ty[i], col, px <= x ? 1 : -1, bld && Math.sin(now / 150 + i * 2) > .2 ? 5 : 4, fl(i)]); } } }
  list.sort((p, q) => p[1] - q[1]); for (const f of list) { if (f[4] === 'arrow') { cx.strokeStyle = '#2a2018'; cx.lineWidth = Math.max(.08, s * .14); cx.beginPath(); cx.moveTo(f[0], f[1]); cx.lineTo(f[2], f[3]); cx.stroke(); continue; } cx.drawImage(spr(f[2], f[3], f[4], f[5], f[6]), f[0] - W / 2, f[1] - W * .617, W, W); MST.sols++; } }
// 被打的地：火和煙，守備掉越多火越大；打完（不管誰贏）再冒 15 秒的煙。拉遠只剩一團火光。
function siegeFx(z, now, inV) {
  MST.fires = 0; MST.smokes = 0; const cur = new Set(siege.keys()); for (const p of SGP) if (!cur.has(p)) SMK.set(p, now + 15000); SGP = cur; for (const [p, t] of SMK) if (t < now || cur.has(p)) SMK.delete(p);
  const sz = Math.max(1.3, Math.min(6, 13 / z));
  const smoke = (P, k, a0) => { const t = (now / 1700 + k * .31) % 1; cx.globalAlpha = (1 - t) * a0; cx.fillStyle = '#3a3f45'; cx.beginPath(); cx.arc(P.x + Math.sin(k * 2.1 + t * 3) * sz * .5 + (k - 1.5) * sz * .3, P.y - sz * .6 - t * sz * 3.2, sz * (.35 + t * .6), 0, 7); cx.fill(); cx.globalAlpha = 1; };
  for (const p of cur) { const P = PR[p]; if (!inV(P)) continue; const m = milMax(p), f = m > 0 ? Math.max(0, Math.min(1, 1 - D[p] / m)) : 1; MST.fires++;
    cx.globalAlpha = .22 + .1 * Math.sin(now / 130); cx.fillStyle = '#ff8a2a'; cx.beginPath(); cx.arc(P.x, P.y, sz * (1.5 + f), 0, 7); cx.fill(); cx.globalAlpha = 1; if (z < 2) continue;
    const nf = 1 + Math.round(f * 4); for (let k = 0; k < nf; k++) { const fx = P.x + (k - (nf - 1) / 2) * sz * .5, h = sz * (.7 + f * .9) * (.8 + .25 * Math.sin(now / 80 + k * 1.9)), by = P.y + sz * .15 - (k % 2) * sz * .2;
      cx.fillStyle = '#f0741e'; cx.beginPath(); cx.moveTo(fx - sz * .28, by); cx.quadraticCurveTo(fx - sz * .3, by - h * .5, fx + Math.sin(now / 100 + k) * sz * .08, by - h); cx.quadraticCurveTo(fx + sz * .3, by - h * .5, fx + sz * .28, by); cx.closePath(); cx.fill();
      cx.fillStyle = '#ffd54a'; cx.beginPath(); cx.moveTo(fx - sz * .13, by); cx.quadraticCurveTo(fx - sz * .14, by - h * .3, fx, by - h * .55); cx.quadraticCurveTo(fx + sz * .14, by - h * .3, fx + sz * .13, by); cx.closePath(); cx.fill(); }
    for (let k = 0; k < 2 + Math.round(f * 2); k++) smoke(P, k, .5); }
  for (const [p] of SMK) { const P = PR[p]; if (!inV(P)) continue; MST.smokes++; if (z < 2) continue; for (let k = 0; k < 3; k++) smoke(P, k, .42 * Math.min(1, (SMK.get(p) - now) / 4000)); } }
window.__M = { solN, get sprites() { return SPR.size; }, get st() { return MST; }, get SMK() { return SMK; }, MZ, MZ_FAR };
'''
s = rep(s, '// ---- 介面 ----\nfunction popup(', FX + '// ---- 介面 ----\nfunction popup(')
s = rep(s, "  const r0 = tokR(), my = ME().al; for (const a of G.A) { const [x, y] = tokPos(a);", "  siegeFx(z, now, inV); marchDraw(z, now, x0, x1, y0, y1);\n  const r0 = tokR(), my = ME().al; for (const a of G.A) { const [x, y] = tokPos(a);")
s = rep(s, '</body>', '<div style="position:fixed;left:calc(env(safe-area-inset-left) + 6px);bottom:calc(env(safe-area-inset-bottom) + 4px);z-index:99;background:#b3261e;color:#fff;font:700 11px/1.2 system-ui;padding:3px 8px;border-radius:999px;pointer-events:none;opacity:.9">行軍試看版</div>\n</body>')
pathlib.Path('hegemony/march.html').write_text(s, encoding='utf8')
print('march.html', len(s), 'bytes; index.html untouched', len(src))
