// 第二批武將（有圖、有語音、還沒有主題曲）：武將頁開得起來、語音照播、不去抓不存在的主題曲、對話框照出
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 816, height: 398 }, deviceScaleFactor: 2 }); const errs = [], reqs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => { if (!/ERR_ABORTED/.test(r.failure().errorText)) errs.push('FAIL ' + r.url()); }); p.on('response', r => { if (/look\//.test(r.url())) { reqs.push(r.status() + ' ' + r.url().split('look/')[1]); if (r.status() >= 400) errs.push('HTTP ' + r.status() + ' ' + r.url()); } });
  await p.goto(process.argv[2]); await p.waitForTimeout(1500); await p.evaluate(() => { localStorage.clear(); sessionStorage.setItem('hg_war', '1'); }); await p.reload(); await p.waitForTimeout(1500); await p.locator('#tGo').click(); await p.waitForTimeout(300); await p.locator('.cvb').first().click(); await p.locator('#cvOk').click(); await p.waitForTimeout(1200);
  await p.addLocatorHandler(p.locator('#msg'), async () => { await p.locator('#mB').click(); });
  const Q = ['腓力二世', '熙德', '亞歷山大·涅夫斯基', '完顏阿骨打', '恩里科·丹多洛', '蘇利耶跋摩二世'];
  await p.evaluate(Q => { const o = gOwn(); for (const k in o) delete o[k]; for (const n of Q.concat(['岳飛'])) o[n] = 1; }, Q);
  await p.locator('#bGen').click(); await p.waitForTimeout(900); await p.screenshot({ path: '/tmp/gv2_list.png' });
  const R = []; const ok = (n, c, x) => R.push((c ? 'PASS ' : 'FAIL ') + n + (x ? ' ' + x : ''));
  const cards = await p.evaluate(() => [...document.querySelectorAll('#gacha .gc')].filter(c => !c.classList.contains('dim')).map(c => c.dataset.n + (c.querySelector('image') ? '(圖)' : '(畫)')));
  ok('六位卡片都是生的圖', Q.every(n => cards.includes(n + '(圖)')), cards.join(' '));
  const card = n => p.locator(`#gacha .gc[data-n="${n}"]`);
  for (const n of Q) {
    await card(n).scrollIntoViewIfNeeded(); await card(n).click(); await p.waitForTimeout(250); if (!(await p.evaluate(() => gvOn))) await p.locator('#gView').click(); await p.waitForTimeout(700);
    const s = await p.evaluate(() => { const v = $('gview'), sy = v.querySelector('.say'), a = sy.getBoundingClientRect(), c = $('gvLv').getBoundingClientRect(), h1 = v.querySelector('h1'), L = v.querySelector('.L').getBoundingClientRect(), hb = h1.getBoundingClientRect(); return { on: gvOn, name: h1.textContent, small: v.querySelector('.L small').textContent, bg: v.querySelector('.bg').style.backgroundImage, say: sy.classList.contains('on') ? sy.textContent : '', btn: $('gvSay').textContent, mus: !!gvMus, vox: gvVox ? gvVox.src.split('/').pop() + (gvVox.paused ? ' 停' : ' 播') : '', duck: typeof SND.ducked === 'function' ? SND.ducked() : null, id: GART[gvOn].id, align: Math.round(a.top - c.top) + '/' + Math.round(a.bottom - c.bottom) + '/' + Math.round(c.left - a.right), nameFits: hb.right <= L.right + 1 && h1.scrollWidth <= h1.clientWidth + 1 && hb.height < parseFloat(getComputedStyle(h1).fontSize) * 1.6, fs: getComputedStyle(h1).fontSize, lines: GART[gvOn].l, hs: v.querySelectorAll('.hs p').length }; });
    ok(n + ' 開得起來', s.on === n && s.hs === 2 && s.bg.includes('look/'), s.name + '｜' + s.small);
    ok(n + ' 沒有主題曲、語音在播', !s.mus && new RegExp('^' + s.id + '_v[123]\\.mp3 播$').test(s.vox), s.vox);
    ok(n + ' 對話框有字、有對齊', s.lines.includes(s.say) && s.align === '0/0/10', s.say + ' ' + s.align);
    ok(n + ' 按鈕字', s.btn === '聽他說一句');
    ok(n + ' 名字一行、沒有超出', s.nameFits, s.fs);
    if (n === '亞歷山大·涅夫斯基' || n === '恩里科·丹多洛') await p.screenshot({ path: '/tmp/gv2_' + (n[0] === '亞' ? 'nevsky' : 'dandolo') + '.png' });
    const before = s.say; await p.locator('#gvSay').click(); await p.waitForTimeout(300); const s2 = await p.evaluate(() => $('gview').querySelector('.say').textContent);
    ok(n + ' 再說一句會換', s2 !== before && s.lines.includes(s2), s2);
    await p.locator('#gvX').click(); await p.waitForTimeout(450);
  }
  // 有聲音的武將不受影響
  await card('岳飛').scrollIntoViewIfNeeded(); await card('岳飛').click(); await p.waitForTimeout(250); if (!(await p.evaluate(() => gvOn))) await p.locator('#gView').click(); await p.waitForTimeout(900);
  const y = await p.evaluate(() => ({ btn: $('gvSay').textContent, mus: gvMus ? gvMus.src.split('/').pop() : '', vox: gvVox ? gvVox.src.split('/').pop() : '' }));
  ok('岳飛還是有音樂和語音', y.btn === '聽他說一句' && y.mus === 'yuefei_theme.mp3' && /^yuefei_v\d\.mp3$/.test(y.vox), JSON.stringify(y)); await p.locator('#gvX').click(); await p.waitForTimeout(400);
  const bad = reqs.filter(r => /^(philip|cid|nevsky|aguda|dandolo|suryavarman)_theme\.mp3/.test(r.split(' ')[1]));
  ok('沒有去抓不存在的主題曲', bad.length === 0, bad.join(','));
  const vok = reqs.filter(r => /^(200|206) (philip|cid|nevsky|aguda|dandolo|suryavarman)_v[123]\.mp3/.test(r)).length;
  ok('語音檔都抓得到', vok >= 6, String(vok));
  const imgs = await p.evaluate(async Q => { Q.forEach(n => faceImg(n)); await new Promise(r => setTimeout(r, 900)); return Q.map(n => { const a = faceImg(n); return a ? a.naturalWidth + 'x' + a.naturalHeight + (a._sq ? 'sq' : '') : 'null'; }); }, Q);
  ok('地圖用的頭像都載得到', imgs.every(x => x === '256x256sq'), imgs.join(' '));
  ok('沒有錯誤', errs.length === 0, errs.join(' | '));
  console.log(R.join('\n')); console.log(R.every(x => x.startsWith('PASS')) ? 'ALL PASS ' + R.length : 'HAS FAIL'); await b.close(); })();
