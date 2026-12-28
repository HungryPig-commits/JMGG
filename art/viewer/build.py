"""미리보기 화면을 한 폴더로 모음: python build.py 출력폴더"""
import sys, os, shutil
from PIL import Image
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = sys.argv[1]; N = 'Falconer Swiftblade Alchemist Bulwark Gladiator Bard'.split()
for d in ('models', 'icons', 'textures'): os.makedirs(f'{O}/{d}', exist_ok=True)
for n in N:
    shutil.copy(f'{A}/characters/{n}/{n}.glb', f'{O}/models/{n}.glb')
    for k in 'PQWERT': Image.open(f'{A}/icons/{n}_{k}.png').resize((192, 192), Image.LANCZOS).save(f'{O}/icons/{n}_{k}.png')
    p = Image.open(f'{A}/characters/{n}/{n}_portrait.png'); b = p.getbbox(); p.crop((b[0], b[1], b[2], b[1]+int((b[3]-b[1])*.62))).resize((int((b[2]-b[0])*220/((b[3]-b[1])*.62)), 220), Image.LANCZOS).save(f'{O}/icons/{n}_face.png')
for f in os.listdir(f'{A}/effects/textures'): shutil.copy(f'{A}/effects/textures/{f}', f'{O}/textures/{f}')
shutil.copy(f'{A}/effects/effects.json', O); shutil.copy(f'{A}/viewer/fx.js', O)
t = os.path.getsize(f'{O}/effects.json')+sum(os.path.getsize(f'{O}/models/{n}.glb') for n in N); open(f'{O}/index.html', 'w').write(open(f'{A}/viewer/index.html').read().replace('__TOTAL__', str(t)))
