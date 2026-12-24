"""担当C：データ（JSON）を返す。失敗したときは {"error": "理由"} を返す。"""
from flask import Blueprint, jsonify, request

from models import Creature

api_bp = Blueprint('api', __name__, url_prefix='/api')

# ?sort= に書ける値と、並べる順番
SORT_ORDERS = {
    'new': Creature.id.desc(),
    'name': Creature.name,
    'sound': Creature.sound_text,
}


@api_bp.route('/creatures', methods=['GET'])
def list_creatures():
    order = SORT_ORDERS.get(request.args.get('sort'), SORT_ORDERS['new'])
    creatures = Creature.select().order_by(order)
    return jsonify([creature.to_dict() for creature in creatures])


@api_bp.route('/creatures', methods=['POST'])
def create_creature():
    # 届くもの: request.form の name, sound_text / request.files の image, audio
    # TODO(C): 入力を確認 → FileStorageで保存 → Creature.create → to_dict() と 201 を返す
    return jsonify(error='登録はまだ作っていません'), 501


@api_bp.route('/creatures/<int:creature_id>', methods=['DELETE'])
def delete_creature(creature_id):
    # TODO(C): なければ404。データとファイルを消して204を返す
    return jsonify(error='削除はまだ作っていません'), 501
