"""스킬 아이콘 36개. 물체는 Blender로, 빛과 배경은 numpy로 그려 합침. 사용법: icons.py 이름 출력폴더"""
import sys, os; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import chars
from kit import *
from PIL import Image, ImageFilter, ImageDraw
S = 512
yy, xx = np.mgrid[0:S, 0:S]; X = (xx+.5)/S*2-1; Y = 1-(yy+.5)/S*2
col = lambda h: np.array(hexrgb(h), np.float32)
def blur(a, r):
    if a.ndim == 2: return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1)*255)).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
    return np.stack([blur(a[..., i], r) for i in range(a.shape[-1])], -1)
class Lay:
    """더하기로 합치는 빛 레이어"""
    def __init__(s): s.a = np.zeros((S, S, 3), np.float32)
    def put(s, m, c, k=1): c = col(c) if isinstance(c, str) else c; s.a += (m*k)[..., None]*c**2.1*1.25; return s
    def poly(s, pts, c, k=1, soft=1.0, glow=10, gk=.8):
        im = Image.new('L', (S*2, S*2)); ImageDraw.Draw(im).polygon([((x+1)*S, (1-y)*S) for x, y in pts], fill=255); m = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32)/255
        if soft > 1: m = blur(m, soft)
        s.put(m, c, k); return s.put(blur(m, glow), c, k*gk) if glow else s
    def streak(s, p0, p1, w, c, k=1, core=True):
        """p0에서 사라지고 p1에서 굵은 꼬리"""
        p0, p1 = np.array(p0), np.array(p1); d = p1-p0; n = np.array([-d[1], d[0]])/np.hypot(*d)*w
        s.poly([p0, p1+n, p1+d/np.hypot(*d)*w, p1-n], c, k*.8, 2, 14)
        return s.poly([p0+d*.25, p1+n*.4, p1-n*.4], '#ffffff', k*.7, 1.5, 0) if core else s
    def arc(s, c0, r, a0, a1, w, c, k=1, sq=1.0, core=True, rot=0):
        """끝으로 갈수록 두꺼워지는 베기 자국"""
        t = np.linspace(0, 1, 60); a = np.radians(a0+(a1-a0)*t); th = w*np.sin(np.pi*np.clip(t*.93+.02, 0, 1))**.8*(.35+.65*t); R_ = math.radians(rot)
        def P(rr): x, y = rr*np.cos(a), rr*np.sin(a)*sq; return list(zip(c0[0]+x*math.cos(R_)-y*math.sin(R_), c0[1]+x*math.sin(R_)+y*math.cos(R_)))
        s.poly(P(r+th)+P(r-th*.5)[::-1], c, k*.85, 1.5, 14)
        return s.poly(P(r+th*.75)+P(r+th*.1)[::-1], '#ffffff', k*.65, 1.5, 0) if core else s
    def ring(s, c0, r, w, c, k=1, sq=1.0):
        d = np.hypot(X-c0[0], (Y-c0[1])/sq); return s.put(np.exp(-((d-r)/w)**2), c, k).put(np.exp(-((d-r)/(w*3.5))**2), c, k*.35)
    def rays(s, c0, n, c, k=.5, r0=.15, r1=1.2, sharp=6, seed=0, tw=0):
        a = np.arctan2(Y-c0[1], X-c0[0]); d = np.hypot(X-c0[0], Y-c0[1]); rg = np.random.RandomState(seed); m = np.zeros_like(X); L = rg.uniform(.6, 1, n)
        for i in range(n): m = np.maximum(m, np.maximum(0, np.cos(a-2*np.pi*i/n-tw))**(sharp*n)*np.clip(1-d/(r1*L[i]), 0, 1))
        return s.put(m*np.clip(d/r0, 0, 1), c, k)
    def star(s, c0, n, r0, r1, c, k=1, seed=0, rot=0, glow=16):
        rg = np.random.RandomState(seed); P = []
        for i in range(n*2): r = (r1*rg.uniform(.72, 1) if i % 2 == 0 else r0*rg.uniform(.85, 1.1)); a = math.pi*i/n+math.radians(rot); P.append((c0[0]+r*math.cos(a), c0[1]+r*math.sin(a)))
        return s.poly(P, c, k, 1.2, glow)
    def spark(s, n, c, seed=0, c0=(0, 0), r=(.3, .95), sz=(.008, .022), k=1.0):
        rg = np.random.RandomState(seed)
        for i in range(n):
            a = rg.uniform(0, 6.28); q = rg.uniform(*r); x, y = c0[0]+q*math.cos(a), c0[1]+q*math.sin(a); z = rg.uniform(*sz); d = np.hypot(X-x, Y-y); s.put(np.exp(-(d/z)**2), '#ffffff', k).put(np.exp(-(d/(z*3))**2), c, k*.6)
        return s
    def glow(s, c0, r, c, k=1, sq=1): return s.put(np.exp(-(np.hypot(X-c0[0], (Y-c0[1])/sq)/r)**2), c, k)
    def cloud(s, c0, r, c, k=1, seed=0, n=14, sq=.7):
        rg = np.random.RandomState(seed); m = np.zeros_like(X)
        for i in range(n): a = rg.uniform(0, 6.28); q = r*rg.uniform(.1, .8); z = r*rg.uniform(.28, .5); m = np.maximum(m, np.clip(1.25-np.hypot(X-c0[0]-q*math.cos(a), Y-c0[1]-q*math.sin(a)*sq)/z, 0, 1)*(rg.uniform(.65, 1)))
        return s.put(blur(m, 4), c, k)
    def flame(s, c0, h, w, k=1, seed=0, cs=('#ff4a12', '#ff9a1e', '#fff0a0')):
        rg = np.random.RandomState(seed); 
        for j, (c, z) in enumerate(zip(cs, (1, .72, .42))):
            for i in range(7):
                x0 = c0[0]+w*(i/6-.5)*1.5*z; H = h*z*(1-.8*abs(i/6-.5))*rg.uniform(.7, 1.1); q = w*.26*z; b = rg.uniform(-.08, .08); s.poly([(x0-q, c0[1]), (x0-q*.9, c0[1]+H*.3), (x0+b*.3, c0[1]+H*.62), (x0+b, c0[1]+H), (x0+q*.75, c0[1]+H*.45), (x0+q, c0[1])], c, k*.30, 3, 12, .5)
        return s
    def zig(s, pts, w, c, k=1):
        for a, b in zip(pts, pts[1:]): a, b = np.array(a), np.array(b); d = b-a; n = np.array([-d[1], d[0]])/np.hypot(*d)*w; s.poly([a+n, b+n, b-n, a-n], c, k, 1.2, 9, .7)
        return s
def background(c0, c1, c2, seed):
    d = np.hypot(X*.95, Y-.08); t = np.clip(d/1.25, 0, 1)[..., None]; a = np.where(t < .45, col(c0)+(col(c1)-col(c0))*(t/.45), col(c1)+(col(c2)-col(c1))*((t-.45)/.55)).astype(np.float32)
    n = np.asarray(Image.fromarray(np.uint8(np.random.RandomState(seed).rand(9, 9)*255)).resize((S, S), Image.BICUBIC), np.float32)/255
    return a*(.86+.28*n[..., None])
def compose(path, bg, back, subj, front, rim, seed=0):
    a = background(*bg, seed); a = 1-(1-np.clip(a, 0, 1))*np.exp(-np.maximum(back.a, 0)*1.1)
    if subj is not None:
        al = subj[..., 3:]; sh = np.roll(blur(al[..., 0], 12), (12, 5), (0, 1))[..., None]; a = a*(1-.55*sh); hl = blur(al[..., 0], 5)[..., None]; a = a+(hl*(1-al))*col(rim)*.55; dk = blur(al[..., 0], 1.6)[..., None]; a = a*(1-.55*dk*(1-al))
        a = a*(1-al)+subj[..., :3]*al
    a = 1-(1-np.clip(a, 0, 1))*np.exp(-np.maximum(front.a, 0)*1.1)
    # 테두리
    e = np.maximum(abs(X), abs(Y)); q = np.clip(e-.80, 0, 1); rr = np.hypot(np.maximum(abs(X)-.80, 0), np.maximum(abs(Y)-.80, 0)); A = np.clip((.196-rr)*S/2, 0, 1)
    a = a*(1-.38*np.clip((np.maximum(rr, e-.8)-.0)/.19, 0, 1)[..., None]**1.5); b = np.clip(1-abs(rr-.168)/.022, 0, 1)*(np.maximum(abs(X), abs(Y)) > .8); b = np.clip(b*3, 0, 1)
    lin = (col(rim)*.75+.22)*(.72+.42*np.clip(Y*.5+.5, 0, 1))[..., None]; a = a*(1-b[..., None])+lin*b[..., None]; o = np.clip((rr-.182)*S/3, 0, 1)[..., None]; a = a*(1-o*.85)
    Image.fromarray(np.uint8(np.clip(np.concatenate([a, A[..., None]], -1), 0, 1)*255), 'RGBA').save(path, optimize=False)

# ---------- 물체 ----------
SRC = {}
def grab(n, bones=None, mats=None, fn=None):
    if n not in SRC: SRC[n] = chars.BUILD[n]()
    c, _ = SRC[n]; return [dict(p, v=[v.copy() for v in p['v']]) for p in c.parts if (bones is None or (p['bone'] if isinstance(p['bone'], str) else p['bone'][-1]) in bones) and (mats is None or p['mat'] in mats) and (fn is None or fn(p))]
def turn(ps, rot, pivot): M = R(*rot); p0 = V(pivot); [p.__setitem__('v', [p0+M @ (v-p0) for v in p['v']]) for p in ps]; return ps
R = chars.R3
def fit(ps, rot=(0, 0, 0), size=1.5, at=(0, 0), z=0):
    """회전한 뒤 긴 변을 size로 맞춰 at에 놓기"""
    M = R(*rot); P = [M @ v for p in ps for v in p['v']]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; k = size/max(hi[0]-lo[0], hi[2]-lo[2]); C = V([(a+b)/2 for a, b in zip(lo, hi)])
    out = []
    for p in ps: q = dict(p); q['v'] = [(M @ v-C)*k+V((at[0], z, at[1])) for v in p['v']]; h = [v.z for v in q['v']]; q['lo'], q['hi'] = min(h), max(h); out.append(q)
    return out
def new(pal, fn):
    c = Char.__new__(Char); c.name = 't'; c.palette = pal; c.parts = []; fn(c); return c.parts
XP = dict(fire='#ff7a26', ice='#5fd0ff', acid='#8fe33c', pink='#e85fc0', heart='#ff5f7e', leaf='#6fe08a', note='#ffd45e', noteb='#b064ff', rock='#8b7f86', smoke='#cfc6dc', smoke2='#a89cc0', soot='#5b3450', soot2='#7d3a3c', crystal='#bfeeff', aglow='#fff2b0')
def arrow(c, head='steel'):
    c.tube([(0, 0, -.8), (0, 0, .72)], [.022, .022], None, 'wood', 'B', segs=10); c.lathe([(.0, -.02), (.05, .0), (.09, -.05), (.05, .12), (0, .33)], (0, 0, .70), head, 'B', seg=4); c.torus((0, 0, .66), .03, .016, 'gold', 'B', seg=12, rs=6)
    for a in (0, 60, 120): c.plate([(-.11, -.86), (0, -.80), (.11, -.86), (.11, -.60), (0, -.44), (-.11, -.60)], .012, 'red', 'B', M=R(z=a).to_4x4(), bevel=0)
def note(c, m='note', two=False, broken=False):
    if two:
        for x, z in ((-.26, -.36), (.26, -.28)): c.ball((x-.09, 0, z), (.16, .08, .115), m, 'B', rot=R(y=-22), seg=20, ring=12); c.tube([(x+.05, 0, z+.02), (x+.05, 0, z+.72)], [.026, .026], None, m, 'B', segs=10)
        c.tube([(-.225, 0, .33), (.325, 0, .41)], [.07, .07], [.035, .035], m, 'B', segs=8, up=(0, 1, 0), sq=.5)
    else:
        c.ball((-.09, 0, -.36), (.17, .08, .12), m, 'B', rot=R(y=-22), seg=20, ring=12); c.tube([(.06, 0, -.34), (.06, 0, .46)], [.028, .028], None, m, 'B', segs=10); c.tube([(.06, 0, .45), (.13, 0, .28), (.27, 0, .16), (.24, 0, -.06)], [.055, .06, .05, .006], [.03, .03, .025, .006], m, 'B', segs=8, n=10, up=(0, 1, 0))
def heart(c, m='heart'):
    P = [(.0, .0)]; P = [(16*math.sin(t)**3/17, (13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17) for t in np.linspace(0, 2*math.pi, 40, endpoint=False)]; c.plate(P, .22, m, 'B', bulge=.22, bevel=.05); c.parts[-1]['sharp'] = 180
def smoke(c, pts, m='smoke'):
    for i, (x, y, z, r) in enumerate(pts): c.ball((x, y, z), r, m if i % 3 else m+'2', 'B', seg=20, ring=14)
def shards(c, n, r0, r1, m, seed, l=(.12, .3)):
    g = np.random.RandomState(seed)
    for i in range(n): a = 2*math.pi*(i+g.uniform(-.2, .2))/n; r = g.uniform(r0, r1); L = g.uniform(*l); d = V((math.cos(a), g.uniform(-.3, .1), math.sin(a))); c.lathe([(0, -L*.4), (L*.28, 0), (0, L)], d*r, m, 'B', rot=d.to_track_quat('Z', 'Y').to_matrix(), seg=6)
def chainp(c, pts, r=.07, m='iron', n=14):
    P = spline(pts, n)
    for i, p in enumerate(P):
        d = (P[min(i+1, n-1)]-P[max(i-1, 0)]).normalized(); Q = d.to_track_quat('X', 'Z').to_matrix(); c.torus(p, r, r*.30, m, 'B', rot=Q @ R(x=90*(i % 2)+45), seg=16, rs=8, sx=1.35)
falc = lambda: grab('Falconer', ('Falcon', 'FalconHead', 'FalconWing.L', 'FalconWing.R'))
def falcfly(w=100, tail=0):
    ps = falc(); o = (-.52, 0, 1.40); turn([p for p in ps if p['bone'] == 'FalconWing.L'], (0, -w, 0), (-.47, 0, 1.42)); turn([p for p in ps if p['bone'] == 'FalconWing.R'], (0, w, 0), (-.57, 0, 1.42))
    for p in ps:
        if 'Wing' in p['bone']: c = V((-.52, 0, 1.42)); p['v'] = [V((c.x+(v.x-c.x)*1.45, v.y, c.z+(v.z-c.z)*1.2)) for v in p['v']]
    return ps
bow = lambda: grab('Falconer', ('Bow',)); rapier = lambda: [p.__setitem__('v', [V((-.675+(v.x+.675)*1.7, v.y, 1.115+(v.z-1.115)*1.7)) for v in p['v']]) or p for p in grab('Swiftblade', ('Weapon',))]; shield = lambda: grab('Bulwark', ('Shield',)); hammer = lambda: grab('Bulwark', ('Weapon',)); harp = lambda: grab('Bard', ('Bow',))
flail = lambda: grab('Gladiator', ('Ball',)); helmB = lambda: grab('Bulwark', ('Head',)); headG = lambda: grab('Gladiator', ('Head',))
def boot(n, m=('boot', 'sole', 'leather2', 'leather', 'gold')): return grab(n, None, m, lambda p: isinstance(p['bone'], (str, list)) and ('LowerLeg.L' in str(p['bone']) or 'Foot.L' in str(p['bone'])))
def fl(liq, kind=0): return new({**SRC_PAL['Alchemist'], **XP}, lambda c: chars.flask(c, (0, 0, 0), .5, liq, 'B', kind=kind, neck_=1.0))
SRC_PAL = {n: None for n in chars.BUILD}
BG = dict(Falconer=('#6fbf7c', '#2c6b52', '#0e2a2a'), Swiftblade=('#e2706a', '#8d2338', '#2b0d1e'), Alchemist=('#a77be0', '#51308f', '#1a1038'), Bulwark=('#6fa8e6', '#28528f', '#0c1c3a'), Gladiator=('#f0a04e', '#9c4420', '#30110f'), Bard=('#5fd0c4', '#1d7480', '#101f42'))
RIM = dict(Falconer='#ffe08a', Swiftblade='#ffd08a', Alchemist='#f0c0ff', Bulwark='#bfe4ff', Gladiator='#ffd27a', Bard='#ffe49a')
def I_Falconer():
    P = {**SRC_PAL['Falconer'], **XP}; ar = lambda: new(P, arrow); L = Lay
    yield 'P', fit(falc(), (0, 0, -32), 3.6, (.16, -.98)), L().rays((-.1, .25), 14, '#ffe08a', .7), L().star((-.04, .55), 4, .025, .34, '#ffd23c', 1.1, glow=14).ring((-.04, .55), .17, .012, '#ffe9a0', .8)
    yield 'Q', fit(ar(), (0, 52, 0), 1.62, (.05, .04)), L().streak((-1, -.86), (.62, .46), .17, '#8affb0', .9).ring((.28, .22), .30, .02, '#d8ffe0', .6), L().streak((-.9, -.62), (.2, .28), .035, '#d8ffe0', .8).streak((-.62, -.9), (.45, .02), .035, '#d8ffe0', .8).star((.70, .55), 7, .07, .30, '#fff6c0', .9)
    yield 'W', fit(falcfly(104), (22, 0, -14), 1.75, (0, .02)), L().arc((0, 0), .78, 200, 520, .10, '#a8ffc8', .5, .5), L().arc((0, -.1), .82, 190, 345, .07, '#d8ffe0', .8, .42).spark(10, '#c8ffb0', 3)
    yield 'E', fit(boot('Falconer'), (0, 14, 62), 1.25, (.16, .02)), L().streak((.95, -.62), (-.55, -.50), .16, '#8affb0', .8).streak((.98, .1), (-.3, .2), .08, '#8affb0', .6), L().poly([(-.42, .30), (-.72, .02), (-.42, -.26), (-.42, -.10), (-.56, .02), (-.42, .14)], '#e8ffd0', 1).poly([(-.16, .30), (-.46, .02), (-.16, -.26), (-.16, -.10), (-.30, .02), (-.16, .14)], '#e8ffd0', .55).cloud((.42, -.72), .28, '#dff5e0', .6, 2)
    yield 'R', fit(bow(), (0, 0, 90), 1.75, (.18, 0))+fit(ar(), (0, 90, 0), 1.55, (.06, 0), -.2), L().rays((.55, 0), 16, '#fff0a0', .8, seed=2).glow((.5, 0), .5, '#ffd45e', .8), L().star((.80, 0), 8, .10, .42, '#fff3a8', 1.1, 2).streak((-.8, 0), (.7, 0), .05, '#fff0b0', .5)
    yield 'T', fit(falcfly(70), (62, 0, 20), 1.0, (-.10, .24), -.4)+fit(falcfly(80), (62, 0, 20), .68, (.52, .48))+fit(falcfly(80), (62, 0, 20), .66, (-.60, .56))+fit(falcfly(60), (62, 0, 20), .6, (.42, -.14)), L().rays((.1, 1.1), 18, '#ffe9a0', .9, r1=2.4, seed=5), L().ring((0, -.70), .58, .03, '#ffe08a', .9, .26).glow((0, -.7), .4, '#ffc84a', .5, .3).streak((.0, .1), (-.12, -.6), .03, '#ffffff', .4).streak((.5, .2), (.38, -.62), .03, '#ffffff', .4)
def I_Swiftblade():
    L = Lay; r = rapier
    yield 'P', fit(r(), (0, 0, 90), 1.2, (-.36, -.36)) if 0 else fit(r(), (-48, 0, 90), 1.35, (-.32, -.38)), L().rays((.18, .18), 12, '#ffb0a0', .5), L().ring((.22, .22), .42, .022, '#ffe6c0', 1).ring((.22, .22), .24, .014, '#ffd08a', .8).zig([(.22, .74), (.22, .52)], .02, '#fff0d0').zig([(.22, -.08), (.22, -.30)], .02, '#fff0d0').zig([(.74, .22), (.52, .22)], .02, '#fff0d0').star((.22, .22), 4, .05, .22, '#ffe08a', 1.2)
    yield 'Q', fit(r(), (-42, 0, 90), 1.75, (-.02, -.02)), L().streak((-.95, -.9), (.72, .64), .20, '#ff8a70', .9), L().star((.70, .62), 6, .06, .32, '#fff0c8', 1.1).streak((-.6, -.2), (.35, .62), .025, '#ffe0d0', .8).streak((-.2, -.62), (.66, .22), .025, '#ffe0d0', .8)
    yield 'W', fit(r(), (-8, 0, 90), 1.55, (.10, .05)), L().streak((-1.1, .02), (.85, .16), .30, '#ff6a5a', .8).streak((-1, .5), (.3, .52), .05, '#ffd0b0', .7).streak((-1, -.42), (.4, -.34), .05, '#ffd0b0', .7), L().streak((-.95, .25), (.5, .30), .03, '#ffffff', .6).streak((-.95, -.16), (.5, -.08), .03, '#ffffff', .6).arc((.35, .1), .55, -62, 62, .07, '#ffe0b8', .9)
    yield 'E', fit(r(), (-52, 0, 90), 1.7, (.0, -.06), -.2)+fit(r(), (-52, 0, -90), 1.7, (.0, -.06), .1), L().arc((0, .0), .72, 20, 160, .14, '#ffb080', .7).rays((0, .12), 12, '#ffe0a0', .7), L().star((0, .13), 9, .09, .40, '#fff2c0', 1.2, 4).spark(12, '#ffc060', 6, (0, .1), (.2, .7))
    yield 'R', sum([fit(r(), (a, 0, 90), 1.5, (-.02, y), z) for a, y, z in ((-34, .26, .3), (-12, .0, 0), (12, -.27, -.3))], []), L().streak((-1, -.42), (.8, .62), .13, '#ff7a66', .7).streak((-1, 0), (.9, .16), .13, '#ff7a66', .7).streak((-1, .3), (.8, -.45), .13, '#ff7a66', .7), L().star((.72, .60), 5, .04, .2, '#fff0c8', 1).star((.78, .14), 5, .05, .26, '#fff0c8', 1, 1).star((.70, -.46), 5, .04, .2, '#fff0c8', 1, 2)
    yield 'T', fit(r(), (90, 0, 90), 1.75, (0, .04)), L().rays((0, -.55), 18, '#ff9a7a', 1, r1=1.7, seed=3).glow((0, -.5), .6, '#ff3a3a', .8), L().arc((-.1, 1.1), 1.6, 228, 318, .10, '#ff5a50', .9).arc((.1, 1.1), 1.6, 312, 222, .10, '#ff5a50', .9).star((0, -.62), 10, .12, .46, '#ffe8b8', 1.1, 7)
def I_Alchemist():
    L = Lay; P = {**SRC_PAL['Alchemist'], **XP}
    yield 'P', fit(fl('fire'), (0, 26, 0), .92, (-.34, -.06))+fit(fl('ice'), (0, -26, 0), .92, (.34, -.06)), L().rays((0, .25), 16, '#ffd0f0', .8).glow((0, .2), .5, '#ff80e0', .7), L().star((0, .20), 9, .10, .40, '#fff4c0', 1.2, 1).arc((0, .1), .74, 200, 350, .07, '#ff9a40', .8).arc((0, .1), .74, 20, 170, .07, '#7ad8ff', .8).spark(12, '#ffb0ff', 2, (0, .2))
    yield 'Q', fit(fl('fire'), (0, -18, 0), 1.15, (.06, -.10)), L().flame((0, -.72), 1.6, 1.25, 1, 2).glow((0, -.2), .8, '#ff7a20', .5), L().flame((-.02, -.86), .62, 1.35, .9, 5).spark(16, '#ffb040', 4, (0, .2), (.4, .9))
    yield 'W', fit(fl('ice'), (0, 16, 0), 1.05, (-.04, .02))+fit(new(P, lambda c: shards(c, 9, .62, .72, 'crystal', 3)), (0, 0, 0), 1.6, (0, -.02), .3), L().glow((0, 0), .8, '#7ad8ff', .7).rays((0, 0), 6, '#d8f6ff', .8, sharp=10), L().spark(16, '#a8ecff', 8, (0, 0), (.3, .9)).cloud((-.1, -.78), .4, '#c8f0ff', .6, 4, sq=.3)
    yield 'E', fit(new(P, lambda c: smoke(c, [(-.5, .1, -.35, .3), (0, 0, -.45, .36), (.5, .1, -.35, .3), (-.25, .3, -.05, .3), (.3, .3, -.05, .28), (-.68, .2, -.55, .2), (.72, .2, -.55, .2)])), (0, 0, 0), 1.7, (0, -.42), .3)+fit(boot('Alchemist'), (0, -24, 62), .95, (.10, .22), -.6), L().arc((-.1, -.4), .95, 170, 60, .10, '#e0b8ff', .8), L().arc((-.15, -.35), .72, 165, 80, .04, '#ffffff', .6).cloud((-.1, -.72), .5, '#e8dcff', .35, 6, sq=.4)
    yield 'R', fit(fl('acid', 1), (0, 128, 0), .95, (-.24, .36)), L().glow((0, -.5), .8, '#8fe33c', .7, .5), L().poly([(.95*math.cos(t)*(.78+.07*math.sin(5*t)), -.56+.27*math.sin(t)*(1+.10*math.sin(4*t))) for t in np.linspace(0, 6.28, 60)], '#6fcf2a', .85, 1.5, 16, .5).poly([(.28, -.02), (.36, .02), (.40, -.3), (.38, -.52), (.26, -.52), (.28, -.3)], '#a8f04a', .9).ring((.1, -.52), .10, .018, '#f0ffc0', .9).ring((-.38, -.62), .07, .014, '#f0ffc0', .8).ring((.55, -.56), .055, .012, '#f0ffc0', .8).ring((-.1, -.70), .05, .012, '#f0ffc0', .8).glow((-.55, -.2), .05, '#d8ff80', .9).glow((.62, -.1), .04, '#d8ff80', .9)
    yield 'T', fit(new(P, lambda c: smoke(c, [(.62*math.cos(a), .2, .62*math.sin(a)-.05, .26+.05*math.sin(3*a)) for a in np.linspace(0, 6.28, 12)[:-1]], 'soot')), (0, 0, 0), 1.8, (0, 0), .5), L().rays((0, 0), 16, '#ffb040', 1), L().star((0, 0), 12, .42, .92, '#ff5a14', 1.6, 3).star((0, 0), 10, .28, .62, '#ffa62c', 1.5, 5, 12).star((0, 0), 9, .16, .36, '#fff6c8', 1.1, 7).spark(14, '#ffd060', 9)
def I_Bulwark():
    L = Lay; P = {**SRC_PAL['Bulwark'], **XP}
    yield 'P', fit(shield(), (0, 0, -24), 1.45, (.10, -.02)), L().glow((0, 0), .8, '#7ac8ff', .5), L().arc((.05, 0), .84, 118, 242, .08, '#bfeaff', 1).arc((.05, 0), .70, 130, 230, .03, '#ffffff', .8).star((-.66, .22), 7, .06, .24, '#fff2b0', 1).spark(6, '#ffe08a', 2, (-.6, .2), (.1, .35))
    yield 'Q', fit(shield(), (0, 20, 38), 1.45, (-.20, .0)), L().streak((-1, -.5), (.4, .1), .3, '#7ab8ff', .7).rays((.55, .1), 14, '#ffe9a0', .8), L().star((.56, .10), 9, .15, .50, '#fff0a8', 1.1, 2).star((.56, .10), 7, .07, .22, '#ffffff', .8, 3)
    yield 'W', fit(shield(), (0, 0, 0), 1.12, (-.56, -.05), .5)+fit(shield(), (0, 0, 0), 1.12, (.56, -.05), .5)+fit(shield(), (0, 0, 0), 1.35, (0, -.04), -.3), L().glow((0, .1), .9, '#7ac8ff', .7).rays((0, -.4), 14, '#bfeaff', .6), L().ring((0, -.74), .78, .03, '#bfeaff', .9, .16).cloud((-.4, -.76), .3, '#d8e8ff', .5, 1, sq=.35).cloud((.45, -.76), .3, '#d8e8ff', .5, 2, sq=.35)
    yield 'E', fit(helmB(), (0, 0, 34), 1.30, (-.22, .02)), L().glow((-.2, 0), .8, '#ff8a5a', .4), L().arc((-.1, -.06), .56, -46, 46, .06, '#ffb06a', 1).arc((-.1, -.06), .76, -44, 44, .07, '#ff8a50', 1).arc((-.1, -.06), .97, -40, 40, .08, '#ff6a40', .9)
    yield 'R', fit(hammer(), (90, 24, 40), 1.45, (.06, .16)), L().rays((-.2, -.5), 16, '#ffe0a0', .9).streak((.7, .95), (-.1, -.2), .2, '#9ad0ff', .6), L().ring((-.18, -.60), .55, .035, '#ffe9b0', .9, .28).zig([(-.18, -.6), (-.42, -.66), (-.56, -.80), (-.85, -.82)], .02, '#fff0b0').zig([(-.18, -.6), (.05, -.72), (.2, -.70), (.5, -.86)], .02, '#fff0b0').zig([(-.18, -.6), (-.2, -.78), (-.1, -.92)], .018, '#fff0b0').star((-.18, -.56), 8, .08, .30, '#fff4c0', .9, 3)
    yield 'T', fit(shield(), (0, 0, 0), 1.10, (0, -.12)), L().glow((0, -.1), .85, '#ffd87a', .6).rays((0, -.1), 20, '#ffe9a0', .8), L().ring((0, -.18), .80, .028, '#ffe9a0', 1).put(np.clip(1-abs(np.hypot(X, Y+.18)-.6)/.22, 0, 1)*.35, '#ffd070').ring((0, -.74), .62, .02, '#ffe9a0', .7, .2).star((0, .62), 4, .04, .22, '#ffffff', 1)
def I_Gladiator():
    L = Lay; P = {**SRC_PAL['Gladiator'], **XP}
    nob = lambda: [p for p in headG() if p['mat'] in ('bronze', 'gold', 'red', 'red2')]
    yield 'P', fit(nob(), (0, 0, -34), 1.35, (0, .02)), L().flame((0, -.85), 1.9, 1.5, .9, 3).glow((0, 0), .7, '#ff9a30', .5), L().flame((0, -.95), .5, 1.6, .8, 8).spark(12, '#ffc060', 3)
    yield 'Q', fit(flail(), (20, 0, 20), .92, (.32, .10)), L().arc((-.1, -.05), .66, -160, 60, .20, '#ffb050', .9), L().arc((-.1, -.05), .80, -150, 20, .05, '#fff0c0', .9).streak((-.3, .55), (.3, .52), .03, '#fff0c0', .6)
    yield 'W', fit(new(P, lambda c: chainp(c, [(-.85, 0, -.75), (-.4, 0, -.15), (.05, 0, .0), (.45, 0, .5)], .10, n=12)), (0, 0, 0), 1.45, (-.18, -.16))+fit(flail(), (0, 0, 30), .66, (.50, .46), -.2), L().streak((.95, .9), (-.5, -.5), .16, '#ff9a4a', .6), L().poly([(.80, -.62), (.40, -.62), (.40, -.22), (.52, -.34), (.74, -.10), (.88, -.24), (.66, -.48)], '#fff0c0', 1).arc((.5, .46), .46, 0, 150, .05, '#ffe0a0', .8)
    yield 'E', fit(flail(), (0, 0, 10), .82, (.0, .06)), L().streak((-.25, 1.1), (0, .1), .32, '#ff8a3a', .9).rays((0, -.55), 14, '#ffd080', .8), L().ring((0, -.62), .72, .04, '#ffe0a0', 1, .28).ring((0, -.62), .42, .025, '#fff0d0', .8, .28).star((0, -.48), 9, .10, .36, '#fff0b0', .9, 4).cloud((-.62, -.6), .24, '#ffd8b0', .5, 2).cloud((.62, -.6), .24, '#ffd8b0', .5, 5)
    yield 'R', fit(headG(), (0, 0, 36), 1.30, (-.20, .02)), L().glow((-.1, 0), .9, '#ff5030', .6).rays((-.2, -.1), 14, '#ffb060', .5), L().arc((-.05, -.24), .54, -40, 40, .06, '#ffe08a', 1).arc((-.05, -.24), .74, -36, 40, .07, '#ffb050', 1).arc((-.05, -.24), .95, -30, 38, .08, '#ff7a3a', .9).spark(6, '#7dff9a', 3, (-.5, -.6), (.05, .3))
    yield 'T', fit(new(P, lambda c: chainp(c, [(.78*math.cos(a), .4*math.sin(a), .34*math.sin(a)) for a in np.linspace(.0, 6.283, 20)], .085, n=28)), (0, 0, 0), 1.72, (0, -.28))+fit(nob(), (0, 0, -20), .85, (0, .14), .1), L().glow((0, -.2), .8, '#ff7a30', .7).rays((0, -.2), 18, '#ffc070', .7), L().ring((0, -.42), .60, .03, '#ffb050', .8, .40).flame((-.7, -.4), .5, .24, .7, 1).flame((.7, -.4), .5, .24, .7, 2)
def I_Bard():
    L = Lay; P = {**SRC_PAL['Bard'], **XP}; nt = lambda **k: new(P, lambda c: note(c, **k))
    wave = lambda l, y, c, k=1: l.poly([(x, y+.10*math.sin(x*3.4)+.012) for x in np.linspace(-.95, .95, 40)]+[(x, y+.10*math.sin(x*3.4)-.012) for x in np.linspace(.95, -.95, 40)], c, k, 1, 6)
    bg = L(); [wave(bg, y, '#ffe9a0', .6) for y in (-.36, -.18, 0, .18, .36)]
    yield 'P', fit(nt(two=True), (0, 6, 14), 1.05, (-.16, -.02))+fit(nt(), (0, -10, -10), .62, (.52, .26)), bg.glow((0, 0), .7, '#ffd45e', .5), L().spark(14, '#ffe08a', 4)
    yield 'Q', fit(harp(), (0, 0, 64), 1.55, (-.24, .02)), L().streak((-.7, 0), (.82, .02), .16, '#7affea', .9), L().streak((-.5, 0), (.78, 0), .05, '#e8fff8', 1).poly([(.95, 0), (.62, .17), (.70, 0), (.62, -.17)], '#f0fffa', 1).ring((.42, 0), .20, .016, '#a8fff0', .8).ring((.18, 0), .28, .014, '#a8fff0', .6)
    yield 'W', fit(nt(two=True), (0, 0, 12), .72, (0, 0)), L().glow((0, 0), .8, '#7ad8ff', .6), L().ring((0, 0), .70, .024, '#c8f8ff', 1).put(np.clip(np.hypot(X, Y)/.70, 0, 1)**4*(np.hypot(X, Y) < .70)*.6, '#6ad8ff').arc((0, 0), .56, 100, 165, .05, '#ffffff', .9).spark(8, '#a8f0ff', 5, (0, 0), (.72, .9))
    jag = L(); [jag.zig([(x, y+(.13 if i % 2 else -.13)) for i, x in enumerate(np.linspace(-.95, .95, 10))], .016, '#d070ff', .8) for y in (-.42, .0, .42)]
    yield 'E', fit(nt(m='noteb', two=True), (0, -14, 12), 1.10, (0, -.02)), jag.glow((0, 0), .8, '#8a3aff', .6), L().zig([(.02, .62), (-.12, .24), (.08, .06), (-.10, -.24), (.06, -.62)], .024, '#ffd8ff', 1.1).spark(8, '#e08aff', 7)
    yield 'R', fit(new({**P}, heart), (0, 0, 0), .95, (-.06, -.04))+fit(nt(), (0, -8, 10), .55, (.60, .38), -.3), L().glow((0, 0), .85, '#6affa0', .8).rays((0, 0), 14, '#d0ffc8', .6), L().poly([(x-.06, y-.02) for x, y in ((-.07, .24), (.07, .24), (.07, .07), (.24, .07), (.24, -.07), (.07, -.07), (.07, -.24), (-.07, -.24), (-.07, -.07), (-.24, -.07), (-.24, .07), (-.07, .07))], '#ffffff', 1.2, 1, 8).arc((-.05, -.1), .78, 200, 340, .06, '#8affb0', .9).spark(10, '#a0ffb8', 6)
    yield 'T', fit(harp(), (0, 0, 78), 1.45, (.05, .02)), L().rays((0, 0), 20, '#fff0b0', 1.1, r1=1.5).glow((0, 0), .75, '#ffc84a', .8), L().ring((0, 0), .82, .02, '#fff0b0', .7).star((-.52, .52), 4, .03, .2, '#ffffff', 1).star((.62, -.46), 4, .03, .16, '#ffffff', 1).star((.58, .56), 4, .02, .12, '#ffffff', 1).spark(16, '#ffe08a', 9)
def render(ps, path):
    bpy.ops.wm.read_factory_settings(use_empty=True); used = {p['mat'] for p in ps}
    pal = {**{k: v for k, v in PAL.items() if k in used}}; c = Char.__new__(Char); c.name = 'i'; c.palette = pal; c.bones = {'B': ((0, 0, 0), (0, 0, 1), None)}; c.parts = [dict(p, bone='B') for p in ps]
    finalize(c, metal=('gold', 'steel', 'steel2', 'bronze', 'iron', 'iron2', 'note', 'trim'), glow=('fire', 'ice', 'acid', 'pink', 'string', 'gem', 'eyeglow', 'crystal', 'lens', 'noteb'))
    for m in bpy.data.materials:
        if m.name.endswith('Glow'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .75
    studio(res=(S, S), samples=20, transparent=True, floor=False); s = bpy.context.scene
    for o in s.objects:
        if o.type == 'LIGHT': o.location = o.location*1.0-V((0, 0, .9)); o.data.energy *= 1.1; o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2; cam.location = (0, -8, 0); cam.rotation_euler = (math.pi/2, 0, 0); s.render.filepath = path; bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(path).convert('RGBA'), np.float32)/255; os.remove(path); return a
n, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); only = sys.argv[3] if len(sys.argv) > 3 else 'PQWERT'
c, _ = chars.BUILD[n](); SRC[n] = (c, _); SRC_PAL[n] = c.palette; PAL = {**XP, **c.palette, 'noteb': XP['noteb']}
for k, ps, back, front in globals()['I_'+n]():
    if k in only: a = render(ps, f'/tmp/ic_{n}_{k}.png'); compose(f'{out}/{n}_{k}.png', BG[n], back, a, front, RIM[n], hash(k) % 97)
print('ICONS', n)
