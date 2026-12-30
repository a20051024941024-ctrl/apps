const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const errs = [];
  for (const [url, tag] of [[process.argv[2] + 'musemap.html', 't'], [process.argv[2] + 'index.html', 'o']]) { const p = await b.newPage({ viewport: { width: 816, height: 398 }, deviceScaleFactor: 2 }); p.on('pageerror', e => errs.push(tag + ' ' + e.message)); p.on('requestfailed', r => errs.push('FAIL ' + r.url()));
    await p.goto(url); await p.waitForTimeout(1500); await p.evaluate(() => { localStorage.clear(); sessionStorage.setItem('hg_war', '1'); }); await p.reload(); await p.waitForTimeout(1500); await p.locator('#tGo').click(); await p.waitForTimeout(300); await p.locator('.cvb').first().click(); await p.locator('#cvOk').click(); await p.waitForTimeout(900);
    await p.addLocatorHandler(p.locator('#msg'), async () => { await p.locator('#mB').click(); });
    await p.evaluate(() => { const g = __G; try { Object.defineProperty(g.G.PL[0], 'sh', { get: () => 1e9, set() {}, enumerable: true, configurable: true }); } catch (e) {} while (g.G.t < 3000) g.ff(30); });
    // 固定看同幾個地方：歐洲、中東沙漠、喜馬拉雅、主城放大
    const spots = await p.evaluate(() => { const g = __G, h = g.G.PL[0].h, f = n => { const c = g.PR.find(P => g.cityOf && g.cityOf(P.id) && g.cityOf(P.id).nm === n); return c ? [c.x, c.y] : null; }; return { home: [g.PR[h].x, g.PR[h].y] }; });
    const views = [['kf', 1262, 372, 5.6], ['far', 800, 375, .5], ['eu', 260, 190, 1.9], ['alps', 290, 215, 2.6], ['cn', 1250, 330, 2.6], ['tib', 1030, 390, 2.2], ['home', spots.home[0], spots.home[1], 4.2]];
    for (const [n, x, y, z] of views) { await p.evaluate(([x, y, z]) => { const g = __G; g.cam.x = x; g.cam.y = y; g.cam.z = z; g.select(-1); }, [x, y, z]); await p.waitForTimeout(900); await p.screenshot({ path: `/tmp/mm_${tag}_${n}.png` }); }
    await p.close(); }
  console.log('errs', JSON.stringify(errs.slice(0, 4))); await b.close(); })();
