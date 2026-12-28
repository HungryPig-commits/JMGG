import sys; sys.path.insert(0, '/home/user/jmgg/art/src/wc'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from sculpt import *; import falconer_head as H
m = Model('T', dict(Head=((0, 0, 1.4), (0, 0, 1.7), None), Neck=((0, .02, 1.25), (0, 0, 1.4), None), Chest=((0, 0, 1), (0, 0, 1.3), None))); m.pal = dict(skin='#eda67a', hair='#c23c10', brow='#8a2e12', lash='#24100e', leather='#7a4426', leather2='#a8652e', gold='#e8a630', gem='#2fae6a')
H.build(m, (0, 0, 1.5), 1.0); ob = finish(m); stage((620, 760), 20)
shot('/tmp/wc/h1.png', (0, -3, 1.52), (0, 0, 1.44), 170); shot('/tmp/wc/h2.png', (-1.7, -2.4, 1.6), (0, 0, 1.44), 170); shot('/tmp/wc/h3.png', (2.9, -.6, 1.6), (0, 0, 1.44), 170)
from PIL import Image; im = Image.new('RGB', (1860, 760), (110, 120, 130)); [im.paste(a, (620*i, 0), a) for i, a in enumerate(Image.open(f'/tmp/wc/h{i}.png') for i in (1, 2, 3))]; im.save('/tmp/wc/head.png')
