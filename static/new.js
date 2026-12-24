// 担当B：②描く ③名前と鳴き声 ④録音 をまとめる
import { DrawingCanvas } from './drawing.js';
import { VoiceRecorder } from './recorder.js';

const drawing = new DrawingCanvas(document.querySelector('#canvas'));
const recorder = new VoiceRecorder();

// data-go="名前" のボタンを押すと、data-step="名前" の画面だけを出す
function showStep(name) {
  for (const section of document.querySelectorAll('[data-step]')) {
    section.hidden = section.dataset.step !== name;
  }
}

for (const button of document.querySelectorAll('[data-go]')) {
  button.addEventListener('click', () => showStep(button.dataset.go));
}

// 登録する。項目名は仕様書の「5. API」と同じ
async function register() {
  const data = new FormData();
  data.append('name', document.querySelector('#name').value);
  data.append('sound_text', document.querySelector('#sound-text').value);
  data.append('image', await drawing.getImage());
  data.append('audio', recorder.getAudio());

  const response = await fetch('/api/creatures', { method: 'POST', body: data });
  if (response.ok) {
    location.href = '/zukan';
    return;
  }
  const { error } = await response.json();
  document.querySelector('#message').textContent = error;
}

// TODO(B): 絵、声、入力がそろったら #submit を押せるようにする
document.querySelector('#submit').addEventListener('click', register);
