"""The trailer's title tune: the game's eleven-note theme, one note for each letter of the name. usage: title_tune.py out.wav"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio'))
from band import *
from music import TH
s = Song(180, 48, 4.); b = 0
for i, (n, d) in enumerate(TH):
    m = n2m(n) + 12
    s.play('a', 'glock', b, m + 12, 3, .34, .004); s.play('a', 'chime', b, m, 4, .42, .004); s.play('a', 'harp', b, m - 12, 4, .34, .004); b += d
for at, notes, L in ((0, (50, 57, 62), 9), (8, (43, 59, 62), 6), (14, (45, 57, 64), 14)):
    for k, m in enumerate(notes): s.play('a', 'cb' if m < 46 else 'vc' if m < 58 else 'vla', at, m, L * 1.05, .3 + .05 * (at > 8))
s.play('a', 'vlntrem', 14, 76, 12, .16); s.play('a', 'vlntrem', 14, 81, 12, .14)
y = s.out('a', hall(3.4, 4800), .5, 1., once=True); y /= abs(y).max() / .7; sf.write(sys.argv[1], y, SR)
b = 0; print([round((b := b + d) / 3 - d / 3, 3) for n, d in TH])
