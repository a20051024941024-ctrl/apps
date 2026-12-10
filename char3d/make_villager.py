# Q 版釣魚村村民（漁夫小子）：Blender 程式建模 + 骨架 + 待機/走路動畫，匯出 glb
import bpy, math, sys
from mathutils import Vector, Euler
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/char'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, rough=0.6, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def hx(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

M = dict(skin=mat('skin', hx('F6CBA6'), .7), hair=mat('hair', hx('4A2E1E'), .55), shirt=mat('shirt', hx('F4F1E8'), .8),
         vest=mat('vest', hx('E8833A'), .7), pants=mat('pants', hx('3C5A78'), .8), shoe=mat('shoe', hx('5A3A28'), .5),
         hat=mat('hat', hx('E9D9A6'), .8), band=mat('band', hx('2F7FD8'), .6), eye=mat('eye', hx('1E1A18'), .25),
         white=mat('white', (1, 1, 1), .2, 0.6), blush=mat('blush', hx('F59A8E'), .8), mouth=mat('mouth', hx('8A3A2A'), .6),
         rod=mat('rod', hx('8A5A2A'), .5), line=mat('line', hx('DDDDDD'), .4))

parts = []
def sm(o, sub=2):
    for p in o.data.polygons: p.use_smooth = True
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = sub; m.render_levels = sub
    return o
def add(kind, name, loc, scale, m, rot=(0, 0, 0), sub=2, bone=None, **kw):
    if kind == 'sphere': bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, location=loc, rotation=rot)
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=kw.get('v', 24), location=loc, rotation=rot)
    elif kind == 'cube': bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(vertices=24, location=loc, rotation=rot, radius1=kw.get('r1', 1), radius2=kw.get('r2', 0), depth=2)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(M[m])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sm(o, sub); parts.append((o, bone)); return o

# ===== 身體（高約 1.1，頭大身體小）=====
# 頭
add('sphere', 'head', (0, 0, 0.78), (0.30, 0.28, 0.27), 'skin', bone='head', sub=1)
for s in (-1, 1): add('sphere', 'ear', (s * 0.29, 0, 0.77), (0.05, 0.035, 0.06), 'skin', bone='head', sub=1)
# 眼睛、亮點、腮紅、嘴
for s in (-1, 1):
    add('sphere', 'eye', (s * 0.105, -0.255, 0.79), (0.045, 0.025, 0.06), 'eye', bone='head', sub=1)
    add('sphere', 'hl', (s * 0.105 + 0.015, -0.278, 0.815), (0.014, 0.008, 0.016), 'white', bone='head', sub=0)
    add('sphere', 'blush', (s * 0.17, -0.225, 0.715), (0.05, 0.012, 0.025), 'blush', bone='head', sub=0)
add('sphere', 'mouth', (0, -0.268, 0.69), (0.03, 0.01, 0.014), 'mouth', bone='head', sub=0)
# 頭髮（後腦和瀏海）
add('sphere', 'hairback', (0, 0.05, 0.79), (0.31, 0.285, 0.265), 'hair', bone='head', sub=1)
for i, x in enumerate((-0.17, -0.06, 0.06, 0.17)):
    add('sphere', 'bang', (x, -0.2, 0.915 - abs(x) * 0.2), (0.09, 0.06, 0.045), 'hair', rot=(0.4, 0, x * 1.5), bone='head', sub=1)
# 漁夫帽（帽頂是壓扁的半球，帽沿是一圈斜斜往下的錐面）
add('sphere', 'hattop', (0, 0.02, 0.97), (0.285, 0.275, 0.17), 'hat', bone='head', sub=1)
add('cyl', 'hatband', (0, 0.02, 0.925), (0.288, 0.278, 0.028), 'band', bone='head', sub=0, v=32)
add('cone', 'brim', (0, 0.02, 0.885), (1, 1, 0.03), 'hat', bone='head', sub=0, r1=0.43, r2=0.29)
# 身體：上衣＋背心（都用圓的，比較 Q）
add('sphere', 'torso', (0, 0, 0.37), (0.15, 0.125, 0.17), 'shirt', bone='spine', sub=1)
add('sphere', 'vestL', (-0.06, 0.004, 0.37), (0.11, 0.128, 0.155), 'vest', bone='spine', sub=1)
add('sphere', 'vestR', (0.06, 0.004, 0.37), (0.11, 0.128, 0.155), 'vest', bone='spine', sub=1)
add('sphere', 'vestB', (0, 0.03, 0.37), (0.15, 0.105, 0.155), 'vest', bone='spine', sub=1)
for s in (-1, 1): add('cube', 'pocket', (s * 0.085, -0.122, 0.33), (0.035, 0.012, 0.03), 'vest', bone='spine', sub=1)
add('cyl', 'neck', (0, 0, 0.53), (0.055, 0.055, 0.03), 'skin', bone='spine', sub=0)
# 褲子（臀部）
add('sphere', 'hips', (0, 0, 0.22), (0.145, 0.12, 0.08), 'pants', bone='hips', sub=1)
# 腳
for s, b in ((-1, 'leg.L'), (1, 'leg.R')):
    add('sphere', 'leg', (s * 0.072, 0, 0.13), (0.058, 0.058, 0.09), 'pants', bone=b, sub=1)
    add('sphere', 'shoe', (s * 0.075, -0.03, 0.035), (0.068, 0.1, 0.045), 'shoe', bone=b, sub=1)
# 手
for s, b in ((-1, 'arm.L'), (1, 'arm.R')):
    add('sphere', 'sleeve', (s * 0.185, 0, 0.44), (0.055, 0.055, 0.06), 'shirt', bone=b, sub=1)
    add('sphere', 'arm', (s * 0.225, 0, 0.35), (0.04, 0.04, 0.085), 'skin', rot=(0, s * 0.3, 0), bone=b, sub=1)
    add('sphere', 'hand', (s * 0.255, -0.005, 0.27), (0.048, 0.045, 0.05), 'skin', bone=b, sub=1)
# 右手拿釣竿
add('cyl', 'rod', (0.27, -0.12, 0.55), (0.012, 0.012, 0.36), 'rod', rot=(-0.85, 0, 0), bone='arm.R', sub=0, v=8)
add('sphere', 'reel', (0.27, -0.0, 0.33), (0.035, 0.035, 0.035), 'band', bone='arm.R', sub=1)

# ===== 骨架 =====
bpy.ops.object.armature_add(location=(0, 0, 0)); arm = bpy.context.object; arm.name = 'Villager'
bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
eb[0].name = 'root'; eb['root'].head = (0, 0, 0); eb['root'].tail = (0, 0.1, 0)
def bone(n, h, t, p):
    b = eb.new(n); b.head = h; b.tail = t; b.parent = eb[p]; return b
bone('hips', (0, 0, 0.22), (0, 0, 0.30), 'root')
bone('spine', (0, 0, 0.26), (0, 0, 0.52), 'hips')
bone('head', (0, 0, 0.53), (0, 0, 0.9), 'spine')
bone('arm.L', (-0.19, 0, 0.47), (-0.26, 0, 0.27), 'spine'); bone('arm.R', (0.19, 0, 0.47), (0.26, 0, 0.27), 'spine')
bone('leg.L', (-0.075, 0, 0.2), (-0.075, 0, 0.02), 'hips'); bone('leg.R', (0.075, 0, 0.2), (0.075, 0, 0.02), 'hips')
bpy.ops.object.mode_set(mode='OBJECT')

# 每個零件先套用 subsurf，再合併成「一個骨頭一塊」，綁 100% 權重
bpy.ops.object.select_all(action='DESELECT')
groups = {}
for o, b in parts:
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    groups.setdefault(b, []).append(o)
meshes = []
for b, objs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = 'part_' + b
    vg = o.vertex_groups.new(name=b); vg.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
    meshes.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]; bpy.ops.object.join()
body = bpy.context.object; body.name = 'VillagerMesh'
mod = body.modifiers.new('arm', 'ARMATURE'); mod.object = arm; body.parent = arm

# ===== 動畫 =====
sc.render.fps = 30
def key(action, frames):
    arm.animation_data_create(); a = bpy.data.actions.new(action); arm.animation_data.action = a
    for f, poses in frames:
        for bn, (rot, loc) in poses.items():
            pb = arm.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = Euler(rot); pb.keyframe_insert('rotation_euler', frame=f)
            pb.location = Vector(loc); pb.keyframe_insert('location', frame=f)
    tr = arm.animation_data.nla_tracks.new(); tr.name = action; tr.strips.new(action, 1, a)
    arm.animation_data.action = None
Z = (0, 0, 0)
B = ['hips', 'spine', 'head', 'arm.L', 'arm.R', 'leg.L', 'leg.R']
def pose(**kw): return {b: kw.get(b.replace('.', '_'), (Z, Z)) for b in B}
# 待機：呼吸、頭微微晃（40 格）
key('Idle', [(1, pose()), (21, pose(spine=((0.03, 0, 0), Z), head=((0, 0, 0.06), Z), hips=(Z, (0, 0, 0.004)), arm_L=((0, 0.05, 0), Z), arm_R=((0, -0.05, 0), Z))), (41, pose())])
# 走路（24 格一步循環）
def wk(p):
    s = math.sin(p * 2 * math.pi); c = abs(math.cos(p * 2 * math.pi))
    return pose(hips=((0, 0, s * 0.08), (0, 0, c * 0.03)), spine=((0.08, 0, -s * 0.06), Z), head=((-0.05, 0, s * 0.05), Z),
                leg_L=((s * 0.6, 0, 0), Z), leg_R=((-s * 0.6, 0, 0), Z), arm_L=((-s * 0.7, 0, 0), Z), arm_R=((s * 0.5, 0, 0), Z))
key('Walk', [(1 + i * 3, wk(i / 8)) for i in range(9)])
# 揮竿（36 格）
key('Cast', [(1, pose()), (10, pose(arm_R=((-2.2, 0, 0.2), Z), spine=((-0.12, 0, 0.1), Z))), (16, pose(arm_R=((0.6, 0, 0), Z), spine=((0.18, 0, -0.05), Z), head=((0.1, 0, 0), Z))), (36, pose())])

bpy.ops.export_scene.gltf(filepath=OUT + '.glb', export_format='GLB', export_animation_mode='NLA_TRACKS', export_apply=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend')
print('EXPORTED', OUT)
