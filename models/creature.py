from datetime import datetime

from flask import url_for
from peewee import CharField, DateTimeField, Model

from .db import db


class Creature(Model):
    """図鑑に載る生き物。絵と声はファイルに保存し、DBにはファイル名だけを入れる。"""
    name = CharField(max_length=20)
    sound_text = CharField(max_length=10)
    image_file = CharField()
    audio_file = CharField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db

    def to_dict(self):
        """APIで返す形にする。項目名は仕様書の「5. API」と同じ。"""
        return {
            'id': self.id,
            'name': self.name,
            'sound_text': self.sound_text,
            'image_url': url_for('static', filename=f'uploads/{self.image_file}'),
            'audio_url': url_for('static', filename=f'uploads/{self.audio_file}'),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M'),
        }
