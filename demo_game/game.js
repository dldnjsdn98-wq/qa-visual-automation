(() => {
'use strict';

const LOCALES = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP' };
const SCREENS = ['lobby', 'play', 'shop', 'reward', 'settings'];
const BUGS = ['none', 'typo', 'broken'];

const I18N = {
  ko: {
    'lobby.title': '별빛 탭 퀘스트', 'lobby.play': '플레이', 'lobby.shop': '상점',
    'lobby.reward': '보상', 'lobby.settings': '설정',
    'common.back': '뒤로',
    'play.score': '점수', 'play.time': '시간', 'play.lives': '목숨', 'play.combo': '콤보',
    'play.over': '게임 오버', 'play.retry': '다시 하기', 'play.lobby': '로비',
    'shop.title': '상점', 'shop.gold': '골드',
    'shop.item1': '별빛 검', 'shop.item2': '회복 포션', 'shop.item3': '행운 부적',
    'shop.buy': '구매', 'shop.owned': '보유 중', 'shop.poor': '골드가 부족해요',
    'reward.title': '일일 보상', 'reward.banner': '오늘의 보상이 도착했어요!',
    'reward.claim': '받기', 'reward.claimed': '수령 완료',
    'settings.title': '설정', 'settings.language': '언어', 'settings.sound': '효과음',
    'settings.on': '켜짐', 'settings.off': '꺼짐'
  },
  en: {
    'lobby.title': 'STAR TAP QUEST', 'lobby.play': 'PLAY', 'lobby.shop': 'SHOP',
    'lobby.reward': 'REWARD', 'lobby.settings': 'SETTINGS',
    'common.back': 'BACK',
    'play.score': 'SCORE', 'play.time': 'TIME', 'play.lives': 'LIVES', 'play.combo': 'COMBO',
    'play.over': 'GAME OVER', 'play.retry': 'RETRY', 'play.lobby': 'LOBBY',
    'shop.title': 'SHOP', 'shop.gold': 'GOLD',
    'shop.item1': 'STAR SWORD', 'shop.item2': 'HEAL POTION', 'shop.item3': 'LUCKY CHARM',
    'shop.buy': 'BUY', 'shop.owned': 'OWNED', 'shop.poor': 'NOT ENOUGH GOLD',
    'reward.title': 'DAILY REWARD', 'reward.banner': "TODAY'S REWARD IS READY!",
    'reward.claim': 'CLAIM', 'reward.claimed': 'CLAIMED',
    'settings.title': 'SETTINGS', 'settings.language': 'LANGUAGE', 'settings.sound': 'SOUND',
    'settings.on': 'ON', 'settings.off': 'OFF'
  },
  ja: {
    'lobby.title': 'スタータップクエスト', 'lobby.play': 'プレイ', 'lobby.shop': 'ショップ',
    'lobby.reward': '報酬', 'lobby.settings': '設定',
    'common.back': '戻る',
    'play.score': 'スコア', 'play.time': '時間', 'play.lives': 'ライフ', 'play.combo': 'コンボ',
    'play.over': 'ゲームオーバー', 'play.retry': 'リトライ', 'play.lobby': 'ロビー',
    'shop.title': 'ショップ', 'shop.gold': 'ゴールド',
    'shop.item1': '星光の剣', 'shop.item2': '回復ポーション', 'shop.item3': '幸運のお守り',
    'shop.buy': '購入', 'shop.owned': '所持中', 'shop.poor': 'ゴールドが足りません',
    'reward.title': 'デイリー報酬', 'reward.banner': '今日の報酬が届きました！',
    'reward.claim': '受け取る', 'reward.claimed': '受取済み',
    'settings.title': '設定', 'settings.language': '言語', 'settings.sound': '効果音',
    'settings.on': 'オン', 'settings.off': 'オフ'
  }
};

// QA bug mode "typo": one extra char on the first shop item (RapidFuzz ~89-90% -> REVIEW)
const TYPO_ITEM1 = { ko: '별빛 검검', en: 'STAR SWORT', ja: '星光の剣剣' };
// QA bug mode "broken": shop heading replaced with garbled text (<85% -> FAIL)
const BROKEN_TITLE = 'ERR_STR_MISSING_404';

const ITEM_PRICES = [150, 80, 120];
const CLAIM_GOLD = 100;

const state = {
  lang: 'ko', screen: 'lobby', bug: 'none', sound: true,
  gold: 300, claimed: false, owned: [false, false, false]
};

const $ = (s) => document.querySelector(s);
const $$ = (s) => Array.from(document.querySelectorAll(s));
const stage = $('#stage');

function text(key) {
  if (state.bug === 'broken' && key === 'shop.title') return BROKEN_TITLE;
  if (state.bug === 'typo' && key === 'shop.item1') return TYPO_ITEM1[state.lang];
  return I18N[state.lang][key];
}

/* ---------- audio ---------- */
let actx = null;
function beep(freq, dur, type, vol) {
  if (!state.sound) return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!actx) actx = new AC();
    if (actx.state === 'suspended') actx.resume();
    const o = actx.createOscillator();
    const g = actx.createGain();
    o.type = type || 'sine';
    o.frequency.value = freq;
    g.gain.value = vol || 0.08;
    g.gain.exponentialRampToValueAtTime(0.0001, actx.currentTime + dur);
    o.connect(g); g.connect(actx.destination);
    o.start(); o.stop(actx.currentTime + dur);
  } catch (e) { /* audio is optional */ }
}

/* ---------- render ---------- */
function render() {
  const L = state.lang;
  document.documentElement.lang = LOCALES[L];
  document.title = I18N[L]['lobby.title'];
  stage.dataset.activeScreen = state.screen;
  stage.dataset.uiLang = L;
  stage.dataset.bugMode = state.bug;

  $$('.screen').forEach((s) => s.classList.toggle('active', s.dataset.screen === state.screen));
  $$('[data-i18n]').forEach((el) => { el.textContent = text(el.dataset.i18n); });
  $$('[data-gold]').forEach((el) => { el.textContent = state.gold; });
  $$('[data-lang]').forEach((b) => {
    const on = b.dataset.lang === L;
    b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on));
  });
  $$('[data-bug]').forEach((b) => {
    const on = b.dataset.bug === state.bug;
    b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on));
  });
  $$('[data-buy]').forEach((b) => {
    const i = Number(b.dataset.buy);
    b.textContent = text(state.owned[i] ? 'shop.owned' : 'shop.buy');
    b.disabled = state.owned[i];
  });
  const claim = $('#claim');
  claim.textContent = text(state.claimed ? 'reward.claimed' : 'reward.claim');
  claim.disabled = state.claimed;
  const snd = $('#sound-toggle');
  snd.textContent = text(state.sound ? 'settings.on' : 'settings.off');
  snd.classList.toggle('on', state.sound);
  hud();
}

function updateUrl() {
  try {
    const p = new URLSearchParams({ lang: state.lang, screen: state.screen, bug: state.bug });
    history.replaceState(null, '', '?' + p.toString());
  } catch (e) { /* file:// etc. */ }
}

function showScreen(name) {
  if (!SCREENS.includes(name)) name = 'lobby';
  state.screen = name;
  if (name === 'play') startGame(); else stopGame();
  render();
  updateUrl();
}

let toastTimer = 0;
function toast(msg) {
  const t = $('#toast');
  t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, 1600);
}

/* ---------- mini-game ---------- */
const cv = $('#cv');
const ctx = cv.getContext('2d');
const W = cv.width, H = cv.height;
const GAME_SECONDS = 20;

const game = {
  running: false, score: 0, time: GAME_SECONDS, lives: 3, combo: 0,
  objs: [], pops: [], spawn: 0.4, last: 0, raf: 0, flash: 0,
  bg: Array.from({ length: 50 }, () => ({
    x: Math.random() * W, y: Math.random() * H, r: 1 + Math.random() * 1.5, v: 8 + Math.random() * 20
  }))
};

function startGame() {
  cancelAnimationFrame(game.raf);
  Object.assign(game, {
    running: true, score: 0, time: GAME_SECONDS, lives: 3, combo: 0,
    objs: [], pops: [], spawn: 0.4, flash: 0, last: performance.now()
  });
  $('#over').hidden = true;
  game.raf = requestAnimationFrame(loop);
}

function stopGame() {
  game.running = false;
  cancelAnimationFrame(game.raf);
}

function endGame() {
  game.running = false;
  const earned = Math.floor(game.score / 10);
  state.gold += earned;
  $('#over-score').textContent = game.score;
  $('#over-gold').textContent = earned;
  $('#over').hidden = false;
  beep(220, 0.5, 'sawtooth', 0.06);
  render();
}

function hud() {
  $('#hud-score').textContent = game.score;
  $('#hud-time').textContent = Math.max(0, Math.ceil(game.time));
  $('#hud-lives').textContent = game.lives;
  $('#hud-combo').textContent = game.combo;
}

function spawnObj() {
  const bomb = Math.random() < 0.22;
  game.objs.push({
    bomb, x: 50 + Math.random() * (W - 100), y: -30,
    r: bomb ? 24 : 26,
    vy: 110 + Math.random() * 100 + (GAME_SECONDS - game.time) * 4,
    rot: Math.random() * 6
  });
}

function update(dt) {
  game.time -= dt;
  game.spawn -= dt;
  if (game.spawn <= 0) {
    spawnObj();
    game.spawn = Math.max(0.35, 0.75 - (GAME_SECONDS - game.time) * 0.02);
  }
  for (const o of game.objs) { o.y += o.vy * dt; o.rot += dt * 1.5; }
  game.objs = game.objs.filter((o) => {
    if (o.y > H + 40) { if (!o.bomb) game.combo = 0; return false; }
    return true;
  });
  game.pops.forEach((p) => { p.life -= dt; p.y -= 40 * dt; });
  game.pops = game.pops.filter((p) => p.life > 0);
  game.flash = Math.max(0, game.flash - dt);
  game.bg.forEach((s) => { s.y += s.v * dt; if (s.y > H) { s.y = 0; s.x = Math.random() * W; } });
  if (game.time <= 0) { game.time = 0; hud(); endGame(); }
}

function starPath(x, y, r, rot) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = rot + i * Math.PI / 5 - Math.PI / 2;
    const rr = i % 2 ? r * 0.45 : r;
    ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
  }
  ctx.closePath();
}

function draw() {
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = '#070b26'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(255,255,255,0.35)';
  game.bg.forEach((s) => { ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.2832); ctx.fill(); });
  for (const o of game.objs) {
    if (o.bomb) {
      ctx.shadowColor = '#ff2d2d'; ctx.shadowBlur = 16;
      ctx.fillStyle = '#e02020';
      ctx.beginPath(); ctx.arc(o.x, o.y, o.r, 0, 6.2832); ctx.fill();
      ctx.shadowBlur = 0;
      ctx.fillStyle = '#ffb3b3';
      ctx.beginPath(); ctx.arc(o.x - 8, o.y - 8, 6, 0, 6.2832); ctx.fill();
      ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(o.x + 6, o.y - o.r + 2); ctx.lineTo(o.x + 14, o.y - o.r - 10); ctx.stroke();
    } else {
      ctx.shadowColor = '#ffd23f'; ctx.shadowBlur = 22;
      ctx.fillStyle = '#ffe14d';
      starPath(o.x, o.y, o.r, o.rot); ctx.fill();
      ctx.shadowBlur = 0;
      ctx.fillStyle = '#fff6b0';
      starPath(o.x, o.y, o.r * 0.5, o.rot); ctx.fill();
    }
  }
  ctx.font = '700 28px "Segoe UI", Arial, sans-serif';
  ctx.textAlign = 'center';
  for (const p of game.pops) {
    ctx.globalAlpha = Math.min(1, p.life * 2);
    ctx.fillStyle = p.color; ctx.fillText(p.text, p.x, p.y);
  }
  ctx.globalAlpha = 1;
  if (game.flash > 0) {
    ctx.fillStyle = 'rgba(255,40,40,' + (game.flash * 1.6) + ')';
    ctx.fillRect(0, 0, W, H);
  }
}

function loop(ts) {
  if (!game.running) return;
  const dt = Math.min(0.05, (ts - game.last) / 1000);
  game.last = ts;
  update(dt);
  if (game.running) { draw(); hud(); game.raf = requestAnimationFrame(loop); } else { draw(); }
}

function onCanvasDown(ev) {
  if (!game.running) return;
  ev.preventDefault();
  const rect = cv.getBoundingClientRect();
  const x = (ev.clientX - rect.left) * (W / rect.width);
  const y = (ev.clientY - rect.top) * (H / rect.height);
  for (let i = game.objs.length - 1; i >= 0; i--) {
    const o = game.objs[i];
    if (Math.hypot(o.x - x, o.y - y) <= o.r + 14) {
      game.objs.splice(i, 1);
      if (o.bomb) {
        game.lives -= 1; game.combo = 0; game.flash = 0.25;
        game.pops.push({ x: o.x, y: o.y, life: 0.8, text: '-1', color: '#ff7a7a' });
        beep(140, 0.25, 'square', 0.07);
        if (game.lives <= 0) { hud(); endGame(); }
      } else {
        game.combo += 1;
        const pts = 10 + Math.min(game.combo - 1, 10) * 2;
        game.score += pts;
        game.pops.push({ x: o.x, y: o.y, life: 0.8, text: '+' + pts, color: '#ffe14d' });
        beep(520 + Math.min(game.combo, 10) * 40, 0.12, 'triangle', 0.08);
      }
      hud();
      return;
    }
  }
  game.combo = 0; // missed tap breaks the streak
  hud();
}
cv.addEventListener('pointerdown', onCanvasDown);

/* ---------- events ---------- */
document.addEventListener('click', (ev) => {
  const t = ev.target.closest('button');
  if (!t) return;
  if (t.dataset.go) { beep(440, 0.08); showScreen(t.dataset.go); return; }
  if (t.dataset.lang) { state.lang = t.dataset.lang; beep(500, 0.08); render(); updateUrl(); return; }
  if (t.dataset.bug) { state.bug = t.dataset.bug; beep(500, 0.08); render(); updateUrl(); return; }
  if (t.dataset.buy !== undefined) {
    const i = Number(t.dataset.buy);
    if (state.owned[i]) return;
    if (state.gold < ITEM_PRICES[i]) { toast(text('shop.poor')); beep(150, 0.2, 'square'); return; }
    state.gold -= ITEM_PRICES[i]; state.owned[i] = true;
    beep(700, 0.15, 'triangle'); render(); return;
  }
  if (t.id === 'claim') {
    if (state.claimed) return;
    state.claimed = true; state.gold += CLAIM_GOLD;
    beep(800, 0.2, 'triangle'); render(); return;
  }
  if (t.id === 'sound-toggle') {
    state.sound = !state.sound; render(); beep(600, 0.1); return;
  }
  if (t.id === 'retry') { startGame(); render(); return; }
});

function fit() {
  const s = Math.min(window.innerWidth / 968, window.innerHeight / 608, 1);
  stage.style.transform = 'translate(-50%, -50%) scale(' + s + ')';
}
window.addEventListener('resize', fit);

/* ---------- boot ---------- */
(function boot() {
  const q = new URLSearchParams(location.search);
  const lang = q.get('lang'), screen = q.get('screen'), bug = q.get('bug');
  if (lang && LOCALES[lang]) state.lang = lang;
  if (bug && BUGS.includes(bug)) state.bug = bug;
  fit();
  showScreen(screen && SCREENS.includes(screen) ? screen : 'lobby');
})();

})();
