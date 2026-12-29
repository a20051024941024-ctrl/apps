const { chromium } = require('playwright');
(async () => {
  const url = process.argv[2]; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 800, height: 380 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(url); await p.waitForTimeout(1500); await p.evaluate(() => { localStorage.clear(); }); await p.reload(); await p.waitForTimeout(1500); await p.locator('#tGo').click(); await p.waitForTimeout(300); await p.locator('.cvb').first().click(); await p.locator('#cvOk').click(); await p.waitForTimeout(2500);
  const r = await p.evaluate(() => {
    const o = {}; o.types = [...new Set(GENL.map(g => g[1]))].sort().join(''); o.gty = Object.keys(GTY).join('');
    o.cnt = {}; GENL.forEach(g => o.cnt[g[1]] = (o.cnt[g[1]] || 0) + 1);
    if (typeof G === 'undefined' || !G || !G.PL) return Object.assign(o, { nog: 1 });
    const own = gOwn(), keep = JSON.stringify(own); for (const k in own) delete own[k];
    own['源義經'] = 1; own['岳飛'] = 1; own['速不台'] = 1; own['旭烈兀'] = 1; own['韋爾芒杜瓦的于格'] = 1;
    o.eff = ['源義經', '岳飛', '速不台', '旭烈兀', '韓世忠'].map(n => GTY[GENL[GIX[n]][1]] + '｜' + gEff(n));
    const A = (g, n) => ({ o: 0, g, n, at: ME().h, to: -1, sup: 1 });
    o.ty = [gTy(A('源義經', [0, 100, 0])), gTy(A('源義經', [100, 0, 0])), gTy(A('源義經', [50, 50, 0])), gTy(A('旭烈兀', [0, 0, 100])), gTy(A('', [1, 1, 1]))];
    o.atk = [gAtk(A('源義經', [0, 100, 0]), -1), gAtk(A('旭烈兀', [0, 0, 100]), -1)];
    o.misc = [gHurt(A('岳飛', [9, 0, 0])), gSpd(A('速不台', [0, 0, 9])), gSpd(A('韓世忠', [9, 0, 0])) > 1, gGat(A('岳飛', [9, 0, 0]))];
    const U = ME().U, ku = U.slice();
    U[0] = 10; U[1] = 300; U[2] = 10; o.pickB = pickGen('atk', -1);
    U[0] = 300; U[1] = 10; U[2] = 10; o.pickI = pickGen('atk', -1);
    U[0] = 10; U[1] = 10; U[2] = 300; o.pickC = pickGen('atk', -1);
    o.pickWork = pickGen('flag', -1); o.pickGuard = pickGen('guard', -1);
    const h = ME().h; let city = -1; for (let i = 0; i < CT.length; i++) if (CT[i] > 0) { city = i; break; } o.pickSiege = city >= 0 ? pickGen('atk', city) : 'nocity';
    U[0] = ku[0]; U[1] = ku[1]; U[2] = ku[2]; for (const k in own) delete own[k]; Object.assign(own, JSON.parse(keep));
    o.face = [gFace('源義經').length > 500, gFace('道路後勤官').length > 500];
    return o;
  });
  console.log(JSON.stringify(r, null, 1)); console.log('errs', JSON.stringify(errs)); await b.close();
})();
