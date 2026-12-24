"""担当C：絵と声のファイルを保存・削除する。"""
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent / 'static' / 'uploads'


class FileStorage:
    def save(self, file):
        """送られてきたファイルを保存し、付けたファイル名を返す。"""
        # TODO(C): 重ならない名前を付ける。拡張子は送られてきた形式に合わせる
        raise NotImplementedError

    def delete(self, filename):
        """ファイルを消す。"""
        # TODO(C)
        raise NotImplementedError
