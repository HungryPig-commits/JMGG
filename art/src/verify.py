"""내보낸 FBX를 다시 불러와 뼈, 동작, 크기 확인"""
import sys, bpy
for n in sys.argv[2:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{sys.argv[1]}/{n}/{n}.fbx')
    m = [o for o in bpy.data.objects if o.type == 'MESH']; a = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    print(n, 'mesh', [(o.name, len(o.data.polygons), [round(x, 2) for x in o.dimensions]) for o in m], 'bones', len(a.data.bones), 'mats', len(bpy.data.materials), sorted((x.name.split('|')[-1], int(x.frame_range[1])) for x in bpy.data.actions))
