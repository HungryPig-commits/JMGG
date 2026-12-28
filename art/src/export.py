"""사용법: python export.py 이름 출력폴더 -> FBX, GLB, 팔레트 PNG, 대표 그림"""
import sys, os; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import chars, anims
from kit import *
n, out = sys.argv[1], sys.argv[2]; d = f'{out}/{n}'; os.makedirs(d, exist_ok=True)
if len(sys.argv) > 3: import dummy; chars = type('X', (), dict(BUILD=dummy.BUILD, IDLE=chars.IDLE))
c, opt = chars.BUILD[n](); arm, ob, img = finalize(c, **opt)
img.filepath_raw = f'{d}/{n}_Palette.png'; img.file_format = 'PNG'; img.save(); img.source = 'FILE'; img.filepath = f'{d}/{n}_Palette.png'
acts = anims.bake(arm, n)
arm.animation_data.action = acts[0][0]; s = bpy.context.scene; s.frame_start = 0; s.frame_end = max(a[1] for a in acts); s.frame_set(0)
for o in s.objects: o.select_set(o in (arm, ob))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=f'{d}/{n}.fbx', use_selection=True, apply_scale_options='FBX_SCALE_ALL', add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, mesh_smooth_type='FACE', path_mode='RELATIVE', object_types={'ARMATURE', 'MESH'})
bpy.ops.export_scene.gltf(filepath=f'{d}/{n}.glb', use_selection=True, export_format='GLB', export_animation_mode='ACTIONS', export_force_sampling=False, export_optimize_animation_size=True)
arm.animation_data.action = None
studio(res=(800, 1000), samples=48, transparent=True, floor=False); pose(arm, *chars.IDLE[n]); shot(f'{d}/{n}_portrait.png', (-1.35, -5.0, 1.55), (.0, 0, .93), 82)
print('OK', n, os.path.getsize(f'{d}/{n}.fbx')//1024, os.path.getsize(f'{d}/{n}.glb')//1024, [a[0].name for a in acts])
