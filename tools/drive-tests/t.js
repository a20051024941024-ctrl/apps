// 路上練車：用固定步子把規則走一遍，再用滑鼠試方向盤和踏板
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const ctx = await b.newContext({ viewport: { width: 915, height: 412 }, locale: 'zh-TW' }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/version\.txt|favicon/.test(m.text())) errs.push('C ' + m.text()); });
  const R = []; const ok = (n, c, x) => R.push((c ? 'PASS ' : 'FAIL ') + n + (x != null ? ' → ' + (typeof x === 'string' ? x : JSON.stringify(x)) : ''));
  await p.goto(process.argv[2]); await p.waitForTimeout(1200);
  const E = (f, a) => p.evaluate(f, a);
  ok('3D 畫面有開起來', await E(() => document.getElementById('err').style.display !== 'flex' && !!window.__d));
  ok('第一次會跳出說明', await p.locator('#sh.on').count() === 1 && (await p.textContent('#box')).includes('第一次開'));
  await p.click('#box button.pri'); await p.waitForTimeout(100); ok('按開始後視窗關掉', await p.locator('#sh.on').count() === 0);
  ok('一開始是 P 檔，提示先踩煞車', await E(() => __d.st.gear === 'P') && (await p.textContent('#coach')).includes('踩住煞車'));
  // 換檔
  await p.dispatchEvent('#gD', 'pointerdown'); ok('沒踩煞車按 D 不會換', await E(() => __d.st.gear === 'P'));
  await E(() => { __d.inp.brake = true; }); await p.dispatchEvent('#gD', 'pointerdown'); ok('踩住煞車按 D 會換', await E(() => __d.st.gear === 'D'));
  // 自己慢慢走
  let r = await E(() => { const d = __d; d.inp.brake = false; const x0 = d.st.x, z0 = d.st.z; d.sim(6); return { k: d.st.v * 3.6, dx: d.st.x - x0, dz: d.st.z - z0 }; });
  ok('D 檔放開煞車會自己走，大約時速 6', r.k > 4.5 && r.k < 7 && r.dx > 5 && Math.abs(r.dz) < .01, r);
  r = await E(() => { const d = __d; d.inp.gas = true; d.sim(5); const k1 = d.st.v * 3.6; d.inp.gas = false; d.inp.brake = true; d.sim(4); return { k1, v: d.st.v }; });
  ok('踩油門會加速、踩煞車會停住', r.k1 > 30 && r.v === 0, r);
  ok('車停著還踩著煞車可以換 R', await E(() => __d.setGear('R') && __d.st.gear === 'R'));
  r = await E(() => { const d = __d; d.inp.brake = false; const x0 = d.st.x; d.sim(3); return { dx: d.st.x - x0, k: d.st.v * 3.6 }; }); ok('R 檔會往後退', r.dx < -1 && r.k < 0, r);
  ok('車還在動的時候不能換檔', await E(() => { __d.inp.brake = true; const a = __d.setGear('D'); return a === false && __d.st.gear === 'R'; }));
  // 方向盤
  const go = `(o) => { const d = __d; d.reset(); d.inp.brake = true; d.setGear('D'); d.inp.brake = false; Object.assign(d.st, o); }`;
  r = await E(`(${go})({ v: 4 }); (() => { const d = __d; d.inp.wheelHeld = true; d.st.wheel = 270; const z0 = d.st.z; d.sim(1.5); return { h: d.st.h, dz: d.st.z - z0 }; })()`);
  ok('方向盤往右打，車頭往右偏（往 +z）', r.h > .15 && r.dz > .1, r);
  r = await E(() => { const d = __d; d.st.wheel = 100; d.inp.wheelHeld = false; d.st.v = 5; d.st.h = 0; d.st.z = 71.75; d.st.x = 15; d.sim(.8); return d.st.wheel; }); ok('手放開方向盤會自己回正', r === 0, r);
  // 路面判斷
  r = await E(() => { const d = __d, { S, W } = d.K; return [d.onRoad(35, S), d.onRoad(35, S + W + .5), d.onRoad(S + W + 1, S + W + 1), d.onRoad(S + W + 3, S + W + 3), d.onRoad(-10, 0), d.onRoad(0, 0)]; });
  ok('路面判斷：路上、人行道、圓角內外、界外、路口', JSON.stringify(r) === '[true,false,true,false,false,true]', r);
  // 紅綠燈
  const Tof = c => E(c2 => { for (let t = 0; t < 64; t += .5) if (__d.light(1, 1, true, t) === c2 && __d.light(1, 1, true, t + 4) === c2) return t; return -1; }, c);
  const TR = await Tof('R'), TG = await Tof('G');
  r = await E(`(${go})({ x: 70 - 7.5 - 3, z: 71.75, h: 0, v: 6, T: ${TR}, task: { i: 1, j: 1, want: 0 } }); (() => { __d.sim(1.2); return { log: __d.st.log, viol: __d.st.viol }; })()`);
  ok('紅燈開進路口算闖紅燈', r.viol === 1 && r.log[0] === '闖紅燈了', r);
  r = await E(`(${go})({ x: 70 - 7.5 - 3, z: 71.75, h: 0, v: 6, T: ${TG}, task: { i: 1, j: 1, want: 0 } }); (() => { __d.sim(4); return { viol: __d.st.viol, done: __d.st.done, x: __d.st.x, task: __d.st.task }; })()`);
  ok('綠燈直走過路口：做對 1、沒違規、出下一題', r.viol === 0 && r.done === 1 && r.x > 78 && r.task && r.task.i === 2 && r.task.j === 1, r);
  r = await E(`(${go})({ x: 70 - 7.5 - 3, z: 71.75, h: 0, v: 0, T: ${TR} }); (() => { __d.inp.brake = true; __d.sim(3); return { viol: __d.st.viol, x: __d.st.x }; })()`);
  ok('紅燈停在線前面不會被記', r.viol === 0 && r.x < 70 - 7.5, r);
  // 轉彎和方向燈
  const turn = (sig, want) => E(`(${go})({ x: 70 - 7.5 - 2, z: 71.75, h: 0, v: 5, T: ${TG}, sig: ${sig}, task: { i: 1, j: 1, want: ${want} } }); (() => { const d = __d; d.sim(.6); const inside = !!d.st.box; Object.assign(d.st, { x: 70 - 1.75, z: 70 + 6, h: Math.PI / 2, v: 5 }); d.sim(1.5); return { inside, done: d.st.done, viol: d.st.viol, log: d.st.log, sig: d.st.sig, msg: d.st.msg && d.st.msg.t, task: d.st.task }; })()`);
  r = await turn(0, 1); ok('右轉沒打方向燈：算做對但記一次違規', r.inside && r.done === 1 && r.viol === 1 && r.log[0] === '轉彎沒打方向燈', r);
  r = await turn(1, 1); ok('右轉有打右邊方向燈：做對、沒違規、方向燈自己關', r.done === 1 && r.viol === 0 && r.sig === 0 && r.task && r.task.i === 1 && r.task.j === 2, r);
  r = await turn(-1, 1); ok('右轉卻打左邊：記違規', r.done === 1 && r.viol === 1, r);
  r = await turn(0, 3); ok('教練說左轉卻右轉：不算做對，告訴他走錯', r.done === 0 && r.viol === 0 && /走錯了.*左轉/.test(r.msg || ''), r);
  // 逆向、超速、撞路邊
  r = await E(`(${go})({ x: 15, z: 70 - 1.75, h: 0, v: 5 }); (() => { __d.sim(2); return __d.st.log; })()`); ok('開在中線左邊會記逆向', r.includes('開到對向車道了'), r);
  r = await E(`(${go})({ x: 15, z: 71.75, h: 0, v: 5 }); (() => { __d.sim(2); return __d.st.log; })()`); ok('靠右開不會記逆向', r.length === 0, r);
  r = await E(`(${go})({ x: 78, z: 71.75, h: 0, v: 17 }); (() => { __d.inp.gas = true; __d.sim(2.2); return { log: __d.st.log, k: __d.st.v * 3.6 }; })()`); ok('時速超過 53 一秒半以上會記超速', r.log.includes('超速了，這裡限速 50') && r.log.length === 1, r);
  r = await E(`(${go})({ x: 30, z: 71, h: 0.2, v: 3 }); (() => { const d = __d; d.sim(2); const c = Math.cos(d.st.h), s = Math.sin(d.st.h); const pts = [[3.5, .9], [3.5, -.9], [-.9, .9], [-.9, -.9]].map(([f, q]) => d.onRoad(d.st.x + c * f - s * q, d.st.z + s * f + c * q)); return { v: d.st.v, log: d.st.log, pts }; })()`);
  ok('開上人行道會被擋住、車停下、四個角都還在路上', r.v === 0 && r.log[0] === '撞到路邊了' && r.log.length === 1 && r.pts.every(Boolean), r);
  // 鏡子左右
  r = await E(`(${go})({ x: 20, z: 71.75, h: 0, v: 0 }); (() => { const d = __d; return { mirL: d.proj('C', 0, 1.2, 66.75), mirR: d.proj('C', 0, 1.2, 76.75), viewL: d.proj('M', 40, 1.2, 66), viewR: d.proj('M', 40, 1.2, 78), sideL: d.proj('L', 5, 1, 68.5), sideR: d.proj('R', 5, 1, 75) }; })()`);
  ok('往前看：左邊的東西在畫面左邊', r.viewL[0] < 0 && r.viewR[0] > 0, [r.viewL[0], r.viewR[0]]);
  ok('中間後視鏡：左後方的東西在鏡子左邊', r.mirL[0] < 0 && r.mirR[0] > 0 && Math.abs(r.mirL[2]) < 1, [r.mirL[0], r.mirR[0]]);
  ok('左右後視鏡照得到後面隔壁的位置', Math.abs(r.sideL[0]) < 1 && Math.abs(r.sideL[1]) < 1 && Math.abs(r.sideR[0]) < 1 && Math.abs(r.sideR[1]) < 1, [r.sideL, r.sideR]);
  // 手指操作
  await E(`(${go})({ v: 0 })`); await E(() => { __d.inp.brake = true; __d.st.gear = 'P'; __d.inp.brake = false; });
  const wb = await p.locator('#wheel').boundingBox(), cx = wb.x + wb.width / 2, cy = wb.y + wb.height / 2, rr = wb.width * .4;
  await p.mouse.move(cx + rr, cy); await p.mouse.down(); for (let k = 1; k <= 9; k++) { const a = k * 10 * Math.PI / 180; await p.mouse.move(cx + rr * Math.cos(a), cy + rr * Math.sin(a)); }
  r = await E(() => ({ w: __d.st.wheel, held: __d.inp.wheelHeld })); ok('手指繞方向盤順時針四分之一圈 → 方向盤轉 90 度', Math.abs(r.w - 90) < 3 && r.held, r);
  await p.mouse.up(); ok('放開後不算握著', await E(() => !__d.inp.wheelHeld));
  const gb = await p.locator('#gas').boundingBox(); await p.mouse.move(gb.x + 20, gb.y + 20); await p.mouse.down(); await p.waitForTimeout(150); const g1 = await E(() => __d.inp.gas); await p.mouse.up(); await p.waitForTimeout(60);
  ok('油門按住才算踩、放開就鬆', g1 === true && await E(() => __d.inp.gas === false));
  await p.dispatchEvent('#sigR', 'pointerdown'); const s1 = await E(() => __d.st.sig); await p.dispatchEvent('#sigR', 'pointerdown'); ok('方向燈按一次開、再按一次關', s1 === 1 && await E(() => __d.st.sig === 0));
  await p.mouse.move(457, 150); await p.mouse.down(); await p.mouse.move(657, 150); r = await E(() => __d.inp.look); await p.mouse.up(); ok('在畫面上往右拖會轉頭看右邊', r > .5, r);
  // 選單、返回鍵
  await p.click('#menuBtn'); await p.waitForTimeout(80); ok('選單會開', await p.locator('#sh.on').count() === 1 && (await p.textContent('#box')).includes('重新開始'));
  r = await E(() => { const t = __d.st.T; return new Promise(res => setTimeout(() => res(__d.st.T - t), 300)); }); ok('開著選單時時間暫停', r === 0, r);
  await p.goBack(); await p.waitForTimeout(150); ok('返回鍵會關掉選單，不會離開', await p.locator('#sh.on').count() === 0 && p.url().includes('drive'));
  // 截圖
  await E(`(${go})({ x: 70 - 30, z: 71.75, h: 0, v: 0, T: ${TR} })`); await p.waitForTimeout(400); await p.screenshot({ path: '/tmp/dr_1.png' });
  await E(`(${go})({ x: 70 - 1.0, z: 70 + 3, h: 1.0, v: 0, T: ${TG}, sig: 1, wheel: 300 })`); await E(() => { __d.inp.wheelHeld = true; }); await p.waitForTimeout(400); await p.screenshot({ path: '/tmp/dr_2.png' });
  await p.setViewportSize({ width: 412, height: 915 }); await p.waitForTimeout(150); ok('手機直拿會請他橫過來', await p.locator('#rot').isVisible());
  ok('沒有錯誤', errs.length === 0, errs.join(' | '));
  console.log(R.join('\n')); console.log(R.every(x => x.startsWith('PASS')) ? 'ALL PASS ' + R.length : 'HAS FAIL'); await b.close(); })();
