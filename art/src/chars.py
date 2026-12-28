"""기본 캐릭터 6종의 모양"""
import math, numpy as np
from kit import *
BASE = dict(skin='#f0b98f', white='#fbfaf5', shine='#ffffff', dark='#2a1d22', mouth='#8c4038', blush='#ee9b7e')
R3 = lambda x=0, y=0, z=0: (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'))

def legs(c, pants, boot, sole, trim, hw=.085, k=1.0, cuff=True, boot_top=.33):
    c.tube([(hw*.92, 0, .74), (hw, -.004, .58), (hw, -.008, .40), (hw, 0, .26)], [.088*k, .084*k, .062*k, .06*k], [.092*k, .09*k, .066*k, .066*k], pants, ['Hips', 'UpperLeg.L', 'LowerLeg.L'], segs=14, n=9, sub=1, mirror=True)
    c.tube([(hw, 0, boot_top+.03), (hw, .006, .22), (hw, .006, .11), (hw, -.002, .04)], [.079*k, .07*k, .06*k, .066*k], [.082*k, .076*k, .064*k, .075*k], boot, ['LowerLeg.L', 'Foot.L'], segs=14, n=7, sub=1, mirror=True, power=4)
    c.tube([(hw, .055, .05), (hw, -.01, .062), (hw, -.09, .052), (hw+.004, -.155, .042)], [.055*k, .064*k, .068*k, .046*k], [.045, .058, .048, .034], boot, 'Foot.L', segs=12, n=7, up=(0, 0, 1), sub=1, mirror=True)
    c.tube([(hw, .068, .014), (hw, -.03, .014), (hw+.004, -.172, .014)], [.056*k, .069*k, .05*k], [.016]*3, sole, 'Foot.L', segs=10, n=6, up=(0, 0, 1), mirror=True, sub=1)
    if cuff: c.tube([(hw, 0, boot_top-.015), (hw, 0, boot_top+.02), (hw, 0, boot_top+.055)], [.084*k, .094*k, .098*k], [.088*k, .098*k, .102*k], trim, ['LowerLeg.L', 'UpperLeg.L'], segs=14, sub=1, mirror=True)
def torso(c, mat, k=1.0, waist=1.0, chest=1.0, top=1.205, bot=.74):
    zs = [bot, .80, .90, 1.02, 1.12, 1.18, top]
    c.tube([(0, 0, z) for z in zs], np.array([.142*k, .138*waist, .122*waist, .150*chest, .163*chest, .125*chest, .062]), np.array([.105*k, .102*waist, .094*waist, .115*chest, .112*chest, .092*chest, .058]), mat, ['Hips', 'Spine', 'Chest'], segs=20, sub=1, power=4)
def neck(c, mat='skin', r=.052): c.tube([(0, .008, 1.17), (0, .004, 1.31)], [r, r], None, mat, 'Neck', segs=12)
def arms(c, mat, sw=.17, k=1.0, puff=0, z=1.16, cuffmat=None, end=.44, side=True, **kw):
    a = np.array([.062, .068+puff, .058+puff*.6, .05, .046, .047])*k
    c.tube([(sw-.055, 0, z-.012), (sw+.04, 0, z), (sw+.13, 0, z), (sw+.235, .003, z), (sw+.33, .002, z), (sw+end, 0, z)], a, None, mat, ['Chest', 'UpperArm.L', 'LowerArm.L'], segs=14, sub=1, mirror=side, up=(0, 0, 1), power=5, **kw)
def belt(c, mat, buckle='gold', z=.80, r=(.148, .112), h=.045):
    c.tube([(0, 0, z-h/2), (0, 0, z+h/2)], [r[0]]*2, [r[1]]*2, mat, 'Hips', segs=24, cap=False, solid=.014)
    c.box((0, -r[1]-.006, z), (.06, .018, h+.018), buckle, 'Hips', bevel=.006); c.box((0, -r[1]-.012, z), (.032, .014, h-.008), mat, 'Hips', bevel=.003)
def bangs(c, items, w=.034, th=.013, mat='hair'):
    h = c.hc
    for x, dx, l in items:
        P = []
        for t in (0, .35, .7, 1):
            z = h.z+lerp(.165, .165-l, t); X = x*lerp(.55, 1, t)+dx*t; X = max(-.17, min(.17, X)); P.append(V((X, c.face_y(X*.96, z, lerp(.012, .022, t)), z)))
        c.lock(P, w, th, mat)
def backhair(c, n=9, z0=0, L=.18, w=.05, mat='hair', spread=1.0, a0=20, a1=160):
    h = c.hc
    for i in range(n):
        a = math.radians(lerp(a0, a1, i/(n-1))); d = V((math.cos(a), math.sin(a), 0)); r = c.hr[0]*1.07
        P = [h+d*r*.75+V((0, 0, z0+.12)), h+d*r*1.02+V((0, 0, z0+.02)), h+d*r*1.0*spread+V((0, 0, z0-L*.55)), h+d*r*.84*spread+V((0, 0, z0-L))]
        c.lock(P, w, .022, mat, up=d)
def feather(c, base, dir_, L, w, mat, bone, bend=.3, tip=None, up=(0, -1, 0)):
    b = V(base); d = V(dir_).normalized(); s = d.cross(V((0, 0, 1))); g = V((0, 0, -1))
    P = [b+d*L*t+g*bend*L*t*t for t in (0, .33, .66, 1)]
    c.lock(P, w, w*.14, mat, bone, n=9, up=up)
    c.tube(P[:3]+[P[2].lerp(P[3], .5)], [.004, .0035, .002, .001], None, tip or 'white', bone, segs=5, n=6)

# ============ 1. 매사냥꾼 ============
def falconer():
    fal = dict(Falcon=((-.52, -.02, 1.24), (-.52, -.02, 1.40), 'LowerArm.R'), FalconHead=((-.52, -.05, 1.44), (-.52, -.05, 1.53), 'Falcon'))
    fal['FalconWing.L'] = ((-.47, 0, 1.40), (-.40, 0, 1.40), 'Falcon'); fal['FalconWing.R'] = ((-.57, 0, 1.40), (-.64, 0, 1.40), 'Falcon')
    fal['Bow'] = ((.66, 0, 1.12), (.66, -.12, 1.12), 'Hand.L'); fal['Cape1'] = ((0, .11, 1.17), (0, .15, .97), 'Chest'); fal['Cape2'] = ((0, .15, .97), (0, .19, .74), 'Cape1')
    pal = dict(BASE, eye='#3f9a5b', hair='#a8522b', brow='#7a3719', tunic='#3f7d58', shirt='#efe3c8', leather='#7a4a2c', leather2='#a56a3c', pants='#5a4a44', boot='#5f3a25', sole='#2f2220', gold='#e0a93e', fur='#e9d9bd', cape='#28594a', wood='#8a5630', string='#f4eede', feath='#6b5140', feath2='#efe2c6', beak='#f0b23a', red='#c8453a', steel='#c5ccd6')
    c = Char('Falconer', pal, skeleton(extra=fal))
    legs(c, 'pants', 'boot', 'sole', 'leather2', k=.95, boot_top=.40); torso(c, 'tunic', waist=.92, chest=.95)
    # 튜닉 자락
    c.tube([(0, 0, .83), (0, 0, .74), (0, 0, .60)], [.135, .165, .205], [.10, .135, .175], 'tunic', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=36, n=6, cap=False, folds=.05, foldn=9, solid=.012, power=2.5)
    c.tube([(0, 0, .615), (0, 0, .588)], [.206, .211], [.176, .181], 'gold', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=36, cap=False, folds=.05, foldn=9, solid=.018, power=2.5)
    # 가죽 조끼
    c.tube([(0, 0, z) for z in (.84, .92, 1.02, 1.11)], [.130, .124, .155, .166], [.102, .100, .122, .118], 'leather', ['Hips', 'Spine', 'Chest'], segs=24, cap=False, solid=.014, sub=1, power=4)
    for z in (.89, .95, 1.01, 1.07): c.box((0, -.112-.10*(z-.89), z), (.075, .012, .011), 'shirt', 'Spine' if z < .98 else 'Chest', rot=R3(y=18), bevel=.003)
    belt(c, 'leather2', z=.82, r=(.146, .112)); c.box((.125, -.075, .775), (.075, .05, .085), 'leather', 'Hips', rot=R3(z=-50), bevel=.014); c.ball((.142, -.10, .79), .011, 'gold', 'Hips', seg=8, ring=6)
    neck(c); arms(c, 'shirt', puff=.012, k=.93, end=.40)
    # 왼팔 가죽 보호대, 오른팔 큰 매 장갑
    c.tube([(.43, 0, 1.16), (.52, 0, 1.16), (.60, 0, 1.16)], [.058, .055, .050], None, 'leather', 'LowerArm.L', segs=14, sub=1)
    c.tube([(-.385, 0, 1.16), (-.40, 0, 1.16), (-.50, 0, 1.16), (-.62, 0, 1.16)], [.088, .092, .074, .058], None, 'leather2', 'LowerArm.R', segs=16, sub=1); c.torus((-.40, 0, 1.16), .089, .011, 'gold', 'LowerArm.R', rot=R3(y=90))
    c.hand(.62, 1.16, 'skin', side=1); c.hand(.62, 1.16, 'leather2', side=-1, sc=1.12)
    # 털 깃과 짧은 망토
    c.torus((0, .012, 1.205), .112, .042, 'fur', 'Chest', rot=R3(x=8), seg=28, rs=10, sx=1.15)
    for i in range(14):
        a = 2*math.pi*i/14; p = V((.128*math.cos(a), .012+.112*math.sin(a), 1.20)); d = V((math.cos(a), math.sin(a), -.9)); c.lock([p, p+d*.035, p+d*.06], .034, .016, 'fur', 'Chest', n=5, up=(0, 0, 1))
    n = 7; c.tube([(0, .0, 1.18), (0, .045, 1.06), (0, .085, .92), (0, .125, .74)], [.15, .185, .205, .235], [.105, .10, .10, .11], 'cape', ['Chest', 'Cape1', 'Cape2'], segs=26, n=10, arc=(-12, -168), cap=False, folds=.07, foldn=11, solid=.012, up=(0, -1, 0), power=3)
    # 머리
    c.head(); c.face(female=True, mouth=.9, browt=.12)
    c.haircap(line=lambda a: lerp(.52, -.62, min(1, max(0, (a-.75)/.7))))
    h = c.hc
    bangs(c, ((-.12, -.05, .17), (-.075, -.05, .125), (-.03, -.04, .10), (.02, .035, .085), (.065, .05, .11), (.115, .05, .16))); backhair(c, n=9, z0=.02, L=.17)
    for s in (-1, 1): c.lock([(s*.15, -.08, h.z+.09), (s*.195, -.075, h.z-.0), (s*.195, -.07, h.z-.09), (s*.17, -.085, h.z-.17)], .034, .018, up=(s, 0, 0))
    # 땋은 머리(왼쪽 어깨로)
    br = spline([(.08, .16, h.z-.02), (.13, .17, h.z-.13), (.16, .08, h.z-.24), (.15, -.10, h.z-.34), (.13, -.135, h.z-.46)], 9)
    for i, p in enumerate(br): c.ball(p, (.046-.002*i, .043-.002*i, .044), 'hair', 'Head' if i < 3 else 'Chest', seg=10, ring=7)
    c.torus(br[-1]+V((0, 0, -.035)), .02, .012, 'red', 'Chest', seg=12); c.lock([br[-1]+V((0, 0, -.03)), br[-1]+V((0, -.01, -.08)), br[-1]+V((0, 0, -.12))], .032, .02, bone='Chest')
    # 머리띠와 깃털
    c.torus(h+V((0, .004, .085)), .191, .013, 'leather2', 'Head', rot=R3(x=-9), seg=36, rs=6)
    feather(c, (.185, .05, h.z+.09), (.75, .35, .95), .27, .036, 'feath2', 'Head', .2, 'feath', up=(.3, -1, 0)); feather(c, (.19, .04, h.z+.08), (.95, .3, .45), .20, .03, 'red', 'Head', .3, up=(.3, -1, .3))
    # 활 (쥐는 축 Y, 활대는 X축 방향으로 놓임: 팔을 내리면 세로가 됨)
    g = V((.675, 0, 1.115)); arcp = [g+V((0, y, z)) for y, z in ()]
    for s in (-1, 1):
        P = [g, g+V((0, -.02, s*.16)), g+V((0, .03, s*.36)), g+V((0, .13, s*.54)), g+V((0, .11, s*.62))]
        c.tube(P, [.021, .022, .019, .013, .008], [.017, .017, .015, .011, .008], 'wood', 'Bow', segs=8, n=14, up=(1, 0, 0)); c.torus(g+V((0, .005, s*.255)), .021, .008, 'gold', 'Bow', seg=12, rs=6); c.ball(g+V((0, .108, s*.625)), .015, 'gold', 'Bow', seg=8, ring=6)
        c.tube([g+V((0, .12, 0)), g+V((0, .118, s*.6))], [.003, .003], None, 'string', 'Bow', segs=5)
    c.tube([g+V((0, 0, -.06)), g+V((0, 0, .06))], [.026, .026], None, 'leather', 'Bow', segs=10)
    # 화살통
    M = R3(y=-24, x=8); q = V((-.05, .185, 1.03)); c.lathe([(0, -.17), (.045, -.17), (.052, -.1), (.058, .16), (.062, .165), (.062, .19), (.05, .19), (.045, .12), (0, .12)], q, 'leather', 'Chest', rot=M, seg=14); c.torus(q+M @ V((0, 0, .175)), .06, .009, 'gold', 'Chest', rot=M, seg=16, rs=6)
    for x, y in ((-.02, 0), (.015, .018), (.018, -.016), (-.008, -.025)):
        c.tube([q+M @ V((x, y, .1)), q+M @ V((x*1.3, y*1.3, .30))], [.005, .005], None, 'wood', 'Chest', segs=5)
        for a in (0, 90): c.plate([(-.018, .22), (.018, .22), (.018, .29), (0, .305), (-.018, .29)], .004, 'red' if x < 0 else 'feath2', 'Chest', M=Matrix.Translation(q+M @ V((x*1.3, y*1.3, 0))) @ (M @ R3(z=a)).to_4x4(), bevel=0)
    falcon(c, V((-.52, 0, 1.235)))
    return c, dict(metal=('gold', 'steel'), glow=())
def falcon(c, o):
    P = lambda x, y, z: o+V((x, y, z))
    c.tube([P(0, .05, .03), P(0, .02, .08), P(0, -.01, .15), P(0, -.015, .21), P(0, -.03, .25)], [.035, .062, .068, .05, .04], [.03, .055, .06, .046, .04], 'feath2', 'Falcon', segs=14, n=8, sub=1)
    c.ball(P(0, -.035, .275), (.047, .052, .046), 'feath', 'FalconHead', seg=14, ring=10); c.ball(P(0, -.055, .262), (.036, .04, .032), 'feath2', 'FalconHead', seg=12, ring=8)
    c.tube([P(0, -.085, .275), P(0, -.112, .27), P(0, -.118, .248)], [.015, .011, .002], None, 'beak', 'FalconHead', segs=8, n=6, up=(1, 0, 0))
    for s in (-1, 1):
        c.ball(P(s*.036, -.066, .284), .0115, 'beak', 'FalconHead', seg=8, ring=6); c.ball(P(s*.041, -.071, .285), .0085, 'dark', 'FalconHead', seg=8, ring=6)
        c.tube([P(s*.028, -.01, .05), P(s*.03, -.015, .0)], [.016, .011], None, 'beak', 'Falcon', segs=8)
        for t in (-.018, 0, .018): c.tube([P(s*.03, -.01, .0), P(s*.03+t, -.05, .0), P(s*.03+t*1.3, -.062, -.02)], [.008, .007, .002], None, 'beak', 'Falcon', segs=6)
        b = 'FalconWing.L' if s > 0 else 'FalconWing.R'
        c.tube([P(s*.055, -.02, .20), P(s*.075, .01, .15), P(s*.065, .06, .06), P(s*.045, .10, -.03)], [.03, .055, .045, .012], [.016, .022, .018, .008], 'feath', b, segs=10, n=8, up=(s, 0, 0), sub=1)
        for i in range(4): c.lock([P(s*(.075-.004*i), .0+.02*i, .15-.02*i), P(s*(.082-.006*i), .045+.022*i, .07-.03*i), P(s*(.05-.006*i), .085+.022*i, -.015-.022*i)], .024, .009, 'leather' if i % 2 else 'feath', b, up=(s, 0, 0))
    for x in (-.026, 0, .026): c.lock([P(x*.6, .05, .05), P(x, .09, -.03), P(x*1.4, .115, -.12)], .024, .008, 'feath', 'Falcon', up=(0, 1, 0))

# ============ 2. 쾌검사 ============
def swiftblade():
    ex = dict(Weapon=((-.675, 0, 1.115), (-.675, -.15, 1.115), 'Hand.R'), Cape1=((.12, .10, 1.17), (.14, .14, .98), 'Chest'), Cape2=((.14, .14, .98), (.15, .17, .78), 'Cape1'), Hair1=((0, .19, 1.42), (0, .24, 1.22), 'Head'))
    pal = dict(BASE, eye='#4a7fc4', hair='#3a2b2e', brow='#2c1f22', coat='#9e2b3c', coat2='#7a1f31', vest='#f1e8d6', pants='#ece2cf', boot='#33262c', sole='#1d1619', gold='#e6b44a', leather='#4a3135', hat='#2d3350', band='#9e2b3c', feath='#fff6e4', cape='#2d3350', lining='#c9485a', steel='#d9e2ee', glove='#f3ead8')
    c = Char('Swiftblade', pal, skeleton(extra=ex))
    legs(c, 'pants', 'boot', 'sole', 'boot', k=.93, boot_top=.42)
    c.torus((.085, 0, .455), .096, .009, 'gold', ['LowerLeg.L', 'UpperLeg.L'], mirror=True, seg=20, rs=6)
    torso(c, 'coat', waist=.9, chest=1.0)
    # 앞판, 단추, 뒷자락
    c.tube([(0, -.012, .86), (0, -.018, .96), (0, -.02, 1.08), (0, -.012, 1.16)], [.062, .078, .090, .06], [.096, .102, .112, .097], 'vest', ['Spine', 'Chest'], segs=16, sub=1, n=6)
    for z in (.90, .96, 1.02, 1.08):
        for s in (-1, 1): c.ball((s*.093, -.094-.10*(z-.9), z), (.0105, .008, .0105), 'gold', 'Spine' if z < .98 else 'Chest', seg=8, ring=6)
    c.tube([(0, 0, .82), (0, .01, .68), (0, .03, .47)], [.135, .165, .20], [.102, .135, .165], 'coat', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=26, n=8, arc=(-42, 222), cap=False, folds=.05, foldn=8, solid=.014, power=2.2, up=(0, -1, 0))
    for p in c.parts[-1:]: p['v'] = [V((v.x, -v.y+.06*max(0, (.82-v.z)), v.z)) for v in p['v']]; p['f'] = [tuple(reversed(f)) for f in p['f']]
    belt(c, 'leather', z=.82, r=(.143, .108)); c.tube([(-.13, -.07, .82), (.0, -.125, .775), (.14, -.05, .72)], [.018]*3, [.007]*3, 'leather', 'Hips', segs=8, n=8, up=(0, 1, 0))
    neck(c); arms(c, 'coat', puff=.018, k=.92, end=.38)
    c.tube([(.35, 0, 1.16), (.42, 0, 1.16)], [.064, .072], None, 'coat2', 'LowerArm.L', segs=16, mirror=True, sub=1); c.torus((.42, 0, 1.16), .068, .008, 'gold', 'LowerArm.L', rot=R3(y=90), mirror=True, seg=18, rs=6)
    c.tube([(.42, 0, 1.16), (.45, 0, 1.16), (.47, 0, 1.16)], [.054, .07, .058], None, 'feath', 'LowerArm.L', segs=20, mirror=True, folds=.2, foldn=8)
    c.tube([(.46, 0, 1.16), (.60, 0, 1.16)], [.046, .04], None, 'glove', 'LowerArm.L', segs=12, mirror=True); c.hand(.62, 1.16, 'glove', side=0)
    # 목 장식
    c.tube([(0, 0, 1.185), (0, 0, 1.235)], [.085, .078], [.08, .074], 'coat2', 'Chest', segs=20, solid=.014, cap=False, sub=1)
    for i in range(5): a = lerp(-.05, .05, i/4); c.lock([(a*.3, -.095, 1.19), (a*.8, -.132, 1.13), (a*1.15, -.140, 1.05+.5*abs(a))], .034, .013, 'feath', 'Chest')
    c.ball((0, -.108, 1.195), (.017, .012, .021), 'gold', 'Chest', seg=10, ring=8)
    # 왼쪽 어깨 짧은 망토
    c.tube([(.09, .0, 1.215), (.13, .03, 1.12), (.15, .06, .98), (.165, .085, .80)], [.10, .155, .165, .175], [.10, .125, .125, .13], 'cape', ['Chest', 'Cape1', 'Cape2'], segs=22, n=10, arc=(75, -150), cap=False, folds=.07, foldn=9, solid=.012, up=(0, -1, 0), power=3)
    c.tube([(-.10, -.085, 1.10), (0, -.125, 1.16), (.10, -.10, 1.20)], [.010]*3, None, 'gold', 'Chest', segs=8, n=8); c.ball((.11, -.098, 1.198), (.026, .014, .026), 'gold', 'Chest', seg=12, ring=8)
    for i in range(7):
        a = math.radians(lerp(-80, 80, i/6)); c.tube([(.185+.035*math.cos(a), .06*math.sin(a), 1.215), (.215+.05*math.cos(a), .075*math.sin(a), 1.165)], [.012, .009], None, 'gold', ['Shoulder.L', 'UpperArm.L'], segs=6)
    c.ball((.175, 0, 1.205), (.062, .068, .026), 'gold', 'Shoulder.L', seg=14, ring=8)
    # 머리
    c.head(jaw=.27); c.face(mouth=.6, browt=.22, ez=-.035)
    c.decal([(x, z) for x, z in ((-.012, -.155), (.012, -.155), (.007, -.185), (-.007, -.185))], .006, 'hair')
    c.haircap(line=lambda a: lerp(.35, -.5, min(1, max(0, (a-.7)/.7))))
    bangs(c, ((-.13, -.04, .17), (-.09, -.04, .135), (.05, .05, .11), (.10, .05, .15), (.13, .035, .19))); backhair(c, n=9, L=.14)
    h = c.hc; c.torus((0, .195, h.z-.06), .032, .012, 'band', 'Hair1', rot=R3(x=70), seg=14)
    for x, l in ((-.025, .24), (.025, .25), (0, .30)): c.lock([(x*.4, .19, h.z-.05), (x, .24, h.z-.12), (x*1.4, .235, h.z-.2), (x*.8, .21, h.z-.05-l)], .042, .03, bone='Hair1', up=(0, 1, 0))
    # 깃털 모자
    T = R3(x=-8, y=8); hp = h+V((0, .01, .105))
    c.lathe([(.14, .0), (.20, .004), (.27, .002), (.325, .012), (.325, .022), (.27, .014), (.20, .018), (.14, .02)], hp, 'hat', 'Head', rot=T, seg=36, sub=1)
    for v in c.parts[-1]['v']:
        d = v-hp; r = math.hypot(d.x, d.y); k = max(0, r-.17); v.z += k*(max(0, d.x/r)**2*1.25-.10*(d.x/r)**2+.12*max(0, d.y/r)); v.x -= k*max(0, d.x/r)*.35
    c.lathe([(.196, .0), (.198, .05), (.182, .11), (.13, .145), (.05, .15), (0, .146)], hp, 'hat', 'Head', rot=T, seg=26, sub=1); c.lathe([(.203, .012), (.206, .03), (.203, .05)], hp, 'band', 'Head', rot=T, seg=26, solid=.01)
    c.ball(hp+V((-.135, -.155, .035)), (.028, .02, .028), 'gold', 'Head', seg=12, ring=8)
    for d, L, w, m in (((-.5, .55, .95), .46, .062, 'feath'), ((-.75, .65, .65), .40, .052, 'band'), ((-.3, .45, 1), .30, .045, 'feath')): feather(c, hp+V((-.14, -.14, .05)), d, L, w, m, 'Head', .45, 'gold', up=(-.75, -.65, .1))
    # 찌르기 검
    g = V((-.675, 0, 1.115)); W = 'Weapon'
    c.tube([g+V((0, .075, 0)), g+V((0, -.055, 0))], [.014, .016], None, 'leather', W, segs=10); c.ball(g+V((0, .09, 0)), .022, 'gold', W, seg=10, ring=8)
    c.lathe([(.012, 0), (.045, .004), (.068, .026), (.072, .034), (.06, .026), (.012, .01)], g+V((0, -.085, 0)), 'gold', W, rot=R3(x=-90), seg=20)
    c.tube([g+V((-.10, -.07, 0)), g+V((0, -.072, 0)), g+V((.10, -.07, 0))], [.008, .010, .008], None, 'gold', W, segs=8, n=7, up=(0, 0, 1))
    for s in (-1, 1): c.ball(g+V((s*.105, -.07, 0)), .014, 'gold', W, seg=8, ring=6)
    c.tube([g+V((0, -.08, .02)), g+V((0, -.045, .062)), g+V((0, .03, .058)), g+V((0, .085, .012))], [.007]*4, None, 'gold', W, segs=7, n=10, up=(1, 0, 0))
    c.tube([g+V((0, -.08, 0)), g+V((0, -.5, 0)), g+V((0, -.88, 0)), g+V((0, -.96, 0))], [.007, .006, .0045, .001], [.017, .014, .010, .001], 'steel', W, segs=4, n=8, up=(0, 0, 1), sharp=20)
    # 칼집
    c.tube([(.17, -.02, .74), (.20, .16, .62), (.22, .36, .50)], [.014, .013, .009], [.019, .018, .012], 'leather', 'Hips', segs=10, n=7); c.ball((.221, .37, .494), .014, 'gold', 'Hips', seg=8, ring=6); c.torus((.17, -.015, .737), .02, .007, 'gold', 'Hips', rot=R3(x=60), seg=12, rs=6)
    return c, dict(metal=('gold', 'steel'), glow=())

def flask(c, p, r, liq, bone, rot=None, neck_=1.0, kind=0):
    M = rot or Matrix.Identity(3); p = V(p)
    prof = [(0, -r), (r*.6, -r*.86), (r*.95, -r*.35), (r*.98, .0), (r*.75, r*.6), (r*.34, r*.92), (r*.3, r*1.0)] if kind == 0 else [(0, -r*1.3), (r*.55, -r*1.3), (r*.6, -r*1.2), (r*.6, r*.6), (r*.35, r*.9), (r*.3, r)]
    c.lathe(prof, p, liq, bone, rot=M, seg=14, sub=1 if kind == 0 else 0)
    c.lathe([(r*.3, r*.9), (r*.3, r*(1+.5*neck_)), (r*.42, r*(1.02+.5*neck_)), (r*.42, r*(1.15+.5*neck_)), (0, r*(1.15+.5*neck_))], p, 'glass', bone, rot=M, seg=12); c.lathe([(r*.27, r*(1.1+.5*neck_)), (r*.3, r*(1.5+.5*neck_)), (0, r*(1.5+.5*neck_))], p, 'cork', bone, rot=M, seg=10)
# ============ 3. 연금술사 ============
def alchemist():
    ex = dict(Weapon=((-.675, 0, 1.115), (-.675, -.12, 1.115), 'Hand.R'))
    for s, k in (('L', 1), ('R', -1)): ex['Coat1.'+s] = ((k*.10, .10, .74), (k*.13, .15, .52), 'Hips'); ex['Coat2.'+s] = ((k*.13, .15, .52), (k*.16, .19, .30), 'Coat1.'+s)
    pal = dict(BASE, eye='#b0672a', hair='#d9d2ea', brow='#a99fc4', coat='#5a3f86', coat2='#432d69', trim='#e3b23c', shirt='#f4ecdc', vest='#c98a2e', pants='#3b3350', boot='#5b3b2a', sole='#2a1f1e', gold='#dba63a', leather='#6e452b', glove='#7d4f31', glass='#dcefe9', cork='#b98a57', fire='#ff7a26', ice='#5fd0ff', acid='#8fe33c', pink='#e85fc0', lens='#66e6d0')
    c = Char('Alchemist', pal, skeleton(extra=ex))
    legs(c, 'pants', 'boot', 'sole', 'leather', k=.93, boot_top=.34); torso(c, 'shirt', waist=.93, chest=.96)
    c.tube([(0, 0, z) for z in (.78, .86, .94, 1.04)], [.142, .134, .126, .152], [.108, .103, .098, .118], 'vest', ['Hips', 'Spine', 'Chest'], segs=24, cap=False, solid=.012, sub=1)
    for z in (.85, .91, .97): c.ball((0, -.115, z), .010, 'gold', 'Spine', seg=8, ring=6)
    # 긴 외투: 위는 열린 몸판, 아래는 넓은 자락
    c.tube([(0, 0, .84), (0, .0, .95), (0, 0, 1.06), (0, 0, 1.14), (0, 0, 1.20)], [.148, .142, .168, .178, .10], [.115, .112, .128, .125, .092], 'coat', ['Spine', 'Chest'], segs=28, n=9, arc=(-62, 242), cap=False, solid=.016, sub=1)
    sk = ['Hips', 'UpperLeg.L', 'UpperLeg.R', 'Coat1.L', 'Coat1.R', 'Coat2.L', 'Coat2.R']
    c.tube([(0, 0, .87), (0, .0, .74), (0, .01, .54), (0, .02, .30)], [.146, .170, .215, .265], [.112, .135, .18, .225], 'coat', sk, segs=36, n=11, arc=(-66, 246), cap=False, folds=.055, foldn=9, solid=.016, power=2.5)
    c.tube([(0, .018, .335), (0, .02, .295)], [.262, .270], [.222, .230], 'trim', sk, segs=36, arc=(-66, 246), cap=False, folds=.055, foldn=9, solid=.024, power=2.5)
    # 약병 어깨띠
    B = spline([(-.15, -.06, 1.15), (-.09, -.125, 1.08), (.02, -.142, .98), (.10, -.12, .88), (.145, -.06, .82)], 16); c.tube(B, [.026]*16, [.009]*16, 'leather', ['Spine', 'Chest'], segs=8, up=(0, 1, 0))
    for i, l in zip((3, 6, 9, 12), ('fire', 'ice', 'acid', 'pink')): flask(c, B[i]+V((0, -.026, -.004)), .024, l, 'Chest' if i < 8 else 'Spine', neck_=.6)
    belt(c, 'leather', z=.79, r=(.158, .124)); flask(c, (.175, -.07, .72), .036, 'ice', 'Hips'); flask(c, (-.17, -.08, .725), .032, 'acid', 'Hips', kind=1); c.box((.13, -.115, .735), (.075, .045, .08), 'leather', 'Hips', rot=R3(z=-35), bevel=.013)
    neck(c); arms(c, 'coat', puff=.012, k=1.0, end=.36)
    c.tube([(.33, 0, 1.16), (.40, 0, 1.16)], [.063, .074], None, 'coat2', 'LowerArm.L', segs=16, sub=1, mirror=True); c.torus((.40, 0, 1.16), .069, .008, 'trim', 'LowerArm.L', rot=R3(y=90), mirror=True, seg=18, rs=6)
    c.tube([(.39, 0, 1.16), (.47, 0, 1.16), (.60, 0, 1.16)], [.060, .052, .045], None, 'glove', 'LowerArm.L', segs=12, mirror=True, sub=1); c.hand(.62, 1.16, 'glove', side=0, sc=1.05)
    # 세운 깃
    c.tube([(0, .008, 1.17), (0, .014, 1.22), (0, .022, 1.285)], [.105, .108, .135], [.095, .098, .122], 'coat2', 'Chest', segs=22, n=5, arc=(-48, 228), cap=False, solid=.014, sub=1); c.box((0, -.095, 1.175), (.05, .02, .035), 'trim', 'Chest', bevel=.008)
    for s in (-1, 1): c.lock([(0, -.10, 1.175), (s*.045, -.115, 1.19), (s*.075, -.11, 1.165)], .028, .014, 'vest', 'Chest', up=(0, 0, 1)); c.lock([(0, -.105, 1.17), (s*.02, -.135, 1.11), (s*.035, -.14, 1.06)], .022, .010, 'vest', 'Chest')
    # 머리
    c.head(); c.face(female=True, mouth=1.1, browt=-.05)
    c.haircap(line=lambda a: lerp(.45, -.62, min(1, max(0, (a-.75)/.7))))
    bangs(c, ((-.125, -.04, .20), (-.085, -.035, .14), (-.045, -.03, .115), (0, -.02, .10), (.04, .035, .115), (.085, .04, .14), (.125, .04, .20)), w=.036); backhair(c, n=11, L=.20, z0=-.02, spread=1.05, a0=-8, a1=188)
    h = c.hc; bp = h+V((.02, .10, .225)); c.ball(bp, (.085, .085, .078), 'hair', 'Head', seg=14, ring=10)
    for i in range(7): a = i*.9; c.lock([bp+V((.07*math.cos(a), .07*math.sin(a), -.03)), bp+V((.10*math.cos(a+.6), .10*math.sin(a+.6), .03)), bp+V((.05*math.cos(a+1.3), .05*math.sin(a+1.3), .10))], .032, .02, up=(math.cos(a), math.sin(a), 0))
    c.tube([bp+V((-.13, .0, -.03)), bp+V((.14, -.01, .055))], [.008, .008], None, 'trim', 'Head', segs=8); c.ball(bp+V((.145, -.01, .057)), .016, 'fire', 'Head', seg=8, ring=6)
    # 보호 안경 (이마)
    c.torus(h+V((0, .008, .085)), .200, .016, 'leather', 'Head', rot=R3(x=-14), seg=36, rs=6)
    for s in (-1, 1):
        q = V((s*.068, c.face_y(s*.068, h.z+.118, .032), h.z+.128)); M = R3(x=-14, z=s*16)
        c.lathe([(.045, .022), (.058, .02), (.060, -.012), (.052, -.024), (.046, -.022), (.046, -.012)], q, 'gold', 'Head', rot=M @ R3(x=-90) @ R3(x=180), seg=20); c.ball(q, (.047, .014, .047), 'lens', 'Head', rot=M, seg=14, ring=8)
    c.box((0, c.face_y(0, h.z+.118, .040), h.z+.128), (.032, .016, .018), 'gold', 'Head', bevel=.004)
    # 오른손 약병
    g = V((-.675, 0, 1.115)); flask(c, g+V((0, -.125, 0)), .075, 'fire', 'Weapon', rot=R3(x=-90) @ R3(x=0) @ Matrix.Rotation(math.pi, 3, 'X'), neck_=1.3)
    return c, dict(metal=('gold', 'trim'), glow=('fire', 'ice', 'acid', 'pink', 'lens'))

# ============ 4. 방벽기사 ============
def bulwark():
    SW = .20; ex = dict(Weapon=((-.705, 0, 1.115), (-.705, -.15, 1.115), 'Hand.R'), Shield=((.69, -.06, 1.10), (.69, -.2, 1.10), 'Hand.L'), Cape1=((0, .13, 1.17), (0, .17, .95), 'Chest'), Cape2=((0, .17, .95), (0, .21, .60), 'Cape1'))
    pal = dict(BASE, steel='#aeb9c9', steel2='#7d8aa0', gold='#e2ad42', blue='#2f5fa8', blue2='#23477f', mail='#5d6678', leather='#5b4032', sole='#2b2a33', slit='#14161f', eyeglow='#8fdcff', wood='#7b5236', wood2='#5f3d28', cape='#24497f', white2='#eef1f5')
    c = Char('Bulwark', pal, skeleton(sw=SW, hw=.10, extra=ex)); hw = .10
    c.tube([(hw*.92, 0, .74), (hw, 0, .56), (hw, -.006, .40)], [.10, .098, .078], None, 'mail', ['Hips', 'UpperLeg.L', 'LowerLeg.L'], segs=14, n=7, sub=1, mirror=True)
    c.tube([(hw, 0, .62), (hw, -.004, .52), (hw, -.006, .44)], [.108, .106, .090], None, 'steel', 'UpperLeg.L', segs=16, sub=1, mirror=True)
    c.ball((hw, -.055, .405), (.062, .052, .062), 'gold', 'LowerLeg.L', seg=12, ring=8, mirror=True)
    c.tube([(hw, 0, .385), (hw, .004, .27), (hw, .004, .10)], [.092, .092, .078], None, 'steel', 'LowerLeg.L', segs=16, n=6, sub=1, mirror=True); c.tube([(hw, -.088, .36), (hw, -.098, .25), (hw, -.082, .12)], [.012, .012, .008], None, 'gold', 'LowerLeg.L', segs=6, n=5, mirror=True)
    c.tube([(hw, .065, .06), (hw, -.01, .075), (hw, -.09, .06), (hw+.004, -.165, .045)], [.068, .078, .082, .058], [.055, .068, .056, .04], 'steel2', 'Foot.L', segs=12, n=7, up=(0, 0, 1), sub=1, mirror=True); c.tube([(hw, .075, .016), (hw, -.17, .016)], [.07, .06], [.018, .018], 'sole', 'Foot.L', segs=10, up=(0, 0, 1), mirror=True)
    torso(c, 'mail', k=1.1, waist=1.15, chest=1.2)
    # 흉갑
    c.tube([(0, -.004, z) for z in (.84, .92, 1.02, 1.12, 1.19, 1.215)], [.158, .160, .196, .206, .15, .09], [.128, .130, .158, .156, .125, .08], 'steel', ['Spine', 'Chest'], segs=24, sub=1, power=5)
    c.tube([(0, -.128, .86), (0, -.166, 1.03), (0, -.146, 1.16)], [.013, .015, .010], None, 'gold', ['Spine', 'Chest'], segs=8, n=8); c.torus((0, 0, .85), .160, .016, 'gold', 'Spine', seg=28, rs=6, sx=1); 
    for v in c.parts[-1]['v']: v.y *= .82
    # 앞뒤 휘장과 허리판
    for s in (-1, 1): c.tube([(0, s*.135, .83), (0, s*.165, .66), (0, s*.185, .44)], [.085, .092, .10], [.012, .010, .008], 'blue', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=12, n=7, up=(0, 1, 0), sq=.6, power=1.5); c.tube([(0, s*.183, .468), (0, s*.186, .438)], [.101, .102], [.013, .013], 'gold', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=12, up=(0, 1, 0), sq=.6, power=1.5)
    c.plate([(0, .06), (.022, .022), (.055, .0), (.022, -.022), (0, -.07), (-.022, -.022), (-.055, .0), (-.022, .022)], .012, 'gold', 'Hips', M=Matrix.Translation((0, -.178, .62)) @ R3(x=-6).to_4x4())
    for i in range(3): c.tube([(.115+.012*i, 0, .82-.06*i), (.135+.014*i, 0, .75-.06*i)], [.075, .088], [.125, .135], 'steel' if i % 2 == 0 else 'steel2', ['Hips', 'UpperLeg.L'], segs=14, arc=(-80, 80), cap=False, solid=.014, mirror=True, up=(0, 1, 0))
    c.tube([(0, 0, .80), (0, 0, .85)], [.168]*2, [.136]*2, 'leather', 'Hips', segs=24, cap=False, solid=.016); c.box((0, -.145, .825), (.075, .025, .062), 'gold', 'Hips', bevel=.01)
    # 팔
    arms(c, 'mail', sw=SW, k=1.2, end=.45)
    for i, (x, r) in enumerate(((SW+.015, .122), (SW+.058, .118), (SW+.105, .098))): c.ball((x, 0, 1.175-.012*i), (r*(.82 if i != 1 else .62), r*1.0, r*.95), 'steel' if i != 1 else 'blue', ['Shoulder.L', 'UpperArm.L'], seg=32, ring=22, fn=lambda v: V((v.x, v.y, max(v.z, -.045))), mirror=True, power=3)
    c.torus((SW-.005, 0, 1.18), .112, .014, 'gold', 'Shoulder.L', rot=R3(y=78), seg=24, rs=8, mirror=True)
    c.ball((SW+.235, .01, 1.16), (.055, .066, .066), 'gold', 'LowerArm.L', seg=12, ring=8, mirror=True); c.tube([(SW+.26, 0, 1.16), (SW+.36, 0, 1.16), (SW+.435, 0, 1.16)], [.070, .072, .084], None, 'steel', 'LowerArm.L', segs=16, sub=1, mirror=True); c.torus((SW+.435, 0, 1.16), .080, .010, 'gold', 'LowerArm.L', rot=R3(y=90), seg=20, rs=6, mirror=True)
    c.hand(SW+.45, 1.16, 'steel2', side=0, sc=1.25)
    # 망토
    c.tube([(0, .02, 1.20), (0, .07, 1.06), (0, .11, .84), (0, .155, .50)], [.17, .215, .235, .27], [.115, .12, .115, .125], 'cape', ['Chest', 'Cape1', 'Cape2'], segs=28, n=11, arc=(-10, -170), cap=False, folds=.07, foldn=11, solid=.014, up=(0, -1, 0), power=3)
    # 투구
    neck(c, 'mail', .075); h = V((0, -.005, 1.455)); c.hc = h; c.torus((0, 0, 1.255), .098, .030, 'steel2', 'Chest', seg=24, rs=8)
    c.lathe([(.12, -.185), (.165, -.165), (.196, -.09), (.202, .0), (.196, .08), (.165, .155), (.10, .205), (0, .222)], h, 'steel', 'Head', seg=28, sub=1)
    for v in c.parts[-1]['v']:
        d = v-h
        if d.y < 0: v.y -= .030*max(0, 1-abs(d.x)/.11)*max(0, 1-abs(d.z+.03)/.17)
    fy = lambda x, z: h.y-math.sqrt(max(0, .204**2-x*x))-.012-.030*max(0, 1-abs(x)/.11)*max(0, 1-abs(z+.03)/.17)
    def band(xs, z0, z1, off, mat):
        n = len(xs); vs = [V((x, fy(x, (z0(x)+z1(x))/2)-off, h.z+z)) for x in xs for z in (z0(x), z1(x))]; c.add(vs, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n-1)], mat, 'Head', solid=.012)
    X = np.linspace(-.155, .155, 15)
    band(X, lambda x: -.030-.05*abs(x), lambda x: .024-.02*abs(x), .000, 'slit')
    for s in (-1, 1): c.ball((s*.066, fy(.066, 0)-.006, h.z-.005), (.026, .008, .011), 'eyeglow', 'Head', rot=R3(z=s*18, y=s*10), seg=12, ring=6)
    band(X, lambda x: .022-.02*abs(x), lambda x: .048-.02*abs(x), .008, 'gold'); band(np.linspace(-.015, .015, 3), lambda x: -.17, lambda x: -.03, .010, 'gold')
    for s in (-1, 1):
        for i in range(3): x = s*(.05+.028*i); c.ball((x, fy(x, -.09)-.002, h.z-.088+.006*i), (.006, .008, .026), 'slit', 'Head', seg=8, ring=6)
    c.tube([(0, -.20, h.z+.06), (0, -.13, h.z+.185), (0, 0, h.z+.240), (0, .13, h.z+.185), (0, .205, h.z+.04)], [.013, .017, .018, .017, .012], None, 'gold', 'Head', segs=8, n=14, up=(1, 0, 0))
    # 성벽 모양 볏
    for i in range(4): c.box((0, lerp(-.095, .105, i/3), h.z+.262-.022*abs(i-1.5)), (.036, .040, .055), 'blue', 'Head', rot=R3(x=lerp(24, -24, i/3)), bevel=.007)
    for s in (-1, 1): c.lathe([(0, .02), (.032, .018), (.036, 0), (.036, -.01)], h+V((s*.198, 0, .0)), 'gold', 'Head', rot=R3(y=s*90), seg=14)
    # 성문 방패 (왼손, 앞을 봄)
    o = V((.69, -.105, 1.06)); w = .37; H = .60
    arch = [(-w, -H), (w, -H), (w, H*.55)]+[(w*math.cos(a), H*.55+.24*math.sin(a)) for a in np.linspace(.25, math.pi-.25, 9)]+[(-w, H*.55)]
    M = Matrix.Translation(o); sc_ = lambda P, k, dz=0: [(x*k, z*k+dz) for x, z in P]
    c.plate(arch, .055, 'steel', 'Shield', M=M, bulge=.05, bevel=.012); c.plate(sc_(arch, .87), .05, 'wood', 'Shield', M=Matrix.Translation(o+V((0, -.022, 0))), bulge=.052, bevel=.006)
    by = lambda x, z: o.y-.050-.054*(1-(max(abs(x)/w, abs(z)/(H*1.2)))**2)
    for x in (-.21, -.105, .105, .21): c.tube([(o.x+x, by(x, z), o.z+z) for z in np.linspace(-.50, .44, 7)], [.006]*7, None, 'wood2', 'Shield', segs=6)
    for z in (-.34, .24): c.tube([(o.x+x, by(x, z)-.004, o.z+z) for x in np.linspace(-.325, .325, 9)], [.036]*9, [.010]*9, 'steel2', 'Shield', segs=8, up=(0, 1, 0), sq=.5); [c.ball((o.x+x, by(x, z)-.016, o.z+z), (.018, .012, .018), 'gold', 'Shield', seg=10, ring=6) for x in (-.27, -.15, .15, .27)]
    c.tube([(o.x, by(0, z)-.004, o.z+z) for z in np.linspace(-.52, .50, 9)], [.020]*9, [.012]*9, 'gold', 'Shield', segs=8, up=(0, 1, 0), sq=.5)
    c.lathe([(0, .045), (.05, .04), (.09, .025), (.115, .0), (.115, -.01)], (o.x, by(0, 0)-.004, o.z-.05), 'gold', 'Shield', rot=R3(x=90), seg=24, sub=1); c.torus((o.x, by(0, 0)-.012, o.z-.05), .118, .013, 'steel2', 'Shield', rot=R3(x=90), seg=28, rs=8)
    c.ball((o.x, by(0, 0)-.044, o.z-.05), (.036, .02, .036), 'eyeglow', 'Shield', seg=14, ring=8)
    for i in range(5): x = lerp(-.29, .29, i/4); zt = .33+.24*math.sqrt(max(0, 1-(x/w)**2)); c.box((o.x+x, o.y-.012, o.z+zt+.045), (.088, .075, .115), 'steel', 'Shield', bevel=.012)
    c.tube([(o.x, o.y+.03, o.z+.14), (o.x, o.y+.10, o.z+.09), (o.x, o.y+.10, o.z+.02), (o.x, o.y+.03, o.z-.04)], [.016]*4, None, 'leather', 'Shield', segs=8, n=10, up=(1, 0, 0))
    # 전투 망치
    g = V((-.705, 0, 1.115)); c.tube([g+V((0, .14, 0)), g+V((0, -.42, 0))], [.017, .017], None, 'wood2', 'Weapon', segs=10); c.ball(g+V((0, .15, 0)), .028, 'gold', 'Weapon', seg=10, ring=8)
    c.box(g+V((0, -.43, 0)), (.12, .125, .24), 'steel', 'Weapon', bevel=.022); c.box(g+V((0, -.43, 0)), (.132, .137, .05), 'gold', 'Weapon', bevel=.008); c.box(g+V((0, -.505, 0)), (.05, .05, .05), 'gold', 'Weapon', bevel=.012)
    return c, dict(metal=('gold', 'steel', 'steel2', 'mail'), glow=('eyeglow',))

# ============ 5. 검투사 ============
def gladiator():
    SW = .215; X = -(SW+.505); ex = dict(Weapon=((X, 0, 1.105), (X, -.15, 1.105), 'Hand.R'), Chain1=((X, -.36, 1.105), (X, -.48, 1.105), 'Weapon'), Chain2=((X, -.48, 1.105), (X, -.60, 1.105), 'Chain1'), Ball=((X, -.60, 1.105), (X, -.78, 1.105), 'Chain2'))
    pal = dict(BASE, skin='#c98457', skin2='#b9744a', blush='#c26d4c', mouth='#6d3227', eye='#7a4a26', hair='#2e2022', brow='#241819', bronze='#c98a45', gold='#eab54c', red='#b5322c', red2='#8a2223', leather='#6b412a', leather2='#8b5a37', cloth='#a52f2b', sole='#33221c', iron='#7e8592', iron2='#5b616e', wrap='#dccbb0')
    c = Char('Gladiator', pal, skeleton(sw=SW, hw=.105, extra=ex)); hw = .105
    c.tube([(hw*.9, 0, .74), (hw, 0, .58), (hw, -.008, .41), (hw, .008, .27), (hw, .004, .10)], [.108, .108, .078, .082, .056], [.112, .114, .082, .088, .062], 'skin', ['Hips', 'UpperLeg.L', 'LowerLeg.L'], segs=16, n=12, sub=1, mirror=True)
    c.tube([(hw, .006, .39), (hw, .006, .27), (hw, .002, .12)], [.090, .092, .070], [.094, .096, .074], 'bronze', 'LowerLeg.L', segs=18, n=6, sub=1, mirror=True); c.ball((hw, -.06, .40), (.06, .046, .06), 'gold', 'LowerLeg.L', seg=12, ring=8, mirror=True)
    c.tube([(hw, .06, .05), (hw, -.01, .064), (hw, -.09, .052), (hw+.004, -.155, .04)], [.062, .072, .076, .054], [.048, .06, .048, .034], 'leather', 'Foot.L', segs=12, n=7, up=(0, 0, 1), sub=1, mirror=True); c.tube([(hw, .072, .014), (hw, -.168, .014)], [.066, .056], [.016]*2, 'sole', 'Foot.L', segs=10, up=(0, 0, 1), mirror=True)
    # 근육 몸통
    zs = [.74, .82, .90, 1.0, 1.09, 1.16, 1.21]; c.tube([(0, 0, z) for z in zs], [.150, .148, .146, .186, .212, .185, .085], [.112, .108, .106, .132, .142, .12, .078], 'skin', ['Hips', 'Spine', 'Chest'], segs=22, sub=1)
    c.ball((.082, -.062, 1.085), (.108, .082, .078), 'skin', 'Chest', rot=R3(y=14), seg=22, ring=14, mirror=True)
    for i, z in enumerate((1.0, .945, .892)): c.ball((.036, -.080+.007*i, z), (.044, .036, .034), 'skin', ['Spine', 'Chest'], seg=12, ring=8, mirror=True)
    c.tube([(0, .02, 1.17), (.10, .01, 1.225), (SW, 0, 1.19)], [.07, .062, .06], None, 'skin', ['Chest', 'Shoulder.L'], segs=12, n=6, sub=1, mirror=True)
    neck(c, r=.078)
    a = np.array([.08, .102, .092, .066, .080, .060, .050]); c.tube([(SW-.05, 0, 1.15), (SW+.02, 0, 1.16), (SW+.12, 0, 1.16), (SW+.225, .002, 1.16), (SW+.29, 0, 1.16), (SW+.39, 0, 1.16), (SW+.46, 0, 1.16)], a, None, 'skin', ['Chest', 'UpperArm.L', 'LowerArm.L'], segs=16, n=13, sub=1, up=(0, 0, 1), mirror=True)
    # 가죽띠
    for s in (-1, 1): c.tube([(s*.17, -.03, 1.20), (s*.115, -.135, 1.12), (0, -.158, 1.035), (-s*.10, -.128, .94), (-s*.15, -.05, .87)], [.022]*5, [.010]*5, 'leather', ['Spine', 'Chest'], segs=8, n=14, up=(0, 1, 0)); c.tube([(s*.17, .03, 1.20), (s*.10, .135, 1.10), (0, .14, 1.0), (-s*.10, .115, .92), (-s*.15, .04, .87)], [.022]*5, [.010]*5, 'leather', ['Spine', 'Chest'], segs=8, n=14, up=(0, 1, 0))
    c.lathe([(0, .028), (.03, .024), (.05, .010), (.054, 0)], (0, -.158, 1.035), 'gold', 'Chest', rot=R3(x=90), seg=18)
    # 넓은 허리띠와 가죽 자락
    c.tube([(0, 0, .775), (0, 0, .815), (0, 0, .87)], [.166, .164, .160], [.128, .125, .121], 'leather2', 'Hips', segs=26, cap=False, solid=.02); 
    for z in (.778, .867): c.torus((0, 0, z), .166, .010, 'gold', 'Hips', seg=30, rs=6); [setattr(v, 'y', v.y*.78) for v in c.parts[-1]['v']]
    c.lathe([(0, .03), (.035, .026), (.06, .012), (.064, 0)], (0, -.132, .822), 'gold', 'Hips', rot=R3(x=90), seg=20)
    c.tube([(0, 0, .80), (0, 0, .68), (0, 0, .52)], [.155, .185, .215], [.12, .155, .185], 'cloth', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=36, n=6, cap=False, folds=.05, foldn=12, solid=.012, power=2.5)
    for i in range(14):
        an = 2*math.pi*(i+.5)/14; d = V((math.cos(an), math.sin(an)*.82, 0)); u = V((math.cos(an), math.sin(an), 0)); P = [d*.172+V((0, 0, .78)), d*.205+V((0, 0, .67)), d*.232+V((0, 0, .56))]
        c.tube(P, [.030, .031, .027], [.008]*3, 'leather', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=8, n=4, up=u, sq=.6, power=2.5); c.ball(P[2]+u*.010+V((0, 0, .018)), (.013, .013, .013), 'gold', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], seg=8, ring=6, power=2.5)
    # 오른쪽 어깨 갑옷과 팔 보호대
    for i, (x, r) in enumerate(((SW+.02, .150), (SW+.070, .143), (SW+.125, .118))): c.ball((-x, 0, 1.18-.012*i), (r*(.8 if i != 1 else .62), r, r*.98), 'bronze' if i != 1 else 'red2', ['Shoulder.R', 'UpperArm.R'], seg=32, ring=22, fn=lambda v: V((v.x, v.y, max(v.z, -.05))), power=3)
    c.torus((-SW+.005, 0, 1.185), .135, .016, 'gold', 'Shoulder.R', rot=R3(y=-78), seg=26, rs=8)
    for s in (-1, 0, 1): c.lathe([(.024, 0), (.016, .03), (0, .075)], (-SW-.05+abs(s)*.01, s*.075, 1.32-abs(s)*.035), 'gold', 'Shoulder.R', rot=R3(x=-s*32, y=-18), seg=10)
    for i in range(4): x = SW+.265+.05*i; c.tube([(-x, 0, 1.16), (-x-.055, 0, 1.16)], [.089-.008*i, .080-.008*i], None, 'bronze' if i % 2 == 0 else 'leather2', 'LowerArm.R', segs=16, solid=.008, cap=False)
    c.tube([(SW+.29, 0, 1.16), (SW+.45, 0, 1.16)], [.086, .062], None, 'leather', 'LowerArm.L', segs=14, sub=1); [c.torus((SW+x, 0, 1.16), r, .008, 'gold', 'LowerArm.L', rot=R3(y=90), seg=18, rs=6) for x, r in ((.30, .086), (.445, .066))]; c.torus((SW+.09, 0, 1.16), .098, .012, 'gold', 'UpperArm.L', rot=R3(y=90), seg=20, rs=6)
    c.hand(SW+.45, 1.16, 'skin', side=0, sc=1.25)
    # 머리: 수염과 투구
    c.head(r=(.18, .18, .20), jaw=.14, c=(0, -.01, 1.475)); c.face(mouth=-.4, browt=.30, ew=.031, eh=.038, blush=False); h = c.hc
    for i in range(9):
        a = math.radians(lerp(200, 340, i/8)); d = V((math.cos(a), math.sin(a), 0)); c.lock([h+d*.166+V((0, 0, -.07)), h+d*.180+V((0, 0, -.14)), h+d*.13+V((0, 0, -.235+.02*abs(i-4)))], .040, .024, up=d)
    for s in (-1, 1): c.lock([(0, c.face_y(0, h.z-.095, .012), h.z-.097), (s*.035, c.face_y(.035, h.z-.105, .014), h.z-.104), (s*.07, c.face_y(.07, h.z-.13, .010), h.z-.14)], .017, .012)
    ln = lambda a: lerp(.34, -.55, min(1, max(0, (a-.85)/.5))); c.haircap('bronze', grow=1.13, line=ln, sub=0); c.haircap('hair', grow=1.05, line=lambda a: lerp(.36, -.7, min(1, max(0, (a-.85)/.4))))
    c.tube([(x, c.face_y(x*.88, h.z+.065+.02*(1-abs(x)/.15), .026), h.z+.068+.02*(1-abs(x)/.15)) for x in np.linspace(-.165, .165, 11)], [.012]*11, [.018]*11, 'gold', 'Head', segs=8, up=(0, 0, 1))
    for s in (-1, 1): c.plate([(-.035, .06), (.035, .06), (.040, -.04), (.012, -.13), (-.03, -.08)], .016, 'bronze', 'Head', M=Matrix.Translation(h+V((s*.186, -.055, -.02))) @ (R3(z=s*72) @ R3(y=0)).to_4x4(), bevel=.004)
    c.tube([(0, y, h.z+z) for y, z in ((-.175, .135), (-.09, .215), (.02, .243), (.13, .19), (.20, .06))], [.018]*5, [.022]*5, 'gold', 'Head', segs=8, n=12, up=(1, 0, 0))
    for i in range(13):
        a = math.radians(lerp(148, -12, i/12)); d = V((0, -math.cos(a) if 0 else math.cos(a), math.sin(a))); d = V((0, math.cos(a), math.sin(a))); b0 = h+V((0, d.y*.195, d.z*.225)); c.tube([b0, b0+d*.075+V((0, .02, 0)), b0+d*.155+V((0, .05, 0))], [.020, .030, .024], [.030, .044, .040], 'red' if i % 2 else 'red2', 'Head', segs=8, n=4, up=(0, -d.z, d.y), sub=1)
    # 사슬 철퇴
    g = V((X, 0, 1.105)); W = 'Weapon'; c.tube([g+V((0, .14, 0)), g+V((0, -.32, 0))], [.021, .021], None, 'leather', W, segs=10); [c.torus(g+V((0, y, 0)), .023, .010, 'gold', W, rot=R3(x=90), seg=14, rs=6) for y in (.14, -.10, -.32)]; c.ball(g+V((0, -.335, 0)), .026, 'iron', W, seg=10, ring=8)
    for i in range(6): y = -.365-.042*i; c.torus(g+V((0, y, 0)), .023, .0075, 'iron', 'Chain1' if i < 3 else 'Chain2', rot=R3(y=90) if i % 2 else R3(), seg=12, rs=6); [setattr(v, 'y', (v.y-y)*1.25+y) for v in c.parts[-1]['v']]
    b = g+V((0, -.70, 0)); c.ball(b, .098, 'iron2', 'Ball', seg=18, ring=12); c.torus(b, .098, .012, 'gold', 'Ball', rot=R3(x=90), seg=24, rs=6)
    for d in [V(p).normalized() for p in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (.8, -.6, .8), (-.8, -.6, .8), (.8, -.6, -.8), (-.8, -.6, -.8), (.8, .6, .8), (-.8, .6, .8), (.8, .6, -.8), (-.8, .6, -.8))]: c.lathe([(.024, 0), (.014, .03), (0, .066)], b+d*.090, 'iron', 'Ball', rot=d.to_track_quat('Z', 'Y').to_matrix(), seg=8)
    return c, dict(metal=('bronze', 'gold', 'iron', 'iron2'), glow=())

# ============ 6. 음유시인 ============
def bard():
    ex = dict(Bow=((.675, 0, 1.115), (.675, -.12, 1.115), 'Hand.L'), Cape1=((0, .11, 1.17), (0, .15, .97), 'Chest'), Cape2=((0, .15, .97), (0, .19, .74), 'Cape1'), Scarf1=((-.08, -.11, 1.18), (-.09, -.14, 1.0), 'Chest'), Scarf2=((-.09, -.14, 1.0), (-.10, -.15, .80), 'Scarf1'))
    pal = dict(BASE, eye='#2f9c9c', hair='#eec05a', brow='#b98a33', tunic='#1f8f8d', tunic2='#16706f', white2='#fbf2de', mag='#c43a78', mag2='#96265b', pants='#3c3a63', boot='#8a4b32', sole='#33221f', gold='#efbc4b', leather='#6b4030', cape='#c43a78', feath='#fff4da', feath2='#2fb7a6', string='#9ffcf0', gem='#7af0ff', wood='#a8622f')
    c = Char('Bard', pal, skeleton(extra=ex))
    legs(c, 'pants', 'boot', 'sole', 'gold', k=.92, boot_top=.30); torso(c, 'tunic', waist=.92, chest=.95)
    c.tube([(0, 0, .84), (0, 0, .74), (0, 0, .59)], [.136, .168, .215], [.10, .138, .185], 'tunic', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=36, n=6, cap=False, folds=.07, foldn=8, solid=.012, power=2.5); c.tube([(0, 0, .61), (0, 0, .575)], [.213, .221], [.183, .191], 'gold', ['Hips', 'UpperLeg.L', 'UpperLeg.R'], segs=36, cap=False, folds=.07, foldn=8, solid=.02, power=2.5)
    c.tube([(0, -.010, .86), (0, -.018, .97), (0, -.018, 1.08), (0, -.01, 1.16)], [.042, .05, .062, .05], [.094, .098, .106, .095], 'white2', ['Spine', 'Chest'], segs=14, sub=1, n=6)
    for z in (.90, .96, 1.02): 
        for s in (-1, 1): c.tube([(s*.05, -.113, z-.012), (-s*.05, -.113, z+.016)], [.005]*2, None, 'gold', 'Spine', segs=6)
    belt(c, 'mag2', z=.82, r=(.146, .112)); c.lathe([(0, -.05), (.036, -.045), (.042, 0), (.034, .035), (.02, .045), (.028, .06), (0, .06)], (-.15, -.06, .755), 'leather', 'Hips', seg=12)
    neck(c); arms(c, 'white2', k=.9, end=.44)
    for i in range(10):
        an = 2*math.pi*i/10; f = lambda x, r: V((x, r*math.cos(an), 1.16+r*math.sin(an))); c.lock([f(.15, .055), f(.215, .098), f(.29, .092), f(.345, .052)], .034, .018, 'mag' if i % 2 else 'tunic', 'UpperArm.L', up=V((0, math.cos(an), math.sin(an))), mirror=True, n=8)
    c.torus((.342, 0, 1.16), .054, .010, 'gold', 'UpperArm.L', rot=R3(y=90), seg=18, rs=6, mirror=True)
    c.tube([(.55, 0, 1.16), (.585, 0, 1.16), (.605, 0, 1.16)], [.045, .068, .058], None, 'white2', 'LowerArm.L', segs=20, folds=.2, foldn=8, mirror=True); c.tube([(.44, 0, 1.16), (.555, 0, 1.16)], [.052, .049], None, 'mag2', 'LowerArm.L', segs=14, mirror=True, sub=1); c.hand(.62, 1.16, 'skin', side=0, sc=.98)
    # 망토, 스카프
    c.tube([(0, .0, 1.18), (0, .045, 1.06), (0, .085, .92), (0, .125, .72)], [.15, .19, .215, .25], [.105, .10, .10, .115], 'cape', ['Chest', 'Cape1', 'Cape2'], segs=26, n=10, arc=(-14, -166), cap=False, folds=.08, foldn=11, solid=.012, up=(0, -1, 0), power=3)
    for i in range(12):
        an = 2*math.pi*i/12; d = V((math.cos(an)*1.15, math.sin(an), 0)); p = V((0, .004, 1.215)); c.lock([p+d*.075, p+d*.125+V((0, 0, -.018)), p+d*.158+V((0, 0, -.075))], .048, .012, 'white2' if i % 2 else 'mag', 'Chest', up=(d.x*.4, d.y*.4, 1), n=6)
    c.torus((0, 0, 1.225), .088, .030, 'feath2', 'Chest', seg=24, rs=8, rot=R3(x=6)); c.tube([(-.055, -.095, 1.20), (-.075, -.155, 1.10), (-.085, -.155, .96), (-.095, -.165, .82)], [.030, .038, .042, .050], [.014, .012, .010, .008], 'feath2', ['Scarf1', 'Scarf2'], segs=10, n=10, up=(0, 1, 0), sq=.7)
    c.ball((-.052, -.108, 1.20), (.032, .026, .030), 'feath2', 'Chest', seg=10, ring=8)
    # 머리: 곱슬머리, 베레모
    c.head(); c.face(mouth=1.2, browt=.02, female=False); h = c.hc; c.haircap(line=lambda a: lerp(.40, -.6, min(1, max(0, (a-.75)/.6))))
    rng = np.random.RandomState(4)
    for i in range(26):
        a = math.radians(lerp(-28, 208, i/25)); z = (-.02, -.10, -.175)[i % 3]; r = (.198, .200, .175)[i % 3]; c.ball(h+V((r*math.cos(a), r*math.sin(a)*.98, z+rng.uniform(-.012, .012))), .054+rng.uniform(-.006, .008), 'hair', 'Head', seg=12, ring=8)
    for x, z in ((-.14, .055), (-.095, .092), (-.045, .112), (.005, .118), (.055, .11), (.10, .09), (.145, .05)): c.ball((x, c.face_y(x*.95, h.z+z, .012), h.z+z), (.040, .034, .040), 'hair', 'Head', seg=12, ring=8)
    T = R3(x=-6, y=-14); hp = h+V((-.012, .02, .135)); c.lathe([(.165, -.012), (.192, .0), (.262, .03), (.275, .062), (.235, .105), (.13, .132), (0, .138)], hp, 'mag', 'Head', rot=T, seg=30, sub=1); c.lathe([(.19, -.02), (.198, -.002), (.19, .016)], hp, 'gold', 'Head', rot=T, seg=30, solid=.016)
    c.ball(hp+T @ V((0, 0, .145)), .022, 'gold', 'Head', seg=10, ring=8); q = hp+V((.165, -.125, .055)); 
    for d, L, w, m in (((.75, .55, .95), .36, .044, 'feath'), ((.95, .5, .55), .28, .036, 'feath2')): feather(c, q, d, L, w, m, 'Head', .35, 'gold', up=(.5, -1, .2))
    c.lathe([(0, .02), (.024, .016), (.034, 0)], q+V((-.004, -.014, 0)), 'gem', 'Head', rot=R3(x=90), seg=12); c.torus(q+V((-.004, -.012, 0)), .034, .008, 'gold', 'Head', rot=R3(x=90), seg=16, rs=6)
    # 활처럼 쓰는 하프
    g = V((.675, 0, 1.115)); up_ = [(0, -.0), (-.03, .13), (-.01, .30), (.09, .46), (.20, .52), (.27, .47), (.25, .41)]; dn = [(0, 0), (-.03, -.13), (0, -.29), (.09, -.42), (.18, -.45), (.22, -.40)]
    for P in (up_, dn): c.tube([g+V((0, y, z)) for y, z in P], [.026, .027, .026, .022, .018, .013, .008][:len(P)], None, 'gold', 'Bow', segs=10, n=22, up=(1, 0, 0), sub=0)
    U = spline([V((0, y, z)) for y, z in up_[1:5]], 24); D = spline([V((0, y, z)) for y, z in dn[1:5]], 24)
    for k in range(5): a = U[int(3+k*5)]; b = D[int(3+k*5)]; c.tube([g+a+V((0, .012, 0)), g+b+V((0, .012, 0))], [.0042]*2, None, 'string', 'Bow', segs=6)
    c.tube([g+V((0, -.006, -.075)), g+V((0, -.006, .075))], [.032]*2, None, 'mag2', 'Bow', segs=12); [c.torus(g+V((0, -.004, s*.085)), .029, .010, 'white2', 'Bow', seg=14, rs=6) for s in (-1, 1)]
    for s in (-1, 1): c.ball(g+V((s*.024, .02, .37)), (.014, .034, .034), 'gem', 'Bow', seg=12, ring=8)
    for i, (y, z) in enumerate(((-.04, .16), (-.035, .24), (-.04, -.16), (-.03, -.24))): feather(c, g+V((0, y, z)), (0, -.9, .55 if z > 0 else -.55), .13, .024, 'feath', 'Bow', 0, 'gold', up=(1, 0, 0))
    return c, dict(metal=('gold',), glow=('string', 'gem'))

BUILD = dict(Falconer=falconer, Swiftblade=swiftblade, Alchemist=alchemist, Bulwark=bulwark, Gladiator=gladiator, Bard=bard)
LG = lambda a=5, y=9: {'UpperLeg.L': (-a, -5, y), 'UpperLeg.R': (a, 5, -y), 'LowerLeg.L': (3, 0, 0), 'LowerLeg.R': (3, 0, 0), 'Foot.L': (a-3, 5, 0), 'Foot.R': (-a-3, -5, 0)}
# 기본 자세: (회전, 이동, 월드 고정 회전). 팔은 y로 내리고 x로 앞뒤(-가 앞), 팔꿈치는 z로 굽힘(왼팔 -, 오른팔 +)
IDLE = dict(
    Falconer=({'UpperArm.L': (6, 64, 0), 'LowerArm.L': (0, 0, -24), 'UpperArm.R': (4, -60, 0), 'LowerArm.R': (0, 0, 78), 'Head': (0, 0, -8), **LG(4)}, {}, {'Bow': (8, 0, 6), 'Falcon': (0, 0, 16)}),
    Swiftblade=({'UpperArm.L': (18, 48, 0), 'LowerArm.L': (0, 0, -70), 'UpperArm.R': (-12, -66, 0), 'LowerArm.R': (0, 0, 48), 'Hips': (0, 0, 16), 'Head': (0, 0, -14), **LG(9, 10)}, {}, {'Weapon': (14, 0, 10)}),
    Alchemist=({'UpperArm.L': (4, 66, 0), 'LowerArm.L': (0, 0, -34), 'UpperArm.R': (-10, -66, 0), 'LowerArm.R': (0, 0, 92), 'Head': (4, 6, -6), **LG(3)}, {}, {'Weapon': (-90, 0, 0)}),
    Bulwark=({'UpperArm.L': (-22, 62, 0), 'LowerArm.L': (0, 0, -62), 'UpperArm.R': (8, -56, 0), 'LowerArm.R': (0, 0, 32), **LG(6, 12)}, {}, {'Shield': (0, 0, 10), 'Weapon': (10, 0, -8)}),
    Gladiator=({'UpperArm.L': (12, 52, 0), 'LowerArm.L': (0, 0, -52), 'UpperArm.R': (0, -52, 0), 'LowerArm.R': (0, 0, 58), 'Head': (0, 0, -5), **LG(7, 14)}, {}, {'Weapon': (-28, 0, -20), 'Chain1': (80, 0, 0), 'Chain2': (88, 0, 0), 'Ball': (90, 0, 0)}),
    Bard=({'UpperArm.L': (-18, 60, 0), 'LowerArm.L': (0, 0, -66), 'UpperArm.R': (-6, -66, 0), 'LowerArm.R': (0, 0, 74), 'Head': (0, -8, -6), **LG(4)}, {}, {'Bow': (0, 0, 24)}),
)
