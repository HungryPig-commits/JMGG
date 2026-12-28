"""유니티에 넣을 폴더를 만들고 zip으로 묶음: python pack.py 출력폴더 [placeholder]"""
import sys, os, json, shutil, re, zipfile
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H); O = sys.argv[1]; SRC = sys.argv[2] if len(sys.argv) > 2 else 'characters'; ZIP = 'JMGG-Placeholder-Unity' if SRC == 'placeholder' else 'JMGG-Characters-Unity'; R = f'{O}/Assets/JMGG'; N = 'Falconer Swiftblade Alchemist Bulwark Gladiator Bard'.split()
shutil.rmtree(R, ignore_errors=True); shutil.copytree(f'{H}/JMGG', R)
for n in N:
    os.makedirs(f'{R}/Characters/{n}'); [shutil.copy(f'{A}/{SRC}/{n}/{f}', f'{R}/Characters/{n}/') for f in (f'{n}.fbx', f'{n}_Palette.png')]
os.makedirs(f'{R}/Icons/Portraits'); [shutil.copy(f'{A}/icons/{f}', f'{R}/Icons/') for f in os.listdir(f'{A}/icons')]; [shutil.copy(f'{A}/{SRC}/{n}/{n}_portrait.png', f'{R}/Icons/Portraits/') for n in N]
shutil.copytree(f'{A}/effects/textures', f'{R}/Resources/JMGG/FX')
v3 = lambda a: dict(x=a[0], y=a[1], z=a[2]); v2 = lambda a: dict(x=a[0], y=a[1])
def color(h): return dict(r=int(h[1:3], 16)/255, g=int(h[3:5], 16)/255, b=int(h[5:7], 16)/255, a=1)
def part(e):
    d = dict(k=e['k'], tex=e.get('tex', ''), t=e['t'], life=0 if e['k'] == 'p' else e['life'], a=e.get('a', 1), fi=e.get('fi', 0), fo=e.get('fo', -1), asp=e.get('asp', 1), add=bool(e.get('add', 1)))
    for k in ('f', 'ease', 'mt', 'shape', 'dir'): 
        if k in e: d[k] = e[k]
    for k in ('rot', 'spin', 'rise', 'wob', 'arc', 'grow', 'n', 'dur', 'g', 'drag', 'up', 'w', 'a0', 'a1', 'tilt', 'tail'):
        if k in e: d[k] = e[k]
    for k in ('at', 'to', 'd'):
        if k in e: d[k] = v3(e[k])
    if 'to' in e: d['hasTo'] = True
    if 'd' in e: d['hasDir'] = True
    if 'frames' in e: d['frames'] = e['frames']
    if e.get('follow'): d['follow'] = True
    if e.get('half'): d['half'] = True
    if e.get('st'): d['stretch'] = True
    if 'orbit' in e: d.update(hasOrbit=True, orbitR=e['orbit']['r'], orbitSpeed=e['orbit']['spd'], orbitPhase=e['orbit'].get('ph', 0))
    if 'c' in e: d['c'] = color(e['c']); d['c1'] = color(e.get('c1', e['c']))
    if e['k'] == 'dome': d['r2'] = v2(e['r'])
    elif 'r' in e: d['r'] = e['r']
    if 's' in e: d['s'] = v2(e['s'])
    if e['k'] == 'p': d.update(v=v2(e['v']), lifeRange=v2(e['life']), sprd=e.get('sprd', 5))
    return d
E = json.load(open(f'{A}/effects/effects.json'))['effects']; out = []
for i, e in E.items():
    d = dict(id=i, ko=e['ko'], dur=e['dur'], anims=[dict(t=a, clip=b, speed=c) for a, b, c in e.get('seq', [[0, e['anim'], e['spd']]])], move=[dict(t=a, z=b, y=c) for a, b, c in e.get('move', [])], fx=[part(p) for p in e['fx']])
    if 'hide' in e: d.update(hideBone=e['hide'][0], hideFrom=e['hide'][1], hideTo=e['hide'][2])
    out.append(d)
json.dump(dict(effects=out), open(f'{R}/Resources/JMGG/effects.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# 검사: JSON의 모든 이름이 C# 자료형에 있고, 쓰는 텍스처와 동작이 모두 있는지
cs = open(f'{H}/JMGG/Scripts/SkillEffectData.cs').read(); names = set(re.findall(r'\b(\w+)\s*(?=[,;])', cs)); used = set().union(*(p.keys() for d in out for p in d['fx']), *(d.keys() for d in out)); assert used <= names, used-names
tex = {t for d in out for p in d['fx'] for t in [p['tex']]+p.get('frames', []) if t}; assert all(os.path.exists(f'{R}/Resources/JMGG/FX/{t}.png') for t in tex); assert {a['clip'] for d in out for a in d['anims']} <= {'Idle', 'Run', 'Attack', 'Skill', 'Ultimate', 'Death'}
shutil.copy(f'{H}/README.md', f'{R}/README.md')
with zipfile.ZipFile(f'{O}/{ZIP}.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(f'{O}/Assets'): [z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), O)) for f in fs]
print('PACK', len(out), 'effects', len(tex), 'textures', os.path.getsize(f'{O}/{ZIP}.zip')//1024, 'KB')
