// 担当C：図鑑の一覧
const cards = document.querySelector('#cards');
const sort = document.querySelector('#sort');

function createCard(creature) {
  const link = document.createElement('a');
  link.className = 'card';
  link.href = `/creatures/${creature.id}`;

  const image = document.createElement('img');
  image.src = creature.image_url;
  image.alt = '';

  // 名前は人が入力した文字なので、innerHTMLではなくappendで入れる
  link.append(image, creature.name);
  return link;
}

async function load() {
  const response = await fetch(`/api/creatures?sort=${sort.value}`);
  if (!response.ok) {
    document.querySelector('#message').textContent = '図鑑を読み込めませんでした';
    return;
  }
  const creatures = await response.json();
  document.querySelector('#count').textContent = creatures.length;
  cards.replaceChildren(...creatures.map(createCard));
}

sort.addEventListener('change', load);
load();
