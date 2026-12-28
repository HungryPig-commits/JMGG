"""여러 게임풍 비교안, 2단계: 저장한 색, 빛, 방향으로 칠하고 배경과 합침
python gamestyles_paint.py 폴더 스타일..."""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
D = sys.argv[1]; W, HB, HG = 1200, 780, 430
st = lambda x, a, b: np.clip((x-a)/(b-a), 0, 1)
hx = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
def noise(h, w, s, seed=0, oct=4):
    r = np.random.default_rng(seed); o = np.zeros((h, w)); t = 0
    for i in range(oct):
        q = max(1.5, s/2**i); g = r.random((int(h/q)+4, int(w/q)+4)); y, x = np.mgrid[:h, :w]/q; o += nd.map_coordinates(g, [y+1, x+1], order=1)/2**i; t += 1/2**i
    o /= t; return (o-o.mean())/(o.std()+1e-6)
def grow(e, r):
    if r <= 0: return e
    y, x = np.mgrid[-r:r+1, -r:r+1]; return nd.binary_dilation(e, x*x+y*y <= r*r+.6)
def jump(a, th):
    e = np.zeros(a.shape[:2], bool)
    for ax in (0, 1):
        d = np.abs(np.diff(a, axis=ax)); d = d.sum(-1) if d.ndim == 3 else d; sl = [slice(None)]*2; sl[ax] = slice(0, -1); e[tuple(sl)] |= d > th
    return e
def load(s, n, v):
    q = np.load(f'{D}/{s}_{n}_{v}.npz'); z = q['z'].astype(float); fg = z < 50; col = np.clip(q['col'].astype(float), 0, 1)**(1/2.2); lit = q['lit'].astype(float); lit = lit/max(1e-4, np.percentile(lit[fg], 99)); return col, np.clip(lit, 0, 1.2), q['n'].astype(float), z, fg
def down(rgb, a, k=2):
    h, w = a.shape; a2 = a.reshape(h//k, k, w//k, k).mean((1, 3)); c = (rgb*a[..., None]).reshape(h//k, k, w//k, k, 3).mean((1, 3))/np.maximum(a2, 1e-4)[..., None]
    return Image.fromarray((np.clip(np.dstack([c, a2]), 0, 1)*255).astype(np.uint8))
def edges(col, n, z, fg, zt=.10, nt=.9, ct=.34):
    zz = np.where(fg, z, 60); return jump(zz, zt), (jump(n, nt) & jump(zz, .008) | jump(col, ct)) & fg

def sprite(s, n, v):
    """투명 배경의 칠한 그림"""
    if s in ('hero', 'bean'): return Image.open(f'{D}/{s}_{n}_{v}.png').convert('RGBA')
    col, lit, nr, z, fg = load(s, n, v); big = v == 'big'; h, w = fg.shape; one = np.ones(3)
    if s == 'anime':
        k = st(lit, .26, .34)[..., None]; warm = np.where((col[..., 0:1] > col[..., 2:3]+.12), np.array([[.93, .72, .74]]), np.array([[.70, .72, .92]]))
        o = col*(warm*(1-k)+k); up = st(nr[..., 1], -.6, 1)[..., None]; o = o*(.93+.10*up)+.02
        spec = st(nr[..., 0]*-.35+nr[..., 1]*.55+nr[..., 2]*.75, .965, .985)[..., None]*k; o += spec*.16
        rim = (st(1-nr[..., 2], .55, .75)*st(nr[..., 0], .15, .45))[..., None]; o = o+(1-o)*rim*.5
        a, b = edges(col, nr, z, fg); r = 2 if big else 1; L = col*np.array([.46, .30, .36]); o = np.where(grow(b, 1 if big else 0)[..., None], o*.35+L*.65, o); m = grow(a, r); blurc = nd.grey_erosion(col*fg[..., None]+(~fg)[..., None], (5, 5, 1)); o = np.where(m[..., None], np.minimum(blurc*np.array([.48, .32, .40]), .42), o); al = (fg | m).astype(float)
    elif s == 'comic':
        k = (lit > .40)[..., None]; hi = (lit > .97)[..., None]; key = nr[..., 0]*.0
        o = np.where(k, np.clip((col-.5)*1.15+.52, 0, 1)*np.array([1.04, .98, .92]), col*.20+np.array([.055, .03, .12])); o = np.where(hi, o*.6+np.array([1, .93, .72])*.4, o)
        r1 = ((nr[..., 0] > .60) & (nr[..., 2] < .72))[..., None]; o = np.where(r1 & ~k, col*.45+np.array([.10, .72, .78])*.62, o)
        a, b = edges(col, nr, z, fg, nt=1.1, ct=.42); m = grow(a, 5 if big else 2); o = np.where((grow(b, 2 if big else 0) | m)[..., None], np.array([.035, .02, .07]), o); al = (fg | m).astype(float)
    elif s == 'hollow':
        k = st(lit, .30, .36)[..., None]; o = col*(np.array([.50, .60, .82])*(1-k)+k*np.array([.96, 1, 1.04])); y = np.linspace(1, 0, h)[:, None, None]; o = o*(.72+.34*y)
        a, b = edges(col, nr, z, fg, nt=1.3, ct=.5); m = grow(a, 4 if big else 2); rim = ((nr[..., 0] < -.62))[..., None]*fg[..., None]; o = np.where(rim, o*.7+np.array([.45, .75, .95])*.3, o); o = np.where((grow(b, 1 if big else 0) | m)[..., None], np.array([.03, .045, .09]), o); al = (fg | m).astype(float)
    elif s == 'pen':
        g = (col@np.array([.3, .59, .11]))[..., None]; o = (col*.72+g*.28)*np.array([1.0, .96, .86]); o = o*(1+.055*noise(h, w, 60 if big else 20, 3)[..., None])
        yy, xx = np.mgrid[:h, :w]; wob = noise(h, w, 50, 5)*4; per = 13 if big else 7; ht = ((xx+yy*1.0+wob) % per) < per*.36; ht2 = ((xx-yy*1.1+wob) % per) < per*.30
        dk = lit < .34; dk2 = (nd.gaussian_filter(lit, 4) < .14); INK = np.array([.10, .075, .07]); o = np.where(dk[..., None], o*.78, o); o = np.where(((dk & ht) | (dk2 & ht2))[..., None], o*.30+INK*.6, o)
        a, b = edges(col, nr, z, fg, nt=1.0, ct=.30); nn = noise(h, w, 70 if big else 24, 8); m = np.where(nn > .3, grow(a, 8 if big else 3), grow(a, 4 if big else 2)); i = np.where(nn > .4, grow(b, 3 if big else 1), grow(b, 1 if big else 0)); o = np.where((m | i)[..., None], INK, o); al = (fg | m).astype(float)
        dx, dy = noise(h, w, 46 if big else 16, 11, 2)*(3.4 if big else 1), noise(h, w, 46 if big else 16, 12, 2)*(3.4 if big else 1); C = [yy+dy, xx+dx]; o = np.dstack([nd.map_coordinates(o[..., q], C, order=1, mode='nearest') for q in range(3)]); al = nd.map_coordinates(al, C, order=1)
    elif s == 'ink':
        g = col@np.array([.3, .59, .11]); sat = col.max(-1)-col.min(-1); shade = g*(.45+.55*st(nd.gaussian_filter(lit, 5 if big else 2), .05, .8)); nn = noise(h, w, 90 if big else 30, 4, 5); t = np.clip(shade+nn*.055, 0, 1); q = np.where(t > .66, .97, np.where(t > .46, .80, np.where(t > .28, .56, .24)))
        q = nd.gaussian_filter(q, 2.2 if big else .8); pap = np.array([.965, .935, .86]); inkc = np.array([.10, .10, .125]); o = inkc+(pap-inkc)*q[..., None]
        red = st(col[..., 0]-np.maximum(col[..., 1], col[..., 2]), .38, .50)[..., None]; tint = col/np.maximum(col.max(-1, keepdims=True), .05); keep = (st(sat, .12, .4)*.85)[..., None]; o = o*(1-keep)+(o*tint*1.05)*keep; o = o*(1-red)+np.array([.80, .14, .09])*(.75+.25*q[..., None])*red
        a, b = edges(col, nr, z, fg, nt=.9, ct=.30); n2 = noise(h, w, 80 if big else 26, 21); n3 = noise(h, w, 5, 22, 2)
        R = [2, 5, 9] if big else [1, 2, 3]; m = np.where(n2 > .9, grow(a, R[2]), np.where(n2 > -.3, grow(a, R[1]), grow(a, R[0]))); dry = ~((n2 > .5) & (n3 > 1.1)); i = np.where(n2 > .3, grow(b, 3 if big else 1), np.where(n2 > -.9, grow(b, 1 if big else 0), False)); ln = nd.gaussian_filter(((m & dry) | i).astype(float), 1.0 if big else .5)[..., None]; o = o*(1-ln)+np.array([.055, .055, .07])*ln; al = np.maximum(fg, nd.gaussian_filter(m.astype(float), 1))
    elif s == 'pixel':
        k = np.where(lit > .62, 1.0, np.where(lit > .25, .84, .60))[..., None]; o = col*(k+(1-k)*np.array([.25, .10, .55])); H = 150 if big else 0
        f = h//H if big else 6; H = h//f; o = o[:H*f, :H*f]; a = fg[:H*f, :H*f].astype(float); im = down(o, a, f); A = np.array(im).astype(float); mk = A[..., 3] > 120
        P = Image.fromarray(A[..., :3].astype(np.uint8)).quantize(28 if n != 'Monster' else 12, dither=0).convert('RGB'); A[..., :3] = np.array(P); ol = nd.binary_dilation(mk) & ~mk; A[ol, :3] = (38, 22, 44); A[..., 3] = np.where(mk | ol, 255, 0); return Image.fromarray(A.astype(np.uint8)).resize((900, 900) if big else (260, 260), Image.NEAREST)
    return down(o, al)

# ---------- 배경 ----------
IM = lambda a: Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8))
def grad(h, w, stops):
    y = np.linspace(0, 1, h); a = np.stack([np.interp(y, [s[0] for s in stops], [hx(s[1])[i] for s in stops]) for i in range(3)], -1); return np.repeat(a[:, None], w, 1)
def hills(d, w, base, amp, col, seed, step=1):
    r = np.random.default_rng(seed); x = np.arange(0, w+step, step); y = base+sum(amp/(i+1)*np.sin(x/(170/(i+1))+r.random()*6.28) for i in range(4)); d.polygon([(0, 2000)]+list(zip(x.tolist(), y.tolist()))+[(w, 2000)], fill=col)
def bg(s, v):
    H = HB if v == 'big' else HG; r = np.random.default_rng(5); top = v == 'game'; hz = int(H*.60)
    if s == 'hero':
        a = grad(H, W, [(0, '#5f86a8'), (.5, '#c9d8a8'), (1, '#e0d59a')]) if not top else np.ones((H, W, 3))*hx('#5f8a3c')
        im = IM(a); d = ImageDraw.Draw(im)
        if not top:
            hills(d, W, 250, 60, '#6f9a86', 1); hills(d, W, 330, 50, '#4c7f5c', 2)
            for i in range(16):
                x = r.integers(-40, W+40); b = 470+r.integers(-20, 20); q = r.integers(120, 230); d.rectangle((x-12, b-60, x+12, b+30), fill='#4a3222')
                for j in range(4): d.polygon([(x-q*(.55-.11*j), b-j*q*.33), (x+q*(.55-.11*j), b-j*q*.33), (x+8*(j % 2), b-(j+1.7)*q*.36)], fill=('#1f4d33', '#28603a', '#337544', '#418a4c')[j])
            d.rectangle((0, hz+20, W, H), fill='#5f8a3c'); hills(d, W, hz+10, 12, '#6a9a42', 4)
        a = np.array(im)/255.; m = 1+(.07*noise(H, W, 40, 2, 5)+.04*noise(H, W, 8, 3, 2))*(1 if top else (.35+.65*(np.arange(H)[:, None] > hz))); a *= m[..., None]; g0 = 0 if top else hz; p = st(noise(H, W, 230, 9, 3), .1, .5)[..., None]; p[:g0] = 0; a = a*(1-p)+np.array([.62, .47, .27])*m[..., None]*p; im = IM(a); d = ImageDraw.Draw(im)
        for i in range(260):
            x, y = r.integers(0, W), r.integers(g0+20, H); q = r.integers(8, 20); d.polygon([(x-3, y), (x+3, y), (x+r.integers(-6, 6), y-q)], fill=('#86b84e', '#4a7430', '#a3c85c')[i % 3])
    elif s == 'anime':
        if top: a = np.ones((H, W, 3))*hx('#a9dc8c'); p = st(noise(H, W, 200, 9, 2), .4, .48)[..., None]; a = a*(1-p)+hx('#93cf84')*p; p = st(noise(H, W, 260, 13, 2), .8, .84)[..., None]; a = a*(1-p)+hx('#f0dfb4')*p; im = IM(a)
        else:
            im = IM(grad(H, W, [(0, '#5fb4f2'), (.45, '#bfe6ff'), (.62, '#fff4dc'), (1, '#fff4dc')])); d = ImageDraw.Draw(im)
            for cx, cy, q in ((180, 150, 1.2), (900, 120, 1.5), (560, 230, .8)):
                for i in range(12): x, y, t = cx+r.normal(0, 80*q), cy-abs(r.normal(0, 30*q)), r.uniform(26, 58)*q; d.ellipse((x-t, y-t, x+t, y+t), fill='#ffffff')
            im = im.filter(ImageFilter.GaussianBlur(3)); d = ImageDraw.Draw(im); hills(d, W, 380, 60, '#a9d4e6', 3); hills(d, W, 430, 40, '#8fd0a8', 6); hills(d, W, hz+15, 14, '#a9dc8c', 8); d.ellipse((-200, hz+120, W+300, H+300), fill='#bbe69a')
        d = ImageDraw.Draw(im)
        for i in range(150):
            x, y = r.integers(0, W), r.integers(20 if top else hz+40, H); c = ('#ffffff', '#ffd1e0', '#fff0a0', '#7fc07a', '#7fc07a')[i % 5]; q = 3; d.ellipse((x-q, y-q*.7, x+q, y+q*.7), fill=c)
    elif s == 'comic':
        im = Image.new('RGB', (W, H), '#3b1030' if not top else '#5a1c3a'); d = ImageDraw.Draw(im)
        if not top:
            d.ellipse((330, -60, 930, 540), fill='#ff6a3a'); d.ellipse((420, 30, 840, 450), fill='#ffb347')
            for x, w_ in ((60, 90), (250, 60), (920, 70), (1080, 110)): d.rectangle((x, -10, x+w_, hz+20), fill='#1c0a24'); d.rectangle((x, -10, x+w_*.22, hz+20), fill='#a02a4a'); d.rectangle((x-18, hz-40, x+w_+18, hz+20), fill='#1c0a24'); d.rectangle((x-18, 40, x+w_+18, 70), fill='#1c0a24')
            d.rectangle((0, hz, W, H), fill='#5a1c3a'); d.line((0, hz, W, hz), fill='#14061c', width=8)
        g0 = 0 if top else hz
        for i in range(9 if top else 5):
            y = g0+(i*56 if top else int(6+i*i*11+i*20)); d.line((0, y, W, y), fill='#2a0c26', width=5)
            for x in range(-100 + (i % 2)*70, W+100, 140): d.line((x, y, x-(20 if top else 40), y+(56 if top else 40+22*i)), fill='#2a0c26', width=5)
        for i in range(14):
            x, y = r.integers(0, W), r.integers(g0+10, H); d.polygon([(x, y), (x+40, y+8), (x+22, y+16), (x-20, y+12)], fill='#7d2a48')
        for i in range(40): x, y, q = r.integers(0, W), r.integers(0, H), r.integers(2, 5); d.polygon([(x, y-q), (x+q, y), (x, y+q), (x-q, y)], fill='#ffb347')
    elif s == 'hollow':
        im = IM(grad(H, W, [(0, '#0c1a30'), (.45, '#2f6a8c'), (.75, '#1c3f5c'), (1, '#0a1524')])) if not top else IM(np.ones((H, W, 3))*hx('#1f3d55')*(1+.06*noise(H, W, 120, 4)[..., None]))
        if not top:
            a = np.array(im)/255.; y, x = np.mgrid[:H, :W]; a += np.exp(-(((x-600)/330)**2+((y-330)/210)**2))[..., None]*np.array([.30, .48, .52]); im = IM(a)
            for lay, (c, b) in enumerate((('#2a5a78', 9), ('#1a3b55', 4), ('#0a1626', 0))):
                L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
                for i in range(7 if lay < 2 else 4):
                    x = (r.integers(0, W) if lay < 2 else (20, 130, 1080, 1190)[i]); w_ = r.integers(30, 90); hh = r.integers(140, 330); d.polygon([(x-w_, -5), (x+w_, -5), (x+r.integers(-15, 15), hh)], fill=c); x2 = r.integers(0, W) if lay < 2 else (0, 60, 1140, 1200)[i]
                    P = [(x2-14, hz+60), (x2-8, hz-hh*.8), (x2-60, hz-hh*1.1), (x2, hz-hh*.95), (x2+50, hz-hh*1.25), (x2+10, hz-hh*.75), (x2+16, hz+60)]; d.polygon(P, fill=c)
                im.paste(L.filter(ImageFilter.GaussianBlur(b)), (0, 0), L.filter(ImageFilter.GaussianBlur(b)))
            d = ImageDraw.Draw(im); hills(d, W, hz+70, 8, '#0b1828', 7); d.line((0, hz+72, W, hz+72), fill='#3f7f9c', width=2)
        d = ImageDraw.Draw(im, 'RGBA')
        for i in range(120 if top else 60): x, y, q = r.integers(0, W), r.integers(0 if top else hz+90, H), r.integers(10, 46); d.ellipse((x-q, y-q*.4, x+q, y+q*.4), fill=(10, 24, 40, 70)) if top or y > hz+90 else None
        L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
        for i in range(46): x, y, q = r.integers(0, W), r.integers(0, H), r.uniform(2, 5); d.ellipse((x-q, y-q, x+q, y+q), fill=(190, 240, 255, 210))
        G = L.filter(ImageFilter.GaussianBlur(7)); im.paste(G, (0, 0), G); im.paste(L, (0, 0), L)
    elif s == 'pen':
        a = np.ones((H, W, 3))*(hx('#a59a78') if top else hx('#b8ad8c')); a *= (1+.05*noise(H, W, 160, 3, 5)+.03*noise(H, W, 4, 6, 2))[..., None]; im = IM(a); d = ImageDraw.Draw(im)
        if not top:
            hills(d, W, 400, 26, '#8d8468', 3)
            for x, q in ((70, 1.25), (300, .7), (610, .6), (850, .75), (1120, 1.3)):
                def br(x, y, a, l, w):
                    if w < 1.5: return
                    pts = [(x, y)]
                    for k in range(4): a += r.normal(0, .22); x += math.cos(a)*l/4; y -= math.sin(a)*l/4; pts.append((x, y))
                    d.line(pts, fill='#231c1a', width=int(w), joint='curve'); [br(x, y, a+t, l*.72, w*.58) for t in (.55, -.5)]
                br(x, hz+30, 1.57, 150*q, 26*q)
            a = np.array(im)/255.; g = np.ones((H, W, 3))*hx('#8f8562'); g *= (1+.06*noise(H, W, 100, 12, 5))[..., None]; ln = hz+18+10*np.sin(np.arange(W)/90.); y = np.arange(H)[:, None]; a = np.where((y > ln[None])[..., None], g, a); im = IM(a); d = ImageDraw.Draw(im); d.line([(x, ln[x]) for x in range(0, W, 6)], fill='#231c1a', width=5)
        for i in range(70 if top else 34):
            x, y = r.integers(0, W), r.integers(20 if top else hz+50, H)
            for k in range(4): d.line((x+k*4, y, x+k*4+r.integers(-9, 9), y-r.integers(9, 24)), fill='#3a3024', width=2)
        a = np.array(im)/255.; y, x = np.mgrid[:H, :W]; vg = st(np.hypot((x-W/2)/(W*.62), (y-H/2)/(H*.72)), .55, 1.15)[..., None]; a = a*(1-.72*vg); im = IM(a)
    elif s == 'bean':
        im = Image.new('RGB', (W, H), '#7fe0ff' if not top else '#ffd6f0'); d = ImageDraw.Draw(im)
        if not top:
            for i in range(24): a = 2*math.pi*i/24; d.polygon([(600, 420), (600+1400*math.cos(a), 420+1400*math.sin(a)), (600+1400*math.cos(a+.131), 420+1400*math.sin(a+.131))], fill='#96e8ff')
            for x, y, q, c in ((90, 470, 170, '#ff9ed2'), (1100, 480, 200, '#b99bff'), (820, 500, 120, '#ffe27a'), (330, 500, 120, '#8cf0b8')): d.ellipse((x-q, y-q, x+q, y+q), fill=c); d.ellipse((x-q*.6, y-q*.8, x-q*.1, y-q*.4), fill='#ffffff')
            d.rounded_rectangle((-40, hz+10, W+40, H+80), 60, fill='#ff8fca'); d.rounded_rectangle((-40, hz+36, W+40, H+80), 50, fill='#ffd6f0')
        g0 = 0 if top else hz+50
        for j in range(9):
            for i in range(20): x, y = i*70+(j % 2)*35-30, g0+20+j*52; d.ellipse((x-13, y-9, x+13, y+9), fill='#ffc0e6')
    elif s == 'pixel':
        f = 6; h, w = H//f+1, W//f; pal = [hx(c) for c in ('#4f9a48', '#5cab50', '#6fbf5a', '#3f8442')]; q = noise(h, w, 3, 1, 1); a = np.choose((np.digitize(q, [-1.1, .5, 1.3]))[..., None], [pal[3], pal[0], pal[1], pal[2]]); rng = np.random.default_rng(2)
        yy, xx = np.mgrid[:h, :w]; pth = np.abs(xx-w*.5-(12*np.sin(yy/9.) if top else (yy-h*.6)*.0)-0) < (26 if top else 20+np.maximum(0, yy-h*.6)*1.2); st_ = np.where((((xx+(yy//5 % 2)*5) % 10 == 0) | (yy % 5 == 0))[..., None], hx('#8a7a68'), hx('#c2b092')); st_ = st_*(1+.05*noise(h, w, 4, 7, 1)[..., None]); a = np.where(pth[..., None], st_, a)
        if not top:
            hz2 = int(h*.60); sky = grad(h, w, [(0, '#2a3a78'), (.35, '#c86a7a'), (.6, '#ffcf8a'), (1, '#ffcf8a')]); a[:hz2] = sky[:hz2]
            for i in range(26):
                x = rng.integers(-5, w+5); t = rng.integers(14, 26); b = hz2+rng.integers(0, 6); c = [hx('#274d3c'), hx('#33664a'), hx('#417f54')]
                for k in range(3):
                    m = (yy < b-4+k*0) & (((xx-x)/(t*.5-k*2))**2+((yy-(b-t*.62-k*2))/(t*.6-k*2))**2 < 1); a[m] = c[k]
                a[max(0, b-5):b+3, max(0, x-1):max(0, x+2)] = hx('#5a3a2a')
        for i in range(60): x, y = rng.integers(0, w-2), rng.integers(4 if top else int(h*.68), h-2); a[y, x:x+2] = hx(('#ffe27a', '#ff9ab0', '#ffffff')[i % 3]) if not pth[y, x] else a[y, x]
        im = IM(np.repeat(np.repeat(a, f, 0), f, 1)[:H, :W])
        if not top: b1 = im.filter(ImageFilter.GaussianBlur(9)); mk = Image.fromarray((np.clip(1-np.abs(np.arange(H)-hz-150)/250, 0, 1)**.5*255).astype(np.uint8)[:, None].repeat(W, 1)); im = Image.composite(im, b1, mk)
    elif s == 'ink':
        pap = np.ones((H, W, 3))*np.array([.955, .92, .84]); pap *= (1+.022*noise(H, W, 200, 2, 6)+.018*noise(H, W, 3, 3, 2))[..., None]; a = pap; y = np.arange(H)[:, None]; x = np.arange(W)
        if not top:
            a = a*(1-np.exp(-(((x[None]-880)/92.)**2+((y-170)/92.)**2)**6)[..., None]*np.array([.12, .78, .80]))
            for b, amp, dk, sd in ((330, 120, .20, 1), (400, 80, .32, 5), (450, 50, .46, 9)):
                r2 = np.random.default_rng(sd); ln = b-sum(np.abs(amp/(i+1)*np.sin(x/(150/(i+1))+r2.random()*6)) for i in range(5)); t = np.clip((y-ln[None]), 0, None); m = (y > ln[None])*np.exp(-t/90.)*dk*(1+.35*noise(H, W, 60, sd, 5)); a = a*(1-np.clip(m, 0, .8)[..., None]*np.array([.92, .88, .78]))
        g = st(noise(H, W, 260 if top else 200, 14, 5), .2, 1.6)*(.22 if top else .30)*(1 if top else st(y, hz, hz+80)); a = a*(1-g[..., None]*np.array([.9, .8, .85])); im = IM(a); d = ImageDraw.Draw(im, 'RGBA')
        for i in range(60 if top else 30):
            x0, y0 = r.integers(0, W), r.integers(20 if top else hz+70, H)
            for k in range(5): l = r.integers(12, 34); q = r.integers(-14, 14); d.line((x0+k*5, y0, x0+k*5+q*.4, y0-l*.6, x0+k*5+q, y0-l), fill=(25, 25, 30, 150), width=int(r.integers(1, 4)))
        for i in range(26): x0, y0, q = r.integers(0, W), r.integers(0, H), r.integers(4, 9); d.ellipse((x0-q, y0-q*.6, x0+q, y0+q*.6), fill=(226, 120, 130, 190))
    return im.convert('RGB')

def shadow(im, x, y, rx, ry, s):
    L = Image.new('L', im.size); ImageDraw.Draw(L).ellipse((x-rx, y-ry, x+rx, y+ry), fill={'ink': 90, 'hollow': 170, 'comic': 235, 'pen': 150, 'anime': 70}.get(s, 115))
    if s not in ('comic', 'pixel', 'anime'): L = L.filter(ImageFilter.GaussianBlur(7))
    im.paste({'anime': (70, 110, 110), 'comic': (20, 6, 28), 'bean': (190, 90, 160), 'hero': (30, 40, 20)}.get(s, (22, 18, 30)), (0, 0), L)
def paint(s):
    P = os.path.join; big = bg(s, 'big'); S = {n: sprite(s, n, 'big') for n in ('Falconer', 'Bulwark', 'Monster')}
    def foot(im): b = im.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox(); return b
    MB = {'bean': 1.22, 'pen': 1.12, 'pixel': 1.25, 'hollow': 1.22, 'hero': 1.02}.get(s, 1.0)
    def put(im, sp, cx, fy, k):
        q = Image.NEAREST if s == 'pixel' else Image.LANCZOS; sp = sp.resize((round(sp.width*k), round(sp.height*k)), q) if abs(k-1) > .01 else sp; b = foot(sp); mid = sp.width/2; shadow(im, cx, fy-6, max(26, (b[2]-b[0])*.30), max(8, (b[2]-b[0])*.075), s); im.paste(sp, (round(cx-mid), round(fy-b[3])), sp)
    put(big, S['Monster'], 610, 560 if s == 'bean' else 590, .62*(1 if s != 'pixel' else 1)); put(big, S['Falconer'], 330, 735, MB); put(big, S['Bulwark'], 880, 742, MB)
    g = bg(s, 'game'); G = {n: sprite(s, n, 'game') for n in S}; k = {'bean': 1.15, 'pixel': 1.0, 'hollow': 1.1}.get(s, 1.0); items = [('Falconer', 330, 260), ('Bulwark', 500, 320)]+[('Monster', x, y) for x, y in ((720, 200), (800, 330), (900, 240), (985, 370), (1060, 190), (640, 400))]
    for n, x, y in sorted(items, key=lambda a: a[2]): put(g, G[n], x, y, k*(.80 if n == 'Monster' else 1))
    if s == 'pixel': b = big.filter(ImageFilter.GaussianBlur(14)); big = Image.fromarray(np.clip(np.array(big)*1.0+np.maximum(0, np.array(b).astype(float)-140)*.35, 0, 255).astype(np.uint8))
    o = Image.new('RGB', (W, HB+HG+8), '#14171d'); o.paste(big, (0, 0)); o.paste(g, (0, HB+8)); o.save(f'{D}/card_{s}.png'); print('PAINT', s)
if __name__ == '__main__': paint(sys.argv[2])
