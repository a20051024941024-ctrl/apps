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
  await ev(() => __G.ff(3)); let s = await look(5.5); await p.screenshot({ path: '/tmp/mr_walk.png', clip: { x: 262, y: 75, width: 320, height: 240 } });
  ok(s.armies >= 1 && s.sols >= 20, '拉近：走路的部隊後面有一群小兵', s);
  s = await look(2); ok(s.armies === 0 && s.sols === 0, '拉遠：不畫小兵', s); await p.screenshot({ path: '/tmp/mr_far.png' });
  // 走到了停下來
  await ev(() => { const g = __G; let k = 0; while (g.G.A.some(a => a.o === 0 && (a.to >= 0 || a.path.length)) && k++ < 600) g.ff(1); }); s = await look(5.5); await p.screenshot({ path: '/tmp/mr_camp.png', clip: { x: 262, y: 75, width: 320, height: 240 } });
  ok(s.sols >= 20, '停下來：一群小兵在旁邊', s);
  // 找一塊正在被打的地
  const sg = await ev(() => { const g = __G; let k = 0; while (g.siege.size === 0 && k++ < 1500) g.ff(1); const p = [...g.siege.keys()][0]; if (p == null) return null; g.cam.x = g.PR[p].x; g.cam.y = g.PR[p].y; g.cam.z = 5.5; return { p, waited: k }; });
  if (!sg) R.push('SKIP 等了 25 分鐘都沒有任何一塊地在被打'); else { await p.waitForTimeout(400); s = await ev(() => Object.assign({}, __M.st)); await p.screenshot({ path: '/tmp/mr_siege.png', clip: { x: 262, y: 75, width: 320, height: 240 } });
    ok(s.fires >= 1 && s.sols >= 8, '被打的地有火，旁邊有圍城的小兵', s);
    await ev(() => { __G.cam.z = 1.5; }); await p.waitForTimeout(300); s = await ev(() => Object.assign({}, __M.st)); ok(s.fires >= 1 && s.sols === 0, '拉遠：只剩火光，沒有小兵', s);
    const sm = await ev(pp => { const g = __G; let k = 0; while (g.siege.has(pp) && k++ < 900) g.ff(1); g.cam.x = g.PR[pp].x; g.cam.y = g.PR[pp].y; g.cam.z = 5.5; return k; }, sg.p); await p.waitForTimeout(400); s = await ev(() => ({ st: Object.assign({}, __M.st), smk: __M.SMK.size }));
    ok(s.smk >= 1, '打完之後那塊地還在冒煙', s); await p.screenshot({ path: '/tmp/mr_smoke.png' }); }
  // 存檔裡沒有多出小兵的資料
  ok(await ev(() => { __G.save(); const k = Object.keys(localStorage).find(k => /^hegemony_v9r$/.test(k)); return !!k && !/MDIR|_md|SMK/.test(localStorage.getItem(k)); }), '存檔鍵是試看版自己的，裡面沒有多存東西');
  ok(errs.length === 0, '沒有錯誤', errs.slice(0, 3));
  console.log(R.join('\n')); console.log(R.every(x => !x.startsWith('FAIL')) ? 'ALL PASS ' + R.length : 'HAS FAIL'); await b.close(); })();
