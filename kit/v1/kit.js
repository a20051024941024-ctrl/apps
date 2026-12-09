/*!
 * 小遊戲共用套件 Kit v1
 * 用法：<script src="https://a20051024941024-ctrl.github.io/apps/kit/v1/kit.js"></script>
 * 之後用 window.Kit。說明：https://a20051024941024-ctrl.github.io/apps/kit/
 *
 * 版本規則：v1 這個資料夾只修 bug、只加新功能，不改舊的用法（已經在用的遊戲不會壞）。
 * 要改舊用法就開 v2 資料夾，舊遊戲照樣用 v1。
 */
(function () {
  'use strict';
  if (window.Kit) return;
  const Kit = { version: '1.1.0' };
  const d = document;
  const onReady = fn => d.body ? fn() : addEventListener('DOMContentLoaded', fn);
  const css = s => onReady(() => { const st = d.createElement('style'); st.textContent = s; d.head.appendChild(st); });

  // ================= 存檔：localStorage 包一層，壞掉或不能用也不會讓遊戲當掉 =================
  Kit.store = function (prefix) {
    const p = prefix ? prefix + '.' : '';
    return {
      get(k, def) { try { const v = localStorage.getItem(p + k); return v == null ? def : JSON.parse(v); } catch (e) { return def; } },
      set(k, v) { try { localStorage.setItem(p + k, JSON.stringify(v)); return true; } catch (e) { return false; } },
      del(k) { try { localStorage.removeItem(p + k); } catch (e) {} },
    };
  };

  // ================= 小提示：畫面下方跳一行字，1.8 秒自己消失 =================
  let toastEl = null, toastT = 0;
  css('.kit-toast{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 90px);transform:translateX(-50%);background:rgba(20,20,20,.88);color:#fff;padding:9px 16px;border-radius:18px;font:600 14px/1.3 system-ui,sans-serif;opacity:0;transition:opacity .25s;z-index:2147483000;pointer-events:none;white-space:nowrap;max-width:90vw;overflow:hidden;text-overflow:ellipsis}');
  Kit.toast = function (msg, ms = 1800) {
    if (!toastEl) { toastEl = d.createElement('div'); toastEl.className = 'kit-toast'; toastEl.setAttribute('role', 'status'); d.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.style.opacity = 1; clearTimeout(toastT); toastT = setTimeout(() => { toastEl.style.opacity = 0; }, ms);
  };
  Kit.toastStyle = function (style) { if (!toastEl) Kit.toast(' ', 1); Object.assign(toastEl.style, style); };

  // ================= 返回鍵：先關視窗 → 回首頁 → 首頁再按一次才離開 =================
  // Kit.back.init({ isHome: () => 在首頁嗎, goHome: () => 回首頁 })
  // 開視窗時 Kit.back.open(關掉的函式)；自己用按鈕關掉時 Kit.back.close(同一個函式)
  const stack = []; let backAt = 0, inited = false, opt = {};
  Kit.back = {
    init(o = {}) {
      opt = Object.assign({ isHome: () => true, goHome: () => {}, msg: '再按一次返回鍵離開', wait: 2000 }, o);
      if (inited) return; inited = true;
      history.replaceState({ kit: 'base' }, ''); history.pushState({ kit: 'top' }, '');
      addEventListener('popstate', () => {
        if (stack.length) { const fn = stack.pop(); try { fn(); } catch (e) { console.error(e); } history.pushState({ kit: 'top' }, ''); return; }
        if (!opt.isHome()) { try { opt.goHome(); } catch (e) { console.error(e); } history.pushState({ kit: 'top' }, ''); return; }
        if (Date.now() - backAt < opt.wait) { history.back(); return; }
        backAt = Date.now(); Kit.toast(opt.msg); history.pushState({ kit: 'top' }, '');
      });
    },
    open(fn) { stack.push(fn); return fn; },
    close(fn) { const i = stack.lastIndexOf(fn); if (i >= 0) stack.splice(i, 1); },
    get depth() { return stack.length; },
  };

  // ================= 直的畫面：Android 第一次點就全螢幕＋鎖直；橫的時候蓋一層「請轉直」 =================
  const isAndroid = /Android/i.test(navigator.userAgent);
  const standalone = () => matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches;
  Kit.isAndroid = isAndroid;
  Kit.lockPortrait = async function () {
    try {
      if (!d.fullscreenElement && !standalone() && d.documentElement.requestFullscreen) await d.documentElement.requestFullscreen();
      await screen.orientation.lock('portrait'); return true;
    } catch (e) { try { if (d.fullscreenElement && !standalone()) await d.exitFullscreen(); } catch (e2) {} return false; }
  };
  Kit.portrait = function (o = {}) {
    const bg = o.bg || '#111', fg = o.fg || '#fff';
    css(`.kit-rot{display:none;position:fixed;inset:0;z-index:2147483600;background:${bg};color:${fg};flex-direction:column;align-items:center;justify-content:center;gap:16px;text-align:center;padding:20px;font:16px/1.5 system-ui,sans-serif}
@media (orientation:landscape) and (max-height:520px){.kit-rot{display:flex}}
.kit-rot b{font-size:22px}.kit-rot button{font:700 17px system-ui,sans-serif;padding:12px 18px;border-radius:12px;border:0;background:${fg};color:${bg}}.kit-rot small{opacity:.8}`);
    onReady(() => {
      const r = d.createElement('div'); r.className = 'kit-rot';
      r.innerHTML = '<b>請把手機轉直的</b><button type="button">點我自動轉直的</button><small>iPhone 不能自動轉：請把控制中心的「螢幕方向鎖定」打開</small>';
      r.querySelector('button').onclick = Kit.lockPortrait; d.body.appendChild(r);
    });
    if (o.autoLock !== false) addEventListener('pointerdown', function once() { removeEventListener('pointerdown', once); if (isAndroid) Kit.lockPortrait(); }, { once: true });
  };

  // ================= 橫的畫面（1.1 新增）：Android 第一次點就全螢幕＋鎖橫；直的時候蓋一層「請轉橫」 =================
  Kit.lockLandscape = async function () {
    try {
      if (!d.fullscreenElement && !standalone() && d.documentElement.requestFullscreen) await d.documentElement.requestFullscreen();
      await screen.orientation.lock('landscape'); return true;
    } catch (e) { try { if (d.fullscreenElement && !standalone()) await d.exitFullscreen(); } catch (e2) {} return false; }
  };
  Kit.landscape = function (o = {}) {
    const bg = o.bg || '#111', fg = o.fg || '#fff';
    css(`.kit-rotl{display:none;position:fixed;inset:0;z-index:2147483600;background:${bg};color:${fg};flex-direction:column;align-items:center;justify-content:center;gap:16px;text-align:center;padding:20px;font:16px/1.5 system-ui,sans-serif}
@media (orientation:portrait) and (max-width:620px){.kit-rotl{display:flex}}
.kit-rotl b{font-size:22px}.kit-rotl button{font:700 17px system-ui,sans-serif;padding:12px 18px;border-radius:12px;border:0;background:${fg};color:${bg}}.kit-rotl small{opacity:.8}`);
    onReady(() => {
      const r = d.createElement('div'); r.className = 'kit-rotl';
      r.innerHTML = '<b>請把手機轉橫的</b><button type="button">點我自動轉橫的</button><small>iPhone 不能自動轉：請把「螢幕方向鎖定」關掉再轉</small>';
      r.querySelector('button').onclick = Kit.lockLandscape; d.body.appendChild(r);
    });
    if (o.autoLock !== false) addEventListener('pointerdown', function once() { removeEventListener('pointerdown', once); if (isAndroid) Kit.lockLandscape(); }, { once: true });
  };

  // ================= 聲音：全部用程式合成（撥弦、雜音、鼓、嗶），不用音檔 =================
  const S = Kit.sound = { ctx: null, on: true, cache: {}, master: null, _store: null };
  S.init = function (o = {}) {
    S._store = Kit.store(o.key || 'kit'); S.on = S._store.get('snd', o.on !== false);
    addEventListener('pointerdown', function once() { removeEventListener('pointerdown', once); S.ac(); }, { once: true });
    return S;
  };
  S.setOn = function (v) { S.on = !!v; if (S._store) S._store.set('snd', S.on); if (S.on) S.ac(); return S.on; };
  S.toggle = () => S.setOn(!S.on);
  S.ac = function () {
    if (!S.ctx) { try { S.ctx = new (window.AudioContext || window.webkitAudioContext)(); S.master = S.ctx.createGain(); S.master.connect(S.ctx.destination); } catch (e) { return null; } }
    if (S.ctx.state === 'suspended') S.ctx.resume(); return S.ctx;
  };
  S.volume = v => { if (S.ac()) S.master.gain.value = v; };
  const ready = () => S.on && S.ac();
  // 撥弦（像古琴、吉他）：f 頻率
  S.pluck = function (f, vol = .3, when = 0, bright = 2600) {
    if (!ready()) return; const c = S.ctx, k = Math.round(f);
    if (!S.cache[k]) { const sr = c.sampleRate, n = Math.floor(sr * 2.2), b = c.createBuffer(1, n, sr), y = b.getChannelData(0), D = Math.max(2, Math.floor(sr / f));
      for (let i = 0; i < D; i++) y[i] = Math.random() * 2 - 1; for (let i = D; i < n; i++) y[i] = .4985 * (y[i - D] + y[i - D - 1 < 0 ? 0 : i - D - 1]); S.cache[k] = b; }
    const s = c.createBufferSource(), g = c.createGain(), lp = c.createBiquadFilter(); s.buffer = S.cache[k]; lp.type = 'lowpass'; lp.frequency.value = bright; g.gain.value = vol;
    s.connect(lp).connect(g).connect(S.master); s.start(c.currentTime + when);
  };
  // 雜音掃過去（毛筆、風、水、揮刀）：f0 → f1
  S.noise = function (dur, vol, f0, f1, q = 1, when = 0) {
    if (!ready()) return; const c = S.ctx, n = Math.floor(c.sampleRate * dur), b = c.createBuffer(1, n, c.sampleRate), y = b.getChannelData(0);
    for (let i = 0; i < n; i++) y[i] = (Math.random() * 2 - 1) * (1 - i / n);
    const s = c.createBufferSource(), bp = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime + when; s.buffer = b; bp.type = 'bandpass'; bp.Q.value = q;
    bp.frequency.setValueAtTime(f0, t); bp.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); g.gain.value = vol; s.connect(bp).connect(g).connect(S.master); s.start(t);
  };
  // 鼓／打中
  S.drum = function (vol = .8, f = 90, when = 0) {
    if (!ready()) return; const c = S.ctx, o = c.createOscillator(), g = c.createGain(), t = c.currentTime + when;
    o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * .45, t + .35); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + .5);
    o.connect(g).connect(S.master); o.start(t); o.stop(t + .55); S.noise(.08, vol * .4, 900, 300, .7, when);
  };
  // 嗶一聲（按鈕、提示）
  S.beep = function (f = 880, dur = .08, vol = .2, type = 'sine', when = 0) {
    if (!ready()) return; const c = S.ctx, o = c.createOscillator(), g = c.createGain(), t = c.currentTime + when;
    o.type = type; o.frequency.value = f; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + dur); o.connect(g).connect(S.master); o.start(t); o.stop(t + dur + .02);
  };
  // 五聲音階（宮商角徵羽），從 D3 開始兩個八度多
  S.PENT = [146.8, 164.8, 185, 220, 246.9, 293.7, 329.6, 370, 440, 493.9, 587.3];
  // 念出來：手機有中文語音就用（沒有就算了）
  S.speak = function (text, o = {}) {
    if (!S.on || !window.speechSynthesis) return;
    try { const u = new SpeechSynthesisUtterance(text); u.lang = o.lang || 'zh-TW'; u.rate = o.rate || .9; u.pitch = o.pitch || 1;
      const vs = speechSynthesis.getVoices(); const v = vs.find(v => /zh[-_]TW|zh-Hant|cmn-Hant/i.test(v.lang)) || vs.find(v => /^zh/i.test(v.lang)); if (v) u.voice = v;
      speechSynthesis.cancel(); speechSynthesis.speak(u); } catch (e) {}
  };
  try { window.speechSynthesis && speechSynthesis.getVoices(); } catch (e) {}

  window.Kit = Kit;
})();
