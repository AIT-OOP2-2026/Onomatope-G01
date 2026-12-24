// 人との対戦。計算はサーバー（battle.py、rooms.py）がして、ここは結果を動かして見せる
// player は自分、enemy は相手
const MAX_HP = 100;
const SIDES = ['player', 'enemy'];
const SCREENS = ['lobby-screen', 'waiting-screen', 'fight-screen'];
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

const $ = (id) => document.getElementById(id);
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

let creatures = [];
let fighters = {};    // { player: {creature, hp}, enemy: {...} }
let session = null;   // 入っている部屋 { code, token }
let shownTurn = 0;    // 画面に出し終わったターン
let chosenTurn = -1;  // 技を送ったターン

function showMessage(text) {
  $('message').textContent = text;
}

function showScreen(id) {
  for (const screen of SCREENS) $(screen).hidden = screen !== id;
}

// ---- サーバーとのやりとり ----

async function request(path, options = {}) {
  const response = await fetch(`/api${path}`, options);
  if (response.status === 204) return null;
  const result = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(result.error ?? 'サーバーでエラーが起きました');
    error.status = response.status;
    throw error;
  }
  return result;
}

function post(path, body) {
  return request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

// ---- キャラ選びとマッチング ----

function selectedCreature() {
  return creatures.find((creature) => creature.id === Number($('creature-select').value));
}

function updateLobby() {
  const creature = selectedCreature();
  $('creature-preview').hidden = !creature;
  if (creature) $('creature-preview').src = creature.image_url;
  $('create').disabled = !creature;
  $('join').disabled = !creature;
}

async function loadCreatures() {
  $('creature-select').replaceChildren(new Option('自分のキャラを選ぶ', ''));
  creatures = await request('/creatures?sort=name');
  $('creature-select').append(...creatures.map((creature) => new Option(creature.name, creature.id)));
  if (creatures.length === 0) showMessage('先に「作る」でキャラを登録してね');
  updateLobby();
}

// 部屋を作る、または部屋に入る
async function enterRoom(path) {
  showMessage('');
  $('create').disabled = true;
  $('join').disabled = true;
  try {
    session = await post(path, { creature_id: selectedCreature().id });
    shownTurn = 0;
    chosenTurn = -1;
    $('room-code').textContent = session.code;
    showScreen('waiting-screen');
    watchRoom(session);
  } catch (error) {
    showMessage(error.message);
  } finally {
    updateLobby();
  }
}

function leaveRoom() {
  if (!session) return;
  // ページを閉じるときでも届くように、fetchではなくsendBeaconを使う
  const body = new Blob([JSON.stringify({ token: session.token })], { type: 'application/json' });
  navigator.sendBeacon(`/api/rooms/${session.code}/leave`, body);
  session = null;
}

function backToLobby() {
  leaveRoom();
  showMessage('');
  showScreen('lobby-screen');
}

// ---- バトルの表示 ----

function showHp(side) {
  const { hp } = fighters[side];
  $(`${side}-hp`).textContent = hp;
  $(`${side}-bar`).style.width = `${(hp / MAX_HP) * 100}%`;
  $(`${side}-bar`).classList.toggle('low', hp <= 30);
}

// 文章を1文字ずつ出す
async function say(text) {
  $('log').textContent = '';
  for (const char of text) {
    $('log').textContent += char;
    if (!reduceMotion) await wait(30);
  }
  await wait(600);
}

function playVoice(creature) {
  // 音が出せなくても、バトルは続ける
  new Audio(creature.audio_url).play().catch(() => {});
}

// 鳴き声の文字を、攻撃した側から相手へ飛ばす
async function throwSound(from, to, text, big) {
  if (reduceMotion) return;
  const arena = $('arena').getBoundingClientRect();
  const center = (side) => {
    const box = $(side).getBoundingClientRect();
    return [box.left + box.width / 2 - arena.left, box.top + box.height / 2 - arena.top];
  };
  const [startX, startY] = center(from);
  const [endX, endY] = center(to);

  const word = document.createElement('div');
  word.className = 'flying-sound';
  word.textContent = text;
  $('arena').append(word);
  const at = (x, y, scale) => `translate(${x}px, ${y}px) translate(-50%, -50%) rotate(-10deg) scale(${scale})`;
  await word.animate(
    [
      { transform: at(startX, startY, 0.3) },
      { transform: at(startX, startY, 1), offset: 0.4 },
      { transform: at(endX, endY, big ? 1.6 : 1) },
    ],
    { duration: 800, easing: 'ease-in', fill: 'forwards' },
  ).finished;
  word.remove();
}

// 攻撃を受けた側が、点滅して揺れる
async function shake(side) {
  if (reduceMotion) return;
  await $(side).animate(
    [
      { transform: 'translateX(0)', opacity: 1 },
      { transform: 'translateX(-12px)', opacity: 0.2 },
      { transform: 'translateX(12px)', opacity: 1 },
      { transform: 'translateX(-12px)', opacity: 0.2 },
      { transform: 'translateX(0)', opacity: 1 },
    ],
    { duration: 400 },
  ).finished;
}

async function showAction(action) {
  const from = action.side;
  const to = from === 'player' ? 'enemy' : 'player';
  const attacker = fighters[from].creature;
  const target = fighters[to].creature;

  if (action.command === 'charge') {
    await say(`${attacker.name}は 息を 大きく すいこんだ！`);
    return;
  }

  await say(`${attacker.name}の「${attacker.sound_text}」`);
  if (!action.hit) {
    await say('声が 裏返って はずれた！');
    return;
  }
  playVoice(attacker);
  await throwSound(from, to, attacker.sound_text, action.critical);
  fighters[to].hp = Math.max(0, fighters[to].hp - action.damage);
  showHp(to);
  await shake(to);
  if (action.critical) await say('とんでもない 声が 出た！');
  await say(`${target.name}の 耳に ささった！ ${action.damage}のダメージ！`);
}

function setMoves(enabled) {
  for (const button of document.querySelectorAll('#moves button')) button.disabled = !enabled;
}

// ---- バトルの進行 ----

async function startFight(room) {
  for (const side of SIDES) {
    const { creature } = room[side];
    fighters[side] = { creature, hp: MAX_HP };
    $(`${side}-name`).textContent = side === 'player' ? `${creature.name}（自分）` : creature.name;
    $(`${side}-image`).src = creature.image_url;
    $(side).style.opacity = 1;
    showHp(side);
  }
  $('moves').hidden = false;
  $('back-to-lobby').hidden = true;
  setMoves(false);
  showScreen('fight-screen');
  await say(`${room.enemy.creature.name}が 図鑑から にじみ出てきた！`);
}

async function endFight(text) {
  session = null;
  $('moves').hidden = true;
  await say(text);
  $('back-to-lobby').hidden = false;
}

// 1秒ごとに部屋の様子を聞き、変わったところを画面に出す
async function watchRoom(mySession) {
  let started = false;
  let failures = 0;

  while (session === mySession) {
    let room;
    try {
      room = await request(`/rooms/${mySession.code}`, { headers: { 'X-Player-Token': mySession.token } });
      if (failures > 0) showMessage('');
      failures = 0;
    } catch (error) {
      if (session !== mySession) return;
      failures += 1;
      // 部屋がなくなったか、つながらない状態が続いたらあきらめる
      if (error.status || failures >= 10) {
        backToLobby();
        showMessage(error.status ? error.message : 'サーバーにつながりません');
        return;
      }
      showMessage('つなぎ直しています…');
      await wait(1000);
      continue;
    }
    if (session !== mySession) return;

    if (room.enemy && !started) {
      started = true;
      await startFight(room);
    }
    if (room.turn > shownTurn) {
      for (const action of room.actions) {
        if (session !== mySession) return;
        await showAction(action);
      }
      shownTurn = room.turn;
    }
    if (session !== mySession) return;

    if (room.status === 'finished') {
      const loser = room.winner === 'player' ? 'enemy' : 'player';
      $(loser).style.opacity = 0.2;
      const result = room.winner === 'player' ? 'あなたの 勝ち！' : 'あなたの 負け…';
      await endFight(`${fighters[loser].creature.name}は 図鑑に 帰っていった… ${result}`);
      return;
    }
    if (room.status === 'left') {
      await endFight('相手が いなくなった…');
      return;
    }
    // chosenTurnも見るのは、技を送る直前の古い返事でボタンが戻らないようにするため
    if (room.status === 'fighting' && !room.chosen && chosenTurn !== shownTurn) {
      $('log').textContent = 'どうする？';
      setMoves(true);
    }
    await wait(1000);
  }
}

async function choose(command) {
  const mySession = session;
  chosenTurn = shownTurn;
  setMoves(false);
  showMessage('');
  $('log').textContent = '相手が 技を 選ぶのを 待っています…';
  try {
    await post(`/rooms/${mySession.code}/command`, { token: mySession.token, command, turn: shownTurn });
  } catch (error) {
    if (session !== mySession) return;
    chosenTurn = -1;  // もう一度選べるようにする
    showMessage(error.message);
  }
}

$('creature-select').addEventListener('change', updateLobby);
$('create').addEventListener('click', () => enterRoom('/rooms'));
$('join-form').addEventListener('submit', (event) => {
  event.preventDefault();
  enterRoom(`/rooms/${$('code').value}/join`);
});
for (const button of document.querySelectorAll('[data-command]')) {
  button.addEventListener('click', () => choose(button.dataset.command));
}
for (const id of ['cancel', 'give-up', 'back-to-lobby']) $(id).addEventListener('click', backToLobby);

// ページを閉じたら部屋から抜ける。「戻る」で復元されたときは最初からにする
addEventListener('pagehide', leaveRoom);
addEventListener('pageshow', (event) => {
  if (event.persisted) location.reload();
});

loadCreatures().catch((error) => showMessage(error.message));
