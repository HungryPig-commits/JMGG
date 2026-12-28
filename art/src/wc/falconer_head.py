"""매사냥꾼 머리. 머리 중심이 원점인 좌표로 빚은 뒤 옮김"""
from sculpt import *
EYE = (.052, -.098, .012); ER = .036
def head_sdf(p):
    q = mx(p); d = ell(q, (0, .012, .055), (.128, .146, .125))                       # 두개골
    d = smin(d, ell(q, (0, -.030, -.035), (.094, .106, .115)), .06)                   # 얼굴
    d = smin(d, ell(q, (0, -.078, -.128), (.040, .036, .034)), .055)                  # 턱
    d = smin(d, cap(q, (.076, .010, -.060), (.032, -.070, -.122), .024, .022), .045)  # 턱선
    d = smin(d, ell(q, (.066, -.082, -.034), (.034, .028, .026)), .035)               # 광대
    d = smax(d, -ell(q, (.054, -.140, .010), (.042, .036, .027)), .028)               # 눈구멍
    d = smin(d, cap(q, (.018, -.128, .046), (.078, -.106, .056), .012, .010), .024)   # 눈썹뼈
    d = smin(d, U(.012, cap(q, (0, -.128, .030), (0, -.158, -.030), .0095, .0125), ell(q, (0, -.160, -.036), (.0135, .0135, .0115)), ell(q, (.0125, -.146, -.041), (.0085, .011, .0085))), .014)  # 코
    d = smax(d, -ell(q, (.0075, -.155, -.049), (.0042, .006, .004)), .004)
    d = smin(d, ell(q, (0, -.122, -.078), (.036, .022, .022)), .022)                  # 입 둘레
    up = U(.006, cap(q, (.004, -.1455, -.0715), (.028, -.130, -.0765), .0058, .0026)); lo = cap(q, (0, -.1440, -.0855), (.021, -.132, -.0825), .0072, .0032)
    d = smin(d, up, .006); d = smin(d, lo, .007); d = smax(d, -cap(q, (0, -.1530, -.0782), (.032, -.132, -.0765), .0024, .0016), .004)
    d = smin(d, ell(q, (.054, -.108, .010), (.040, .024, .030)), .012)                # 눈꺼풀 덩어리
    d = smax(d, -ell(q, (.0535, -.140, .0085), (.0315, .032, .0165), rot(y=-10)), .005)  # 눈 틈
    d = smin(d, cap(q, (0, .01, -.09), (0, .025, -.26), .050, .056), .05)             # 목
    ear = smax(ell(q, (.128, .016, .000), (.013, .026, .040), rot(z=-18, y=8)), -ell(q, (.140, .004, .004), (.010, .015, .026), rot(z=-18)), .008); return smin(d, ear, .012)
def paint_face(c):
    v = c['v']; x = np.abs(v[:, 0]); y, z = v[:, 1], v[:, 2]; b = C3(hexc(c['pal']['skin']), len(v)).copy(); fr = sst(-y, .03, .09)
    def dab(col, w): nonlocal b; b = lerp(b, hexc(col), np.clip(w*fr, 0, 1)[:, None])
    dab('#e2704e', .50*np.exp(-(((x-.070)/.030)**2+((z+.030)/.022)**2))); dab('#dd6a4c', .45*np.exp(-((x/.016)**2+((z+.034)/.016)**2)))
    lip = np.exp(-(((x)/.0285)**4+((z+.079)/.0125)**4)); dab('#b8443a', .85*lip*(y < -.115)); dab('#6a2020', .9*np.exp(-((x/.028)**6+((z+.0787)/.0020)**2))*(y < -.12))
    dab('#8a4034', .55*np.exp(-(((x-.054)/.038)**4+((z-.034)/.010)**2)))                                        # 눈두덩
    ey = np.exp(-(((x-.0535)/.0345)**6+((z-.0095)/.0235)**6)); dab('#4a2220', .8*np.clip(ey*1.2-.55, 0, 1))
    fk = noise(v, .010, 1, 4); dab('#b8603c', .55*(fk > 1.02)*np.exp(-(((x-.045)/.045)**2+((z+.022)/.016)**2)))   # 주근깨
    for i in range(2): u = (x-.060)*.35; dab('#c43a22', .9*sst(.0052-np.abs(z+.036-u*.5+i*.0135), 0, .002)*sst(x, .050+.004*i, .056+.004*i)*sst(-x, -.102+.014*i, -.094+.014*i))   # 전투 칠
    dab('#9a5040', .25*np.exp(-((z+.128)/.016)**2)); return b
def paint_eye(c):
    v = c['v']; s = np.sign(v[:, 0]+1e-9); dx = np.abs(v[:, 0])-(EYE[0]-.0025); dz = v[:, 2]-(EYE[2]-.0005); r = np.sqrt(dx**2+dz**2); a = np.arctan2(dz, dx); b = C3(hexc('#f3ede2'), len(v)).copy()
    ir = hexc('#4fa04a')*(.62+.55*sst(-dz, -.014, .013)+.12*np.sin(a*22))[:, None]; b = np.where((r < .0150)[:, None], ir, b); b = np.where(((r > .0128) & (r < .0156))[:, None], hexc('#17301c'), b); b = np.where((r < .0066)[:, None], A(.02, .02, .02), b)
    hl = np.sqrt((v[:, 0]-s*(EYE[0]-.0025)+.0055)**2+(dz-.0062)**2); b = np.where((hl < .0040)[:, None], A(1.6, 1.6, 1.6), b); return b*(1-.45*sst(v[:, 2], EYE[2]+.006, EYE[2]+.017))[:, None]
def build(m, C, S=1.0, bone='Head'):
    C = A(*C); M = np.eye(4); M[:3, :3] *= S; M[:3, 3] = C; add = lambda vf, mat, **k: m.add(vf, mat, bone, M=None, **k); st = len(m.parts)
    m.sd(head_sdf, (-.16, -.19, -.24), (.16, .18, .20), .0020, 'skin', ['Head', 'Neck'], paint=paint_face, lod=.06)
    for s in (-1, 1):
        a = np.linspace(0, np.pi, 24); b = np.linspace(0, 2*np.pi, 40, endpoint=False); P = np.stack([np.outer(np.sin(a), np.cos(b)), np.repeat(-np.cos(a)[:, None], 40, 1), np.outer(np.sin(a), np.sin(b))], -1).reshape(-1, 3)*ER*A(1, .92, 1)+A(EYE[0]*s, EYE[1], EYE[2]); i, j = np.meshgrid(np.arange(23), np.arange(40), indexing='ij'); q = lambda i, j: i*40+j % 40
        F = np.stack([q(i, j), q(i, j+1), q(i+1, j+1), q(i+1, j)], -1).reshape(-1, 4); add((P, np.concatenate([F[:, [0, 2, 1]], F[:, [0, 3, 2]]])), 'eye', paint=paint_eye)
    # 속눈썹과 눈썹
    add(sweep([(.0235, -.1335, .0050), (.036, -.1405, .0205), (.055, -.1395, .0270), (.074, -.1270, .0265), (.093, -.1090, .0260)], [.0010, .0030, .0036, .0030, .0006], [.0016, .0030, .0032, .0028, .0006], n=26, segs=10), 'flat:lash', mirror=True)
    add(sweep([(.018, -.1465, .0460), (.036, -.1450, .0590), (.060, -.1330, .0690), (.084, -.1090, .0640), (.098, -.0920, .0540)], [.0040, .0075, .0070, .0048, .0008], [.0030, .0055, .0050, .0040, .0008], n=30, segs=14, fn=lambda a, t: 1+.10*np.sin(a*4+t*30)), 'hair:brow', mirror=True)
    hair(m, add)
    for p in m.parts[st:]: p['v'] = (p['v']*S+C).astype(np.float32); f0 = p['paint']; p['paint'] = (lambda g: lambda c: g({**c, 'v': (c['v']-C)/S}))(f0) if f0 else None
def hair(m, add):
    r = np.random.default_rng(3)
    def cover(p): q = mx(p); d = ell(q, (0, .016, .060), (.139, .156, .132)); d = smax(d, -(p[..., 1]+.055+np.clip(.075-p[..., 2], 0, 1)*-.9), .02); return smax(d, -(p[..., 2]+.085), .02)+.0035*np.sin(np.arctan2(p[..., 0], p[..., 1]-.03)*26)
    m.sd(cover, (-.16, -.16, -.12), (.16, .20, .22), .004, 'hair', 'Head', lod=.08)
    def lk(P, w, h, up): add(sweep(P, [w*.35, w*.9, w, w*.75, .001], [h*.4, h, h, h*.7, .001], n=30, segs=16, up=up, fn=lambda a, t: 1+.10*np.cos(a*5)*(1-t)), 'hair', lod=.2)
    # 가르마 한 점에서 퍼지는 큰 덩어리들. 겹겹이 길이와 굵기를 달리함
    top = A(.018, -.010, .196)
    def fan(a0, a1, L_, w, lift, h=.015, tip=0):
        a0, a1 = math.radians(a0), math.radians(a1); R = A(.150+lift, .168+lift, 1); e = A(0, .016, 0)
        def q(t, k, z): a = a0+(a1-a0)*t; return tuple(e+A(math.sin(a), -math.cos(a), 0)*R*k+A(0, 0, z))
        P = [tuple(top+A(math.sin(a0), -math.cos(a0), 0)*.010), q(.10, .52, .190+lift), q(.32, .90, .146+lift*.7), q(.60, 1.03, .070), q(.85, 1.0, .060-L_*.5), q(1.0, .93+tip, .060-L_)]
        u = [(math.sin(a0+(a1-a0)*t), -math.cos(a0+(a1-a0)*t), .5*(1-t)) for t in (0, .33, .66, 1)]
        add(sweep(P, [w*.35, w*.85, w, w*.92, w*.6, .0008], [h*.5, h, h, h*.9, h*.6, .0008], n=44, segs=30, ups=u, fn=lambda a, t: 1+(.10*np.cos(a*7+t*3)+.05*np.cos(a*12))*(1-t**3)), 'hair', lod=.2)
    for i, a in enumerate(range(74, 290, 18)): fan(a, a+4*(-1)**i, .150+.026*((i*5) % 3), .031, -.006)       # 아래층
    for s in (-1, 1):   # 이마를 드러내며 옆으로 넘긴 앞머리
        for a0, a1, l, w, li, tp in ((4, 62, .030, .030, .002, .02), (14, 78, .085, .031, .006, .03), (30, 92, .150, .032, .010, .02), (52, 104, .205, .029, .012, .0), (76, 118, .185, .030, .011, .0)): fan(s*a0, s*a1*(1 if s > 0 else .96), l*(1 if s > 0 else 1.12), w, li, tip=tp)
    for a0, a1, l, w in ((104, 122, .17, .034), (128, 136, .19, .036), (150, 152, .17, .036), (172, 168, .19, .036), (194, 188, .17, .036), (216, 206, .19, .036), (238, 226, .175, .035), (257, 242, .19, .034)): fan(a0, a1, l, w, .012, .018)
    for a0, a1, l, w in ((-6, -30, .060, .0085), (12, 84, .12, .007), (-20, -96, .19, .008), (60, 100, .235, .008), (-64, -112, .24, .008), (140, 150, .23, .009), (205, 196, .235, .009), (100, 128, .11, .008), (-100, -124, .12, .008)): fan(a0, a1, l, w, .022, .006, .03)
    # 굵게 땋은 머리: 세 가닥이 엇갈림
    B = spline([(.050, .110, -.110), (.110, .085, -.190), (.150, .000, -.270), (.142, -.085, -.370), (.115, -.125, -.480), (.105, -.130, -.590)], 60)
    for q in range(3):
        n = 90; t = np.linspace(0, 1, n); P = np.stack([np.interp(t*59, np.arange(60), B[:, k]) for k in range(3)], 1); ph = t*2*np.pi*4.2+q*2*np.pi/3; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, [0, -1, .2]); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T); wd = np.interp(t, [0, .15, .7, 1], [.022, .029, .025, .017])
        P = P+S*(np.sin(ph)*wd)[:, None]+N*(np.sin(2*ph)*wd*.42)[:, None]; m.add(sweep(P, [.021, .025, .022, .013], [.018, .021, .019, .011], n=n, segs=14, up=(0, -1, .2), fn=lambda a, t: 1+.09*np.cos(a*5)), 'hair', ['Head', 'Chest'], lod=.2, power=3)
    e = B[-1]
    for i in range(7): a = i*.9; m.add(sweep([e+A(0, 0, .01), e+A(.016*math.cos(a), .014*math.sin(a), -.05), e+A(.012*math.cos(a+.6), .012*math.sin(a+.6), -.105-.02*(i % 3))], [.010, .013, .001], [.008, .010, .001], n=16, segs=10), 'hair', 'Chest', lod=.2)
    for z in (0, .016): m.add(sweep([tuple(e+A(.021*math.cos(a), .019*math.sin(a), z)) for a in np.linspace(0, 2*np.pi, 24, endpoint=False)], [.007]*24, [.008]*24, closed=True, segs=10, up=(0, 0, 1)), 'leather:leather2', 'Chest')
    # 이마 가죽 띠, 금속 장식, 깃털
    R = [(.166*math.cos(a), .014+.186*math.sin(a), .098-.030*math.sin(a)+.004) for a in np.linspace(0, 2*np.pi, 90, endpoint=False)]
    add(sweep(R, [.0125]*90, [.0075]*90, closed=True, segs=14, up=(0, 0, 1), sq=.55), 'leather'); 
    add(sweep([(0, -.172, .128), (0, -.184, .128)], [.017, .012], [.022, .015], n=8, segs=20, up=(0, 0, 1)), 'gold'); add(sweep([(0, -.180, .128), (0, -.192, .128)], [.009, .003], [.012, .004], n=8, segs=16, up=(0, 0, 1)), 'flat:gem')
