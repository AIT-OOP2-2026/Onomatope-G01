from pathlib import Path

from peewee import SqliteDatabase

# どのフォルダから起動しても、同じ場所のDBを使う
db = SqliteDatabase(Path(__file__).resolve().parent.parent / 'my_database.db')
