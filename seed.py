"""バトルや図鑑を試すための見本キャラを登録する。登録機能ができたら消してよい。

使い方: python seed.py
見本を消したいとき: アプリを止めて my_database.db を消す（登録したキャラも全部消える）
"""
import math
import struct
import wave

from models import Creature, db, initialize_database
from storage import UPLOAD_DIR

FACE = (
    '<circle cx="-13" cy="-5" r="6" fill="#fff"/><circle cx="15" cy="-8" r="9" fill="#fff"/>'
    '<circle cx="-12" cy="-4" r="2" fill="#333"/><circle cx="16" cy="-7" r="3" fill="#333"/>'
    '<path d="M-14 13 Q2 24 18 11" fill="none"/>'
)

# 名前、鳴き声、色、体の形、声の高さ（Hz）
SAMPLES = [
    ('もにょすけ', 'ンゴェー', '#ffd166', 'M-40 25 Q-50 -35 0 -38 Q50 -35 40 25 Q20 40 0 25 Q-20 40 -40 25Z', 180),
    ('ギザやま', 'ギャッ！', '#74c0fc', 'M-45 20 L-30 -35 L-10 -15 L12 -38 L30 -12 L46 22 Q0 45 -45 20Z', 520),
    ('ぷるりん', 'ぷる', '#b2f2bb', 'M-30 35 Q-55 0 -20 -30 Q0 -50 22 -28 Q55 5 28 35Z', 760),
]


def write_image(filename, color, body):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="-55 -55 110 110">'
        f'<g fill="{color}" stroke="#333" stroke-width="3" stroke-linejoin="round">'
        f'<path d="{body}"/>{FACE}</g></svg>'
    )
    (UPLOAD_DIR / filename).write_text(svg, encoding='utf-8')


def write_sound(filename, pitch):
    """だんだん低くなる0.5秒の音を作る。"""
    rate = 16000
    length = rate // 2
    phase = 0
    frames = bytearray()
    for i in range(length):
        rest = 1 - i / length
        phase += 2 * math.pi * pitch * (0.6 + 0.4 * rest) / rate
        frames += struct.pack('<h', int(9000 * rest * math.sin(phase)))
    with wave.open(str(UPLOAD_DIR / filename), 'wb') as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(rate)
        file.writeframes(bytes(frames))


def main():
    initialize_database()
    with db:
        if Creature.select().exists():
            print('もうキャラがいるので、何もしませんでした')
            return
        for number, (name, sound_text, color, body, pitch) in enumerate(SAMPLES, start=1):
            image_file = f'sample{number}.svg'
            audio_file = f'sample{number}.wav'
            write_image(image_file, color, body)
            write_sound(audio_file, pitch)
            Creature.create(name=name, sound_text=sound_text, image_file=image_file, audio_file=audio_file)
    print(f'見本キャラを{len(SAMPLES)}匹登録しました')


if __name__ == '__main__':
    main()
