# オノマトペ図鑑

落書きに名前と鳴き声をつけて、自分だけの生き物として図鑑に残すWebアプリです。

> 作っている途中です。画面の移動、図鑑の一覧、バトルが動きます。お絵かき、録音、登録、削除はまだです。

## 動作条件

- Python 3.14
- Flask 3.1.3
- peewee 4.5.3
- Google Chrome

## 使い方

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Chromeで http://localhost:8080 を開きます。

登録機能ができるまでは、見本キャラで試せます。

```bash
python seed.py
```

### 人と対戦する

1台のPCをサーバーにして、2人とも同じサーバーを開きます。

```bash
python app.py --lan
```

- 相手は、起動したときに出る `http://192.168.…:8080` のようなURLを開きます（同じWi-Fiの中だけ）。
- 「戦う」でキャラを選び、片方が「ルームを作成する」、もう片方が参加コードを入力します。
- 1台のPCで試すときは、Chromeのウィンドウを2つ並べて開きます。
- 録音は `localhost` でしかできないので、キャラはサーバーのPCで登録します。
- 終わったら `Ctrl + C` で止めます（つながっている間は、同じWi-Fiの人が開けます）。

## 担当と問い合わせ先

| 担当 | ファイル | 名前 | GitHub |
|---|---|---|---|
| A：絵と動き | `static/drawing.js`、`static/effect.js`、`templates/home.html` | | |
| B：声と登録 | `static/recorder.js`、`static/new.js`、`templates/new.html` | | |
| C：図鑑とデータ | `routes/api.py`、`storage.py`、`models/`、`static/zukan.js`、`templates/zukan.html`、`templates/detail.html` | | |

まだ作っていない場所には `TODO(A)` のように担当を書いてあります。

```bash
grep -rn "TODO(" --include="*.py" --include="*.js" --include="*.html" .
```
