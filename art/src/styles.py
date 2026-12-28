"""그림체 비교안. python styles.py 스타일 캐릭터 출력폴더 → 정면 그림(front)과 게임 시점 그림(game)
같은 부품을 뼈대별로 늘이고 줄여 비율을 바꾸고, 색과 재질과 선을 다르게 입힌다."""
import sys, os, math, colorsys
import numpy as np, bpy
import kit, chars
from kit import *

# head: 머리 배율(x,y,z), leg/torso/arm: 길이, thick: 팔다리 굵기, body: 몸통 폭, hand/foot: 크기, weapon: 무기 배율
S = {
 'A': dict(),
 'B': dict(head=(1.42, 1.38, 1.30), leg=.50, torso=.66, arm=.62, thick=1.02, body=(.98, 1.0), hand=1.05, foot=1.05, weapon=.80, eye=(1.12, 1.22)),
 'C': dict(head=(.74, .76, .78), leg=1.24, torso=1.10, arm=1.12, thick=.90, body=(.96, .92), hand=.86, foot=.96, weapon=1.08, eye=(1.12, .92)),
 'D': dict(head=(1.0, 1.0, .96), leg=.86, torso=.94, arm=.94, thick=1.08, body=(1.04, 1.02), hand=1.15, foot=1.1, weapon=1.05),
 'E': dict(head=(.60, .68, .70), leg=1.22, torso=1.14, arm=1.16, thick=1.0, body=(1.08, 1.04), hand=.90, foot=1.0, weapon=1.12, eye=(.80, .36)),
 'F': dict(head=(1.18, 1.10, 1.02), leg=.66, torso=.80, arm=.80, thick=1.15, body=(1.0, 1.05), hand=1.15, foot=1.1, weapon=1.0),
}

def tone(style, h):
    r, g, b = hexrgb(h); H, L, Sa = colorsys.rgb_to_hls(r, g, b)
    if style == 'B': L = L*.78+.20; Sa = min(1, Sa*1.10)
    if style == 'C': Sa = min(1, Sa*1.25); L = L*.98+.02
    if style == 'D': L = L*.92+.05; Sa *= .86; H = (H+(.09-H)*.06) if H < .5 else H
    if style == 'E': Sa *= .60; L = L*.74
    if style == 'F': Sa = min(1, Sa*1.18); L = L*.95+.04
    return '#%02x%02x%02x' % tuple(int(round(max(0, min(1, x))*255)) for x in colorsys.hls_to_rgb(H, L, Sa))

# ---------- 만들기 전에 도형 함수 바꾸기 ----------
def patch(style):
    C = kit.Char; face = C.face
    ex, ey = S[style].get('eye', (1, 1))
    def f(self, **k):
        k['ew'] = k.get('ew', .036)*ex; k['eh'] = k.get('eh', .05)*ey
        if style == 'E': k.update(blush=False, female=False, mouth=0, ez=-.02, browt=.16)
        if style == 'C': k.update(blush=False)
        if style in 'DF':   # 점 눈과 눈썹만
            for s in (-1, 1):
                if style == 'D':
                    self.decal([(s*.072+.019*math.cos(a), -.04+.034*math.sin(a)) for a in [math.pi*(i+.5)/4 for i in range(8)]], .006, 'dark')
                    self.decal([(s*.045, .018), (s*.105, .030), (s*.105, .042), (s*.045, .032)], .008, 'brow')
                else: self.decal([(s*.076-.012, -.075), (s*.076+.012, -.075), (s*.076+.012, -.02), (s*.076-.012, -.02)], .012, 'dark')
            return
        face(self, **k)
    C.face = f
    if style == 'D':
        add, tube, ball, lathe, torus = C.add, C.tube, C.ball, C.lathe, C.torus
        def add2(self, v, fc, m, b, **k): k.update(sub=0, bevel=0); return add(self, v, fc, m, b, **k)
        def tube2(self, path, ra, rb=None, mat=None, bone=None, segs=12, n=None, **k):
            k['folds'] = 0; n = n or len(path)
            return tube(self, path, ra, rb, mat, bone, segs=max(4, round(segs*.45)), n=max(2 if len(path) == 2 else 3, round(n*.55)), **k)
        C.add = add2; C.tube = tube2
        C.ball = lambda self, c, r, m, b, seg=16, ring=10, **k: ball(self, c, r, m, b, seg=max(5, round(seg*.45)), ring=max(3, round(ring*.45)), **k)
        C.lathe = lambda self, p, c, m, b, seg=20, **k: lathe(self, p, c, m, b, seg=max(6, round(seg*.4)), **k)
        C.torus = lambda self, c, R, r, m, b, seg=24, rs=8, **k: torus(self, c, R, r*1.1, m, b, seg=max(8, round(seg*.4)), rs=4, **k)

def weights(c, seg, p, v):
    if isinstance(p['bone'], str): return {p['bone']: 1.0}
    w = {b: 1/(segdist(v, *seg[b])+.012)**p['power'] for b in p['bone']}; s = sum(w.values()); return {b: x/s for b, x in w.items()}

def reshape(c, st, fn=None):
    if not st: return
    bx, by = st['body']; k = st['thick']
    def scale(n):
        b = n.split('.')[0]
        if fn: return fn(b)
        if b == 'Root': return V((1, 1, 1))
        if b in ('Head', 'Hair1'): return V(st['head'])
        if b in ('UpperLeg', 'LowerLeg'): return V((k, k, st['leg']))
        if b == 'Foot': return V((st['foot'],)*3)
        if b in ('UpperArm', 'LowerArm'): return V((st['arm'], k, k))
        if b == 'Hand': return V((st['hand'],)*3)
        if b == 'Shoulder': return V((bx, k, k))
        if b in ('Hips', 'Spine', 'Chest'): return V((bx, by, st['torso']))
        if b == 'Neck': return V((.9*k, .9*k, st['torso']))
        if b.startswith(('Cape', 'Coat')): return V((bx, by, (st['torso']+st['leg'])/2))
        return V((st['weapon'],)*3)
    old = c.bones; new = {}
    def m(n, v): return new[n][0]+V([a*b for a, b in zip(scale(n), V(v)-V(old[n][0]))])
    left = list(old)
    while left:
        for n in list(left):
            h, t, p = old[n]
            if p and p not in new: continue
            new[n] = (V(h),) if p is None else (m(p, h),); new[n] = (new[n][0], m(n, t)); left.remove(n)
    dz = .09*st['foot']-new['Foot.L'][0].z
    seg = {n: (V(h), V(t)) for n, (h, t, p) in old.items()}
    for p in c.parts:
        p['v'] = [sum((m(b, v)*w for b, w in weights(c, seg, p, v).items()), V((0, 0, 0)))+V((0, 0, dz)) for v in p['v']]
        z = [v.z for v in p['v']]; p['lo'], p['hi'] = min(z), max(z)+1e-5
    c.bones = {n: (tuple(new[n][0]+V((0, 0, dz if n != 'Root' else 0))), tuple(new[n][1]+V((0, 0, dz if n != 'Root' else 0))), old[n][2]) for n in old}

def decimate(c):
    for p in c.parts:
        if len(p['f']) < 110 or p['sharp'] == 180: continue
        me = bpy.data.meshes.new('d'); me.from_pydata([tuple(v) for v in p['v']], [], p['f']); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob)
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = max(.16, 70/len(p['f'])); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        p['v'] = [v.co.copy() for v in m2.vertices]; p['f'] = [tuple(q.vertices) for q in m2.polygons]; bpy.data.objects.remove(ob)

def voxelize(c, q=.036):
    """부품 겉면을 격자에 담아 뼈마다 네모 칸으로 바꿈"""
    seg = {n: (V(h), V(t)) for n, (h, t, p) in c.bones.items()}; grid = {}
    prio = {'dark': 40, 'slit': 6, 'eyeglow': 60, 'gold': 1.6, 'beak': 4, 'string': .0, 'white': .5, 'wood': 4, 'wood2': 4}
    rng = np.random.default_rng(1)
    for p in c.parts:
        vs = np.array([tuple(v) for v in p['v']]); W = prio.get(p['mat'], 1)
        if W == 0: continue
        bones = [max(weights(c, seg, p, v).items(), key=lambda a: a[1])[0] for v in p['v']] if not isinstance(p['bone'], str) else None
        for f in p['f']:
            for i in range(1, len(f)-1):
                a, b, d = vs[f[0]], vs[f[i]], vs[f[i+1]]; ar = np.linalg.norm(np.cross(b-a, d-a))/2; n = max(1, int(ar/(q*q)*14))
                r = rng.random((n, 2)); fl = r.sum(1) > 1; r[fl] = 1-r[fl]; P = a+(b-a)*r[:, :1]+(d-a)*r[:, 1:]
                bn = p['bone'] if bones is None else bones[f[0]]; o = np.array(tuple(seg[bn][0])) if bn.split('.')[0] in ('Hand', 'Weapon', 'Bow', 'Falcon', 'Shield') else 0
                for cell in map(tuple, np.floor(P/q).astype(int)):
                    g = grid.setdefault(bn, {}).setdefault(cell, {}); g[p['mat']] = g.get(p['mat'], 0)+W*ar/n
    c.parts = []; D = [((1,0,0),(1,3,7,5)), ((-1,0,0),(0,4,6,2)), ((0,1,0),(2,6,7,3)), ((0,-1,0),(0,1,5,4)), ((0,0,1),(4,5,7,6)), ((0,0,-1),(0,2,3,1))]
    for bn, cells in grid.items():
        cells = {k: g for k, g in cells.items() if sum(g.values()) > q*q*.10}
        by = {}
        for (x, y, z), g in cells.items(): by.setdefault(max(g, key=g.get), []).append((x, y, z))
        for mat, L in by.items():
            vs = []; fs = []
            for x, y, z in L:
                for d, idx in D:
                    if (x+d[0], y+d[1], z+d[2]) in cells: continue
                    o = len(vs); vs += [V(((x+(i & 1))*q, (y+(i >> 1 & 1))*q, (z+(i >> 2))*q)) for i in idx]; fs.append((o, o+1, o+2, o+3))
            if vs: c.parts.append(dict(v=vs, f=fs, mat=mat, bone=bn, lo=min(v.z for v in vs)-.3, hi=max(v.z for v in vs)+.05, sharp=0, power=5, group='body'))

# ---------- 재질 ----------
def painted(ob, scale=1.0):
    """손으로 칠한 듯한 색: 붓 자국, 모서리 닳음, 틈 어둠"""
    for m in ob.data.materials:
        nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']; tx = next(n for n in N if n.type == 'TEX_IMAGE'); metal = 'Metal' in m.name
        co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 4); L.new(co.outputs['Object'], mp.inputs[0])
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 7; no.inputs['Roughness'].default_value = .68; no.inputs['Distortion'].default_value = 1.4; L.new(mp.outputs[0], no.inputs['Vector'])
        def ramp(src, stops):
            r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0][0], (stops[0][1],)*3+(1,); e[1].position, e[1].color = stops[1][0], (stops[1][1],)*3+(1,); L.new(src, r.inputs[0]); return r.outputs[0]
        def mul(a, c, bl='MULTIPLY', f=1):
            x = N.new('ShaderNodeMixRGB'); x.blend_type = bl; x.inputs[0].default_value = f; L.new(a, x.inputs[1]); L.new(c, x.inputs[2]); return x.outputs[0]
        col = mul(tx.outputs[0], ramp(no.outputs[0], ((.30, .58), (.70, 1.30))))
        ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .07; ao.samples = 8; col = mul(col, ramp(ao.outputs['AO'], ((.25, .22), (.9, 1.0))))
        ge = N.new('ShaderNodeNewGeometry'); edge = ramp(ge.outputs['Pointiness'], ((.525, 0), (.60, .30))); col = mul(col, edge, 'ADD', .55 if metal else .25)
        L.new(col, b.inputs['Base Color']); L.new(ramp(no.outputs[0], ((.3, .75 if not metal else .55), (.7, .55 if not metal else .30))), b.inputs['Roughness'])
        if metal: b.inputs['Metallic'].default_value = .75
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .02; L.new(no.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])

def flat(ob):
    for m in ob.data.materials:
        b = m.node_tree.nodes['Principled BSDF']
        if 'Metal' in m.name: b.inputs['Metallic'].default_value = .25; b.inputs['Roughness'].default_value = .55
        else: b.inputs['Roughness'].default_value = .9

# ---------- 면 색과 선을 나눠 뽑아 만화 채색 ----------
def toon(path, loc, tgt, lens, style, px):
    import OpenEXR
    s = bpy.context.scene; W, H = s.render.resolution_x, s.render.resolution_y; K = 2
    for o in list(s.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.0; l.angle = .01; o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); o.rotation_euler = V((.42, .95, -.62)).to_track_quat('-Z', 'Y').to_euler()
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    for ob in s.objects:
        if ob.type == 'MESH':
            for m in ob.data.materials:
                b = m.node_tree.nodes['Principled BSDF']
                if ob.name == 'Floor': b.inputs[0].default_value = (0, 1, 0, 1)
                b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Strength'].default_value = 0
    vl = s.view_layers[0]; vl.use_pass_normal = vl.use_pass_z = vl.use_pass_diffuse_direct = vl.use_pass_diffuse_color = vl.use_pass_material_index = True
    s.cycles.use_denoising = False; s.cycles.samples = 8; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01
    s.render.resolution_x, s.render.resolution_y = W*K, H*K; f = s.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE'; f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'
    tmp = path[:-4]+'.exr'; shot(tmp, loc, tgt, lens)
    ch = {k: v for q in OpenEXR.File(tmp, separate_channels=True).parts for k, v in q.channels.items()}; g = lambda n: next(np.array(v.pixels, np.float32) for k, v in ch.items() if k.endswith(n)); 
    col = np.stack([g('Diffuse Color.'+c) for c in 'RGB'], -1) if any('Diffuse Color' in k for k in ch) else np.stack([g('DiffCol.'+c) for c in 'RGB'], -1)
    dr = 'Diffuse Direct.' if any('Diffuse Direct' in k for k in ch) else 'DiffDir.'; lit = g(dr+'G'); nrm = np.stack([g('Normal.'+c) for c in 'XYZ'], -1)
    z = g('Depth.Z'); os.remove(tmp); ground = ((col[..., 1] > .9) & (col[..., 0] < .1)) | (z > 25); empty = z > 25; col[ground] = 0
    lit = lit/max(1e-4, np.percentile(lit, 99.5)); srgb = np.clip(col, 0, 1)**(1/2.2)
    st = lambda x, a, b: np.clip((x-a)/(b-a), 0, 1)
    if style == 'C': k = st(lit, .30, .33)[..., None]; hi = st(lit, .93, .95)[..., None]; out = srgb*(np.array([.56, .50, .72])*(1-k)+k)+hi*.07
    else: k = st(lit, .12, .55)[..., None]; hi = st(lit, .75, 1)[..., None]; out = srgb*(np.array([.80, .70, .84])*(1-k)+k)+hi*.05
    # 선: 깊이, 방향, 색이 갑자기 바뀌는 곳
    def jump(a, th):
        e = np.zeros(z.shape, bool)
        for ax in (0, 1):
            d = np.abs(np.diff(a, axis=ax)); d = d.sum(-1) if d.ndim == 3 else d
            sl = [slice(None)]*2; sl[ax] = slice(0, -1); e[tuple(sl)] |= d > th
        return e
    zz = np.minimum(z, 50); back = ground | empty
    sil = (jump(zz, .07) & ~back) | jump(back.astype(np.float32), .5); inner = jump(nrm, .85) & jump(zz, .006) | jump(srgb, .33)
    inner &= ~back
    def grow(e, r):
        o = e.copy()
        for y in range(-r, r+1):
            for x in range(-r, r+1):
                if x*x+y*y <= r*r+.5: o |= np.roll(np.roll(e, y, 0), x, 1)
        return o
    r1, r0 = px; e1 = grow(sil, r1); e0 = grow(inner, r0) if r0 >= 0 else np.zeros_like(sil)
    line = np.array([.13, .09, .16]) if style == 'C' else np.array([.36, .20, .20])
    out = np.where(e0[..., None], out*.35+line*.4, out); out = np.where(e1[..., None], line, out)
    al = np.where(back & ~e1, np.where(ground & (z < 25) & (lit < .3), .34, 0), 1.0)[..., None]; out = np.where(back[..., None] & ~e1[..., None], np.array([.07, .08, .13]), out)
    al2 = al.reshape(H, K, W, K, 1).mean((1, 3)); out = (out*al).reshape(H, K, W, K, 3).mean((1, 3))/np.maximum(al2, 1e-4)
    from PIL import Image; Image.fromarray((np.clip(np.concatenate([out, al2], -1), 0, 1)*255).astype(np.uint8)).save(path)

def main(style, name, out):
    patch(style); c, k = chars.BUILD[name](); c.palette = {a: b if style == 'E' and a == 'skin' else tone(style, b) for a, b in c.palette.items()}
    reshape(c, S[style])
    if style == 'D': decimate(c)
    if style == 'F': voxelize(c)
    arm, ob, img = finalize(c, **k)
    if style in 'DF': ob.data.polygons.foreach_set('use_smooth', [False]*len(ob.data.polygons)); ob.data.update(); flat(ob)
    pose(arm, *chars.IDLE[name]) if isinstance(chars.IDLE[name], (tuple, list)) else pose(arm, **chars.IDLE[name]) if 'rots' in chars.IDLE[name] else pose(arm, chars.IDLE[name])
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); co = np.array([tuple(v.co) for v in ev.data.vertices]); ft = {ob.vertex_groups[b].index for b in ('Foot.L', 'Foot.R')}; fz = min(co[v.index, 2] for v in ob.data.vertices if any(g.group in ft and g.weight > .5 for g in v.groups)); arm.location.z -= fz; H = np.percentile(co[:, 2]-fz, 99.5)
    arm.rotation_euler.z = math.radians(22 if name == 'Falconer' else 20)
    studio(res=(560, 760), samples=48, bg='#59616f')
    if style == 'E':
        painted(ob)
        for o in bpy.context.scene.objects:
            if o.type == 'LIGHT': o.data.energy *= 1.15
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .35
    s = bpy.context.scene
    if style not in 'BC': s.render.film_transparent = True; bpy.data.objects['Floor'].is_shadow_catcher = True; s.render.image_settings.color_mode = 'RGBA'
    h = H*1.0; views = {'front': ((0, -5.4*h/1.75, h*.5+.55*h), (0, 0, h*.49), 78)}
    # 게임 시점: 위에서 52도로 내려다봄. 모든 안을 같은 거리, 같은 배율로
    a = math.radians(52); d = 14; views['game'] = ((0, -d*math.cos(a), d*math.sin(a)+.6), (0, 0, .6), 125)
    for v, (loc, tgt, lens) in views.items():
        s.render.resolution_x, s.render.resolution_y = (560, 760) if v == 'front' else (300, 300)
        p = f'{out}/{style}_{name}_{v}.png'
        if style in 'BC':
            toon(p, loc, tgt, lens, style, ((3, 0) if style == 'B' else (2, 0)) if v == 'front' else ((1, -1) if style == 'B' else (1, -1)))
        else: shot(p, loc, tgt, lens)
if __name__ == '__main__': main(*sys.argv[1:4])
