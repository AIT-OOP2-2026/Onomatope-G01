"""オノマトペ図鑑の起動ファイル。

python app.py        自分のPCだけで使う（開発用）
python app.py --lan  同じネットワークのほかのPCからも開ける（対戦用）
"""
import sys

from flask import Flask

from models import db, initialize_database
from routes import blueprints


def create_app():
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 送れるデータは5MBまで
    app.json.ensure_ascii = False  # JSONの日本語をそのまま返す

    initialize_database()

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    # リクエストごとにDBへの接続を開いて、終わったら閉じる
    @app.before_request
    def open_db():
        db.connect(reuse_if_open=True)

    @app.teardown_request
    def close_db(error):
        if not db.is_closed():
            db.close()

    return app


if __name__ == '__main__':
    # デバッグ画面からはPCを操作できてしまうので、ほかのPCに公開するときは必ず切る
    lan = '--lan' in sys.argv
    create_app().run(host='0.0.0.0' if lan else '127.0.0.1', port=8080, debug=not lan)
