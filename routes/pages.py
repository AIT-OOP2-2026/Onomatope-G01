"""画面（HTML）を返す。"""
from flask import Blueprint, abort, render_template

from models import Creature

pages_bp = Blueprint('pages', __name__)


@pages_bp.route('/')
def home():
    return render_template('home.html')


@pages_bp.route('/new')
def new():
    return render_template('new.html')


@pages_bp.route('/zukan')
def zukan():
    return render_template('zukan.html')


@pages_bp.route('/creatures/<int:creature_id>')
def detail(creature_id):
    creature = Creature.get_or_none(Creature.id == creature_id)
    if creature is None:
        abort(404)
    return render_template('detail.html', creature=creature.to_dict())


@pages_bp.route('/battle')
def battle():
    return render_template('battle.html')
