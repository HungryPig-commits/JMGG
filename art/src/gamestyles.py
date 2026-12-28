"""여러 게임풍 그림체 비교안, 1단계: 스타일마다 모양을 바꿔 만들고 색, 빛, 방향, 깊이를 따로 저장
python gamestyles.py 스타일 (Falconer|Bulwark|Monster) 출력폴더"""
import sys, os, math, colorsys, random
import numpy as np, bpy
import kit, chars, anims, styles
from kit import *
R3 = chars.R3
U = lambda a: (a, a, a)
# 뼈마다 (x,y,z) 배율. 팔은 x가 길이, 나머지는 z가 길이
SC = {
 'hero': dict(Head=(.92, .92, .90), Hair1=(.92, .92, .9), Neck=(1.3, 1.3, .7), Shoulder=(1.30, 1.45, 1.45), UpperArm=(.95, 1.30, 1.30), LowerArm=(.98, 1.62, 1.62), Hand=U(1.65), Chest=(1.26, 1.2, 1.0), Spine=(1.04, 1.04, .9), Hips=(1.06, 1.04, .95), UpperLeg=(1.12, 1.12, .84), LowerLeg=(1.38, 1.38, .88), Foot=U(1.40), other=U(1.32)),
 'anime': dict(Head=(.80, .80, .80), Neck=(.80, .8, 1.15), Shoulder=(.88, .8, .8), UpperArm=(1.12, .76, .76), LowerArm=(1.12, .78, .78), Hand=U(.80), Chest=(.86, .84, 1.06), Spine=(.74, .78, 1.12), Hips=(.90, .86, 1.04), UpperLeg=(.86, .84, 1.36), LowerLeg=(.80, .80, 1.40), Foot=U(.86), other=U(1.12)),
 'comic': dict(Head=(.70, .74, .76), Neck=(.95, .95, 1.0), Shoulder=(1.12, 1.1, 1.1), UpperArm=(1.16, .98, .98), LowerArm=(1.16, 1.10, 1.10), Hand=U(1.08), Chest=(1.08, 1.0, 1.10), Spine=(.86, .88, 1.08), Hips=(.94, .92, 1.0), UpperLeg=(1.0, 1.0, 1.28), LowerLeg=(.92, .92, 1.34), Foot=U(1.0), other=U(1.25)),
 'pen': dict(Head=(1.50, 1.32, 1.40), Neck=(.55, .55, .8), Shoulder=(.66, .5, .5), UpperArm=(.98, .52, .52), LowerArm=(1.0, .60, .60), Hand=U(.86), Chest=(.70, .72, .78), Spine=(.62, .66, .80), Hips=(.72, .72, .80), UpperLeg=(.52, .52, .80), LowerLeg=(.58, .58, .82), Foot=U(.92), other=U(.98)),
 'pixel': dict(Head=(1.34, 1.30, 1.24), Neck=(.9, .9, .6), Shoulder=(.95, 1, 1), UpperArm=(.68, 1.05, 1.05), LowerArm=(.68, 1.1, 1.1), Hand=U(1.15), Chest=(.98, 1, .72), Spine=(.96, 1, .70), Hips=(.98, 1, .7), UpperLeg=(1.05, 1.05, .58), LowerLeg=(1.05, 1.05, .58), Foot=U(1.15), other=U(.92)),
 'ink': dict(Head=(.70, .72, .74), Neck=(.8, .8, 1.0), Shoulder=(1.0, .95, .95), UpperArm=(1.12, .88, .88), LowerArm=(1.12, .98, .98), Hand=U(.90), Chest=(1.0, .95, 1.08), Spine=(.82, .84, 1.08), Hips=(.95, .92, 1.0), UpperLeg=(1.0, 1.0, 1.24), LowerLeg=(.88, .88, 1.30), Foot=U(.95), other=U(1.22)),
}
PAL = {
 'hero': dict(Falconer=dict(tunic='#2f8f4e', leather='#7d4524', leather2='#b86c30', hair='#d1531f', gold='#ffc23a', cape='#1f6b58', fur='#f3dfb6', skin='#f2ad7c', pants='#5b4152'), Bulwark=dict(steel='#8fb0d8', steel2='#5f7fb4', gold='#ffbe32', blue='#2358c8', cape='#1d47a8', wood='#8f5426'), Monster=dict(fur='#8a3fb0', belly='#e0a8d8', horn='#f2dba0', claw='#f2dba0')),
 'anime': dict(Falconer=dict(tunic='#5fb98c', shirt='#fffaf0', leather='#a8714e', leather2='#c98f5f', hair='#f08a52', cape='#3f8f86', skin='#ffe3d0', pants='#6c6480', boot='#8a5a4a', eye='#3fbf8a', fur='#fff6e6', feath='#a08578', brow='#b0522c', blush='#ffb8a8'), Bulwark=dict(steel='#e8eef8', steel2='#b9c6de', gold='#f3c96a', blue='#5b93e6', cape='#4a7fd6', mail='#8c98b8', wood='#c09468', slit='#2a3350'), Monster=dict(fur='#b79cf0', belly='#f4ecff', horn='#fff0c8', claw='#fff0c8')),
 'comic': dict(Falconer=dict(tunic='#1fa06a', shirt='#f4e6c4', leather='#8e3f22', leather2='#d4702a', hair='#ff5a1f', cape='#0f6f66', skin='#f0a06a', pants='#4a2c4c', boot='#6e2c22', gold='#ffd23f', fur='#ffe9b8', eye='#ffd23f'), Bulwark=dict(steel='#a9bfe0', steel2='#6f86b8', gold='#ffc832', blue='#2f6cff', cape='#c41f45', wood='#a4502a', eyeglow='#4ff0ff', mail='#4a4a70'), Monster=dict(fur='#c4264e', belly='#ff8a5c', horn='#ffe0a0', claw='#ffe0a0')),
 'pen': dict(Falconer=dict(tunic='#6f7a58', shirt='#d9cfb4', leather='#6b5140', leather2='#8a6a4e', hair='#8a4630', cape='#46503f', skin='#e6d6bc', pants='#4b4440', boot='#4a3a32', gold='#b59a5a', fur='#cfc3a6', red='#8e3f36'), Bulwark=dict(steel='#a3a59d', steel2='#7c7e78', gold='#b39a5c', blue='#5a6577', cape='#4a5263', wood='#7a5f48', eyeglow='#f6f1dc', mail='#5a5850'), Monster=dict(fur='#5c4a5c', belly='#a89a94', horn='#d6cba8', claw='#d6cba8')),
 'pixel': dict(Falconer=dict(tunic='#3ea55e', hair='#e0622a', leather='#8a4e2c', leather2='#c07a3e', skin='#ffc79a', gold='#ffd050'), Bulwark=dict(steel='#c4d4ea', steel2='#8098c4', blue='#3a72dc', cape='#2f5cb8', gold='#ffd050', wood='#9a6238'), Monster=dict(fur='#9a50c8', belly='#e8b8ec')),
 'ink': dict(Falconer=dict(tunic='#6d9a80', hair='#5a3a30', leather='#6a5a50', leather2='#8c7a6a', cape='#5c8a78', red='#d02a20', skin='#f6ead8', shirt='#fbf6ea', fur='#f6f0e0', gold='#b89a58', pants='#4a4648', boot='#3c3636'), Bulwark=dict(steel='#c6ccd4', steel2='#8e96a2', blue='#3f5f9c', cape='#34549a', gold='#c0a060', wood='#8a7868', eyeglow='#d02a20'), Monster=dict(fur='#4a4450', belly='#b0a8a8', horn='#d02a20', claw='#e8e0d0')),
}
OUT = {}
# ---------- 얼굴 ----------
E = lambda cx, cz, a, b, n=18, sq=1.0: [(cx+a*math.copysign(abs(math.cos(t))**sq, math.cos(t)), cz+b*math.copysign(abs(math.sin(t))**sq, math.sin(t))) for t in [2*math.pi*i/n for i in range(n)]]
def lash(c, ex, ez, w, h, th, mat='dark', tail=.0, a0=176, a1=-6):
    t = np.linspace(math.radians(a0), math.radians(a1), 11); top = [(ex+(w+th*.5)*math.cos(a), ez+(h+th)*max(0, math.sin(a))**.75+.003) for a in t]; bot = [(ex+(w-.001)*math.cos(a), ez+(h-th*.35)*max(0, math.sin(a))**.75+.001) for a in t]
    if tail: top[-1] = (ex+w+tail, ez+.026); top[-2] = (ex+w+tail*.5, ez+.034)
    c.strip(top, bot, .010, mat)
def brow(c, ex, bz, L, th, slope, off=.011):
    xs = np.linspace(ex-L, ex+L, 7); mid = [bz+(x-ex)*slope-((x-ex)/L)**2*.005 for x in xs]; w = np.array([.6, 1, 1, .9, .75, .5, .1])*th; c.strip([(x, m+t) for x, m, t in zip(xs, mid, w)], [(x, m-t) for x, m, t in zip(xs, mid, w)], off, 'brow')
def mouth(c, w, z, curve, th=.004):
    xs = np.linspace(-w, w, 9); f = lambda x: z+curve*(x/w)**2; c.strip([(x, f(x)+th*(1-(x/w)**2)) for x in xs], [(x, f(x)-th*(1-(x/w)**2)) for x in xs], .005, 'mouth', mirror=False)
def ears(c): c.ball((c.hr[0]*.98, c.hc.y+.015, c.hc.z-.04), (.022, .036, .05), 'skin', 'Head', seg=10, ring=8, mirror=True)
def face_for(style):
    def f(c, **k):
        ears(c); nose = lambda r, z=-.075: c.ball((0, c.face_y(0, c.hc.z+z)+.004, c.hc.z+z), r, 'skin', 'Head', seg=10, ring=6)
        if style == 'anime':
            c.palette.update(iris2='#a8f0cf', pup='#14403a', line='#5a2a26')
            ex, ez = .070, -.045
            c.decal(E(ex, ez, .040, .050, sq=.8), .003, 'white', mirror=True); c.decal(E(ex-.002, ez+.002, .029, .049, sq=.9), .0055, 'pup', mirror=True); c.decal(E(ex-.002, ez-.008, .0255, .036), .0065, 'eye', mirror=True); c.decal(E(ex-.002, ez-.022, .017, .018), .0075, 'iris2', mirror=True); c.decal(E(ex-.002, ez+.004, .011, .018), .0085, 'pup', mirror=True)
            for s in (-1, 1): c.decal(E(s*ex+.012, ez+.024, .010, .013, 10), .0105, 'shine'); c.decal(E(s*ex-.012, ez-.022, .005, .006, 8), .0105, 'shine')
            lash(c, ex, ez+.004, .042, .050, .011, 'line', tail=.016); brow(c, ex, ez+.092, .034, .0045, .10); mouth(c, .017, -.128, .007, .003); c.decal(E(ex+.028, ez-.058, .024, .009), .0022, 'blush', mirror=True)
        elif style in ('hero', 'comic'):
            z = -.02; w, h = (.034, .022) if style == 'hero' else (.036, .015)
            c.decal(E(.066, z, w, h), .003, 'white', mirror=True); c.decal(E(.064, z, h*.86, h*.98), .0055, 'eye', mirror=True); c.decal(E(.064, z, h*.42, h*.5), .0075, 'dark', mirror=True); lash(c, .066, z, w, h, .011, tail=.012); brow(c, .066, z+.052, .046, .012 if style == 'hero' else .010, .30); nose((.017, .030, .030), -.065); mouth(c, .036, -.125, -.004 if style == 'comic' else .008, .005)
            c.decal([(s*.02+.0, z) for s in (1,)]*0+[(.075, -.075), (.13, -.060), (.128, -.048), (.075, -.064)], .003, 'red', mirror=True)
        elif style == 'pen':
            c.palette.update(ring='#1c1614')
            c.decal(E(.074, -.035, .058, .066), .003, 'ring', mirror=True); c.decal(E(.074, -.035, .050, .058), .006, 'white', mirror=True); c.decal(E(.066, -.040, .010, .012, 10), .009, 'dark', mirror=True); c.strip([(.02, .050), (.07, .058), (.13, .036)], [(.02, .040), (.07, .046), (.13, .030)], .010, 'dark'); mouth(c, .034, -.140, -.006, .004); nose((.010, .034, .022), -.095)
            for i in range(3): c.strip([(.040+.022*i, -.106), (.050+.022*i, -.104)], [(.034+.022*i, -.122), (.040+.022*i, -.122)], .004, 'ring')
        elif style == 'pixel': c.decal(E(.076, -.035, .024, .048, sq=.6), .006, 'dark', mirror=True); c.decal(E(.070, -.012, .010, .016, 8), .009, 'shine', mirror=True)
        elif style == 'ink': lash(c, .066, -.03, .036, .010, .012, tail=.022); c.decal(E(.064, -.028, .010, .010, 10), .008, 'dark', mirror=True); brow(c, .066, .016, .044, .009, .34); mouth(c, .018, -.125, -.002, .003); nose((.012, .024, .024), -.07); c.decal([(-.012, .055), (0, .085), (.012, .055), (0, .035)], .006, 'red')
    return f

# ---------- 새로 만드는 모양 ----------
ONE = lambda: {'Root': ((0, 0, 0), (0, .1, 0), None), 'Body': ((0, 0, .1), (0, 0, 1), 'Root')}
def monster(style):
    pal = dict(chars.BASE, fur='#8a4ab0', belly='#d8a8e0', horn='#f0dca8', claw='#f0dca8', eye='#ffd23a', fang='#fffaf0'); c = Char('Monster', pal, ONE()); B = 'Body'
    k = {'hero': 1.12, 'comic': 1.05}.get(style, 1); c.ball((0, 0, .50), (.40*k, .36*k, .42), 'fur', B, seg=28, ring=20, fn=lambda v: V((v.x*(1-.25*v.z), v.y, v.z))); c.ball((0, -.13, .42), (.27*k, .25*k, .29), 'belly', B, seg=20, ring=14)
    H_ = {'comic': 1.5, 'ink': 1.7, 'hollow': 1.5, 'pen': 1.4, 'hero': 1.35, 'bean': .7, 'pixel': 1.0}.get(style, 1.0)
    for s in (-1, 1):
        c.tube([(s*.20, 0, .80), (s*.34, -.01, .92), (s*.38, -.05, .92+.18*H_), (s*.28, -.09, .95+.28*H_)], [.075, .065, .042, .004], None, 'horn', B, segs=12, n=12)
        if style in ('hollow', 'pen'): c.ball((s*.14, -.30, .66), (.085, .06, .10), 'white', B)
        else: c.ball((s*.14, -.30, .66), (.075, .05, .062 if style not in ('anime', 'bean') else .09), 'eye', B); c.ball((s*.135, -.345, .655), (.022, .012, .045), 'dark', B)
        if style not in ('anime', 'bean', 'hollow'): c.tube([(s*.05, -.36, .70), (s*.23, -.31, .78)], [.022, .026], None, 'fur', B, segs=8)
        c.ball((s*.20, -.08, .08), (.13, .19, .09), 'fur', B); [c.ball((s*.20+t, -.26, .05), (.03, .045, .03), 'claw', B, seg=8, ring=6) for t in (-.07, 0, .07)]
        c.tube([(s*.36, 0, .55), (s*.50, -.10, .44), (s*.46, -.25, .38)], [.085, .08, .10], None, 'fur', B, segs=12, n=9, sub=1); [c.tube([(s*.46+t, -.30, .38), (s*.46+t*1.2, -.39, .33)], [.025, .004], None, 'claw', B, segs=8) for t in (-.06, 0, .06)]
        c.lock([(s*.10, -.375, .51), (s*.10, -.40, .46), (s*.10, -.395, .40)], .032, .025, 'fang', B)
    c.tube([(-.17, -.335, .53), (0, -.375, .505), (.17, -.335, .53)], [.012, .022, .012], None, 'dark', B, segs=8, n=9)
    for i in range(5): c.lock([(0, .05+.07*i, .92-.05*i), (0, .12+.08*i, 1.02-.07*i), (0, .20+.08*i, 1.02-.10*i)], .05, .03, 'horn' if style == 'ink' else 'fur', B)
    return c, dict(glow=('eye',) if style in ('comic', 'hero') else ())

def bean(name):
    B = 'Body'; body = dict(Falconer='#ff8a3d', Bulwark='#4f8dff')[name]
    pal = dict(chars.BASE, body=body, face='#fff3e0', dark='#22242e', tunic='#2fbf71', gold='#ffcf3f', hair='#e8501f', leaf='#1f9a58', red='#ff4f5e', wood='#c98046', steel='#dfe8f5', steel2='#a9bbd8', blue='#2f62e0', bird='#8a5a44', cream='#fff1d0', beak='#ffb52e', strap='#a55a2c')
    c = Char(name, pal, ONE())
    prof = [(0, .10), (.20, .10), (.31, .16), (.36, .30), (.375, .55), (.36, .85), (.32, 1.05), (.22, 1.20), (.10, 1.265), (0, 1.275)]
    c.lathe(prof, (0, 0, 0), 'body' if name == 'Falconer' else 'steel', B, seg=36, sub=1)
    ry = lambda x, z, off=0: -(math.sqrt(max(0, .37**2-x*x))+off)
    for s in (-1, 1):
        c.ball((s*.17, -.04, .07), (.12, .17, .085), 'tunic' if name == 'Falconer' else 'blue', B); a = [(s*.33, 0, .66), (s*.47, -.08, .56), (s*.50, -.20, .52)]; c.tube(a, [.085, .085, .095], None, 'body' if name == 'Falconer' else 'steel', B, segs=16, n=9, sub=1); c.ball(a[-1], .108, 'cream' if name == 'Falconer' else 'steel2', B)
    c.ball((0, -.20, .90), (.25, .20, .19), 'face' if name == 'Falconer' else 'dark', B, seg=28, ring=18, fn=lambda v: V((v.x, v.y, v.z)))
    for s in (-1, 1): c.ball((s*.085, -.385, .91), (.034, .024, .078), 'dark' if name == 'Falconer' else 'shine', B); 
    if name == 'Falconer':
        for s in (-1, 1): c.ball((s*.078, -.405, .945), (.012, .008, .018), 'shine', B, seg=8, ring=6); c.ball((s*.165, -.345, .84), (.036, .02, .022), 'blush', B)
        c.lathe([(.372, .22), (.42, .18), (.40, .36), (.385, .52), (.375, .53)], (0, 0, 0), 'tunic', B, seg=36, sub=1); c.torus((0, 0, .54), .378, .032, 'strap', B, seg=36); c.ball((0, -.41, .54), (.055, .03, .05), 'gold', B); c.torus((0, 0, 1.09), .30, .026, 'strap', B, seg=36)
        for i in range(7): x = lerp(-.22, .22, i/6); c.lock([(x*.3, -.05, 1.27), (x*.8, -.21, 1.24), (x*1.15, -.325+.25*x*x, 1.10)], .062, .035, 'hair', B)
        c.ball((0, .06, 1.10), (.335, .315, .20), 'hair', B, seg=24, ring=14)
        for i in range(4): c.ball((.27+.02*i, -.18-.03*min(i, 2), .84-.11*i), .062-.006*i, 'hair', B)
        c.lock([(.24, .02, 1.20), (.36, .06, 1.38), (.42, .10, 1.56)], .06, .02, 'red', B); c.lock([(.24, .04, 1.18), (.42, .10, 1.28), (.56, .14, 1.38)], .05, .02, 'cream', B)
        o = V((-.52, -.22, .80)); c.ball(o, (.15, .15, .17), 'bird', B); c.ball(o+V((0, -.05, -.02)), (.115, .115, .13), 'cream', B); c.tube([o+V((0, -.15, .04)), o+V((0, -.225, .005))], [.034, .006], None, 'beak', B, segs=10)
        for s in (-1, 1): c.ball(o+V((s*.055, -.135, .065)), .02, 'dark', B, seg=10, ring=8); c.ball(o+V((s*.15, .02, -.01)), (.035, .09, .10), 'bird', B)
        c.lock([o+V((0, 0, .14)), o+V((0, .03, .22)), o+V((0, .09, .25))], .04, .02, 'bird', B)
        g = V((.53, -.24, .52)); c.tube([g+V((0, .10, .42)), g+V((0, -.02, .30)), g+V((0, -.05, 0)), g+V((0, -.02, -.30)), g+V((0, .10, -.42))], [.022, .036, .042, .036, .022], None, 'wood', B, segs=12, n=18); c.tube([g+V((0, .10, .42)), g+V((0, .10, -.42))], [.007]*2, None, 'cream', B, segs=6)
    else:
        c.torus((0, 0, 1.075), .325, .03, 'gold', B, seg=36); c.torus((0, 0, .70), .375, .03, 'gold', B, seg=36); c.lathe([(.38, .20), (.41, .20), (.39, .42), (.378, .43)], (0, 0, 0), 'blue', B, seg=36, sub=1)
        for i in range(5): c.box((lerp(-.20, .20, i/4), 0, 1.30-.35*lerp(-.2, .2, i/4)**2*4*.6), (.075, .12, .11), 'steel2', B, bevel=.02)
        o = V((.42, -.42, .52)); w = .30; H = .40; arch = [(-w, -H), (w, -H), (w, H*.5)]+[(w*math.cos(a), H*.5+.22*math.sin(a)) for a in np.linspace(.25, math.pi-.25, 9)]+[(-w, H*.5)]
        c.plate(arch, .10, 'steel2', B, M=Matrix.Translation(o), bulge=.05, bevel=.035); c.plate([(x*.82, z*.84) for x, z in arch], .10, 'wood', B, M=Matrix.Translation(o+V((0, -.035, 0))), bulge=.05, bevel=.02)
        for z in (-.2, .16): c.tube([(o.x-.24, o.y-.10, o.z+z), (o.x, o.y-.135, o.z+z), (o.x+.24, o.y-.10, o.z+z)], [.03]*3, [.018]*3, 'gold', B, segs=10, n=9, up=(0, 1, 0))
        c.ball(o+V((0, -.14, -.02)), (.075, .05, .075), 'red', B)
        g = V((-.50, -.24, .52)); c.tube([g+V((0, 0, -.16)), g+V((0, -.04, .34))], [.028]*2, None, 'wood', B, segs=10); c.box(g+V((0, -.05, .42)), (.30, .18, .20), 'steel2', B, bevel=.05); c.box(g+V((0, -.05, .42)), (.09, .20, .22), 'gold', B, bevel=.03)
    return c, {}

def hollow(name):
    B = 'Body'; pal = dict(chars.BASE, mask='#f4f6fa', dark='#0d1018', cloak='#3f6a68', cloak2='#2b4a4e', limb='#161b28', accent='#d8643a', steel='#8fa3bd', wood='#5a4a4c', gold='#d8c48a', bow='#c8cfda') if name == 'Falconer' else dict(chars.BASE, mask='#e6ebf4', dark='#0d1018', cloak='#34528c', cloak2='#223764', limb='#161b28', accent='#7fb4ff', steel='#a9b8d0', wood='#4e4552', gold='#d8c48a', bow='#c8cfda')
    c = Char(name, pal, ONE()); w = 1 if name == 'Falconer' else 1.25
    for s in (-1, 1): c.tube([(s*.09*w, 0, .40), (s*.10*w, -.02, .20), (s*.11*w, -.04, .03)], [.04, .032, .026], None, 'limb', B, segs=8); c.ball((s*.11*w, -.07, .03), (.045, .08, .03), 'limb', B)
    # 망토 몸
    vs = [(.05, .84), (.13*w, .80), (.18*w, .66), (.24*w, .44), (.31*w, .20)]
    c.tube([(0, .02*i, z) for i, (r, z) in enumerate(vs)], [r for r, z in vs], [r*.85 for r, z in vs], 'cloak', B, segs=40, n=14, folds=.12, foldn=7, cap=False, solid=.014)
    for i in range(9): a = 2*math.pi*i/9; r = .30*w; c.lock([(r*.86*math.cos(a), .07+r*.75*math.sin(a), .30), (r*.98*math.cos(a), .08+r*.85*math.sin(a), .20), (r*1.05*math.cos(a), .09+r*.9*math.sin(a), .06)], .085, .02, 'cloak', B, up=(math.cos(a), math.sin(a), 0))
    c.tube([(0, 0, .86), (0, -.01, .80), (0, -.02, .70)], [.10, .19*w, .215*w], [.09, .16*w, .185*w], 'cloak2', B, segs=36, n=8, folds=.12, foldn=6, cap=False, solid=.02)
    h = V((0, -.02, 1.10))
    if name == 'Falconer':   # 매 가면: 부리와 깃 모양 뿔
        c.palette.update(brown='#6e4a3c', amber='#ffb03a')
        c.ball(h, (.25, .22, .23), 'brown', B, seg=32, ring=22)
        for s in (-1, 1):   # 올빼미처럼 넓은 얼굴판과 넘겨진 깃
            c.ball(h+V((s*.105, -.105, -.01)), (.135, .125, .165), 'mask', B, rot=R3(y=s*14), seg=24, ring=16); c.ball(h+V((s*.112, -.212, .015)), (.058, .035, .070), 'dark', B, rot=R3(y=-s*26, z=s*24)); c.ball(h+V((s*.108, -.243, .012)), (.018, .012, .024), 'amber', B)
            for i, (x, y, z, l) in enumerate(((.07, .02, .19, .20), (.14, .04, .15, .24), (.20, .06, .09, .20))): c.lock([h+V((s*x, y, z)), h+V((s*(x+.05), y+.06, z+l*.5)), h+V((s*(x+.13), y+.16, z+l))], .06, .025, 'brown' if i % 2 else 'mask', B, n=9)
        c.lock([h+V((0, 0, .20)), h+V((0, .05, .34)), h+V((0, .15, .44))], .06, .03, 'accent', B, n=9)
        c.tube([h+V((0, -.19, .02)), h+V((0, -.30, -.05)), h+V((0, -.295, -.155))], [.050, .042, .004], None, 'amber', B, segs=12, n=9)
        c.tube([(-.12, -.10, .74), (-.30, -.16, .66), (-.40, -.24, .74)], [.03, .026, .024], None, 'limb', B, segs=8, n=8); o = V((-.42, -.25, .93))
        c.ball(o, (.085, .085, .13), 'limb', B); c.ball(o+V((0, -.02, .15)), (.075, .075, .07), 'mask', B); c.tube([o+V((0, -.08, .15)), o+V((0, -.135, .11))], [.022, .003], None, 'mask', B, segs=8)
        for s in (-1, 1): c.ball(o+V((s*.032, -.08, .165)), (.016, .014, .024), 'amber', B); c.lock([o+V((s*.06, .02, .08)), o+V((s*.13, .06, -.04)), o+V((s*.08, .12, -.24))], .06, .02, 'limb', B, up=(s, 0, 0))
        c.tube([(.12, -.10, .72), (.28, -.16, .60), (.37, -.24, .56)], [.03, .026, .024], None, 'limb', B, segs=8, n=8); g = V((.38, -.25, .56))
        c.tube([g+V((0, .16, .52)), g+V((0, -.02, .36)), g+V((0, -.06, 0)), g+V((0, -.02, -.32)), g+V((0, .16, -.44))], [.006, .022, .026, .022, .006], None, 'bow', B, segs=8, n=20); c.tube([g+V((0, .16, .52)), g+V((0, .16, -.44))], [.004]*2, None, 'accent', B, segs=5)
        c.lock([(0, -.18, .80), (.10, -.24, .62), (.20, -.20, .42)], .06, .015, 'accent', B); c.tube([(0, 0, .83), (0, 0, .87)], [.15, .13], None, 'accent', B, segs=24, cap=False, solid=.03)
    else:   # 성벽 투구: 뿔 대신 성벽 이빨
        c.lathe([(.12, -.24), (.21, -.20), (.27, -.05), (.275, .10), (.26, .20), (.20, .21), (0, .20)], h, 'mask', B, seg=36, sub=1)
        for i in range(7): a = math.radians(-90+(i-3)*38); c.box(h+V((.225*math.cos(a), .225*math.sin(a), .25)), (.095, .075, .16), 'mask', B, rot=R3(z=math.degrees(a)+90), bevel=.012)
        for s in (-1, 1): c.ball(h+V((s*.105, -.235, -.02)), (.066, .05, .055), 'dark', B, rot=R3(y=s*24, z=s*22))
        c.tube([h+V((0, -.27, .12)), h+V((0, -.28, -.02)), h+V((0, -.25, -.20))], [.012, .016, .008], None, 'cloak', B, segs=8)
        o = V((.33, -.33, .56)); W = .27; H = .46; arch = [(-W, -H*.7), (0, -H), (W, -H*.7), (W, H*.55)]+[(W*math.cos(a), H*.55+.2*math.sin(a)) for a in np.linspace(.25, math.pi-.25, 9)]+[(-W, H*.55)]
        c.plate(arch, .05, 'steel', B, M=Matrix.Translation(o), bulge=.05); c.plate([(x*.82, z*.84) for x, z in arch], .05, 'cloak2', B, M=Matrix.Translation(o+V((0, -.02, 0))), bulge=.05)
        c.plate([(0, .20), (.05, .05), (.15, 0), (.05, -.05), (0, -.28), (-.05, -.05), (-.15, 0), (-.05, .05)], .04, 'mask', B, M=Matrix.Translation(o+V((0, -.085, .02))), bulge=.03)
        c.tube([(-.16, -.10, .72), (-.34, -.14, .60), (-.42, -.22, .52)], [.04, .034, .03], None, 'limb', B, segs=8, n=8); g = V((-.43, -.24, .50)); c.tube([g+V((-.05, .02, .22)), g+V((.06, -.10, -.36))], [.016]*2, None, 'wood', B, segs=8); c.box(g+V((.07, -.11, -.40)), (.17, .17, .22), 'steel', B, rot=R3(x=16, y=-14), bevel=.02)
    return c, {}

def hero_pads(c, name):
    """워크래프트풍: 큰 어깨 장식"""
    if name == 'Falconer':
        for i, (x, r, m) in enumerate(((.17, .115, 'leather2'), (.215, .105, 'leather'), (.26, .09, 'leather2'))): c.ball((x, 0, 1.19-.018*i), (r*.8, r*1.05, r), m, ['Shoulder.L', 'UpperArm.L'], seg=24, ring=16, fn=lambda v: V((v.x, v.y, max(v.z, -.02))), mirror=True)
        for i in range(5): c.lock([(.15+.03*i, .02*(i-2), 1.28-.012*i), (.18+.035*i, .025*(i-2), 1.36-.02*i), (.24+.04*i, .03*(i-2), 1.40-.03*i)], .032, .018, 'fur' if i % 2 else 'red', 'Shoulder.L', mirror=True)
        c.torus((.165, 0, 1.19), .118, .014, 'gold', 'Shoulder.L', rot=R3(y=70), mirror=True)
    else:
        for i in range(3): c.box((.19+.05*i, 0, 1.31-.022*i), (.045, .06, .08), 'steel', 'Shoulder.L', rot=R3(y=18*i), bevel=.01, mirror=True)

def poses(style, name):
    I = chars.IDLE[name]; K = anims.K[name]
    if style in ('anime', 'ink') and name == 'Falconer': r = anims.merge(I, K['Attack'][1][2][2:]); r[0].update(Head=(0, 0, -14), Cape1=(-26, 0, 0), Cape2=(-30, 0, 0)); return r
    if style == 'comic' and name == 'Falconer': r = anims.merge(I, K['Skill'][1][2][2:]); r[0].update(Cape1=(-40, 0, 10), Cape2=(-34, 0, 0)); return r
    if style in ('comic', 'ink', 'hero') and name == 'Bulwark':
        r = [dict(x) for x in I]; r[0].update({'UpperArm.R': (-112, -50, 0), 'LowerArm.R': (0, 0, 70), 'UpperArm.L': (-14, 44, 0), 'LowerArm.L': (0, 0, -40), 'Cape1': (-30, 0, 0), 'Cape2': (-26, 0, 0), **anims.LEAN(8, 10), **anims.lunge(.55)}); r[1]['Hips'] = (0, 0, -.06); r[2]['Weapon'] = (-60, 0, 0); return r
    if style == 'hero': r = [dict(x) for x in I]; r[0].update({'UpperArm.L': (6, 48, 0), 'UpperArm.R': (4, -46, 0), **chars.LG(5, 16)}); return r
    return I

# ---------- 저장 ----------
def passes(path, loc, tgt, lens, res, sun):
    import OpenEXR
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; s.render.film_transparent = True
    if not s.world: s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    if 'sun' not in bpy.data.objects: l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3; l.angle = .01; o = bpy.data.objects.new('sun', l); s.collection.objects.link(o)
    bpy.data.objects['sun'].rotation_euler = V(sun).to_track_quat('-Z', 'Y').to_euler(); vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_z = vl.use_pass_diffuse_direct = vl.use_pass_diffuse_color = True
    for ob in s.objects:
        if ob.type == 'MESH':
            for m in ob.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0
    s.render.resolution_x, s.render.resolution_y = res; f = s.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE'; f.color_depth = '32'; t = path+'.exr'; shot(t, loc, tgt, lens)
    ch = {k: v for q in OpenEXR.File(t, separate_channels=True).parts for k, v in q.channels.items()}; os.remove(t); g = lambda n: next(np.array(v.pixels, np.float32) for k, v in ch.items() if k.endswith(n))
    view = (V(loc)-V(tgt)).normalized(); up = V((0, 0, 1)); rt = up.cross(view).normalized(); u2 = view.cross(rt); n = np.stack([g('Normal.'+a) for a in 'XYZ'], -1)
    cam = np.stack([n @ np.array(rt), n @ np.array(u2), n @ np.array(view)], -1)   # 카메라 기준 방향: 오른쪽, 위, 앞
    z = g('Depth.Z'); np.savez(path+'.npz', col=np.clip(np.stack([g('Diffuse Color.'+a) for a in 'RGB'], -1), 0, 1).astype(np.float16), lit=g('Diffuse Direct.G').astype(np.float16), n=cam.astype(np.float16), z=np.minimum(z, 99).astype(np.float32))

def main(style, name, out):
    three = style in ('hero', 'bean')   # 3D 빛 그대로 쓰는 안
    if name == 'Monster': c, k = monster(style)
    elif style == 'bean': c, k = bean(name)
    elif style == 'hollow': c, k = hollow(name)
    else:
        kit.Char.face = face_for(style)
        c, k = chars.BUILD[name]()
        if style == 'hero': hero_pads(c, name)
        T = SC[style]; base = kit.Char
        old = styles.S.get('X'); st = dict(leg=1, torso=1, arm=1, thick=1, body=(1, 1), hand=1, foot=T['Foot'][0], weapon=1, head=U(1)); styles.reshape(c, st, lambda b: V(U(dict(hero=.95, comic=.86, anime=.80, ink=.84, pen=.84, pixel=.74)[style])) if b == 'Shield' else V(T.get(b, ((T['Hips'][0], T['Hips'][1], (T['Hips'][2]+T['UpperLeg'][2])/2) if b.startswith(('Cape', 'Coat')) else T['other']))) if b != 'Root' else V((1, 1, 1)))
    c.palette.update(PAL.get(style, {}).get(name, {}))
    if style == 'bean' and name == 'Monster': c.palette.update(fur='#a46bff', belly='#e7d4ff', horn='#ffe27a', claw='#ffe27a', eye='#ffffff')
    if style == 'hollow' and name == 'Monster': c.palette.update(fur='#222a40', belly='#37456a', horn='#e6ebf4', claw='#e6ebf4', white='#ffb347', fang='#e6ebf4')
    arm, ob, img = finalize(c, **k)
    if name != 'Monster' and style not in ('bean', 'hollow'):
        pose(arm, *poses(style, name)); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); co = np.array([tuple(v.co) for v in ev.data.vertices]); ft = {ob.vertex_groups[b].index for b in ('Foot.L', 'Foot.R')}
        arm.location.z -= min(co[v.index, 2] for v in ob.data.vertices if any(g.group in ft and g.weight > .5 for g in v.groups))
    else: co = np.array([tuple(v.co) for v in ob.data.vertices])
    H = np.percentile(co[:, 2], 99.7)-co[:, 2].min()
    yaw = {'Falconer': 24, 'Bulwark': 26, 'Monster': 16}[name]
    if style in ('anime', 'ink') and name == 'Falconer': yaw = 44
    if style in ('comic',) and name == 'Falconer': yaw = 34
    for v in ('big', 'game'):
        arm.rotation_euler.z = math.radians(yaw if v == 'big' else {'Falconer': 60, 'Bulwark': 50, 'Monster': -60}[name]); a = math.radians(50)
        # big: 화면 높이가 약 2.9m, game: 약 3.2m
        loc, tgt, lens = ((0, -9, 1.5), (0, 0, 1.0), 108) if v == 'big' else ((0, -14*math.cos(a), 14*math.sin(a)+.7), (0, 0, .7), 150)
        if three:
            if v == 'big':
                studio(res=(900, 900), samples=64, floor=False, transparent=True); s = bpy.context.scene; s.render.image_settings.color_mode = 'RGBA'
                for o in s.objects:
                    if o.type == 'LIGHT': o.data.energy *= 1.5
                if style == 'hero': styles.painted(ob)
                else:
                    for m in ob.data.materials: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .32; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Scale'].default_value = .06; b.inputs['Coat Weight'].default_value = .4
                    s.world.node_tree.nodes['Background'].inputs[1].default_value = .55
            else: bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = 260
            shot(f'{out}/{style}_{name}_{v}.png', loc, tgt, lens)
        else: passes(f'{out}/{style}_{name}_{v}', loc, tgt, lens, (1800, 1800) if v == 'big' else (520, 520), {'comic': (.62, .95, -.55), 'hollow': (.3, .7, -.9)}.get(style, (.45, .95, -.75)))
    print('OK', style, name, round(H, 2))
if __name__ == '__main__': main(*sys.argv[1:4])
