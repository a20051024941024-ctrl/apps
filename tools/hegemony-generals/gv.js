const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 816, height: 398 }, deviceScaleFactor: 2 }); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => { if (!/ERR_ABORTED/.test(r.failure().errorText)) errs.push('FAIL ' + r.url()); });
  await p.goto(process.argv[2]); await p.waitForTimeout(1500); await p.evaluate(() => { localStorage.clear(); sessionStorage.setItem('hg_war', '1'); }); await p.reload(); await p.waitForTimeout(1500); await p.locator('#tGo').click(); await p.waitForTimeout(300); await p.locator('.cvb').first().click(); await p.locator('#cvOk').click(); await p.waitForTimeout(1200);
  await p.addLocatorHandler(p.locator('#msg'), async () => { await p.locator('#mB').click(); });
  await p.evaluate(() => { const o = gOwn(); for (const k in o) delete o[k]; for (const n of ['岳飛', '源義經', '薩拉丁', '成吉思汗', '韓世忠', '速不台']) o[n] = 2; });
  await p.locator('#bGen').click(); await p.waitForTimeout(700); await p.screenshot({ path: '/tmp/gv_list.png' });
  const r = {}; r.cards = await p.evaluate(() => [...document.querySelectorAll('#gacha .gc')].map(c => c.dataset.n + (c.querySelector('image') ? '(圖)' : '(畫)')).join(' '));
  const card = n => p.locator(`#gacha .gc[data-n="${n}"]`);
  await card('韓世忠').click(); await p.waitForTimeout(300); r.noArtBtn = await p.locator('#gView').count();
  await card('韓世忠').click(); await p.waitForTimeout(300); r.noArtOpen = await p.evaluate(() => gvOn);
  await card('源義經').click(); await p.waitForTimeout(300); r.artBtn = await p.locator('#gView').count(); r.openAfterOne = await p.evaluate(() => gvOn);
  await p.locator('#gView').click(); await p.waitForTimeout(900);
  const st = () => p.evaluate(() => ({ on: gvOn, shown: getComputedStyle($('gview')).display, name: $('gview').querySelector('h1').textContent, small: $('gview').querySelector('.L small').textContent, lv: $('gvLv').textContent, ef: $('gvEf').textContent, say: $('gview').querySelector('.say').classList.contains('on') ? $('gview').querySelector('.say').textContent : '', mus: gvMus ? gvMus.src.split('/').pop() + (gvMus.paused ? ' 停' : ' 播 v' + gvMus.volume.toFixed(2)) : '-', vox: gvVox ? gvVox.src.split('/').pop() + (gvVox.paused ? ' 停' : ' 播') : '-', align: (() => { const a = $('gview').querySelector('.say').getBoundingClientRect(), c = $('gvLv').getBoundingClientRect(); return Math.round(a.top - c.top) + '/' + Math.round(a.bottom - c.bottom) + '/' + Math.round(c.left - a.right); })() }));
  r.open = await st(); await p.screenshot({ path: '/tmp/gv_page.png' });
  await p.waitForTimeout(6500); r.afterLine = await st();
  await p.locator('#gvSay').click(); await p.waitForTimeout(500); r.again = await st();
  await p.locator('#gvX').click(); await p.waitForTimeout(600); r.closed = await p.evaluate(() => ({ on: gvOn, shown: getComputedStyle($('gview')).display, sheet: sheetOpen, playing: Object.values(gvAud).filter(a => !a.paused).length }));
  await card('源義經').click(); await p.waitForTimeout(700); r.cardTwice = await p.evaluate(() => gvOn);
  // 關掉音樂和音效：不出聲，但對話框照樣出現
  await p.locator('#gvX').click(); await p.waitForTimeout(500); await p.evaluate(() => { SND.set('m', 0); SND.set('s', 0); }); await card('岳飛').click(); await p.waitForTimeout(200); await card('岳飛').click(); await p.waitForTimeout(800); r.muted = await st(); await p.evaluate(() => { SND.set('m', 1); SND.set('s', 1); }); await p.locator('#gvX').click(); await p.waitForTimeout(400);
  // 地圖上的頭像
  r.faceImg = await p.evaluate(async () => { faceImg('岳飛'); faceImg('韓世忠'); await new Promise(r => setTimeout(r, 900)); const a = faceImg('岳飛'), c = faceImg('韓世忠'); return { art: a ? a.naturalWidth + 'x' + a.naturalHeight + ' sq' + a._sq : null, drawn: c ? c.naturalWidth + 'x' + c.naturalHeight : null }; });
  console.log(JSON.stringify(r, null, 1)); console.log('errs', JSON.stringify(errs)); await b.close(); })();
