"""임시 모델. 몸은 직업군 색의 단순한 마네킹, 무기와 머리 장식만 남겨 누구인지 알아보게 함.
뼈 이름과 동작은 chars.py의 캐릭터와 같아서 나중에 진짜 모델로 바꾸기 쉽다."""
import chars, styles
from kit import *
ROLE = dict(Falconer='dealer', Swiftblade='dealer', Alchemist='dealer', Bulwark='tank', Gladiator='tank', Bard='support')
COL = dict(dealer=('#d9483c', '#8f2b26'), tank=('#3f78d8', '#254a8c'), support=('#3fb067', '#23703f'))
HEAD = dict(Falconer=('feath', 'feath2', 'red', 'leather2'), Swiftblade=('hat', 'band', 'gold', 'feath'), Alchemist=('lens', 'leather', 'gold'), Bulwark=('steel', 'slit', 'gold', 'blue'), Gladiator=('bronze', 'gold', 'red', 'red2'), Bard=('mag', 'gold', 'feath', 'feath2', 'gem'))
ITEM = ('Weapon', 'Bow', 'Shield', 'Chain1', 'Chain2', 'Ball', 'Falcon', 'FalconHead', 'FalconWing')
EMBLEM = dict(dealer=[(0, -.085), (.014, -.06), (.014, -.03), (.045, -.03), (.045, -.012), (.016, -.012), (.016, .06), (0, .09), (-.016, .06), (-.016, -.012), (-.045, -.012), (-.045, -.03), (-.014, -.03), (-.014, -.06)],
    tank=[(-.06, .065), (0, .08), (.06, .065), (.056, -.01), (.03, -.055), (0, -.08), (-.03, -.055), (-.056, -.01)],
    support=[(-.022, .065), (.022, .065), (.022, .022), (.065, .022), (.065, -.022), (.022, -.022), (.022, -.065), (-.022, -.065), (-.022, -.022), (-.065, -.022), (-.065, .022), (-.022, .022)])
def build(name):
    c, opt = chars.BUILD[name](); role = ROLE[name]
    keep = [p for p in c.parts if isinstance(p['bone'], str) and (p['bone'].split('.')[0] in ITEM or p['bone'] == 'Head' and p['mat'] in HEAD[name])]
    c.parts = keep; styles.decimate(c); c.palette.update(role=COL[role][0], role2=COL[role][1], mark='#f7f4ea', face='#e9d3bb')
    B = c.bones; V3 = lambda b: (V(B[b][0]), V(B[b][1])); k = 1.18 if role == 'tank' else 1.0
    def seg(b, ra, rb, mat, mirror=True): h, t = V3(b); c.tube([h, h.lerp(t, .5), t], [ra*k, (ra+rb)/2*k, rb*k], None, mat, b, segs=10, up=(0, 1, 0) if abs((t-h).z) > .1 else (0, 0, 1), mirror=mirror)
    def joint(b, r, mat): c.ball(B[b][0], r*k, mat, b, seg=10, ring=7, mirror=True)
    seg('UpperLeg.L', .075, .06, 'role'); seg('LowerLeg.L', .06, .05, 'role2'); seg('UpperArm.L', .056, .048, 'role'); seg('LowerArm.L', .05, .046, 'role2')
    for b, r in (('UpperLeg.L', .08), ('LowerLeg.L', .064), ('UpperArm.L', .068), ('LowerArm.L', .054)): joint(b, r, 'role2')
    f = B['Foot.L'][0]; c.box((f[0], -.045, .045), (.11*k, .24, .09), 'role2', 'Foot.L', bevel=.025, mirror=True); h, t = V3('Hand.L'); c.ball(h.lerp(t, .5), (.062, .056, .05), 'face', 'Hand.L', seg=10, ring=7, mirror=True)
    c.tube([(0, 0, .70), (0, 0, .80), (0, 0, .88)], [.13*k, .135*k, .11*k], [.10*k, .10*k, .09*k], 'role2', 'Hips', segs=14)
    c.tube([(0, 0, .84), (0, 0, 1.0), (0, 0, 1.12), (0, 0, 1.21)], [.11*k, .15*k, .165*k, .09], [.09*k, .11*k, .115*k, .07], 'role', ['Spine', 'Chest'], segs=14, sub=1); c.tube([(0, 0, 1.18), (0, 0, 1.32)], [.05, .05], None, 'face', 'Neck', segs=10)
    c.plate(EMBLEM[role], .018, 'mark', 'Chest', M=Matrix.Translation((0, -.125*k-.004, 1.06)), bevel=0)
    if name != 'Bulwark':
        c.ball((0, -.01, 1.47), (.18, .18, .20), 'face', 'Head', seg=18, ring=12)
        for s in (-1, 1): c.ball((s*.065, -.178, 1.45), (.018, .012, .034), 'dark', 'Head', seg=8, ring=6)
    c.torus((0, 0, .012), .36, .022, 'role', 'Root', seg=32, rs=4)
    return c, opt
BUILD = {n: (lambda n=n: build(n)) for n in chars.BUILD}
