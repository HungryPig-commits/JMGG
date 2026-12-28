"""이펙트용 텍스처. 흰색 텍스처는 게임에서 색을 입히고, 물체 텍스처는 그대로 씀"""
import sys, os; sys.argv = [sys.argv[0], 'Falconer', '/tmp/_x', '-']+sys.argv[1:]
exec(open(__file__.rsplit('/', 1)[0]+'/icons.py').read().split("n, out = sys.argv[1]")[0])
OUT = sys.argv[4]; os.makedirs(OUT, exist_ok=True); D = np.hypot(X, Y); AN = np.arctan2(Y, X)
def save(n, a, rgb=None, size=256):
    a = np.clip(a, 0, 1); c = np.ones((S, S, 3)) if rgb is None else np.clip(rgb, 0, 1); Image.fromarray(np.uint8(np.concatenate([c, a[..., None]], -1)*255), 'RGBA').resize((size, size), Image.LANCZOS).save(f'{OUT}/{n}.png')
edge = np.clip((1-np.maximum(abs(X), abs(Y)))*12, 0, 1)
def noise(seed, o=5):
    r = np.random.RandomState(seed); m = np.zeros((S, S), np.float32)
    for i in range(o): m += np.asarray(Image.fromarray(np.uint8(r.rand(4*2**i, 4*2**i)*255)).resize((S, S), Image.BICUBIC), np.float32)/255*.55**i
    return (m-m.min())/(m.max()-m.min())
def polym(P, soft=1): im = Image.new('L', (S*2, S*2)); ImageDraw.Draw(im).polygon([((x+1)*S, (1-y)*S) for x, y in P], fill=255); m = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32)/255; return blur(m, soft) if soft else m
save('soft', np.clip(np.exp(-(D/.42)**2)-.004, 0, 1)*edge)
save('spark', (np.exp(-(D/.10)**2)+np.exp(-abs(X)/.02-abs(Y)/.26)+np.exp(-abs(Y)/.02-abs(X)/.26))*edge, size=128)
save('streak', np.clip(1-(abs(Y)/.30)/np.clip((X+1)/1.75, .01, 1), 0, 1)**1.6*np.clip((X+1)/1.4, 0, 1)*np.clip((1-X)/.16, 0, 1))
save('ring', np.exp(-((D-.86)/.030)**2)+.35*np.exp(-((D-.84)/.09)**2)*(D < .98))
save('shock', np.clip((D/.92)**5, 0, 1)*(D < .92)*(.6+.4*noise(3))+np.exp(-((D-.92)/.02)**2)*.8)
n = noise(7); save('smoke', np.clip((1-D/.95)*2.1*(.35+n), 0, 1)**1.3*np.clip((1-D)*5, 0, 1), np.repeat((.72+.28*np.clip(Y*.6+.5+(n-.5)*.8, 0, 1))[..., None], 3, -1))
fl_ = np.clip(1-np.hypot(X/(.46*np.clip((1.02-Y)/1.35, 0, 1)**.7+1e-3), np.clip(-(Y+.42), 0, 1)/.5), 0, 1); save('flame', np.clip(fl_*1.8, 0, 1)*np.clip((1-abs(Y))*8, 0, 1)*(.65+.35*noise(11)))
sh = polym([(0, .95), (.24, .05), (0, -.95), (-.24, .05)], 1); save('shard', sh*np.where(X < 0, 1, .62)+polym([(0, .9), (.05, .05), (0, -.9), (-.05, .05)], 1)*.3)
save('star', Lay().star((0, 0), 9, .16, .92, '#ffffff', 1, 3, glow=10).a[..., 0]*.9)
save('rays', Lay().rays((0, 0), 16, '#ffffff', 1, r0=.05, r1=1.0, sharp=5, seed=4).a[..., 0]*1.3)
# 마법진
L = Lay().ring((0, 0), .90, .012, '#ffffff', 1).ring((0, 0), .80, .007, '#ffffff', .9).ring((0, 0), .42, .008, '#ffffff', .9)
for i in range(24): a = 2*math.pi*i/24; L.zig([(.82*math.cos(a), .82*math.sin(a)), (.88*math.cos(a), .88*math.sin(a))], .008 if i % 3 else .02, '#ffffff', .9)
for k in (0, 60): P = [(.79*math.cos(math.radians(90+k+120*i)), .79*math.sin(math.radians(90+k+120*i))) for i in range(4)]; L.zig(P, .006, '#ffffff', .8)
for i in range(6): a = math.radians(60*i+30); L.ring((.60*math.cos(a), .60*math.sin(a)), .06, .008, '#ffffff', .8)
save('circle', L.a[..., 0]*.9, size=512)
L = Lay().ring((0, 0), .88, .014, '#ffffff', 1); 
for q in range(5): L.ring((0, 0), .50+.065*q, .004, '#ffffff', .8)
for i in range(8): a = 2*math.pi*i/8+.2; r = .50+.065*(i*3 % 5); x, y = r*math.cos(a), r*math.sin(a); L.glow((x, y), .035, '#ffffff', 1.5).zig([(x, y), (x*1.28, y*1.28)], .008, '#ffffff', 1)
save('circle_note', L.ring((0, 0), .36, .010, '#ffffff', .9).a[..., 0]*.9, size=512)
rg = np.random.RandomState(5); L = Lay()
for i in range(9):
    a = 2*math.pi*i/9+rg.uniform(-.2, .2); p = np.array([0., 0.]); P = [p]; 
    for j in range(5): a += rg.uniform(-.45, .45); p = p+np.array([math.cos(a), math.sin(a)])*rg.uniform(.13, .2); P.append(p)
    for j, (u, v) in enumerate(zip(P, P[1:])): L.zig([u, v], .024*(1-j/5.5), '#ffffff', 1)
save('crack', L.a[..., 0]*edge, size=512)
save('puddle', polym([((.80+.09*math.sin(5*t)+.05*math.sin(3*t+1))*math.cos(t), (.80+.09*math.sin(5*t)+.05*math.sin(3*t+1))*math.sin(t)) for t in np.linspace(0, 6.283, 90)], 3)*(.55+.55*noise(9)), size=512)
save('bubble', np.exp(-((D-.78)/.07)**2)+.18*(D < .78)+np.exp(-(np.hypot(X+.32, Y-.35)/.13)**2), size=128)
save('plus', polym([(-.2, .8), (.2, .8), (.2, .2), (.8, .2), (.8, -.2), (.2, -.2), (.2, -.8), (-.2, -.8), (-.2, -.2), (-.8, -.2), (-.8, .2), (-.2, .2)], 2), size=128)
save('target', Lay().ring((0, 0), .72, .03, '#ffffff').ring((0, 0), .30, .025, '#ffffff', .8).zig([(0, .98), (0, .55)], .03, '#ffffff').zig([(0, -.98), (0, -.55)], .03, '#ffffff').zig([(.98, 0), (.55, 0)], .03, '#ffffff').zig([(-.98, 0), (-.55, 0)], .03, '#ffffff').a[..., 0])
fe = polym([(0, .95), (.17, .55), (.22, .0), (.12, -.55), (0, -.72), (-.14, -.5), (-.22, .05), (-.15, .6)], 1); save('feather', fe*(.75+.25*np.sin(Y*60+abs(X)*70))+polym([(0, .8), (.02, -.98), (-.02, -.98)], 1)*.4, size=128)
save('wave', polym([(x, .34*math.sin(x*3.14*3)+.07) for x in np.linspace(-.97, .97, 60)]+[(x, .34*math.sin(x*3.14*3)-.07) for x in np.linspace(.97, -.97, 60)], 2)*np.clip((1-abs(X))*4, 0, 1))
save('zigzag', Lay().zig([(x, .42 if i % 2 else -.42) for i, x in enumerate(np.linspace(-.92, .92, 9))], .05, '#ffffff', 1).a[..., 0])
def noterender(n, **k): pass
P = [(x, y) for x, y in []]
note1 = np.maximum(np.clip((1-np.hypot(((X+.16)*.92+(Y+.55)*.35)/.30, ((Y+.55)*.95-(X+.16)*.32)/.21))*14, 0, 1), np.maximum(polym([(.06, -.5), (.13, -.5), (.13, .85), (.06, .85)], 0), polym([(.10, .85), (.24, .52), (.52, .28), (.50, -.05), (.40, .18), (.10, .42)], 1))); save('note', note1, size=128)
n2 = lambda ox, oy: np.clip((1-np.hypot(((X-ox)*.92+(Y-oy)*.35)/.27, ((Y-oy)*.95-(X-ox)*.32)/.19))*14, 0, 1); save('note2', np.maximum.reduce([n2(-.52, -.6), n2(.36, -.45), polym([(-.34, -.58), (-.27, -.58), (-.27, .55), (-.34, .55)], 0), polym([(.54, -.42), (.61, -.42), (.61, .75), (.54, .75)], 0), polym([(-.34, .62), (.61, .85), (.61, .52), (-.34, .30)], 0)]), size=128)
# 물체
def obj(name, src, ps, size=256):
    global PAL; PAL = {**XP, **src}; a = render(ps, f'/tmp/fx_{name}.png'); al = a[..., 3]; o = blur(al, 5)*1.5; o = np.clip(o, 0, 1)*.8
    if name.startswith('bird'): a, al, o = a[::-1, ::-1], al[::-1, ::-1], o[::-1, ::-1]
    A = al+o*(1-al); rgb = (a[..., :3]*al[..., None]+np.array([.08, .06, .12])*(o*(1-al))[..., None])/np.maximum(A, 1e-4)[..., None]; save(name, A, rgb, size)
for q in ('Falconer', 'Alchemist', 'Bulwark', 'Gladiator'): SRC[q] = chars.BUILD[q](); SRC_PAL[q] = SRC[q][0].palette
F = {**SRC_PAL['Falconer'], **XP}
for i, w in enumerate((60, 100, 140)): obj(f'bird{i}', SRC_PAL['Falconer'], fit(falcfly(w), (90, 0, 0), 1.8*(1, .98, .86)[i]))
obj('arrow', F, fit(new(F, arrow), (0, 90, 0), 1.85)); obj('flask_fire', SRC_PAL['Alchemist'], fit(fl('fire'), (0, 0, 0), 1.6), 128); obj('flask_ice', SRC_PAL['Alchemist'], fit(fl('ice'), (0, 0, 0), 1.6), 128); obj('flask_acid', SRC_PAL['Alchemist'], fit(fl('acid', 1), (0, 0, 0), 1.7), 128)
obj('gate', SRC_PAL['Bulwark'], fit(shield(), (0, 0, 0), 1.85), 512); obj('ball', SRC_PAL['Gladiator'], fit(flail(), (20, 0, 20), 1.75)); obj('chain', SRC_PAL['Gladiator'], fit(new({**SRC_PAL['Gladiator'], **XP}, lambda c: chainp(c, [(-.9, 0, 0), (0, 0, 0), (.9, 0, 0)], .13, n=8)), (0, 0, 0), 1.98))
print('TEX', len(os.listdir(OUT)))
