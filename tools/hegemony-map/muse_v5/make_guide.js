const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 816, height: 398 } });
  await p.goto(process.argv[2]); await p.waitForTimeout(1500); await p.evaluate(() => { localStorage.clear(); sessionStorage.setItem('hg_war', '1'); }); await p.reload(); await p.waitForTimeout(1500); await p.locator('#tGo').click(); await p.waitForTimeout(300); await p.locator('.cvb').first().click(); await p.locator('#cvOk').click(); await p.waitForTimeout(900);
  const r = await p.evaluate(() => { const S = 2.56, W = 4096, H = 1920, COL = ['#b9c97a', '#2f6b2f', '#d9cf7a', '#8a6a4a', '#e6c25a', '#ffffff', '#8a6a4a'];
    const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); g.setTransform(S, 0, 0, S, 0, 0); return [c, g]; };
    const lp = coastNear(-50, -50, 1650, 800, 12);
    // 1) 地形導引圖：純色、沒有線
    const [c1, g1] = mk(); g1.fillStyle = '#1e4f8c'; g1.fillRect(0, 0, 1600, 750); g1.save(); g1.clip(lp); g1.fillStyle = COL[0]; g1.fillRect(0, 0, 1600, 750);
    for (const P of PR) { g1.fillStyle = COL[P.ter] || COL[0]; g1.fill(P.path); g1.strokeStyle = g1.fillStyle; g1.lineWidth = .5; g1.stroke(P.path); } g1.restore();
    // 2) 位置對照圖：淡色地形 + 地塊邊線 + 名城的點
    const [c2, g2] = mk(); g2.fillStyle = '#1e4f8c'; g2.fillRect(0, 0, 1600, 750); g2.save(); g2.clip(lp); g2.fillStyle = COL[0]; g2.fillRect(0, 0, 1600, 750);
    for (const P of PR) { g2.fillStyle = COL[P.ter] || COL[0]; g2.fill(P.path); } g2.globalAlpha = .55; g2.strokeStyle = '#222'; g2.lineWidth = .25; for (const P of PR) g2.stroke(P.path); g2.globalAlpha = 1; g2.restore();
    let nc = 0; for (const P of PR) { const c = cityOf(P.id); if (c && c.nm) { nc++; g2.beginPath(); g2.arc(P.x, P.y, 1.6, 0, 7); g2.fillStyle = '#d0021b'; g2.fill(); g2.lineWidth = .4; g2.strokeStyle = '#fff'; g2.stroke(); } }
    const cnt = [0, 0, 0, 0, 0, 0, 0]; PR.forEach(P => cnt[P.ter]++);
    const kf = PR.find(P => P.name === '開封'), ly = PR.find(P => P.name === '洛陽'), ca = PR.find(P => P.name === '長安');
    return { a: c1.toDataURL('image/png'), b: c2.toDataURL('image/png'), cnt, nc, np: PR.length, kf: kf && [kf.x, kf.y, kf.ter], ly: ly && [ly.x, ly.y, ly.ter], ca: ca && [ca.x, ca.y, ca.ter] }; });
  fs.writeFileSync('/home/claude/out/guide/guide_terrain_4096x1920.png', Buffer.from(r.a.split(',')[1], 'base64')); fs.writeFileSync('/home/claude/out/guide/guide_plots_cities_4096x1920.png', Buffer.from(r.b.split(',')[1], 'base64'));
  console.log(JSON.stringify({ cnt: r.cnt, cities: r.nc, plots: r.np, kf: r.kf, ly: r.ly, ca: r.ca })); await b.close(); })();
