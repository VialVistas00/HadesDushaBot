"""Read one picture from stdin. The only output is a bounded vocabulary of labels."""
from pathlib import Path
import json
import struct
import subprocess
import sys
import numpy as np
import boon_icons
import pact_icons


def decode(data):
    if len(data) > 16 * 1024 * 1024:
        raise ValueError('size')
    command = ['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy',
               'Bypass', '-File', str(Path(__file__).with_name('icon-frame.ps1'))]
    raw = subprocess.run(command, input=data, capture_output=True, timeout=15, check=True,
                         creationflags=subprocess.CREATE_NO_WINDOW).stdout
    w, h = struct.unpack_from('<II', raw)
    stride = (3*w+3) & ~3
    if w*h > 26000000 or len(raw) != 8 + stride*h:
        raise ValueError('frame')
    rows = np.frombuffer(raw, dtype=np.uint8, offset=8).reshape(h, stride)
    return rows[:, :w*3].reshape(h, w, 3)[:, :, ::-1]


def inspect(rgb, root, game):
    answer = {'game': game, 'boons': [], 'pact': '', 'mirror': ''}
    def model(name):
        return json.loads((root/(name+'-icons.json')).read_text('utf-8-sig'))
    if game == 1:
        result = pact_icons.recognize(rgb, model('pact'))
        if result.get('layout'):
            answer.update(pact=result['pact'], mirror=result['mirror'])
    labels = boon_icons.recognize(rgb, model('boon' if game == 1 else 'boon2'))
    if labels.get('game') == game:
        answer['boons'] = labels['boons']
    if game == 2:
        if (root/'vow-icons.json').is_file():
            import vow_icons
            vows = vow_icons.recognize(rgb, model('vow')) or {}
            if vows.get('layout') and vows.get('game') == 2:
                answer.update(arcana=vows.get('arcana',''),pact=vows.get('pact',''),
                              fear=vows.get('fear'))
        if (root/'arm-icons.json').is_file():
            import arm_icons
            arm = arm_icons.recognize(rgb, model('arm')) or {}
            if arm.get('game') == 2:
                answer.update(iconWeapon=arm['weapon'], iconAspect=arm['aspect'])
    return answer


if __name__ == '__main__':
    game = int(sys.argv[2])
    if game not in [1, 2]:
        sys.exit(1)
    try:
        result = inspect(decode(sys.stdin.buffer.read(16777217)), Path(sys.argv[1]), game)
        print(json.dumps(result, ensure_ascii=True))
    except Exception:
        sys.exit(1)
