"""캐릭터 제작 공용 도구. 캐릭터는 -Y를 보고, Z가 위, T자세. 왼쪽이 +X. 단위는 미터."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

V = Vector
def lerp(a, b, t): return a + (b - a) * t
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))

def spline(pts, n):
    """Catmull-Rom으로 점들을 부드럽게 잇기"""
    P = [V(p) for p in pts]
    if len(P) < 3: return [P[0].lerp(P[-1], i / (n - 1)) for i in range(n)]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []; m = len(P) - 3
    for i in range(n):
        t = i / (n - 1) * m; k = min(int(t), m - 1); u = t - k
        a, b, c, d = P[k:k+4]
        out.append(0.5 * ((2*b) + (c-a)*u + (2*a-5*b+4*c-d)*u*u + (3*b-a-3*c+d)*u**3))
    return out

def curve1(vals, n):
    xs = np.linspace(0, 1, len(vals)); return np.interp(np.linspace(0, 1, n), xs, vals)

class Char:
    def __init__(self, name, palette, bones):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name = name; self.palette = palette; self.bones = bones  # {name:(head,tail,parent)}
        self.parts = []
    # ---- 저수준 ----
    def add(self, verts, faces, mat, bone, sub=0, sharp=40, solid=0, bevel=0, grad=None, power=5, mirror=False, group='body'):
        assert mat in self.palette, mat
        me = bpy.data.meshes.new('p'); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
        ob = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(ob)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        if solid: m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = solid; m.offset = 0
        if bevel: m = ob.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(35)
        if sub: m = ob.modifiers.new('u', 'SUBSURF'); m.levels = sub
        dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob)
        vs = [v.co.copy() for v in me2.vertices]; fs = [tuple(p.vertices) for p in me2.polygons]
        zs = [v.z for v in vs]; lo, hi = (min(zs), max(zs)) if grad is None else grad
        part = dict(v=vs, f=fs, mat=mat, bone=bone, lo=lo, hi=hi, sharp=sharp, power=power, group=group)
        self.parts.append(part)
        if mirror: self.parts.append(self.mirrored(part))
        return part
    @staticmethod
    def swap(b):
        if isinstance(b, str): return b[:-2] + ('.R' if b.endswith('.L') else '.L') if b[-2:] in ('.L', '.R') else b
        return [Char.swap(x) for x in b]
    def mirrored(self, p):
        q = dict(p); q['v'] = [V((-v.x, v.y, v.z)) for v in p['v']]; q['f'] = [tuple(reversed(f)) for f in p['f']]; q['bone'] = self.swap(p['bone']); return q
    # ---- 도형 ----
    def tube(self, path, ra, rb=None, mat=None, bone=None, segs=12, n=None, up=(0, 1, 0), sq=1.0, cap=True, folds=0, foldn=6, arc=None, **k):
        """path를 따라 타원 단면을 이은 관. ra는 옆, rb는 up 방향 반지름. sq<1이면 네모에 가까움. arc=(시작,끝)도이면 열린 면"""
        n = n or len(path); P = spline(path, n) if n != len(path) else [V(p) for p in path]
        ra = curve1(np.atleast_1d(ra), n) if len(np.atleast_1d(ra)) != n else ra
        rb = ra if rb is None else (curve1(np.atleast_1d(rb), n) if len(np.atleast_1d(rb)) != n else rb)
        up = V(up); vs = []; fs = []
        A = [2*math.pi*i/segs for i in range(segs)] if arc is None else [math.radians(lerp(arc[0], arc[1], i/(segs-1))) for i in range(segs)]
        for i, p in enumerate(P):
            t = (P[min(i+1, n-1)] - P[max(i-1, 0)]).normalized()
            s = up.cross(t); s = s.normalized() if s.length > 1e-4 else V((1, 0, 0)); u = t.cross(s).normalized()
            for a in A:
                c, d = math.cos(a), math.sin(a)
                c = math.copysign(abs(c)**sq, c); d = math.copysign(abs(d)**sq, d)
                f = 1 + folds * (i/(n-1)) * math.sin(a*foldn)
                vs.append(p + s*c*ra[i]*f + u*d*rb[i]*f)
        S = segs
        for i in range(n-1):
            for j in range(S if arc is None else S-1):
                a, b = i*S+j, i*S+(j+1) % S; fs.append((a, b, b+S, a+S))
        if cap and arc is None:
            for i, sg in ((0, -1), (n-1, 1)):
                c = len(vs); t = (P[min(i+1, n-1)] - P[max(i-1, 0)]).normalized()
                vs.append(P[i] + t*sg*min(ra[i], rb[i])*0.35)
                for j in range(S): fs.append((i*S+j, i*S+(j+1) % S, c))
        return self.add(vs, fs, mat, bone, **k)
    def ball(self, c, r, mat, bone, seg=16, ring=10, rot=None, fn=None, **k):
        r = (r, r, r) if np.isscalar(r) else r; vs = []; fs = []; c = V(c)
        M = Matrix.Rotation(0, 3, 'X') if rot is None else rot
        for i in range(ring+1):
            ph = math.pi*i/ring
            for j in range(seg):
                a = 2*math.pi*j/seg; v = V((math.sin(ph)*math.cos(a)*r[0], math.sin(ph)*math.sin(a)*r[1], math.cos(ph)*r[2]))
                vs.append(c + M @ (fn(v) if fn else v))
        for i in range(ring):
            for j in range(seg): a, b = i*seg+j, i*seg+(j+1) % seg; fs.append((a, b, b+seg, a+seg))
        return self.add(vs, fs, mat, bone, **k)
    def box(self, c, s, mat, bone, rot=None, bevel=0.01, **k):
        M = rot or Matrix.Identity(3); c = V(c)
        vs = [c + M @ V((x*s[0]/2, y*s[1]/2, z*s[2]/2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        return self.add(vs, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], mat, bone, bevel=bevel, **k)
    def plate(self, poly, th, mat, bone, M=None, bulge=0, bevel=0.008, **k):
        """poly: (x,z) 다각형을 y방향 두께로. bulge만큼 가운데가 앞(-y)으로 나옴"""
        M = M or Matrix.Identity(4); n = len(poly); cx = sum(p[0] for p in poly)/n; cz = sum(p[1] for p in poly)/n
        vs = []; fs = []; R = [1, .66, .33]
        for side in (-1, 1):
            for r in R:
                for x, z in poly: vs.append(M @ V((lerp(cx, x, r), side*th/2 - bulge*(1-r*r), lerp(cz, z, r))))
            vs.append(M @ V((cx, side*th/2 - bulge, cz)))
        o = 3*n+1
        for s in (0, o):
            for q in range(2):
                for j in range(n): a, b = s+q*n+j, s+q*n+(j+1) % n; fs.append((a, b, b+n, a+n))
            for j in range(n): fs.append((s+2*n+j, s+2*n+(j+1) % n, s+3*n))
        for j in range(n): fs.append((j, (j+1) % n, o+(j+1) % n, o+j))
        return self.add(vs, fs, mat, bone, bevel=bevel, **k)
    def lathe(self, prof, c, mat, bone, seg=20, rot=None, **k):
        """prof: (반지름, 높이) 목록을 Z축으로 돌림"""
        M = rot or Matrix.Identity(3); c = V(c); vs = []; fs = []
        for r, z in prof:
            for j in range(seg): a = 2*math.pi*j/seg; vs.append(c + M @ V((r*math.cos(a), r*math.sin(a), z)))
        for i in range(len(prof)-1):
            for j in range(seg): a, b = i*seg+j, i*seg+(j+1) % seg; fs.append((a, b, b+seg, a+seg))
        return self.add(vs, fs, mat, bone, **k)
    def torus(self, c, R, r, mat, bone, rot=None, seg=24, rs=8, sx=1, **k):
        M = rot or Matrix.Identity(3); c = V(c); vs = []; fs = []
        for i in range(seg):
            a = 2*math.pi*i/seg
            for j in range(rs):
                b = 2*math.pi*j/rs; q = R + r*math.cos(b); vs.append(c + M @ V((q*math.cos(a)*sx, q*math.sin(a), r*math.sin(b))))
        for i in range(seg):
            for j in range(rs): a = i*rs+j; b = i*rs+(j+1) % rs; e = ((i+1) % seg)*rs; fs.append((a, b, e+(j+1) % rs, e+j))
        return self.add(vs, fs, mat, bone, **k)
    def lock(self, path, w, th, mat='hair', bone='Head', n=7, up=(0, -1, 0), **k):
        """머리카락 한 가닥, 깃털 등 끝이 뾰족한 납작한 가닥"""
        prof = np.sin(np.linspace(0.45, math.pi-0.02, n))**0.8
        k.setdefault('sub', 1)
        return self.tube(path, prof*w, prof*th, mat, bone, segs=6, n=n, up=up, **k)
    # ---- 머리와 얼굴 ----
    def head(self, c=(0, -0.01, 1.47), r=(0.185, 0.185, 0.205), jaw=0.3, skin='skin'):
        self.hc = V(c); self.hr = r; self.jaw = jaw; vs = []; fs = []; S = 28; N = 18
        for i in range(N+1):
            h = -math.cos(math.pi*i/N)
            for j in range(S):
                a = 2*math.pi*j/S; w, d = self.hw(h); y = math.sin(a)
                vs.append(self.hc + V((w*math.cos(a), d*y*(1 if y < 0 else 1.05), h*r[2])))
        for i in range(N):
            for j in range(S): a, b = i*S+j, i*S+(j+1) % S; fs.append((a, b, b+S, a+S))
        self.add(vs, fs, skin, 'Head')
    def hw(self, h):
        b = (max(0, 1-abs(h)**2.4))**(1/2.4); j = max(0, -h)
        return self.hr[0]*b*(1-self.jaw*j**1.4), self.hr[1]*b*(1-0.12*j**1.5)
    def face_y(self, x, z, off=0):
        h = max(-.99, min(.99, (z-self.hc.z)/self.hr[2])); w, d = self.hw(h)
        return self.hc.y - (d*math.sqrt(max(0, 1-(x/w)**2)) + off)
    def decal(self, poly, off, mat, bone='Head', mirror=False, **k):
        """얼굴 곡면에 붙는 얇은 면. poly는 머리 중심 기준 (x,z)"""
        n = len(poly); cx = sum(p[0] for p in poly)/n; cz = sum(p[1] for p in poly)/n; vs = []; fs = []
        for r in (1, .5):
            for x, z in poly:
                X, Z = lerp(cx, x, r), lerp(cz, z, r)+self.hc.z; vs.append((X, self.face_y(X, Z, off if r < 1 else off*0.6), Z))
        vs.append((cx, self.face_y(cx, cz+self.hc.z, off), cz+self.hc.z))
        for j in range(n): fs += [(j, (j+1) % n, n+(j+1) % n, n+j), (n+j, n+(j+1) % n, 2*n)]
        # 바깥(-Y)을 보게 방향 고정
        area = sum(poly[i][0]*poly[(i+1) % n][1]-poly[(i+1) % n][0]*poly[i][1] for i in range(n))
        if area < 0: fs = [tuple(reversed(f)) for f in fs]
        part = dict(v=[V(v) for v in vs], f=fs, mat=mat, bone=bone, lo=hc_lo(vs), hi=hc_hi(vs), sharp=180, power=5, group='body')
        self.parts.append(part)
        if mirror: self.parts.append(self.mirrored(part))
    def face(self, eye='eye', ex=0.072, ez=-0.035, ew=0.036, eh=0.05, brow='brow', browt=0.1, mouth=0.0, female=False, blush=True):
        E = lambda cx, cz, a, b, n=16, sq=1: [(cx+a*math.copysign(abs(math.cos(t))**sq, math.cos(t)), cz+b*math.copysign(abs(math.sin(t))**sq, math.sin(t))) for t in [2*math.pi*i/n for i in range(n)]]
        self.decal(E(ex, ez, ew, eh, sq=.85), .003, 'white', mirror=True)
        self.decal(E(ex-.003, ez-.002, ew*.74, eh*.84), .0055, eye, mirror=True)
        self.decal(E(ex-.003, ez+.002, ew*.42, eh*.52), .0075, 'dark', mirror=True)
        for s in (-1, 1): self.decal(E(s*(ex-.003)+.011, ez+.02, .009, .012, 10), .0095, 'shine')
        # 윗눈꺼풀 선
        t = np.linspace(math.radians(172), math.radians(-2), 9)
        out = [(ex+(ew+.006)*math.cos(a), ez+(eh+.008)*max(0, math.sin(a))**.8+.002) for a in t]
        inn = [(ex+(ew-.004)*math.cos(a), ez+(eh-.007)*max(0, math.sin(a))**.8+.004) for a in t]
        if female: out[-1] = (ex+ew+.018, ez+.022); out[-2] = (ex+ew+.012, ez+.032)
        self.strip(out, inn, .0085, 'dark')
        # 눈썹
        bz = ez+eh+.028; xs = np.linspace(ex-.034, ex+.042, 7); th = np.array([.35, .9, 1, .95, .8, .55, .1])*(.0065 if female else .0105)
        mid = [bz+(x-ex)*browt*2-((x-ex)/.04)**2*.006+(.002 if female else 0) for x in xs]
        self.strip([(x, m+t) for x, m, t in zip(xs, mid, th)], [(x, m-t) for x, m, t in zip(xs, mid, th)], .009, brow)
        if blush: self.decal(E(ex+.036, ez-.062, .024, .012), .0022, 'blush', mirror=True)
        # 코와 입
        zc = self.hc.z-.07
        self.ball((0, self.face_y(0, zc)+.004, zc), (.016, .02, .017), 'skin', 'Head', seg=10, ring=6)
        xs = np.linspace(-.03, .03, 9); m = -.118
        self.strip([(x, m+mouth*(abs(x)/.03)**2*.014+.0035*(1-(abs(x)/.031)**2)) for x in xs], [(x, m+mouth*(abs(x)/.03)**2*.014-.0035*(1-(abs(x)/.031)**2)) for x in xs], .004, 'mouth', mirror=False)
        self.ball((self.hr[0]*.98, self.hc.y+.015, self.hc.z-.04), (.022, .036, .05), 'skin', 'Head', seg=10, ring=8, mirror=True)
    def strip(self, top, bot, off, mat, mirror=True):
        n = len(top); vs = []
        for row in (top, bot):
            for x, z in row: Z = z+self.hc.z; vs.append(V((x, self.face_y(x, Z, off), Z)))
        fs = [(j+n, j+n+1, j+1, j) for j in range(n-1)]
        if top[0][0] > top[-1][0]: fs = [tuple(reversed(f)) for f in fs]
        part = dict(v=vs, f=fs, mat=mat, bone='Head', lo=hc_lo(vs), hi=hc_hi(vs)+1e-4, sharp=180, power=5, group='body'); self.parts.append(part)
        if mirror: self.parts.append(self.mirrored(part))
    def haircap(self, mat='hair', grow=1.07, line=lambda a: 0.35, zoff=0.008, **k):
        """머리 덮개. line(각도)은 앞(0)부터 뒤(pi)까지의 머리선 높이 h"""
        S = 32; N = 12; vs = []; fs = []; r = self.hr
        for i in range(N+1):
            for j in range(S):
                a = 2*math.pi*j/S; dfront = abs((a-1.5*math.pi+math.pi) % (2*math.pi)-math.pi)
                h = math.cos(lerp(0, math.acos(line(dfront)), i/N)); w, d = self.hw(h*.97)
                g = grow if i < N else grow*.97
                vs.append(self.hc + V((w*g*math.cos(a), d*g*math.sin(a)*1.02+.004, h*r[2]*grow+zoff)))
        for i in range(N):
            for j in range(S): a, b = i*S+j, i*S+(j+1) % S; fs.append((a, b, b+S, a+S))
        self.add(vs, fs, mat, 'Head', solid=.012, **k)
    # ---- 몸 ----
    def hand(self, wx, z, mat, sc=1.0, side=1, y=0.0):
        """주먹 쥔 손. 쥐는 축은 Y(앞)"""
        b = 'Hand.L'; m = dict(mat=mat, bone=b, sub=1, mirror=(side == 0)); f = lambda x, yy, zz: ((wx+x*sc), y+yy*sc, z+zz*sc)
        start = len(self.parts)
        self.ball(f(.045, 0, .002), (.056*sc, .052*sc, .032*sc), mat, b, seg=12, ring=8, mirror=side == 0)
        for i, yy in enumerate((-.036, -.012, .012, .035)):
            l = (.95, 1.06, 1, .85)[i]
            self.tube([f(.07, yy, .006), f(.102*l, yy, -.008), f(.104*l, yy, -.045), f(.066, yy, -.06), f(.045, yy, -.045)], [.0155*sc]*5, None, segs=8, n=8, **m)
        self.tube([f(.012, -.038, -.005), f(.045, -.066, -.022), f(.078, -.058, -.05)], [.019*sc, .018*sc, .013*sc], None, segs=8, n=5, **m)
        if side == -1:
            for i in range(start, len(self.parts)): self.parts[i] = self.mirrored(self.parts[i])

def hc_lo(vs): return min(v[2] for v in vs)
def hc_hi(vs): return max(v[2] for v in vs)

# ---------- 뼈대 ----------
def skeleton(sw=0.17, hw=0.085, arm=0.235, fore=0.215, zs=1.16, extra=None):
    """유니티 Humanoid에 바로 맞는 뼈대"""
    B = {
        'Root': ((0, 0, 0), (0, .12, 0), None),
        'Hips': ((0, 0, .72), (0, 0, .82), 'Root'), 'Spine': ((0, 0, .82), (0, 0, .98), 'Hips'), 'Chest': ((0, 0, .98), (0, 0, 1.2), 'Spine'),
        'Neck': ((0, 0, 1.2), (0, 0, 1.28), 'Chest'), 'Head': ((0, 0, 1.28), (0, 0, 1.68), 'Neck'),
        'Shoulder.L': ((.04, 0, zs), (sw, 0, zs), 'Chest'), 'UpperArm.L': ((sw, 0, zs), (sw+arm, .004, zs), 'Shoulder.L'),
        'LowerArm.L': ((sw+arm, .004, zs), (sw+arm+fore, 0, zs), 'UpperArm.L'), 'Hand.L': ((sw+arm+fore, 0, zs), (sw+arm+fore+.1, 0, zs), 'LowerArm.L'),
        'UpperLeg.L': ((hw, 0, .70), (hw, -.006, .39), 'Hips'), 'LowerLeg.L': ((hw, -.006, .39), (hw, .005, .09), 'UpperLeg.L'),
        'Foot.L': ((hw, .005, .09), (hw, -.13, .03), 'LowerLeg.L'),
    }
    for k in list(B):
        if k.endswith('.L'):
            h, t, p = B[k]; B[k[:-2]+'.R'] = ((-h[0], h[1], h[2]), (-t[0], t[1], t[2]), p[:-2]+'.R' if p.endswith('.L') else p)
    B.update(extra or {}); return B

def segdist(p, a, b):
    ab = b-a; t = max(0, min(1, (p-a).dot(ab)/ab.length_squared)); return (p-(a+ab*t)).length

# ---------- 합치기 ----------
CELL = 32
def finalize(ch, metal=(), glow=()):
    """부품을 합쳐 메시 하나, 재질 최대 셋(기본, 금속, 발광), 팔레트 텍스처 한 장으로"""
    names = list(ch.palette); cols = 8; rows = math.ceil(len(names)/cols); W, H = cols*CELL, max(1, rows)*CELL*2
    img = bpy.data.images.new(ch.name+'_Palette', W, H); px = np.ones((H, W, 4), np.float32)
    for i, nme in enumerate(names):
        c = np.array(hexrgb(ch.palette[nme])); cx, cy = i % cols, i//cols
        t = np.linspace(0, 1, CELL*2)[:, None]
        cool = c*np.array([.60, .58, .72]); warm = np.clip(c*1.10+np.array([.035, .03, .01]), 0, 1)
        if nme in glow or nme in ('white', 'shine', 'dark', 'mouth', 'eye'): cool = c*.86; warm = np.clip(c*1.05, 0, 1)
        if nme.startswith('skin'): cool = c*np.array([.90, .80, .80])
        g = np.where(t < .55, cool+(c-cool)*(t/.55), c+(warm-c)*((t-.55)/.45))
        px[cy*CELL*2:(cy+1)*CELL*2, cx*CELL:(cx+1)*CELL, :3] = g[:, None, :]
    img.pixels.foreach_set(px.ravel()); img.update()
    mats = []
    for suffix, mt, ro, em in (('Main', 0, .72, 0), ('Metal', .85, .34, 0), ('Glow', 0, .4, 2.5)):
        m = bpy.data.materials.new(f'{ch.name}_{suffix}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.links.new(tx.outputs[0], b.inputs['Base Color'])
        b.inputs['Metallic'].default_value = mt; b.inputs['Roughness'].default_value = ro
        if em: nt.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = em
        mats.append(m)
    # 뼈대
    ad = bpy.data.armatures.new(ch.name+'_Rig'); arm = bpy.data.objects.new(ch.name+'_Rig', ad); sc = bpy.context.scene; sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in ch.bones.items(): e = ad.edit_bones.new(n); e.head = h; e.tail = t
    for n, (h, t, p) in ch.bones.items():
        if p: ad.edit_bones[n].parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    seg = {n: (V(h), V(t)) for n, (h, t, p) in ch.bones.items()}
    verts = []; faces = []; fmat = []; uvs = []; wts = []
    sharp_edges = []
    for p in ch.parts:
        i = names.index(p['mat']); cx, cy = i % cols, i//cols; o = len(verts); L = max(1e-4, p['hi']-p['lo'])
        mi = 1 if p['mat'] in metal else 2 if p['mat'] in glow else 0
        for v in p['v']:
            verts.append(v)
            if isinstance(p['bone'], str): wts.append({p['bone']: 1.0})
            else:
                w = {b: 1/(segdist(v, *seg[b])+.012)**p['power'] for b in p['bone']}; s = sum(w.values())
                w = {b: x/s for b, x in w.items() if x/s > .02}; s = sum(w.values()); wts.append({b: x/s for b, x in w.items()})
        for f in p['f']:
            faces.append(tuple(o+a for a in f)); fmat.append(mi)
            for a in f:
                t = max(0, min(1, (p['v'][a].z-p['lo'])/L)); uvs.append(((cx+.5)*CELL/W, (cy*CELL*2+2+t*(CELL*2-4))/H))
    me = bpy.data.meshes.new(ch.name); me.from_pydata([tuple(v) for v in verts], [], faces)
    uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', np.array(uvs, np.float32).ravel())
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', fmat); me.polygons.foreach_set('use_smooth', [True]*len(faces)); me.update()
    me.set_sharp_from_angle(angle=math.radians(42))
    ob = bpy.data.objects.new(ch.name, me); sc.collection.objects.link(ob); ob.parent = arm
    for b in ch.bones: ob.vertex_groups.new(name=b)
    for vi, w in enumerate(wts):
        for b, x in w.items(): ob.vertex_groups[b].add([vi], x, 'REPLACE')
    md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    tris = sum(len(f)-2 for f in faces)
    print(f'{ch.name}: verts {len(verts)} tris {tris} bones {len(ch.bones)}')
    return arm, ob, img

# ---------- 자세 ----------
def pose(arm, rots, locs=None, world=None):
    """rots: {뼈: (x,y,z)도}. 축은 T자세의 월드 축 기준"""
    from mathutils import Euler
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    for b, r in rots.items():
        if b not in arm.pose.bones: continue
        pb = arm.pose.bones[b]; R = pb.bone.matrix_local.to_quaternion()
        q = r if isinstance(r, Quaternion) else Euler([math.radians(a) for a in r], 'YZX' if b.startswith('UpperArm') else 'XYZ').to_quaternion()
        pb.rotation_quaternion = R.inverted() @ q @ R
    for b, l in (locs or {}).items():
        if b in arm.pose.bones: pb = arm.pose.bones[b]; pb.location = pb.bone.matrix_local.to_quaternion().inverted() @ V(l)

    if world:
        for b, r in world.items():
            if b not in arm.pose.bones: continue
            bpy.context.view_layer.update(); pb = arm.pose.bones[b]; q = Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
            pb.matrix = Matrix.Translation(pb.matrix.translation) @ (q @ pb.bone.matrix_local.to_quaternion()).to_matrix().to_4x4()
    bpy.context.view_layer.update()

# ---------- 렌더 ----------
def studio(res=(700, 900), samples=32, bg='#2a2f3a', transparent=False, floor=True):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = res; s.render.film_transparent = transparent
    s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .70, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    def area(loc, e, size, col, tgt=(0, 0, .9)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = loc
        o.rotation_euler = (V(tgt)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-2.2, -3, 3.2), 210, 1.6, (1, .95, .86)); area((2.8, -2, 1.6), 60, 2, (.75, .85, 1)); area((1.2, 3, 2.6), 190, 1.2, (.85, .92, 1))
    if floor:
        me = bpy.data.meshes.new('fl'); R = 30; me.from_pydata([(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('Floor', me); s.collection.objects.link(o)
        m = bpy.data.materials.new('fl'); m.use_nodes = True; c = hexrgb(bg); m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = tuple(x**2.2 for x in c)+(1,); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m)
def shot(path, loc, tgt, lens=70):
    s = bpy.context.scene; cam = s.camera
    if not cam: cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (V(tgt)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = path; bpy.ops.render.render(write_still=True)
