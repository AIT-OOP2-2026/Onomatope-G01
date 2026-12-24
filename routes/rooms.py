"""対戦の部屋のAPI。画面は1秒ごとに GET で様子を聞きに来る。"""
import time

from flask import Blueprint, jsonify, request

from models import Creature
from rooms import RoomError, room_list

rooms_bp = Blueprint('rooms', __name__, url_prefix='/api/rooms')


@rooms_bp.errorhandler(RoomError)
def handle_room_error(error):
    return jsonify(error=error.message), error.status


def read_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise RoomError('送られたデータを読めませんでした', 400)
    return data


def find_creature():
    creature_id = read_json().get('creature_id')
    if type(creature_id) is not int:
        raise RoomError('キャラを選んでください', 400)
    creature = Creature.get_or_none(Creature.id == creature_id)
    if creature is None:
        raise RoomError('キャラが見つかりません', 404)
    return creature.to_dict()


@rooms_bp.route('', methods=['POST'])
def create_room():
    creature = find_creature()
    with room_list.lock:
        room = room_list.create(creature)
        return jsonify(code=room.code, token=room.players[0].token), 201


@rooms_bp.route('/<code>/join', methods=['POST'])
def join_room(code):
    creature = find_creature()
    with room_list.lock:
        player = room_list.get(code).join(creature)
        return jsonify(code=code, token=player.token)


@rooms_bp.route('/<code>', methods=['GET'])
def show_room(code):
    with room_list.lock:
        room = room_list.get(code)
        seat = room.seat_of(request.headers.get('X-Player-Token'))
        room.players[seat].last_seen = time.monotonic()
        room.check_left()
        return jsonify(room.to_dict(seat))


@rooms_bp.route('/<code>/command', methods=['POST'])
def choose_command(code):
    data = read_json()
    with room_list.lock:
        room = room_list.get(code)
        seat = room.seat_of(data.get('token'))
        room.choose(seat, data.get('command'), data.get('turn'))
        return '', 204


@rooms_bp.route('/<code>/leave', methods=['POST'])
def leave_room(code):
    data = read_json()
    with room_list.lock:
        room = room_list.get(code)
        room.players[room.seat_of(data.get('token'))].left = True
        return '', 204
