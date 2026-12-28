import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import chars, kit
from kit import *
out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/prev'
c, opt = chars.BUILD[sys.argv[1]](); arm, ob, img = finalize(c, **opt)
studio(res=(500, 640), samples=16)
if len(sys.argv) <= 3: pose(arm, *chars.IDLE[sys.argv[1]])
shot(f'{out}_{sys.argv[1]}_f.png', (-1.6, -5.2, 1.7), (0, 0, .92)); shot(f'{out}_{sys.argv[1]}_b.png', (2.2, 4.8, 1.8), (0, 0, .92)); shot(f'{out}_{sys.argv[1]}_h.png', (-.7, -2.2, 1.6), (0, 0, 1.38))
