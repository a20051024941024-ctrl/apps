# 第二步（Blender）：讀網格 → 減面 → 用三視圖投影貼 UV → 骨架與權重 → 待機/走路/揮手動畫 → 匯出 glb
import bpy, bmesh, numpy as np, json, sys, math
from mathutils import Vector, Euler
D = sys.argv[sys.argv.index('--') + 1]; OUT = sys.argv[sys.argv.index('--') + 2]
p = json.load(open(D + '/p.json')); k = p['k']; FCX = 312.5; SCX = p['scx']; BCX = 1271; BASE = p['base']; W = p['W']; H = p['H']
d = np.load(D + '/hull.npz'); V = d['v']; Fc = d['f']

bpy.ops.wm.read_factory_settings(use_empty=True)
C = d['c']
def mk(name):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], Fc[:, ::-1].tolist()); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
hi = mk('High')
ca = hi.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
CL = np.where(C <= 0.04045, C / 12.92, ((C + 0.055) / 1.055) ** 2.4).astype(np.float32)  # 圖是 sRGB，Blender 要線性
ca.data.foreach_set('color', np.concatenate([CL, np.ones((len(C), 1), np.float32)], 1).ravel())
for poly in hi.data.polygons: poly.use_smooth = True
def sel(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
for o in (hi,):
    sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
mh = bpy.data.materials.new('HighMat'); mh.use_nodes = True
an = mh.node_tree.nodes.new('ShaderNodeVertexColor'); an.layer_name = 'Col'
mh.node_tree.links.new(an.outputs['Color'], mh.node_tree.nodes['Principled BSDF'].inputs['Base Color']); hi.data.materials.append(mh)
# 低面數版本（遊戲用）
ob = hi.copy(); ob.data = hi.data.copy(); ob.name = 'FisherMesh'; bpy.context.scene.collection.objects.link(ob)
sel(ob); m = ob.modifiers.new('dec', 'DECIMATE'); m.ratio = 0.07; bpy.ops.object.modifier_apply(modifier='dec')
me = ob.data; me.materials.clear()
for poly in me.polygons: poly.use_smooth = True
print('faces after decimate', len(me.polygons))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004); bpy.ops.object.mode_set(mode='OBJECT')
img = bpy.data.images.new('FisherTex', 2048, 2048)
mat = bpy.data.materials.new('Fisher'); mat.use_nodes = True
bs = mat.node_tree.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.8
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = img
mat.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color']); me.materials.append(mat)
mat.node_tree.nodes.active = tx
# 從高面數的顏色烘到低面數的貼圖
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
bk = sc.render.bake; bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bk.use_selected_to_active = True; bk.cage_extrusion = 0.02; bk.max_ray_distance = 0.05; bk.margin = 8
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.bake(type='DIFFUSE')
img.filepath_raw = D + '/baked.png'; img.file_format = 'PNG'; img.save(); img.pack()
bpy.data.objects.remove(hi)

# ===== 骨架（像素座標換成公尺）=====
def P(col, row, y=0.0): return Vector(((col - FCX) * k, y, (BASE - row) * k))
bpy.ops.object.armature_add(location=(0, 0, 0)); arm = bpy.context.object; arm.name = 'Fisher'
bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
eb[0].name = 'root'; eb['root'].head = (0, 0, 0); eb['root'].tail = (0, 0.1, 0)
def bone(n, h, t, par): b = eb.new(n); b.head = h; b.tail = t; b.parent = eb[par]
bone('hips', P(312.5, 740), P(312.5, 640), 'root')
bone('spine', P(312.5, 640), P(312.5, 475), 'hips')
bone('head', P(312.5, 475), P(312.5, 100), 'spine')
bone('arm.L', P(312.5 + 85, 510), P(312.5 + 195, 680), 'spine'); bone('arm.R', P(312.5 - 85, 510), P(312.5 - 195, 680), 'spine')
bone('leg.L', P(312.5 + 52, 735), P(312.5 + 60, 950), 'hips'); bone('leg.R', P(312.5 - 52, 735), P(312.5 - 60, 950), 'hips')
bpy.ops.object.mode_set(mode='OBJECT')

# ===== 權重：照位置分區，交界處平滑混合 =====
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
G = {n: ob.vertex_groups.new(name=n) for n in ['hips', 'spine', 'head', 'arm.L', 'arm.R', 'leg.L', 'leg.R']}
for v in me.vertices:
    c = v.co; col = c.x / k; row = BASE - c.z / k; ax = abs(col); side = 'L' if col > 0 else 'R'
    w = {}
    wl = ss(712, 748, row) * ss(2, 14, ax)          # 腳
    wa = ss(96, 126, ax) * ss(470, 500, row) * (1 - ss(700, 730, row))   # 手
    wh = 1 - ss(450, 490, row)                       # 頭
    rest = max(0.0, 1 - wl - wa - wh)
    wsp = rest * (1 - ss(620, 680, row)); whp = rest - wsp
    for n, val in (('leg.' + side, wl), ('arm.' + side, wa), ('head', wh), ('spine', wsp), ('hips', whp)):
        if val > 0.001: G[n].add([v.index], val, 'REPLACE')
mod = ob.modifiers.new('arm', 'ARMATURE'); mod.object = arm; ob.parent = arm

# ===== 動畫 =====
sc = bpy.context.scene; sc.render.fps = 30
B = ['hips', 'spine', 'head', 'arm.L', 'arm.R', 'leg.L', 'leg.R']; Z = (0, 0, 0)
def pose(**kw): return {b: kw.get(b.replace('.', '_'), (Z, Z)) for b in B}
def key(name, frames):
    arm.animation_data_create(); a = bpy.data.actions.new(name); arm.animation_data.action = a
    for f, ps in frames:
        for bn, (rot, loc) in ps.items():
            pb = arm.pose.bones[bn]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = Euler(rot); pb.keyframe_insert('rotation_euler', frame=f)
            pb.location = Vector(loc); pb.keyframe_insert('location', frame=f)
    tr = arm.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 1, a); arm.animation_data.action = None
key('Idle', [(1, pose()), (21, pose(spine=((0.03, 0, 0), Z), head=((0.0, 0.06, 0), Z), hips=(Z, (0, 0.004, 0)))), (41, pose())])
def wk(t):
    s = math.sin(t * 2 * math.pi); c = abs(math.cos(t * 2 * math.pi))
    return pose(hips=((0, s * 0.08, 0), (0, c * 0.025, 0)), spine=((-0.05, -s * 0.06, 0), Z), head=((0.04, s * 0.05, 0), Z),
                leg_L=((s * 0.55, 0, 0), Z), leg_R=((-s * 0.55, 0, 0), Z), arm_L=((-s * 0.6, 0, 0), Z), arm_R=((s * 0.6, 0, 0), Z))
key('Walk', [(1 + i * 3, wk(i / 8)) for i in range(9)])
key('Wave', [(1, pose()), (8, pose(arm_R=((0, 0, 2.0), Z), head=((0, 0, -0.1), Z))), (14, pose(arm_R=((0, 0, 2.35), Z))), (20, pose(arm_R=((0, 0, 1.75), Z))), (26, pose(arm_R=((0, 0, 2.35), Z))), (32, pose(arm_R=((0, 0, 2.0), Z), head=((0, 0, -0.1), Z))), (42, pose())])

bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animation_mode='NLA_TRACKS', export_image_format='JPEG', export_jpeg_quality=88)
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb', '.blend'))
print('EXPORTED', OUT)
