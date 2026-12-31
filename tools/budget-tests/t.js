// 每日預算：用假的時鐘把整套算法走一遍
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, timezoneId: 'Asia/Taipei', locale: 'zh-TW' }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/version\.txt|favicon/.test(m.text())) errs.push('C ' + m.text()); });
  const R = []; const ok = (n, c, x) => R.push((c ? 'PASS ' : 'FAIL ') + n + (x != null ? ' → ' + x : ''));
  const T = s => new Date(s + '+08:00');
  await p.clock.install({ time: T('2026-12-31T00:30:00') });
  await p.goto(process.argv[2]); await p.waitForTimeout(300);
  const txt = id => p.locator('#' + id).textContent();
  const add = async (amt, cat, o = {}) => { await p.fill('#amt', String(amt)); if (cat) await p.locator('#cats .chip', { hasText: new RegExp('^' + cat + '$') }).click(); if (o.y) await p.check('#yest'); if (o.x) await p.check('#excl'); await p.click('#addBtn'); await p.waitForTimeout(80); };
  // 第一次打開
  ok('第一次會跳出設定', await p.locator('#sh.on').count() === 1 && (await p.textContent('#box')).includes('先設定兩個數字'));
  ok('預設 600、開始日是 12/30（半夜還算前一天）', await p.inputValue('#sDaily') === '600' && await p.inputValue('#sStart') === '2026-12-30', await p.inputValue('#sStart'));
  await p.fill('#sStart', '2026-12-29'); await p.click('#box button.pri'); await p.waitForTimeout(100);
  ok('半夜 00:30 顯示的今天是 12/30（三）', (await txt('dayLb')) === '12/30（三）', await txt('dayLb'));
  ok('還沒記：今天還能花 600', (await txt('bigN')) === '600' && (await txt('bigLb')) === '今天還能花');
  // 12/29 沒記任何東西 → 那天整個 600 都算省下來
  ok('前一天沒記帳，存下來 600', (await txt('poolV')) === '600', await txt('poolV'));
  await add(125, '午餐'); ok('記 125 → 剩 475', (await txt('bigN')) === '475');
  await add(235, '宵夜'); ok('再記 235 → 剩 240', (await txt('bigN')) === '240' && (await txt('bigEq')) === '600 − 360 ＝ 240', await txt('bigEq'));
  await add(521, '晚餐', { y: 1 });
  ok('記在昨天 521 → 存下來 79', (await txt('poolV')) === '79' && (await txt('bigN')) === '240', await txt('poolV'));
  ok('今天最多可以花到 319', (await txt('maxV')) === '319', await txt('maxV'));
  await add(40000, '其他', { x: 1 });
  ok('不算額度的 40000 不影響', (await txt('bigN')) === '240' && (await txt('poolV')) === '79');
  ok('今天清單 3 筆、昨天 1 筆', await p.locator('#list .it').count() === 4 && (await p.textContent('#list')).includes('昨天 12/29（二）'));
  ok('勾選的框記完會自己取消', !(await p.isChecked('#yest')) && !(await p.isChecked('#excl')));
  // 過了凌晨五點 → 新的一天
  await p.clock.setFixedTime(T('2026-12-31T06:00:00')); await p.clock.runFor(31000); await p.waitForTimeout(100);
  ok('早上六點變成 12/31（四）', (await txt('dayLb')) === '12/31（四）', await txt('dayLb'));
  ok('昨天剩的 240 加進去 → 存下來 319', (await txt('poolV')) === '319' && (await txt('bigN')) === '600' && (await txt('maxV')) === '919', await txt('poolV') + ' ' + await txt('maxV'));
  // 存錢目標
  const gt = () => p.locator('#goalBtn').textContent();
  ok('還沒設目標時是一顆「設一個存錢目標」', (await gt()).includes('設一個存錢目標'));
  await p.click('#goalBtn'); await p.waitForTimeout(80); await p.fill('#gA', ''); await p.click('#box button.pri'); ok('目標金額沒填不會存', await p.locator('#sh.on').count() === 1);
  await p.fill('#gN', '先試一次'); await p.fill('#gA', '40000'); await p.fill('#gH', '5000'); await p.click('#box button.pri'); await p.waitForTimeout(100);
  ok('設目標時填已經存到 5000 → 已存 5,319', (await gt()).includes('已存 5,319／40,000'), await gt());
  await p.click('#goalBtn'); await p.waitForTimeout(80); ok('已經有目標時不再出現「已經存到的錢」那格', await p.locator('#gH').count() === 0);
  await p.click('#box .dep button'); await p.click('#box .dep button'); await p.waitForTimeout(100); await p.fill('#gN', '<i>測試目標</i>'); await p.click('#box button.pri'); await p.waitForTimeout(100);

  ok('設 40000 → 已存 319／40,000、還差 39,681', (await gt()).includes('已存 319／40,000') && (await gt()).includes('還差 39,681'), await gt());
  ok('目標名字裡的角括號當成字', (await gt()).includes('<i>測試目標</i>') && await p.locator('#goalBtn i').count() === 1);
  await p.click('#goalBtn'); await p.waitForTimeout(80); await p.fill('#gD', '10000'); await p.click('#gDB'); await p.waitForTimeout(100);
  ok('另外存進去 10000 → 已存 10,319、還差 29,681', (await gt()).includes('已存 10,319／40,000') && (await gt()).includes('還差 29,681'), await gt());
  ok('視窗裡有分開列：累積 319、自己加 10,000', (await p.textContent('#box')).includes('每天沒花完累積的：319') && (await p.textContent('#box')).includes('自己加進去的：10,000'));
  await p.goBack(); await p.waitForTimeout(150); ok('返回鍵會關掉目標視窗', await p.locator('#sh.on').count() === 0 && p.url().includes('budget'));
  ok('目標不影響今天還能花和存下來的', (await txt('bigN')) === '600' && (await txt('poolV')) === '319');
  // 超支
  await add(1000, '購物');
  ok('花 1000 → 今天超過了 400，紅字', (await txt('bigLb')) === '今天超過了' && (await txt('bigN')) === '400' && (await p.locator('#bigN.neg').count()) === 1);
  ok('最多可花變 0，寫已經超出 81', (await txt('maxV')) === '0' && (await txt('maxS')) === '已經超出 81', await txt('maxS'));
  // 改一筆
  await p.locator('#list .it', { hasText: '購物' }).click(); await p.fill('#eA', '100'); await p.fill('#eN', '<b>測試</b>'); await p.click('#box button.pri'); await p.waitForTimeout(100);
  ok('把 1000 改成 100 → 剩 500', (await txt('bigN')) === '500');
  ok('備註裡的角括號當成字，不會變粗體', (await p.textContent('#list')).includes('<b>測試</b>') && await p.locator('#list small b').count() === 0);
  // 刪一筆要按兩次
  await add(50, '飲料'); await p.locator('#list .it', { hasText: '飲料' }).click(); await p.click('#box button.bad');
  ok('刪除按第一次只是問', (await txt('bigN')) === '450' && (await p.textContent('#box')).includes('再按一次就刪掉'));
  await p.click('#box button.bad'); await p.waitForTimeout(100); ok('按第二次才刪 → 回到 500', (await txt('bigN')) === '500');
  // 每一天
  await p.click('#tabH'); await p.waitForTimeout(80); const H = await p.textContent('#list');
  const rows = await p.locator('#list .day').allTextContents();
  ok('每一天有三列，數字對', rows.length === 3 && /12\/31.*花 100.*剩 500/.test(rows[0]) && /12\/30.*花 360.*剩 240/.test(rows[1]) && /12\/29.*花 521.*剩 79/.test(rows[2]), rows.join(' | '));
  ok('月小計：花了 981／額度 1,800，不算額度的 40,000', H.includes('12 月　花了 981／額度 1,800') && H.includes('不算額度的 40,000'), H.slice(0, 60));
  // 返回鍵：在「每一天」按返回 → 回到今天，不離開
  await p.goBack(); await p.waitForTimeout(150); ok('返回鍵先回到「今天的」', (await p.locator('#tabT.on').count()) === 1 && p.url().includes('budget'));
  await p.click('#setBtn'); await p.waitForTimeout(80); await p.goBack(); await p.waitForTimeout(150); ok('返回鍵會關掉設定視窗', await p.locator('#sh.on').count() === 0);
  // 改每天額度：只影響今天以後
  await p.click('#setBtn'); await p.fill('#sDaily', '500'); await p.click('#box button.pri'); await p.waitForTimeout(100);
  ok('額度改 500：今天剩 400，之前存的 319 不變', (await txt('bigN')) === '400' && (await txt('poolV')) === '319', await txt('bigN') + ' ' + await txt('poolV'));
  // 重新整理資料還在
  await p.reload(); await p.waitForTimeout(300);
  ok('重新整理後資料還在、不會再跳設定', (await txt('bigN')) === '400' && (await txt('poolV')) === '319' && await p.locator('#sh.on').count() === 0);
  // 跨月：一直累積
  await p.clock.setFixedTime(T('2027-01-01T08:00:00')); await p.clock.runFor(31000); await p.waitForTimeout(100);
  ok('跨到 1/1：存下來 319+400=719，繼續累積', (await txt('dayLb')) === '1/1（五）' && (await txt('poolV')) === '719' && (await txt('bigN')) === '500', await txt('poolV'));
  ok('跨到 1/1：目標已存跟著變 10,719', (await gt()).includes('已存 10,719／40,000'), await gt());
  // 備份還原
  await p.click('#setBtn'); await p.click('#box button:has-text("備份／還原")'); await p.waitForTimeout(80); const bk = await p.inputValue('#bkTa');
  await p.fill('#bkTa', '亂打的'); await p.click('#box button.bad'); ok('亂貼的東西不會被還原', (await p.inputValue('#bkTa')) === '亂打的' && await p.locator('#sh.on').count() === 1);
  await p.click('#box button:has-text("關閉")'); await add(300, '加油'); ok('多記一筆 300 → 剩 200', (await txt('bigN')) === '200');
  await p.click('#setBtn'); await p.click('#box button:has-text("備份／還原")'); await p.fill('#bkTa', bk); await p.click('#box button.bad'); await p.click('#box button.bad'); await p.waitForTimeout(120);
  ok('貼回備份、按兩次 → 回到備份時的樣子', (await txt('bigN')) === '500' && (await txt('poolV')) === '719');
  ok('備份還原後目標還在', (await gt()).includes('已存 10,719／40,000'), await gt());
  // 開始日改晚：存下來的重算
  await p.click('#setBtn'); await p.fill('#sStart', '2026-12-31'); await p.click('#box button.pri'); await p.waitForTimeout(100);
  ok('開始日改成 12/31 → 只算那天剩的 400', (await txt('poolV')) === '400', await txt('poolV'));
  ok('開始日改晚 → 目標已存變 10,400', (await gt()).includes('已存 10,400／40,000'), await gt());
  await p.screenshot({ path: '/tmp/bd_goal.png' });
  await p.click('#goalBtn'); await p.waitForTimeout(80); await p.screenshot({ path: '/tmp/bd_goal_sheet.png' });
  await p.click('#box .dep button'); ok('拿掉另外存的：第一次只是問', (await gt()).includes('已存 10,400'));
  await p.click('#box .dep button'); await p.waitForTimeout(100); ok('第二次才拿掉 → 已存 400', (await gt()).includes('已存 400／40,000'), await gt());
  await p.fill('#gA', '300'); await p.click('#box button.pri'); await p.waitForTimeout(100); ok('目標改成 300 → 達成了，多出 100', (await gt()).includes('達成了，多出 100'), await gt());
  await p.click('#goalBtn'); await p.waitForTimeout(80); await p.click('#box button.bad'); await p.click('#box button.bad'); await p.waitForTimeout(100);
  ok('拿掉目標要按兩次，記帳資料不變', (await gt()).includes('設一個存錢目標') && (await txt('poolV')) === '400' && (await txt('bigN')) === '500');
  // 金額沒填
  await p.fill('#amt', ''); await p.click('#addBtn'); await p.waitForTimeout(60); ok('沒填金額不會記', (await txt('bigN')) === '500');
  await p.click('#tabT'); await p.screenshot({ path: '/tmp/bd_home.png' }); await p.click('#tabH'); await p.screenshot({ path: '/tmp/bd_hist.png' });
  ok('沒有錯誤', errs.length === 0, errs.join(' | '));
  console.log(R.join('\n')); console.log(R.every(x => x.startsWith('PASS')) ? 'ALL PASS ' + R.length : 'HAS FAIL'); await b.close(); })();
