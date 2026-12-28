"""동작 확인용: 캐릭터마다 동작 x 시각 표"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import chars, anims
from kit import *
from PIL import Image
n = sys.argv[1]; c, opt = chars.BUILD[n](); arm, ob, _ = finalize(c, **opt); studio(res=(230, 260), samples=4)
T = {'Idle': (0, .6), 'Run': (0, .15, .35, .5, .75), 'Attack': (.33, .52, .62, .7, .85), 'Skill': (.33, .5, .62, .74, .9), 'Ultimate': (.25, .45, .6, .78, .9), 'Death': (.3, .5, .65, 1)}
S = Image.new('RGB', (230*5, 260*5))
for y, k in enumerate(['Run', 'Attack', 'Skill', 'Ultimate', 'Death']):
    _, f = anims.clip(n, k)
    for x, t in enumerate(T[k]): pose(arm, *f(t)); shot('/tmp/as_%s.png' % n, (-3.2, -4.6, 2.2), (0, -.1, .85), 62); S.paste(Image.open('/tmp/as_%s.png' % n).convert('RGB'), (x*230, y*260))
S.save(f'/tmp/anim_{n}.png')
