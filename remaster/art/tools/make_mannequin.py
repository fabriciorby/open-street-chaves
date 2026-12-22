"""Builds a neutral humanoid mannequin with an armature and basic fight clips.
Run:  python -I make_mannequin.py <out.glb>      (needs the `bpy` pip package)
Neutral on purpose: no character design. Forward is Blender -Y (glTF +Z)."""
import math, sys
import bpy
from mathutils import Vector

out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- armature ---------------------------------------------------------------
arm_data = bpy.data.armatures.new("Rig")
arm = bpy.data.objects.new("Rig", arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')

def bone(name, head, tail, parent=None):
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = Vector(head), Vector(tail)
    if parent: b.parent = arm_data.edit_bones[parent]
    return b

bone("hips", (0, 0, .95), (0, 0, 1.05))
bone("spine", (0, 0, 1.05), (0, 0, 1.42), "hips")
bone("head", (0, 0, 1.42), (0, 0, 1.72), "spine")
for s, sx in (("L", 1), ("R", -1)):
    bone(f"upper_arm.{s}", (.22*sx, 0, 1.38), (.22*sx, 0, 1.10), "spine")
    bone(f"forearm.{s}", (.22*sx, 0, 1.10), (.22*sx, 0, .84), f"upper_arm.{s}")
    bone(f"upper_leg.{s}", (.10*sx, 0, .95), (.10*sx, 0, .52), "hips")
    bone(f"lower_leg.{s}", (.10*sx, 0, .52), (.10*sx, 0, .08), f"upper_leg.{s}")
bpy.ops.object.mode_set(mode='OBJECT')

# ---- body parts, rigidly weighted to one bone each ------------------------------
mat = bpy.data.materials.new("Mannequin"); mat.diffuse_color = (.75, .75, .78, 1)
def part(bone_name, kind, a, b, radius):
    a, b = Vector(a), Vector(b)
    mid, length = (a + b) / 2, (b - a).length
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=mid)
    else:
        bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=length, location=mid)
    o = bpy.context.object
    o.name = "mesh_" + bone_name
    o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    vg = o.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    m = o.modifiers.new("Armature", 'ARMATURE'); m.object = arm
    o.parent = arm
    return o

part("hips", "cyl", (0, 0, .97), (0, 0, 1.08), .17)
part("spine", "cyl", (0, 0, 1.08), (0, 0, 1.40), .19)
part("head", "sphere", (0, 0, 1.58), (0, 0, 1.58), .14)
for s, sx in (("L", 1), ("R", -1)):
    part(f"upper_arm.{s}", "cyl", (.22*sx, 0, 1.36), (.22*sx, 0, 1.12), .055)
    part(f"forearm.{s}", "cyl", (.22*sx, 0, 1.08), (.22*sx, 0, .86), .045)
    part(f"upper_leg.{s}", "cyl", (.10*sx, 0, .93), (.10*sx, 0, .54), .08)
    part(f"lower_leg.{s}", "cyl", (.10*sx, 0, .50), (.10*sx, 0, .10), .06)

# ---- posing helpers: find which local axis swings a bone forward / sideways -----
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
scene = bpy.context.scene

def tail_world(pb):
    return arm.matrix_world @ pb.tail

def probe(pb, want):   # want: 'fwd' (-Y) or 'side' (+X); returns (axis, sign)
    base = tail_world(pb).copy()
    best = None
    for ax in range(3):
        pb.rotation_euler = (0, 0, 0)
        e = [0, 0, 0]; e[ax] = math.radians(10); pb.rotation_euler = e
        bpy.context.view_layer.update()
        d = tail_world(pb) - base
        pb.rotation_euler = (0, 0, 0)
        comp = -d.y if want == 'fwd' else d.x
        if best is None or abs(comp) > abs(best[2]): best = (ax, 1 if comp > 0 else -1, comp)
    return best[0], best[1]

AX = {}
for pb in arm.pose.bones:
    AX[pb.name] = {"fwd": probe(pb, 'fwd'), "side": probe(pb, 'side')}
bpy.context.view_layer.update()

def fwd(name, deg, f):
    pb = arm.pose.bones[name]; ax, sg = AX[name]["fwd"]
    e = list(pb.rotation_euler); e[ax] = math.radians(deg) * sg; pb.rotation_euler = e
    pb.keyframe_insert("rotation_euler", index=ax, frame=f)

def side(name, deg, f):   # positive = away from the body for L, toward for R handled by caller
    pb = arm.pose.bones[name]; ax, sg = AX[name]["side"]
    e = list(pb.rotation_euler); e[ax] = math.radians(deg) * sg; pb.rotation_euler = e
    pb.keyframe_insert("rotation_euler", index=ax, frame=f)

def drop(f, meters):      # lower the hips (world Z) via local location
    pb = arm.pose.bones["hips"]
    base = tail_world(pb).copy()
    for ax in range(3):
        v = [0, 0, 0]; v[ax] = .1; pb.location = v
        bpy.context.view_layer.update()
        d = tail_world(pb) - base; pb.location = (0, 0, 0)
        if abs(d.z) > .05:
            loc = [0, 0, 0]; loc[ax] = (1 if d.z > 0 else -1) * meters * -1; pb.location = loc
            pb.keyframe_insert("location", index=ax, frame=f); return
    bpy.context.view_layer.update()

BONES = [b.name for b in arm.pose.bones]
def new_action(name, end):
    act = bpy.data.actions.new(name)
    arm.animation_data_create().action = act
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    scene.frame_start, scene.frame_end = 0, end
    return act

def reset(f):
    for n in BONES:
        fwd(n, 0, f); side(n, 0, f)
    drop(f, 0)

def pose(f, d):    # d = {bone: (fwd_deg, side_deg)}, hips drop under "_drop"
    reset(f)
    for n, v in d.items():
        if n == "_drop": drop(f, v); continue
        fwd(n, v[0], f)
        if len(v) > 1: side(n, v[1], f)

clips = {}
def clip(name, end, frames, loop=False):
    act = new_action(name, end)
    for f, d in frames: pose(f, d)
    if loop:
        act.use_cyclic = False
    clips[name] = act
    bpy.ops.object.mode_set(mode='POSE')

# guard stance used by several clips
G = {"upper_arm.L": (50, 0), "forearm.L": (80, 0), "upper_arm.R": (50, 0), "forearm.R": (80, 0),
     "upper_leg.L": (15, 0), "upper_leg.R": (-15, 0), "lower_leg.L": (-15, 0), "lower_leg.R": (-10, 0), "_drop": .03}
def G2(**kw): d = dict(G); d.update(kw); return d

CR = {"upper_leg.L": (85, 0), "upper_leg.R": (85, 0), "lower_leg.L": (-95, 0), "lower_leg.R": (-95, 0), "_drop": .45}
JP = {"upper_leg.L": (60, 0), "upper_leg.R": (30, 0), "lower_leg.L": (-70, 0), "lower_leg.R": (-60, 0)}
clip("idle", 48, [(0, G2()), (24, G2(**{"_drop": .06, "spine": (4, 0)})), (48, G2())])
clip("walk", 32, [(0, G2(**{"upper_leg.L": (35, 0), "upper_leg.R": (-30, 0), "lower_leg.R": (-45, 0)})),
                  (16, G2(**{"upper_leg.L": (-30, 0), "upper_leg.R": (35, 0), "lower_leg.L": (-45, 0)})),
                  (32, G2(**{"upper_leg.L": (35, 0), "upper_leg.R": (-30, 0), "lower_leg.R": (-45, 0)}))])
clip("punch", 18, [(0, G2()), (5, G2(**{"upper_arm.L": (95, 0), "forearm.L": (5, 0), "spine": (-8, 0)})), (18, G2())])
clip("kick", 24, [(0, G2()), (8, G2(**{"upper_leg.L": (95, 0), "lower_leg.L": (0, 0), "spine": (-15, 0), "_drop": .05})), (24, G2())])
clip("crouch", 8, [(0, G2()), (8, G2(**{"upper_leg.L": (85, 0), "upper_leg.R": (85, 0), "lower_leg.L": (-95, 0), "lower_leg.R": (-95, 0), "_drop": .45}))])
clip("jump", 12, [(0, G2()), (12, G2(**{"upper_leg.L": (60, 0), "upper_leg.R": (30, 0), "lower_leg.L": (-70, 0), "lower_leg.R": (-60, 0)}))])
clip("block", 6, [(0, G2()), (6, G2(**{"upper_arm.L": (80, 0), "upper_arm.R": (80, 0), "forearm.L": (110, 0), "forearm.R": (110, 0), "spine": (10, 0)}))])
clip("hit", 14, [(0, G2()), (4, G2(**{"spine": (-25, 0), "head": (-20, 0), "upper_arm.L": (-30, 0), "upper_arm.R": (-30, 0)})), (14, G2())])
clip("down", 20, [(0, G2()), (20, G2(**{"hips": (-85, 0), "_drop": .90, "upper_leg.L": (10, 0), "upper_leg.R": (10, 0), "upper_arm.L": (-10, 0), "upper_arm.R": (-10, 0)}))])
clip("taunt", 40, [(0, G2()), (20, G2(**{"upper_arm.L": (160, 0), "upper_arm.R": (160, 0), "forearm.L": (10, 0), "forearm.R": (10, 0)})), (40, G2())])

clip("crouch_punch", 18, [(0, G2(**CR)), (5, G2(**dict(CR, **{"upper_arm.L": (95, 0), "forearm.L": (5, 0)}))), (18, G2(**CR))])
clip("crouch_kick", 24, [(0, G2(**CR)), (8, G2(**dict(CR, **{"upper_leg.L": (100, 0), "lower_leg.L": (0, 0)}))), (24, G2(**CR))])
clip("jump_punch", 15, [(0, G2(**JP)), (4, G2(**dict(JP, **{"upper_arm.L": (95, 0), "forearm.L": (5, 0)}))), (15, G2(**JP))])
clip("jump_kick", 15, [(0, G2(**JP)), (4, G2(**dict(JP, **{"upper_leg.L": (95, 0), "lower_leg.L": (0, 0), "spine": (-15, 0)}))), (15, G2(**JP))])
clip("special", 30, [(0, G2()), (10, G2(**{"upper_arm.L": (100, 0), "upper_arm.R": (100, 0), "forearm.L": (0, 0), "forearm.R": (0, 0), "spine": (-12, 0)})), (30, G2())])

bpy.ops.object.mode_set(mode='OBJECT')
arm.animation_data.action = clips["idle"]
for name, act in clips.items():
    tr = arm.animation_data.nla_tracks.new(); tr.name = name
    tr.strips.new(name, 0, act)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True,
                          export_animation_mode='ACTIONS', export_apply=False, use_selection=False)
print("exported", out, sorted(clips))
