"""八個職位與拉哈布雷亞共用的骨架與顏色表。外型在 outfit.py（衣服、盔甲、武器）和 head.py（臉、頭髮）。"""
import numpy as np
import head
from sculpt import pair

HAND = np.array([0.5, 1.0, 0.03]); PR = ('armU', 'armL', 'hand', 'legU', 'legL')
BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 1.0, 0)), ('spine', 'hips', (0, 1.1, 0)), ('chest', 'spine', (0, 1.26, 0)), ('neck', 'chest', (0, 1.545, -0.015)), ('head', 'neck', tuple(head.JOINT)), ('hair', 'head', (0, 1.72, -0.095)), ('cape1', 'chest', (0, 1.47, -0.13)), ('cape2', 'cape1', (0, 0.98, -0.2))]
BONES += pair('armU', 'chest', (0.185, 1.5, 0)) + pair('armL', 'armU', (0.36, 1.25, 0), PR) + pair('hand', 'armL', (0.47, 1.045, 0.025), PR) + pair('wp', 'hand', HAND, PR)
BONES += pair('legU', 'hips', (0.095, 0.97, 0)) + pair('legL', 'legU', (0.115, 0.52, 0.015), PR) + pair('foot', 'legL', (0.125, 0.1, -0.015), PR)

# 顏色：主色、深色、頭髮（暗、亮）、膚色、盔甲（暗、亮）、寶石、金屬邊
LOOK = {
    'MT': dict(cloth=0x2f62c8, dark=0x2a2e3a, hair=(0x6b4a26, 0xe0b868), skin=0xe8bd98, plate=(0x8a93a3, 0xdde3ec), gem=0x58b4ff, trim=0xd8ae50),
    'OT': dict(cloth=0x23418f, dark=0x23252d, hair=(0x3a1a10, 0xa8482c), skin=0xc48e66, plate=(0x3c424e, 0x8790a0), gem=0x4a86ff, trim=0xa8894a),
    'H1': dict(cloth=0x2f9d5c, dark=0x3a3530, hair=(0x9a6238, 0xf6cf98), skin=0xf2c8aa, plate=(0x8a93a3, 0xdde3ec), gem=0x7dffb0, trim=0xdcb45a),
    'H2': dict(cloth=0x7fae2e, dark=0x2c3326, hair=(0x5b5f68, 0xdfe3ea), skin=0xeac09c, plate=(0x8a93a3, 0xdde3ec), gem=0xd8ff6a, trim=0xd2a848),
    'D1': dict(cloth=0xb8322c, dark=0x25232a, hair=(0x14141a, 0x4a4a58), skin=0xdfae88, plate=(0x1d1f27, 0x9aa1b2), gem=0xff5a40, trim=0xc89a48),
    'D2': dict(cloth=0xc8641e, dark=0x24262e, hair=(0x201a1c, 0x5a4648), skin=0xe0b18a, plate=(0x3a3f4b, 0x848c9b), gem=0xffa040, trim=0xb8bcc6, scarf=0xe07a22),
    'D3': dict(cloth=0xb83a72, dark=0x38283a, hair=(0x6a3018, 0xd88a48), skin=0xf0c8a6, plate=(0x8a93a3, 0xdde3ec), gem=0xff8ac0, trim=0xdcb45a),
    'LA': dict(cloth=0x2a2434, dark=0x241f2c, hair=(0x9a96a8, 0xf4f2f8), skin=0xdcc4b4, plate=(0x3a3f4b, 0x848c9b), gem=0xff3a2a, trim=0xc8a048, scarf=0xa81c20),
    'D4': dict(cloth=0x5a36a8, dark=0x221d30, hair=(0x3a2458, 0xa88ad8), skin=0xecc4a6, plate=(0x8a93a3, 0xdde3ec), gem=0xb884ff, trim=0xcfa548),
}
