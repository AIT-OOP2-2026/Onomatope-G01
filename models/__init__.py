from .db import db
from .creature import Creature

MODELS = [Creature]


def initialize_database():
    """テーブルがなければ作る。"""
    db.connect(reuse_if_open=True)
    db.create_tables(MODELS, safe=True)
    db.close()
