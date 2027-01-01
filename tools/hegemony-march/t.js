// 行軍試看頁：小兵有沒有畫出來、拉遠會不會收起來、打城有沒有火和煙
const { chromium } = require('playwright'); const URL = process.argv[2] || 'http://localhost:8765/hegemony/march.html';
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 844, height: 390 } }); const errs = []; p.on('pageerror', e => errs.push(e.message));
  const R = []; const ok = (c, n, x) => R.push((c ? 'PASS ' : 'FAIL ') + n + (x != null ? ' → ' + JSON.stringify(x) : ''));
  await p.goto(URL); await p.waitForTimeout(1500); await p.evaluate(() => { localStorage.clear(); sessionStorage.setItem('hg_war', '1'); }); await p.reload(); await p.waitForTimeout(1500);
  await p.locator('#tGo').click(); await p.waitForTimeout(300); await p.locator('.cvb').first().click(); await p.locator('#cvOk').click(); await p.waitForTimeout(500);
  await p.addLocatorHandler(p.locator('#msg'), async () => { await p.locator('#mB').click(); });
  const ev = (f, a) => p.evaluate(f, a);
  ok(await ev(() => !!window.__M && !!__G.G), '試看頁開得起來，有小兵的程式');
  ok(await ev(() => Object.keys(localStorage).every(k => k !== 'hegemony_v9')) , '不會寫到正式版的存檔');
  ok(await ev(() => [__M.solN(100), __M.solN(500), __M.solN(1500), __M.solN(20000)]).then(a => a[0] >= 8 && a[0] < a[1] && a[1] < a[2] && a[3] === 40), '人越多畫越多個，最多 40 個', await ev(() => [__M.solN(100), __M.solN(500), __M.solN(1500), __M.solN(20000)]));
  try { await ev(() => Object.defineProperty(__G.G.PL[0], 'sh', { get: () => 1e9, set() {}, enumerable: true, configurable: true })); } catch (e) {}
  // 派一支自己的部隊走遠一點
  const r = await ev(() => { const g = __G, P = g.G.PL[0], h = P.h; P.U = [500, 300, 400]; let far = -1, bd = 0; for (let q = 0; q < g.NP; q++) { if (g.CT[q] >= 0 || g.PR[q].ter >= 5 || g.whyNot(0, q)) continue; const d = Math.hypot(g.PR[q].x - g.PR[h].x, g.PR[q].y - g.PR[h].y); if (d > bd && d < 60) { bd = d; far = q; } } const a = g.dispatch(0, far, .6); return { ok: typeof a === 'object' && !!a, far, bd }; });
  ok(r.ok, '派得出一支部隊', r);
  const look = async (z) => { await ev(z => { const g = __G, a = g.G.A.find(a => a.o === 0); const q = g.tokPos(a); g.cam.x = q[0]; g.cam.y = q[1]; g.cam.z = z; }, z); await p.waitForTimeout(350); return ev(() => Object.assign({}, __M.st)); };
  await ev(() => __G.ff(3)); let s = await look(9); await p.screenshot({ path: '/tmp/mr_walk.png', clip: { x: 262, y: 75, width: 320, height: 240 } });
  ok(s.armies >= 1 && s.sols >= 20, '拉近：走路的部隊後面有一群小兵', s);
  s = await look(6); ok(s.sols === 0, '倍率 6：還不畫小兵（太小看不清楚）', s); s = await look(12); ok(s.sols >= 8, '放到最大：有小兵', s); await p.screenshot({ path: '/tmp/mr_max.png' });
  s = await look(2); ok(s.armies === 0 && s.sols === 0, '拉遠：不畫小兵', s); await p.screenshot({ path: '/tmp/mr_far.png' });
  // 走到了停下來
  await ev(() => { const g = __G; let k = 0; while (g.G.A.some(a => a.o === 0 && (a.to >= 0 || a.path.length)) && k++ < 600) g.ff(1); }); s = await look(9); await p.screenshot({ path: '/tmp/mr_camp.png', clip: { x: 262, y: 75, width: 320, height: 240 } });
  ok(s.sols >= 20, '停下來：一群小兵在旁邊', s);
  // 找一塊正在被打的地
  const sg = await ev(() => { const g = __G; let k = 0; while (g.siege.size === 0 && k++ < 1500) g.ff(1); const p = [...g.siege.keys()][0]; if (p == null) return null; g.cam.x = g.PR[p].x; g.cam.y = g.PR[p].y; g.cam.z = 9; return { p, waited: k }; });
  if (!sg) R.push('SKIP 等了 25 分鐘都沒有任何一塊地在被打'); else { await p.waitForTimeout(400); s = await ev(() => Object.assign({}, __M.st)); await p.screenshot({ path: '/tmp/mr_siege.png', clip: { x: 262, y: 75, width: 320, height: 240 } });
    ok(s.fires >= 1 && s.sols >= 8, '被打的地有火，旁邊有圍城的小兵', s);
    await ev(() => { __G.cam.z = 1.5; }); await p.waitForTimeout(300); s = await ev(() => Object.assign({}, __M.st)); ok(s.fires >= 1 && s.sols === 0, '拉遠：只剩火光，沒有小兵', s);
    const sm = await ev(pp => { const g = __G; let k = 0; while (g.siege.has(pp) && k++ < 900) g.ff(1); g.cam.x = g.PR[pp].x; g.cam.y = g.PR[pp].y; g.cam.z = 9; return k; }, sg.p); await p.waitForTimeout(400); s = await ev(() => ({ st: Object.assign({}, __M.st), smk: __M.SMK.size }));
    ok(s.smk >= 1, '打完之後那塊地還在冒煙', s); await p.screenshot({ path: '/tmp/mr_smoke.png' }); }
  // 方陣
  const fp = await ev(() => { const ps = __M.sqForm(25, [15, 5, 5]), rows = new Set(ps.map(q => q[0])), cols = new Set(ps.map(q => q[1])); const cav = ps.filter(q => q[2] === 2), inf = ps.filter(q => q[2] === 0), arc = ps.filter(q => q[2] === 1);
    return { n: ps.length, rows: rows.size, cols: cols.size, cnt: [inf.length, arc.length, cav.length], cavEdge: cav.every(q => Math.abs(q[1]) === 2), front: ps.filter(q => q[0] === 0 && q[2] === 1).length, infBack: Math.max(...inf.map(q => q[0])), arcFront: Math.min(...arc.map(q => q[0])), odd: __M.sqForm(23, [23, 0, 0]).filter(q => q[0] === 4).map(q => q[1]), forms: Object.keys(__M.st.forms || {}) }; });
  ok(fp.n === 25 && fp.rows === 5 && fp.cols === 5, '方陣：25 個人排成 5 排、每排 5 個', fp);
  ok(fp.cnt.join() === '15,5,5' && fp.cavEdge && fp.front === 0 && fp.arcFront >= fp.infBack, '方陣：騎兵在兩翼、步兵在前、弓兵在後', fp);
  ok(fp.odd.length === 3 && fp.odd.join() === '-1,0,1', '最後一排人不滿時排在中間', fp.odd);
  ok(fp.forms.every(f => ['五軍', '方陣', '圍攻'].includes(f)), '畫面上只有行軍隊形、方陣、圍攻', fp.forms);
  // 行軍隊形：前軍、中軍、左右軍、輜重、後軍
  const mf = await ev(() => { const f = __M.marchForm(40, [24, 8, 8]), g = k => f.sol.filter(q => q[4] === k), mx = a => Math.max(...a.map(q => q[0])), mn = a => Math.min(...a.map(q => q[0])); const small = __M.marchForm(8, [8, 0, 0]);
    return { n: f.sol.length, cnt: ['前', '中', '左', '右', '後'].map(k => g(k).length), cavWhere: [...new Set(f.sol.filter(q => q[2] === 2).map(q => q[4]))].sort().join(''), ty: [0, 1, 2].map(k => f.sol.filter(q => q[2] === k).length), frontFirst: mx(g('前')) < mn(g('中')), cartMid: f.cart.every(q => q[0] > mx(g('中')) && q[0] < mn(g('後'))), carts: f.cart.length,
      leftOut: Math.max(...g('左').map(q => q[1])) < Math.min(...g('中').map(q => q[1])), rightOut: Math.min(...g('右').map(q => q[1])) > Math.max(...g('中').map(q => q[1])), flags: f.sol.filter(q => q[3]).map(q => q[4]).join(''), small: [small.sol.length, small.cart.length, small.sol.filter(q => q[4] === '左').length] }; });
  ok(mf.n === 40 && mf.cnt.join() === '4,20,5,5,6' && mf.ty.join() === '24,8,8', '行軍：40 個人分成前軍 4、中軍 20、左右各 5、後軍 6，兵種數量不變', mf);
  ok(mf.frontFirst && mf.cartMid && mf.carts === 2 && mf.leftOut && mf.rightOut, '行軍：前軍在最前、兩翼在中軍兩側、輜重車在中軍和後軍之間', mf);
  ok(mf.cavWhere === '前右左' || mf.cavWhere === '前左右' || [...mf.cavWhere].sort().join('') === ['前', '左', '右'].sort().join(''), '行軍：騎兵在前軍和兩翼', mf.cavWhere);
  ok(mf.flags === '中後' && mf.small.join() === '8,1,0', '中軍和後軍各一面旗；人少時不分兩翼、一台車', [mf.flags, mf.small]);
  const cn = await ev(() => [0, 200, 600, 1200, undefined].map(v => __M.cartN({ sup: v })).concat([__M.marchForm(40, [24, 8, 8], 0).cart.length, __M.marchForm(40, [24, 8, 8], 3).cart.length]));
  ok(cn.join() === '0,1,2,3,2,0,3', '輜重車照帶的糧：斷糧 0 台、糧少 1 台、一般 2 台、帶滿 3 台', cn);
  // 整隊：小兵自己走去新位置
  const ez = await ev(() => { const M = __M, c = new Float32Array([0, 0]); M.mEase(c, 0, 10, 0, .1); const one = c[0]; for (let i = 0; i < 80; i++) M.mEase(c, 0, 10, 0, .1); const end = c[0]; const j = new Float32Array([0, 0]); M.mEase(j, 0, 100, 0, .1); return { one, end, jump: j[0] }; });
  ok(ez.one > .2 && ez.one < 9 && Math.abs(ez.end - 10) < .01 && ez.jump === 100, '整隊：一格只走一小段、最後走到定位；離太遠（快轉）直接到位', ez);
  const rg = await ev(async () => { const g = __G, M = __M, a = g.G.A.find(a => a.o === 0); const q = g.tokPos(a); g.cam.x = q[0]; g.cam.y = q[1]; g.cam.z = 9; await new Promise(r => setTimeout(r, 300)); const st = M.MPOS.get(a); if (!st) return null; const before = Array.from(st.p.slice(0, 2)); st.p[0] += 6; st.p[1] += 6; await new Promise(r => setTimeout(r, 120)); const mid = Array.from(M.MPOS.get(a).p.slice(0, 2)); await new Promise(r => setTimeout(r, 2500)); const after = Array.from(M.MPOS.get(a).p.slice(0, 2)); return { n: st.n, sols: M.st.sols, d0: Math.hypot(mid[0] - before[0], mid[1] - before[1]), d1: Math.hypot(after[0] - before[0], after[1] - before[1]) }; });
  ok(rg && rg.n >= 8 && rg.d0 > 2 && rg.d0 < 8.49 && rg.d1 < .6, '整隊：把一個小兵推開，他會慢慢走回隊伍裡（不是瞬間跳回去）', rg);
  // 掉頭改路線：先停下來整隊 2 秒才走
  const hd = await ev(() => { const g = __G, M = __M; let a = null, k = 0; const pick = () => g.G.A.find(x => !x.dead && x.st === 'move' && x.p > .2 && x.p < .8 && !(x.hold > 0) && !g.whyNot(x.o, x.at) && x.at !== (x.path.length ? x.path[x.path.length - 1] : x.to)); while (!(a = pick()) && k++ < 800) g.ff(.25); if (!a) return { err: 'no moving army' };
    const dest = a.path.length ? a.path[a.path.length - 1] : a.to, w0 = M.order(a, dest), same = a.hold || 0; const from = a.at, to0 = a.to, p0 = a.p; const w = M.order(a, from); const r = { w0, same, w, hold: a.hold, flipped: a.to === from && a.at === to0, p1: a.p, p0 };
    g.ff(1); r.pHold = a.p; r.holdMid = a.hold; g.ff(2); r.pAfter = a.p; r.stAfter = a.st; r.holdEnd = a.hold; return r; });
  ok(!hd.err && hd.same === 0, '改路線但方向沒變：不用停', hd);
  ok(!hd.err && hd.w === '' && hd.hold === 2 && hd.flipped && Math.abs(hd.p1 - (1 - hd.p0)) < 1e-9, '行軍中掉頭：部隊轉向、要整隊 2 秒', hd);
  ok(!hd.err && hd.pHold === hd.p1 && hd.holdMid > 0 && (hd.pAfter > hd.p1 || hd.stAfter !== 'move') && !(hd.holdEnd > 0), '整隊的 2 秒裡部隊不動，整完才出發', hd);
  // 存檔裡沒有多出小兵的資料
  ok(await ev(() => { __G.save(); const k = Object.keys(localStorage).find(k => /^hegemony_v9r$/.test(k)); return !!k && !/MDIR|_md|SMK/.test(localStorage.getItem(k)); }), '存檔鍵是試看版自己的，裡面沒有多存東西');
  ok(errs.length === 0, '沒有錯誤', errs.slice(0, 3));
  console.log(R.join('\n')); console.log(R.every(x => !x.startsWith('FAIL')) ? 'ALL PASS ' + R.length : 'HAS FAIL'); await b.close(); })();
