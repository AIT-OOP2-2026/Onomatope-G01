"""鳴き声バトルの計算。画面やDBのことは知らず、1ターン分の結果だけを出す。"""
import random
import unicodedata

MAX_HP = 100
COMMANDS = ('cry', 'shout', 'charge')  # なく、さけぶ、ためる

CRITICAL_RATE = 1 / 4  # 必殺が出る確率
MISS_RATE = 1 / 3      # 「さけぶ」が外れる確率


def has_strong_sound(text):
    """濁点か「！」があるか。NFDにすると「ゴ」が「コ」と濁点に分かれる。"""
    return any(char in '\u3099！!' for char in unicodedata.normalize('NFD', text))


class Fighter:
    def __init__(self, sound_text):
        self.sound_text = sound_text
        self.hp = MAX_HP
        self.charged = False  # 「ためる」を使ったか


class Battle:
    """2人の対戦。席の番号（0か1）で、どちらのキャラかを区別する。"""

    def __init__(self, sound_texts):
        self.fighters = [Fighter(text) for text in sound_texts]

    def play_turn(self, commands):
        """commands[席の番号] の技を1回ずつ出す。行動した順の結果を返す。"""
        actions = []
        for seat in self.decide_order():
            attacker, target = self.fighters[seat], self.fighters[1 - seat]
            result = self.act(attacker, target, commands[seat])
            actions.append({'seat': seat, **result})
            if target.hp == 0:
                break
        return actions

    def decide_order(self):
        """鳴き声が短いほうが先。同じ長さならランダム。"""
        seats = [0, 1]
        random.shuffle(seats)
        return sorted(seats, key=lambda seat: len(self.fighters[seat].sound_text))

    def act(self, attacker, target, command):
        result = {
            'command': command,
            'hit': False,
            'damage': 0,
            'critical': False,
        }
        if command == 'charge':
            attacker.charged = True
            return result

        power = 2 if attacker.charged else 1
        attacker.charged = False  # 外れても、ためた力はなくなる

        if command == 'shout':
            if random.random() < MISS_RATE:
                return result
            power *= 1.5

        if has_strong_sound(attacker.sound_text) and random.random() < CRITICAL_RATE:
            result['critical'] = True
            power *= 2

        base = len(attacker.sound_text) * 2 + 10 + random.randint(0, 10)
        result['hit'] = True
        result['damage'] = int(base * power)
        target.hp = max(0, target.hp - result['damage'])
        return result

    def winner(self):
        """勝った席の番号。まだ決まっていなければNone。"""
        for seat, fighter in enumerate(self.fighters):
            if fighter.hp == 0:
                return 1 - seat
        return None
