"""워크래프트풍 캐릭터 조각 도구. 거리 함수로 덩어리를 빚어 면으로 바꾸고, 틈과 모서리를 읽어 손으로 칠한 듯한 색을 입힌다.
좌표는 -Y가 앞, Z가 위, 미터. 왼쪽이 +X."""
import math, numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion, Euler
from skimage.measure import marching_cubes
from scipy import ndimage as nd, sparse
A = lambda *a: np.array(a, np.float32)
def hexc(h): return np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32)
def lerp(a, b, t): return a+(b-a)*t
def sst(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def rot(x=0, y=0, z=0):
    x, y, z = map(math.radians, (x, y, z)); c, s = math.cos, math.sin
    return (np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]])).astype(np.float32)
# ---------- 거리 함수 (p: (...,3)) ----------
def L(v): return np.sqrt((v*v).sum(-1))
def loc(p, c, M=None): q = p-A(*c); return q if M is None else q @ M   # M의 역회전
def ell(p, c, r, M=None): q = loc(p, c, M); r = A(*r) if np.ndim(r) else A(r, r, r); k0 = L(q/r); k1 = L(q/(r*r)); return k0*(k0-1)/np.maximum(k1, 1e-6)
def sph(p, c, r): return L(p-A(*c))-r
def cap(p, a, b, ra, rb=None):
    a, b = A(*a), A(*b); rb = ra if rb is None else rb; d = b-a; t = np.clip(((p-a) @ d)/(d @ d), 0, 1); return L(p-a-t[..., None]*d)-(ra+(rb-ra)*t)
def box(p, c, s, r=.01, M=None): q = np.abs(loc(p, c, M))-(A(*s)/2-r); return L(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
def tor(p, c, R, r, M=None): q = loc(p, c, M); return np.sqrt((np.sqrt(q[..., 0]**2+q[..., 1]**2)-R)**2+q[..., 2]**2)-r
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k/4
def smax(a, b, k): return -smin(-a, -b, k)
def U(k, *d):
    o = d[0]
    for x in d[1:]: o = smin(o, x, k)
    return o
def chain(p, pts, rs, k=.0):
    o = None
    for i in range(len(pts)-1): d = cap(p, pts[i], pts[i+1], rs[i], rs[i+1]); o = d if o is None else (smin(o, d, k) if k else np.minimum(o, d))
    return o
def shell(d, t): return np.abs(d)-t
def mx(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
_r = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32)
def noise(p, s, oct=3, off=0):
    """부드러운 3차원 잡음 -1..1. s는 무늬 크기(미터), 축마다 다르게 줄 수 있음"""
    q = p/np.float32(s) if np.ndim(s) == 0 else p/A(*s); o = 0; t = 0
    for i in range(oct): c = np.moveaxis(q*2**i+off*7.3+i*11.7, -1, 0); o = o+nd.map_coordinates(_r, c, order=1, mode='grid-wrap')/1.8**i; t += 1/1.8**i
    return (o/t-.5)*2*1.6
def sculpt(fn, lo, hi, res):
    lo, hi = A(*lo), A(*hi); n = np.ceil((hi-lo)/res).astype(int)+1; ax = [lo[i]+np.arange(n[i], dtype=np.float32)*res for i in range(3)]
    p = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = np.concatenate([fn(p[i:i+24]) for i in range(0, n[0], 24)], 0); d = np.pad(d, 1, constant_values=res)
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,)*3); return v.astype(np.float32)+lo-res, f[:, ::-1]

# ---------- 곡선을 따라가는 띠와 가닥 ----------
def spline(P, n):
    P = np.asarray(P, float)
    if len(P) == 2: return np.stack([lerp(P[0], P[1], t) for t in np.linspace(0, 1, n)])
    Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); m = len(P)-1; o = []
    for t in np.linspace(0, m, n): k = min(int(t), m-1); u = t-k; a, b, c, d = Q[k:k+4]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
def prof(vals, n): return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(vals)), vals)
def sweep(P, w, h, n=40, segs=20, up=(0, -1, 0), sq=1.0, fn=None, closed=False, ups=None):
    """P를 따라 옆 반지름 w, up 방향 반지름 h인 단면을 이음. fn(각도, 길이비율)로 굴곡. uv를 함께 돌려줌"""
    P = spline(P, n) if not closed else np.asarray(P, float); n = len(P); w = prof(np.atleast_1d(w), n); h = prof(np.atleast_1d(h), n)
    T = np.roll(P, -1, 0)-np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-9
    up = np.repeat(np.asarray(up, float)[None], n, 0) if ups is None else np.array([[np.interp(t, np.linspace(0, 1, len(ups)), [u[i] for u in ups]) for i in range(3)] for t in np.linspace(0, 1, n)])
    S = np.cross(up, T); S /= np.linalg.norm(S, axis=1, keepdims=True)+1e-9; N = np.cross(T, S); a = np.linspace(0, 2*np.pi, segs, endpoint=False); c, s = np.cos(a), np.sin(a); c = np.sign(c)*np.abs(c)**sq; s = np.sign(s)*np.abs(s)**sq
    t = np.linspace(0, 1, n); k = np.ones((n, segs)) if fn is None else np.array([fn(a, q) for q in t]); V_ = P[:, None]+(S[:, None]*(c[None, :, None]*w[:, None, None])+N[:, None]*(s[None, :, None]*h[:, None, None]))*k[..., None]
    v = V_.reshape(-1, 3); uv = np.stack(np.meshgrid(t, a/(2*np.pi), indexing='ij'), -1).reshape(-1, 2); i, j = np.meshgrid(np.arange(n if closed else n-1), np.arange(segs), indexing='ij'); q = lambda i, j: (i % n)*segs+(j % segs)
    F = np.stack([q(i, j), q(i, j+1), q(i+1, j+1), q(i+1, j)], -1).reshape(-1, 4); f = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    if not closed:
        m = len(v); v = np.vstack([v, P[0], P[-1]]); uv = np.vstack([uv, [0, .5], [1, .5]]); j = np.arange(segs); f = np.vstack([f, np.stack([np.full(segs, m), q(0*j, j+1), j], -1), np.stack([np.full(segs, m+1), (n-1)*segs+j, (n-1)*segs+(j+1) % segs], -1)])
    return v.astype(np.float32), f, uv.astype(np.float32)

class Model:
    def __init__(s, name, bones): s.name = name; s.bones = bones; s.parts = []; s.pal = {}
    def add(s, vf, mat, bone, mirror=False, paint=None, M=None, power=4, lod=.12, sway=None):
        v, f = vf[0], np.asarray(vf[1]); uv = vf[2] if len(vf) > 2 else np.full((len(v), 2), -1, np.float32); v = np.asarray(v, np.float32)
        if M is not None: v = (np.c_[v, np.ones(len(v))] @ np.array(M).T)[:, :3].astype(np.float32)
        p = dict(v=v, f=f, uv=uv, mat=mat, bone=bone, paint=paint, power=power, lod=lod); s.parts.append(p)
        if mirror: q = dict(p); q['v'] = v*A(-1, 1, 1); q['f'] = f[:, ::-1]; q['bone'] = swap(bone); q['mir'] = True; s.parts.append(q)
        return p
    def sd(s, fn, lo, hi, res, mat, bone, **k): return s.add(sculpt(fn, lo, hi, res), mat, bone, **k)
def swap(b):
    if isinstance(b, str): return b[:-2]+('.R' if b.endswith('.L') else '.L') if b[-2:] in ('.L', '.R') else b
    return [swap(x) for x in b]
def skin(m, p):
    v = p['v']; bs = [p['bone']] if isinstance(p['bone'], str) else p['bone']; W = []
    for b in bs:
        h, t = A(*m.bones[b][0]), A(*m.bones[b][1]); d = t-h; k = np.clip(((v-h) @ d)/(d @ d), 0, 1); W.append(1/(L(v-h-k[:, None]*d)+.015)**p['power'])
    W = np.stack(W, 1); W /= W.sum(1, keepdims=True); W[W < .03] = 0; return bs, W/W.sum(1, keepdims=True)

# ---------- 틈, 모서리, 칠 ----------
def normals(v, f):
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); o = np.zeros_like(v)
    for i in range(3): np.add.at(o, f[:, i], n)
    return o/np.maximum(L(o), 1e-12)[:, None]
def curvature(v, f, n, it=(2, 10)):
    """+면 볼록한 모서리, -면 오목한 틈. 좁은 것과 넓은 것 두 가지"""
    N = len(v); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); W = sparse.coo_matrix((np.ones(len(e)*2, np.float32), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (N, N)).tocsr(); W.data[:] = 1; D = sparse.diags(1/np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W
    o = []; q = v.astype(np.float32); k = 0
    for t in it:
        while k < t: q = .5*q+.5*(D @ q); k += 1
        o.append(((v-q)*n).sum(1))
    return o, D
SHADE = {}
def finish(m, ao_dist=.22, samples=24):
    """모든 부품을 한 메시로 합쳐 색까지 칠한 고해상도 물체로"""
    sc = bpy.context.scene; V_, F_, uv, mid, pid = [], [], [], [], []; o = 0
    for i, p in enumerate(m.parts): V_.append(p['v']); F_.append(p['f']+o); uv.append(p['uv']); pid.append(np.full(len(p['v']), i)); o += len(p['v'])
    v = np.concatenate(V_); f = np.concatenate(F_); uv = np.concatenate(uv); pid = np.concatenate(pid); n = normals(v, f)
    me = bpy.data.meshes.new(m.name); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); at = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); ob = bpy.data.objects.new(m.name, me); sc.collection.objects.link(ob)
    mt = bpy.data.materials.new('Paint'); mt.use_nodes = True; me.materials.append(mt)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = ao_dist
    me.color_attributes.active_color = at; bpy.context.view_layer.objects.active = ob; [x.select_set(False) for x in sc.objects]; ob.select_set(True); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    ao = np.empty(len(v)*4, np.float32); at.data.foreach_get('color', ao); ao = ao.reshape(-1, 4)[:, 0]
    (c1, c2), D = curvature(v, f, n); 
    for _ in range(2): ao = .5*ao+.5*(D @ ao)
    col = np.zeros((len(v), 3), np.float32); rough = np.full(len(v), .7, np.float32); metal = np.zeros(len(v), np.float32); glow = np.zeros(len(v), np.float32)
    for i, p in enumerate(m.parts):
        k = pid == i; ctx = dict(v=v[k], n=n[k], uv=uv[k], ao=ao[k], c1=c1[k], c2=c2[k], pal=m.pal, seed=i % 17)
        base = p['paint'](ctx) if p['paint'] else None; r = SHADE[p['mat'].split(':')[0]](ctx, p['mat'].split(':')[-1] if ':' in p['mat'] else None, base); col[k] = r[0]; rough[k] = r[1]; metal[k] = r[2]; glow[k] = r[3] if len(r) > 3 else 0
    me.color_attributes.remove(me.color_attributes['AO']); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(col, 0, 1)**2.2, np.ones(len(v))].astype(np.float32).ravel()); a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[rough, metal, glow, np.ones(len(v))].astype(np.float32).ravel())
    nt = mt.node_tree; b = nt.nodes['Principled BSDF']; c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; k = nt.nodes.new('ShaderNodeVertexColor'); k.layer_name = 'Mask'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(k.outputs[0], sp.inputs[0]); nt.links.new(c.outputs[0], b.inputs['Base Color']); nt.links.new(sp.outputs[0], b.inputs['Roughness']); nt.links.new(sp.outputs[1], b.inputs['Metallic']); nt.links.new(sp.outputs[2], b.inputs['Emission Strength']); nt.links.new(c.outputs[0], b.inputs['Emission Color'])
    print(m.name, 'verts', len(v), 'tris', len(f)); return ob

def cm(x, y): return x[..., None]*y if np.ndim(x) else x*y
def ramp(t, stops):
    """0..1 값을 색 띠로"""
    xs = [s[0] for s in stops]; cs = np.array([hexc(s[1]) if isinstance(s[1], str) else s[1] for s in stops]); return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)
def light(c, top=.5):   # 위에서 받은 빛을 색에 미리 칠함
    return .5+.5*c['n'][:, 2]*top-.12*c['n'][:, 1]
def edge(c, k=1.0): return np.clip(c['c1']*900*k, 0, 1), np.clip(-c['c1']*900*k, 0, 1), np.clip(c['c2']*220*k, -1, 1)
def paintlike(base, c, hi, lo, amp=1.0, var=.10, size=.05):
    """공통 손칠: 어두운 틈, 밝은 모서리, 위쪽 빛, 붓 자국"""
    e, cr, wide = edge(c); t = light(c)+.22*wide+var*noise(c['v'], size, 4, c['seed']); a = sst(c['ao'], .15, .95); t = t*(.35+.65*a)
    x = base*(1+amp*(t-.5)[:, None]*.9); dk = np.clip(1-a, 0, 1)*.75+cr*.5; x = lerp(x, lo, np.clip(dk, 0, .92)[:, None]); return lerp(x, hi, (e*.65*(.4+.6*a)*(.75+.35*noise(c['v'], .02, 2, 3)).clip(0, 1))[:, None])
C3 = lambda b, n: np.broadcast_to(b, (n, 3)).astype(np.float32)
def s_skin(c, h, base):
    b = C3(hexc(c['pal'][h or 'skin']), len(c['v'])) if base is None else base; e, cr, w = edge(c); a = sst(c['ao'], .1, .95); t = light(c)+.12*w+.05*noise(c['v'], .04, 3)
    x = b*(.88+.30*t[:, None]); x = lerp(x, b*A(.70, .42, .36), np.clip((1-a)*.50+cr*.2, 0, .7)[:, None]); return lerp(x, np.minimum(b*1.25+.05, 1), (e*.25)[:, None]), .52, 0
def s_leather(c, h, base):
    b = C3(hexc(c['pal'][h or 'leather']), len(c['v'])) if base is None else base; b = b*(1+.16*noise(c['v'], .035, 4, c['seed']))[:, None]; g = np.clip(noise(c['v'], (.05, .05, .006), 3, 5)-.75, 0, 1)
    x = paintlike(b, c, np.minimum(b*1.9+.10, 1), b*A(.28, .22, .26), 1.05, .12); return lerp(x, b*1.55, g[:, None]*.6), .58, 0
def s_metal(c, h, base):
    b = C3(hexc(c['pal'][h or 'steel']), len(c['v'])) if base is None else base; n = c['n']; e, cr, w = edge(c); r = .55*n[:, 2]+.35*(-n[:, 1])+.25*(-n[:, 0]); band = sst(r, .15, .75); low = sst(-n[:, 2], .1, .9); a = sst(c['ao'], .12, .9)
    v = c['v']; s = noise(v, .045, 4, c['seed']); x = b*(.50+.75*band+.10*s)[:, None]; x = x+low[:, None]*A(.02, .05, .13)*a[:, None]; x = lerp(x, b*A(.20, .19, .30), np.clip((1-a)*.85+cr*.7, 0, .93)[:, None]); scr = np.clip(noise(v, (.004, .05, .05), 2, 9)-.95, 0, 1)*1.5
    x = lerp(x, np.minimum(b*1.35+.28, 1), np.clip(e*.95*(.45+.55*a)+scr*.35, 0, 1)[:, None]); return x, .36, .45
def s_gold(c, h, base):
    b = C3(hexc(c['pal'][h or 'gold']), len(c['v'])) if base is None else base; n = c['n']; e, cr, w = edge(c); r = .6*n[:, 2]-.35*n[:, 1]-.2*n[:, 0]+.08*noise(c['v'], .03, 3); a = sst(c['ao'], .12, .9); x = ramp(sst(r, -.7, .95), [(0, b[0]*A(.42, .25, .16)), (.45, b[0]*A(.80, .62, .42)), (.75, b[0]), (1, np.minimum(b[0]*1.2+A(.1, .12, .15), 1))]); x = lerp(x, b*A(.28, .15, .12), np.clip((1-a)*.8+cr*.75, 0, .92)[:, None]); return lerp(x, A(1, .95, .70), (e*.85)[:, None]), .34, .45
def s_cloth(c, h, base):
    b = C3(hexc(c['pal'][h or 'cloth']), len(c['v'])) if base is None else base; e, cr, w = edge(c); a = sst(c['ao'], .12, .95); wv = .05*np.sin(c['v'][:, 2]*2600)*np.sin((c['v'][:, 0]+c['v'][:, 1])*2600); t = light(c, .45)+.55*w+.09*noise(c['v'], .06, 4, c['seed'])
    x = b*(.62+.72*np.clip(t, 0, 1.2)+wv)[:, None]; x = lerp(x, b*A(.26, .26, .42), np.clip((1-a)*.8+np.clip(-w, 0, 1)*.40+cr*.3, 0, .9)[:, None]); return lerp(x, np.minimum(b*1.5+.08, 1), (np.clip(w, 0, 1)*.28+e*.25)[:, None]), .85, 0
def s_hair(c, h, base):
    b = C3(hexc(c['pal'][h or 'hair']), len(c['v'])) if base is None else base; u = c['uv']; has = u[:, 0] >= 0; ph = np.where(has, u[:, 1]*2*np.pi, 0); st = np.where(has, np.sin(ph*9+noise(c['v'], .05, 2, c['seed'])*2.5)*.5+np.sin(ph*17)*.3, noise(c['v'], (.006, .006, .05), 3)); a = sst(c['ao'], .10, .9); e, cr, w = edge(c)
    t = np.where(has, u[:, 0], .5); sh = np.exp(-((t-.32)/.16)**2)*np.clip(c['n'][:, 2]*.5-c['n'][:, 1]*.7+.25, 0, 1); x = b*(.50+.42*light(c)+.24*st+.16*w)[:, None]; x = x*(1.15-.45*t)[:, None]; x = lerp(x, b*A(.36, .20, .24), np.clip((1-a)*.70+cr*.45, 0, .9)[:, None]); return lerp(x, np.minimum(b*1.35+A(.16, .13, .06), 1), np.clip(sh*(.75+.5*st)*a+e*.25, 0, .85)[:, None]), .48, 0
def s_fur(c, h, base):
    b = C3(hexc(c['pal'][h or 'fur']), len(c['v'])) if base is None else base; u = c['uv']; t = np.where(u[:, 0] >= 0, u[:, 0], .6); a = sst(c['ao'], .05, .85); st = np.sin(u[:, 1]*2*np.pi*7)*.12; x = b*(.55+.60*t+st+.10*light(c))[:, None]; return lerp(x, b*A(.40, .30, .30), ((1-a)*.8)[:, None]), .9, 0
def s_wood(c, h, base):
    b = C3(hexc(c['pal'][h or 'wood']), len(c['v'])) if base is None else base; g = noise(c['v'], (.012, .012, .16), 4, c['seed']); k = np.sin(g*9)*.10; b = b*(1+.20*g+k)[:, None]; return paintlike(b, c, np.minimum(b*1.7+.08, 1), b*A(.25, .2, .24), 1.0, .06), .66, 0
def s_feather(c, h, base):
    b = C3(hexc(c['pal'][h or 'feath']), len(c['v'])) if base is None else base; u = c['uv']; has = u[:, 0] >= 0; ax = np.abs(np.cos(u[:, 1]*2*np.pi)); barb = np.where(has, np.sin((u[:, 0]*46-ax*7))*.07, 0); a = sst(c['ao'], .06, .85); sh = np.where(has, sst(.16-ax, 0, .1), 0)
    x = b*(.68+.45*light(c)+barb)[:, None]; x = lerp(x, b*A(.30, .26, .34), ((1-a)*.85)[:, None]); e, cr, w = edge(c); return lerp(x, np.minimum(b*1.4+.12, 1), np.clip(sh*.35+e*.35, 0, 1)[:, None]), .7, 0
def s_flat(c, h, base): b = C3(hexc(c['pal'][h]), len(c['v'])) if base is None else base; return b*(.55+.45*sst(c['ao'], .05, .7))[:, None], .3, 0
def s_eye(c, h, base): return base*(.45+.55*sst(c['ao'], .02, .55))[:, None], .12, 0
def s_glow(c, h, base): b = C3(hexc(c['pal'][h]), len(c['v'])); return lerp(b, np.minimum(b*1.2+.25, 1), np.clip(-c['n'][:, 1], 0, 1)[:, None]*.6), .3, 0, 1.6
for k in list(globals()):
    if k.startswith('s_'): SHADE[k[2:]] = globals()[k]

# ---------- 사진 ----------
def stage(res=(900, 1200), samples=48, bg=((.16, .20, .24), (.05, .07, .09))):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
    w = s.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .74, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    def area(p, e, z, c, t=(0, 0, 1.0)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = z; l.color = c; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    area((-2.4, -3.2, 4.0), 300, 1.1, (1, .90, .72)); area((3.2, -1.8, 1.6), 60, 2, (.62, .78, 1)); area((1.8, 3.0, 2.8), 200, 1.0, (.80, .92, 1)); area((-2.6, 2.4, 1.8), 130, 1.0, (1, .78, .50))
def shot(path, loc_, tgt, lens=70):
    s = bpy.context.scene; c = s.camera
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c
    c.data.lens = lens; c.location = loc_; c.rotation_euler = (Vector(tgt)-Vector(loc_)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = path; bpy.ops.render.render(write_still=True)
