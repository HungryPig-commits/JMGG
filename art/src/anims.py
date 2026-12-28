"""동작. 키마다 기본 자세(IDLE)에서 달라지는 값만 적음"""
import math
import chars
from kit import *
FPS = 30
def merge(base, over):
    r, l, w = [dict(x) for x in base]; o = list(over)+[{}]*(3-len(over)); r.update(o[0]); l.update(o[1]); w.update(o[2]); return r, l, w
def mix(a, b, t):
    out = []
    for x, y in zip(a, b): out.append({k: tuple(lerp(x.get(k, (0, 0, 0))[i], y.get(k, (0, 0, 0))[i], t) for i in range(3)) for k in {**x, **y}})
    return out
def ease(t, k):
    return {'s': t*t*(3-2*t), 'i': t**2.6, 'o': 1-(1-t)**2.6, 'l': t}[k]
LEAN = lambda x, tw=0: {'Spine': (x*.5, 0, tw*.4), 'Chest': (x*.5, 0, tw*.6)}
def lunge(d, a=34): return {'UpperLeg.L': (-a*d, -4, 6), 'LowerLeg.L': (a*.8*d, 0, 0), 'Foot.L': (0, 4, 0), 'UpperLeg.R': (a*.7*d, 4, -10), 'LowerLeg.R': (10*d, 0, 0), 'Foot.R': (6, -4, 0)}
def H(y=0, z=0): return {'Hips': (0, y, z)}
# (프레임 수, 키 목록[(시각, 완급, 회전, 이동, 월드 회전)])
K = {}
K['Falconer'] = dict(
    Attack=(26, [(0, 's'), (.32, 's', {'UpperArm.L': (-88, 78, 0), 'LowerArm.L': (0, 0, 0), 'UpperArm.R': (-80, -60, 30), 'LowerArm.R': (0, 0, 40), **LEAN(0, 0), 'Hips': (0, 0, 0), 'Head': (0, 0, 0)}, {}, {'Bow': (0, 0, 0)}),
        (.60, 'o', {'UpperArm.L': (-90, 80, 0), 'LowerArm.L': (0, 0, 0), 'UpperArm.R': (-84, -30, -30), 'LowerArm.R': (0, 0, 128), **LEAN(-3, -24), 'Hips': (0, 0, -8), 'Head': (0, 0, 28), **lunge(.4)}, {}, {'Bow': (0, 0, 0), 'Falcon': (0, 0, 0)}),
        (.68, 'o', {'UpperArm.L': (-86, 80, 0), 'LowerArm.L': (0, 0, 0), 'UpperArm.R': (-70, -20, -46), 'LowerArm.R': (0, 0, 80), **LEAN(-8, -30), 'Hips': (0, 0, -8), 'Head': (0, 0, 32), **lunge(.4)}, {}, {'Bow': (-8, 0, 0), 'Falcon': (0, 0, 0)}), (1, 's')]),
    Skill=(34, [(0, 's'), (.3, 's', {'UpperArm.R': (24, -58, 0), 'LowerArm.R': (0, 0, 60), **LEAN(10, 24), **lunge(.3)}, H(0, -.05), {}),
        (.5, 'o', {'UpperArm.R': (-118, -74, 0), 'LowerArm.R': (0, 0, 12), **LEAN(-6, -14), 'FalconWing.L': (0, -100, 0), 'FalconWing.R': (0, 100, 0), **lunge(.7)}, {**H(-.06, -.03), 'Falcon': (0, -.25, .22)}, {'Falcon': (35, 0, 0)}),
        (.62, 'l', {'UpperArm.R': (-116, -74, 0), 'LowerArm.R': (0, 0, 14), 'FalconWing.L': (0, -30, 0), 'FalconWing.R': (0, 30, 0), **lunge(.7)}, {**H(-.06, -.03), 'Falcon': (.1, -.7, .5)}, {'Falcon': (50, 0, -8)}),
        (.74, 'l', {'UpperArm.R': (-112, -74, 0), 'LowerArm.R': (0, 0, 18), 'FalconWing.L': (0, -110, 0), 'FalconWing.R': (0, 110, 0), **lunge(.6)}, {**H(-.05, -.03), 'Falcon': (.1, -.5, .42)}, {'Falcon': (20, 0, 90)}),
        (.87, 's', {'UpperArm.R': (-60, -66, 0), 'LowerArm.R': (0, 0, 40), 'FalconWing.L': (0, -50, 0), 'FalconWing.R': (0, 50, 0)}, {'Falcon': (0, -.1, .14)}, {'Falcon': (-10, 0, 40)}), (1, 's')]),
    Ultimate=(48, [(0, 's'), (.25, 's', {'UpperArm.L': (0, 70, 0), 'UpperArm.R': (-20, -70, 0), 'LowerArm.R': (0, 0, 100), **LEAN(16), 'Head': (14, 0, 0), 'UpperLeg.L': (-40, 0, 6), 'LowerLeg.L': (66, 0, 0), 'UpperLeg.R': (-30, 0, -6), 'LowerLeg.R': (60, 0, 0), 'Foot.L': (-26, 0, 0), 'Foot.R': (-30, 0, 0)}, H(0, -.17), {}),
        (.45, 'o', {'UpperArm.L': (-160, 80, 0), 'LowerArm.L': (0, 0, 0), 'UpperArm.R': (-155, -80, 0), 'LowerArm.R': (0, 0, 10), **LEAN(-14), 'Head': (-22, 0, 0), 'FalconWing.L': (0, -110, 0), 'FalconWing.R': (0, 110, 0)}, {**H(0, .10), 'Falcon': (.15, 0, .5)}, {'Bow': (-70, 0, 0), 'Falcon': (-40, 0, 0)}),
        (.6, 's', {'UpperArm.L': (-156, 80, 0), 'LowerArm.L': (0, 0, 0), 'UpperArm.R': (-150, -80, 0), 'LowerArm.R': (0, 0, 14), **LEAN(-12), 'Head': (-20, 0, 0), 'FalconWing.L': (0, -20, 0), 'FalconWing.R': (0, 20, 0)}, {**H(0, 0), 'Falcon': (.2, .1, .85)}, {'Bow': (-70, 0, 0), 'Falcon': (-30, 0, 60)}),
        (.78, 'l', {'UpperArm.L': (-140, 80, 0), 'UpperArm.R': (-130, -80, 0), 'LowerArm.R': (0, 0, 20), **LEAN(-8), 'FalconWing.L': (0, -110, 0), 'FalconWing.R': (0, 110, 0)}, {'Falcon': (.1, .1, .6)}, {'Bow': (-50, 0, 0), 'Falcon': (0, 0, 40)}), (1, 's')]))
K['Swiftblade'] = dict(
    Attack=(20, [(0, 's'), (.3, 's', {'UpperArm.R': (34, -62, 0), 'LowerArm.R': (0, 0, 98), 'UpperArm.L': (-30, 60, 0), 'LowerArm.L': (0, 0, -40), **LEAN(2, 26), 'Head': (0, 0, -30), 'Hips': (0, 0, 24)}, H(.05, -.03), {'Weapon': (0, 0, 0)}),
        (.52, 'i', {'UpperArm.R': (-92, -88, 0), 'LowerArm.R': (0, 0, 0), 'UpperArm.L': (50, 48, 0), 'LowerArm.L': (0, 0, -20), **LEAN(10, -30), 'Hips': (0, 0, -10), 'Head': (-6, 0, 26), 'UpperLeg.R': (-46, 4, 0), 'LowerLeg.R': (44, 0, 0), 'UpperLeg.L': (36, -4, 10), 'LowerLeg.L': (8, 0, 0), 'Foot.L': (14, 0, 0), 'Foot.R': (2, 0, 0)}, H(-.20, -.13), {'Weapon': (0, 0, 0)}),
        (.66, 's', {'UpperArm.R': (-90, -88, 0), 'LowerArm.R': (0, 0, 4), 'UpperArm.L': (48, 48, 0), 'LowerArm.L': (0, 0, -20), **LEAN(9, -28), 'Hips': (0, 0, -10), 'Head': (-6, 0, 26), 'UpperLeg.R': (-45, 4, 0), 'LowerLeg.R': (44, 0, 0), 'UpperLeg.L': (35, -4, 10), 'LowerLeg.L': (8, 0, 0), 'Foot.L': (14, 0, 0)}, H(-.19, -.13), {'Weapon': (0, 0, 0)}), (1, 's')]))
_th = K['Swiftblade']['Attack'][1]
def flurry(n):
    ks = [(0, 's')]
    for i in range(n):
        a, b = list(_th[1]), list(_th[2]); o = (i % 3-1)*9
        a[0] = .10+.72*i/n; b[0] = a[0]+.72/n*.55; b[1] = 'o'; a[1] = 's'
        a[3] = H(-.10, -.10); a[2] = {**a[2], **{k: b[2][k] for k in ('UpperLeg.L', 'UpperLeg.R', 'LowerLeg.L', 'LowerLeg.R', 'Foot.L')}, 'Hips': (0, 0, 4)}; b[4] = {'Weapon': (o, 0, o*.6)}; b[2] = {**b[2], 'UpperArm.R': (-92+o, -88, 0)}
        ks += [tuple(a), tuple(b)]
    return ks+[(1, 's')]
K['Swiftblade']['Skill'] = (44, flurry(5))
K['Swiftblade']['Ultimate'] = (46, [(0, 's'), (.22, 's', {'UpperArm.R': (-60, -60, 0), 'LowerArm.R': (0, 0, 118), 'UpperArm.L': (10, 60, 0), 'Hips': (0, 0, 0), 'Head': (6, 0, 0), **LEAN(0)}, {}, {'Weapon': (-90, 0, 0)}), (.38, 's', {'UpperArm.R': (-60, -60, 0), 'LowerArm.R': (0, 0, 118), 'Hips': (0, 0, 0), 'Head': (6, 0, 0)}, {}, {'Weapon': (-90, 0, 0)}),
    (.52, 's', {**_th[1][2], **lunge(.5, 44)}, H(.08, -.12), {'Weapon': (0, 0, 0)}), (.60, 'i', _th[2][2], H(-.55, -.13), {'Weapon': (0, 0, 0)}), (.80, 's', _th[3][2], H(-.55, -.13), {'Weapon': (0, 0, 0)}), (1, 's')])
throw = lambda up: [(0, 's'), (.34, 's', {'UpperArm.R': (-150 if up else 30, -70, 0), 'LowerArm.R': (0, 0, 70), 'UpperArm.L': (-60, 66, 0), 'LowerArm.L': (0, 0, -20), **LEAN(-8, 26), 'Hips': (0, 0, 14), **lunge(.3)}, H(.05, -.02), {'Weapon': (-60, 0, 0)}),
    (.52, 'i', {'UpperArm.R': (-64, -82, 20), 'LowerArm.R': (0, 0, 4), 'UpperArm.L': (30, 58, 0), 'LowerArm.L': (0, 0, -30), **LEAN(18, -30), 'Hips': (0, 0, -12), 'Head': (-8, 0, 18), **lunge(1)}, H(-.12, -.09), {'Weapon': (20, 0, 0)}), (.66, 'o', {'UpperArm.R': (-36, -76, 30), 'LowerArm.R': (0, 0, 10), 'UpperArm.L': (30, 58, 0), **LEAN(20, -34), 'Hips': (0, 0, -12), **lunge(1)}, H(-.12, -.09), {'Weapon': (50, 0, 0)}), (1, 's')]
K['Alchemist'] = dict(Attack=(24, throw(True)), Skill=(28, throw(False)),
    Ultimate=(50, [(0, 's'), (.28, 's', {'UpperArm.L': (-70, 66, 0), 'LowerArm.L': (0, 0, -70), 'UpperArm.R': (-70, -66, 0), 'LowerArm.R': (0, 0, 76), **LEAN(14), 'Head': (12, 0, 0), 'UpperLeg.L': (-34, 0, 6), 'LowerLeg.L': (56, 0, 0), 'UpperLeg.R': (-28, 0, -6), 'LowerLeg.R': (54, 0, 0), 'Foot.L': (-20, 0, 0), 'Foot.R': (-26, 0, 0)}, H(0, -.14), {}),
        (.48, 'o', {'UpperArm.L': (-165, 74, 0), 'LowerArm.L': (0, 0, -8), 'UpperArm.R': (-165, -74, 0), 'LowerArm.R': (0, 0, 8), **LEAN(-14), 'Head': (-20, 0, 0)}, H(0, .12), {}), (.62, 's', {'UpperArm.L': (-162, 74, 0), 'LowerArm.L': (0, 0, -8), 'UpperArm.R': (-162, -74, 0), 'LowerArm.R': (0, 0, 8), **LEAN(-12), 'Head': (-20, 0, 0)}, H(0, 0), {}),
        (.76, 'i', {'UpperArm.L': (-40, 40, 0), 'LowerArm.L': (0, 0, 0), 'UpperArm.R': (-40, -40, 0), 'LowerArm.R': (0, 0, 0), **LEAN(22), 'Head': (-14, 0, 0), **lunge(.8)}, H(-.06, -.10), {'Weapon': (0, 0, 0)}), (1, 's')]))
K['Bulwark'] = dict(
    Attack=(26, [(0, 's'), (.36, 's', {'UpperArm.R': (-168, -74, 0), 'LowerArm.R': (0, 0, 56), **LEAN(-8, 18)}, H(.04, .02), {'Weapon': (-120, 0, 0)}), (.54, 'i', {'UpperArm.R': (-52, -76, 14), 'LowerArm.R': (0, 0, 8), **LEAN(20, -20), 'Head': (-8, 0, 10), **lunge(.8)}, H(-.12, -.08), {'Weapon': (36, 0, 0)}), (.68, 's', {'UpperArm.R': (-50, -76, 14), 'LowerArm.R': (0, 0, 8), **LEAN(19, -20), 'Head': (-8, 0, 10), **lunge(.8)}, H(-.12, -.08), {'Weapon': (40, 0, 0)}), (1, 's')]),
    Skill=(26, [(0, 's'), (.32, 's', {'UpperArm.L': (12, 60, 0), 'LowerArm.L': (0, 0, -96), **LEAN(6, -22), 'Hips': (0, 0, -8), **lunge(.3)}, H(.06, -.05), {'Shield': (0, 0, -8)}), (.52, 'i', {'UpperArm.L': (-84, 74, 0), 'LowerArm.L': (0, 0, -18), **LEAN(16, 26), 'Hips': (0, 0, 8), 'Head': (-6, 0, -20), **lunge(1)}, H(-.22, -.09), {'Shield': (-10, 0, 0)}), (.68, 's', {'UpperArm.L': (-82, 74, 0), 'LowerArm.L': (0, 0, -20), **LEAN(15, 26), 'Hips': (0, 0, 8), 'Head': (-6, 0, -20), **lunge(1)}, H(-.21, -.09), {'Shield': (-8, 0, 0)}), (1, 's')]),
    Ultimate=(50, [(0, 's'), (.30, 's', {'UpperArm.L': (-130, 72, 0), 'LowerArm.L': (0, 0, -30), 'UpperArm.R': (-150, -72, 0), 'LowerArm.R': (0, 0, 20), **LEAN(-12), 'Head': (-14, 0, 0)}, H(0, .06), {'Shield': (-8, 0, 0), 'Weapon': (-90, 0, 0)}), (.46, 'i', {'UpperArm.L': (-58, 70, 0), 'LowerArm.L': (0, 0, -34), 'UpperArm.R': (-60, -66, 0), 'LowerArm.R': (0, 0, 40), **LEAN(16), 'Head': (-8, 0, 0), 'UpperLeg.L': (-52, 0, 10), 'LowerLeg.L': (78, 0, 0), 'UpperLeg.R': (-6, 0, -10), 'LowerLeg.R': (64, 0, 0), 'Foot.L': (-24, 0, 0), 'Foot.R': (-8, 0, 0)}, H(0, -.17), {'Shield': (0, 0, 0), 'Weapon': (-70, 0, 0)}), (.80, 's', {'UpperArm.L': (-58, 70, 0), 'LowerArm.L': (0, 0, -34), 'UpperArm.R': (-60, -66, 0), 'LowerArm.R': (0, 0, 40), **LEAN(14), 'Head': (-8, 0, 0), 'UpperLeg.L': (-52, 0, 10), 'LowerLeg.L': (78, 0, 0), 'UpperLeg.R': (-6, 0, -10), 'LowerLeg.R': (64, 0, 0), 'Foot.L': (-24, 0, 0), 'Foot.R': (-8, 0, 0)}, H(0, -.165), {'Shield': (0, 0, 0), 'Weapon': (-70, 0, 0)}), (1, 's')]))
_hang = lambda a, b, c_: {'Chain1': a, 'Chain2': b, 'Ball': c_}
K['Gladiator'] = dict(
    Attack=(26, [(0, 's'), (.34, 's', {'UpperArm.R': (-60, -20, -40), 'LowerArm.R': (0, 0, 70), **LEAN(0, -34), 'Hips': (0, 0, -14), 'Head': (0, 0, 30)}, H(.03, -.02), {'Weapon': (-10, 0, -110), **_hang((0, 0, -150), (10, 0, -170), (20, 0, -180))}), (.50, 'i', {'UpperArm.R': (-84, -84, 0), 'LowerArm.R': (0, 0, 14), **LEAN(12, 6), **lunge(.8)}, H(-.10, -.08), {'Weapon': (8, 0, 0), **_hang((6, 0, -20), (4, 0, -40), (0, 0, -60))}), (.62, 'l', {'UpperArm.R': (-78, -70, 50), 'LowerArm.R': (0, 0, 50), **LEAN(14, 34), 'Head': (0, 0, -18), **lunge(.8)}, H(-.10, -.08), {'Weapon': (10, 0, 60), **_hang((8, 0, 60), (8, 0, 50), (8, 0, 40))}), (.80, 's', {'UpperArm.R': (-40, -60, 40), 'LowerArm.R': (0, 0, 70), **LEAN(8, 20)}, H(-.04, -.04), {'Weapon': (0, 0, 40), **_hang((60, 0, 40), (70, 0, 30), (80, 0, 20))}), (1, 's')]),
    Skill=(30, [(0, 's'), (.34, 's', {'UpperArm.R': (-170, -74, 0), 'LowerArm.R': (0, 0, 40), **LEAN(-10, 10)}, H(.02, .06), {'Weapon': (-120, 0, 0), **_hang((-150, 0, 0), (-170, 0, 0), (-190, 0, 0))}), (.50, 'i', {'UpperArm.R': (-70, -82, 8), 'LowerArm.R': (0, 0, 4), **LEAN(26, -14), 'Head': (-14, 0, 8), **lunge(1)}, H(-.16, -.11), {'Weapon': (24, 0, 0), **_hang((40, 0, 0), (50, 0, 0), (56, 0, 0))}), (.70, 's', {'UpperArm.R': (-66, -82, 8), 'LowerArm.R': (0, 0, 6), **LEAN(24, -14), 'Head': (-14, 0, 8), **lunge(1)}, H(-.16, -.11), {'Weapon': (28, 0, 0), **_hang((50, 0, 0), (60, 0, 0), (62, 0, 0))}), (1, 's')]),
    Ultimate=(54, [(0, 's')]+[(.12+.09*i, 'l', {'UpperArm.R': (-172, -80, 0), 'LowerArm.R': (0, 0, 14), 'UpperArm.L': (-30, 50, 0), 'LowerArm.L': (0, 0, -80), **LEAN(-8), 'Head': (-14, 0, 0)}, H(0, .02), {'Weapon': (-80, 0, -120*i), **_hang((-8, 0, -120*i-20), (-4, 0, -120*i-40), (0, 0, -120*i-60))}) for i in range(7)]+[(.80, 'i', {'UpperArm.R': (-60, -78, 0), 'LowerArm.R': (0, 0, 10), 'UpperArm.L': (-60, 60, 0), **LEAN(20), **lunge(1)}, H(-.08, -.11), {'Weapon': (30, 0, -720), **_hang((40, 0, -720), (50, 0, -720), (60, 0, -720))}), (1, 's', {}, {}, {'Weapon': (-28, 0, -740), **_hang((80, 0, -720), (88, 0, -720), (90, 0, -720))})]))
pl = lambda x, e: {'UpperArm.L': (-76, 72, 0), 'LowerArm.L': (0, 0, -10), 'UpperArm.R': (x, -60, 10), 'LowerArm.R': (0, 0, e)}
K['Bard'] = dict(
    Attack=(24, [(0, 's'), (.34, 's', {**pl(-78, 96), **LEAN(-2, -16), 'Head': (0, 0, 16)}, {}, {'Bow': (0, 0, 0)}), (.56, 'o', {**pl(-72, 134), **LEAN(-4, -28), 'Head': (0, 0, 26), **lunge(.4)}, {}, {'Bow': (0, 0, 0)}), (.66, 'o', {**pl(-60, 88), 'UpperArm.R': (-64, -50, -34), **LEAN(-7, -30), 'Head': (0, 0, 28), **lunge(.4)}, {}, {'Bow': (-6, 0, 0)}), (1, 's')]),
    Skill=(36, [(0, 's')]+[(.18+.16*i, 's', {**pl((-86, -56)[i % 2], (100, 72)[i % 2]), 'UpperArm.L': (-56, 66, 0), 'LowerArm.L': (0, 0, -50), 'Head': (0, (-12, 10)[i % 2], 0), 'Spine': (0, (4, -4)[i % 2], 0)}, H(0, (-.02, .02)[i % 2]), {'Bow': (0, (6, -6)[i % 2], 30)}) for i in range(5)]+[(1, 's')]),
    Ultimate=(54, [(0, 's'), (.24, 's', {**pl(-60, 100), 'UpperArm.L': (-50, 66, 0), 'LowerArm.L': (0, 0, -60), **LEAN(14), 'Head': (14, 0, 0), 'UpperLeg.L': (-28, 0, 6), 'LowerLeg.L': (50, 0, 0), 'UpperLeg.R': (-24, 0, -6), 'LowerLeg.R': (48, 0, 0), 'Foot.L': (-20, 0, 0), 'Foot.R': (-24, 0, 0)}, H(0, -.11), {'Bow': (10, 0, 20)}), (.44, 'o', {'UpperArm.L': (-168, 76, 0), 'LowerArm.L': (0, 0, -10), 'UpperArm.R': (-110, -20, -20), 'LowerArm.R': (0, 0, 10), **LEAN(-14), 'Head': (-20, 0, 0)}, H(0, .12), {'Bow': (-10, 0, 0)}), (.74, 's', {'UpperArm.L': (-162, 76, 0), 'LowerArm.L': (0, 0, -14), 'UpperArm.R': (-90, -14, -20), 'LowerArm.R': (0, 0, 10), **LEAN(-12), 'Head': (-18, 0, 0)}, H(0, .0), {'Bow': (-8, 0, 0)}), (1, 's')]))
def death(name):
    base = chars.IDLE[name]; W = {k: (90, 0, 0) if k in ('Weapon', 'Bow', 'Shield') else v for k, v in base[2].items()}
    if name == 'Falconer': W['Falcon'] = (0, 0, 60)
    if name == 'Gladiator': W = {'Weapon': (0, 0, 60), 'Chain1': (0, 0, 50), 'Chain2': (0, 0, 30), 'Ball': (0, 0, 10)}
    if name in ('Swiftblade', 'Bulwark'): W['Weapon'] = (0, 0, 50)
    if name == 'Bulwark': W['Shield'] = (-88, 0, 20)
    knee = {'UpperLeg.L': (-30, 0, 8), 'LowerLeg.L': (95, 0, 0), 'UpperLeg.R': (-20, 0, -8), 'LowerLeg.R': (88, 0, 0), 'Foot.L': (30, 0, 0), 'Foot.R': (30, 0, 0)}
    lie = {'Hips': (-84, 0, 6), 'Spine': (0, 0, 0), 'Head': (6, 0, 24), 'UpperArm.L': (0, 28, 0), 'LowerArm.L': (0, 0, -20), 'UpperArm.R': (0, -24, 0), 'LowerArm.R': (0, 0, 24), 'UpperLeg.L': (-6, -10, 0), 'LowerLeg.L': (18, 0, 0), 'UpperLeg.R': (2, 8, 0), 'LowerLeg.R': (4, 0, 0), 'Foot.L': (30, 0, 0), 'Foot.R': (30, 0, 0), 'Cape1': (0, 0, 0)}
    return (44, [(0, 's'), (.30, 's', {**LEAN(24), 'Head': (22, 0, 0), **knee, 'UpperArm.L': (10, 60, 0), 'UpperArm.R': (10, -60, 0)}, H(.02, -.32), {}), (.62, 'i', lie, H(.25, -.575), W), (.72, 'o', {**lie, 'Head': (0, 0, 24)}, H(.25, -.56), W), (1, 's', lie, H(.25, -.575), W)])
def run(name):
    base = chars.IDLE[name]; N = 20; heavy = name in ('Bulwark', 'Gladiator')
    def f(t):
        a = 2*math.pi*t; s = math.sin(a); r, l, w = [dict(x) for x in base]; A = 40 if heavy else 46
        for sd, p in (('L', a), ('R', a+math.pi)):
            q = math.sin(p); r['UpperLeg.'+sd] = (-A*q-6, 0, 0); r['LowerLeg.'+sd] = (18+34*(1+math.cos(p+.5)), 0, 0) if math.cos(p) > -.2 else (18+12*max(0, 1+math.cos(p)), 0, 0); r['Foot.'+sd] = (-8+16*math.cos(p), 0, 0)
        k = {'Falconer': (.7, .15), 'Swiftblade': (1, .5), 'Alchemist': (1, .2), 'Bulwark': (.15, .6), 'Gladiator': (1, .5), 'Bard': (.3, .8)}[name]
        L, R_ = base[0]['UpperArm.L'], base[0]['UpperArm.R']; r['UpperArm.L'] = (L[0]+40*s*k[0], L[1], 0); r['UpperArm.R'] = (R_[0]-40*s*k[1], R_[1], 0); r['LowerArm.L'] = (0, 0, min(base[0]['LowerArm.L'][2], -60*k[0]))
        r['Hips'] = (0, 0, -7*s); r['Spine'] = (8 if heavy else 11, 0, 6*s); r['Chest'] = (4, 0, 7*s); r['Head'] = (-9, 0, -6*s); l['Hips'] = (0, 0, -.035+.035*abs(math.cos(a)))
        r['Cape1'] = (26+6*math.sin(2*a), 0, 0); r['Cape2'] = (14+10*math.sin(2*a-1), 0, 0)
        for x in ('L', 'R'): r['Coat1.'+x] = (22+8*math.sin(2*a+(x == 'L')), 0, 0); r['Coat2.'+x] = (12+8*math.sin(2*a-1), 0, 0)
        r['Hair1'] = (24+10*math.sin(2*a), 0, 4*s); r['Scarf1'] = (-6+6*math.sin(2*a), 0, 6*s); r['Scarf2'] = (-10+8*math.sin(2*a-1), 0, 0)
        if 'Falcon' in w: r['FalconWing.L'] = (0, -14-10*s, 0); r['FalconWing.R'] = (0, 14+10*s, 0)
        if 'Ball' in w: w['Chain1'] = (62+10*s, 0, 0); w['Chain2'] = (52+14*s, 0, 0); w['Ball'] = (50+16*s, 0, 0)
        return r, l, w
    return N, f
def idle(name):
    base = chars.IDLE[name]
    def f(t):
        a = 2*math.pi*t; s = math.sin(a); r, l, w = [dict(x) for x in base]; add = lambda b, d: r.__setitem__(b, tuple(x+y for x, y in zip(r.get(b, (0, 0, 0)), d)))
        add('Chest', (-1.6*s, 0, 0)); add('Head', (1.4*math.sin(a-.6), 0, 2*math.sin(a))); add('UpperArm.L', (0, -1.6*s, 0)); add('UpperArm.R', (0, 1.6*s, 0)); l['Hips'] = (0, 0, -.006+.006*s)
        for sd in ('L', 'R'): add('UpperLeg.'+sd, (-1.0+1.0*s, 0, 0)); add('LowerLeg.'+sd, (2.0-2.0*s, 0, 0)); add('Foot.'+sd, (-1+1*s, 0, 0))
        add('Cape1', (3+2*math.sin(a-.8), 0, 0)); add('Cape2', (2+3*math.sin(a-1.4), 0, 0)); add('Hair1', (3*math.sin(a-.9), 0, 0)); add('Scarf2', (2*math.sin(a-1), 0, 3*s))
        if 'Falcon' in w: r['FalconHead'] = (0, 0, 34*max(-1, min(1, 2.2*math.sin(a)))); fl = max(0, math.sin(a*4))*max(0, math.sin(a-2.4)); r['FalconWing.L'] = (0, -45*fl, 0); r['FalconWing.R'] = (0, 45*fl, 0)
        if 'Ball' in w: w['Chain2'] = (88+4*s, 0, 0); w['Ball'] = (90+6*s, 0, 0)
        return r, l, w
    return 70, f
def keyed(name, spec):
    n, ks = spec; base = chars.IDLE[name]; P = [(k[0], k[1], merge(base, k[2:])) for k in ks]
    def f(t):
        for (t0, _, a), (t1, e, b) in zip(P, P[1:]):
            if t <= t1+1e-6:
                r, l, w = mix(a, b, ease((t-t0)/(t1-t0), e)); 
                sw = math.sin(math.pi*t); r['Cape1'] = (10*sw, 0, 0); r['Cape2'] = (14*sw, 0, 0); return r, l, w
        return P[-1][2]
    return n, f
CLIPS = ['Idle', 'Run', 'Attack', 'Skill', 'Ultimate', 'Death']
def clip(name, c): return idle(name) if c == 'Idle' else run(name) if c == 'Run' else keyed(name, death(name) if c == 'Death' else K[name][c])
def bake(arm, name):
    """모든 동작을 프레임마다 구워 액션으로"""
    arm.animation_data_create(); acts = []; sc = bpy.context.scene; sc.render.fps = FPS
    for c in CLIPS:
        n, f = clip(name, c); act = bpy.data.actions.new(f'{name}_{c}'); act.use_fake_user = True; arm.animation_data.action = act; prev = {}
        for i in range(n+1):
            pose(arm, *f(i/n))
            for pb in arm.pose.bones:
                q = pb.rotation_quaternion
                if pb.name in prev and prev[pb.name].dot(q) < 0: pb.rotation_quaternion = -q
                prev[pb.name] = pb.rotation_quaternion.copy(); pb.keyframe_insert('rotation_quaternion', frame=i)
                if pb.name in ('Hips', 'Falcon'): pb.keyframe_insert('location', frame=i)
        acts.append((act, n))
    return acts
