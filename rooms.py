"""対戦の部屋。DBには残さず、サーバーが動いている間だけ覚えておく。"""
import random
import secrets
import threading
import time

from battle import COMMANDS, Battle

LEAVE_SECONDS = 75       # この時間、画面から連絡がなければ抜けたとみなす
ROOM_SECONDS = 60 * 60   # 誰も使っていない部屋を消すまでの時間


class RoomError(Exception):
    """画面に出す理由と、HTTPの番号を持つエラー。"""

    def __init__(self, message, status):
        super().__init__(message)
        self.message = message
        self.status = status


class Player:
    def __init__(self, creature):
        self.token = secrets.token_hex(16)  # 本人だと確かめるための合言葉
        self.creature = creature            # Creature.to_dict() の形
        self.command = None                 # このターンに選んだ技
        self.last_seen = time.monotonic()
        self.left = False


class Room:
    def __init__(self, code, creature):
        self.code = code
        self.players = [Player(creature)]
        self.battle = None
        self.turn = 0
        self.actions = []  # 最後のターンの結果

    def seat_of(self, token):
        for seat, player in enumerate(self.players):
            if token == player.token:
                return seat
        raise RoomError('この部屋には入っていません', 403)

    def check_left(self):
        now = time.monotonic()
        for player in self.players:
            if now - player.last_seen > LEAVE_SECONDS:
                player.left = True

    def join(self, creature):
        self.check_left()
        if self.players[0].left:
            raise RoomError('部屋が見つかりません', 404)
        if len(self.players) == 2:
            raise RoomError('この部屋はもういっぱいです', 409)
        self.players.append(Player(creature))
        self.battle = Battle([player.creature['sound_text'] for player in self.players])
        return self.players[1]

    def choose(self, seat, command, turn):
        """技を決める。2人とも決めたら、1ターン進める。"""
        if command not in COMMANDS:
            raise RoomError('その技はありません', 400)
        if self.status() != 'fighting':
            raise RoomError('今は技を出せません', 409)
        player = self.players[seat]
        if turn != self.turn or player.command is not None:
            raise RoomError('このターンの技はもう決まっています', 409)

        player.command = command
        commands = [player.command for player in self.players]
        if None not in commands:
            self.actions = self.battle.play_turn(commands)
            self.turn += 1
            for player in self.players:
                player.command = None

    def status(self):
        if self.battle and self.battle.winner() is not None:
            return 'finished'
        if any(player.left for player in self.players):
            return 'left'
        return 'fighting' if self.battle else 'waiting'

    def to_dict(self, seat):
        """見ている人から見た部屋の様子。相手が選んだ技は、結果が出るまで教えない。"""
        sides = {'player': seat}
        if self.battle:
            sides['enemy'] = 1 - seat
        names = {number: side for side, number in sides.items()}

        result = {
            'code': self.code,
            'status': self.status(),
            'turn': self.turn,
            'chosen': self.players[seat].command is not None,
            'actions': [
                {'side': names[action['seat']], **{key: value for key, value in action.items() if key != 'seat'}}
                for action in self.actions
            ],
            'winner': None,
        }
        for side, number in sides.items():
            result[side] = {'creature': self.players[number].creature}
            if self.battle:
                result[side]['hp'] = self.battle.fighters[number].hp
        if self.battle and self.battle.winner() is not None:
            result['winner'] = names[self.battle.winner()]
        return result


class RoomList:
    """全部の部屋。2人が同時に送ってきても壊れないように、lockを取ってから使う。"""

    def __init__(self):
        self.rooms = {}
        self.lock = threading.RLock()

    def create(self, creature):
        self.remove_old()
        free = [code for code in (f'{number:04}' for number in range(10000)) if code not in self.rooms]
        if not free:
            raise RoomError('部屋がいっぱいです。少し待ってください', 503)
        room = Room(random.choice(free), creature)
        self.rooms[room.code] = room
        return room

    def get(self, code):
        if code not in self.rooms:
            raise RoomError('部屋が見つかりません', 404)
        return self.rooms[code]

    def remove_old(self):
        now = time.monotonic()
        for code, room in list(self.rooms.items()):
            idle = now - max(player.last_seen for player in room.players)
            if idle > ROOM_SECONDS or all(player.left for player in room.players):
                del self.rooms[code]


room_list = RoomList()
