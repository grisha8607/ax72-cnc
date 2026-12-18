import bpy, math, os, csv
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = "METRIC"
S.unit_settings.scale_length = 0.001
S.render.engine = "CYCLES"
S.cycles.samples = 28
S.cycles.use_denoising = False
S.cycles.max_bounces = 4
S.render.resolution_percentage = 100
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.world = bpy.data.worlds.new("Studio")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.72, 0.8, 0.93, 1)
S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55


def mat(n, rgb, m, r):
    a = bpy.data.materials.new(n)
    a.use_nodes = True
    node = a.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Metallic"].default_value = m
    node.inputs["Roughness"].default_value = r
    a.diffuse_color = (*rgb, 1)
    return a


objs = {}
for row in csv.DictReader(open("data/bom.csv")):
    n = row["id"]
    bpy.ops.wm.stl_import(filepath=os.path.abspath("mesh/" + n + ".stl"))
    o = bpy.context.object
    o.name = n
    objs[n] = o
    rgb = [(int(row["color"][j : j + 2], 16) / 255) ** 2.2 for j in (1, 3, 5)]
    o.data.materials.append(mat(n, rgb, 0.75, 0.32))
    bevel = o.modifiers.new("Visual edge catchlight", "BEVEL")
    bevel.width = 0.28 if n[0] == "H" else 0.09
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = 0.5
    bevel.use_clamp_overlap = True
    o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    o.keyframe_insert(data_path="location", frame=1)
    o.location.z = {"H01": 0, "H02": 177, "G1": 73, "G2": 73, "P1": 26, "P2": 26}.get(
        n, 122 if n.endswith("U") else 24
    )
    o.keyframe_insert(data_path="location", frame=90)
S.frame_end = 90
bpy.ops.mesh.primitive_plane_add(size=2800, location=(0, 0, -29))
plane = bpy.context.object
plane.data.materials.append(mat("Charcoal", (0.022, 0.035, 0.054), 0.08, 0.54))


def aim(o, p):
    o.rotation_euler = (Vector(p) - o.location).to_track_quat("-Z", "Y").to_euler()


for xyz, power, size, col in [
    ((-180, -210, 420), 3300000, 280, (1, 0.91, 0.79)),
    ((180, 235, 310), 4500000, 240, (0.78, 0.91, 1)),
    ((310, -80, 80), 1600000, 190, (0.96, 0.98, 1)),
]:
    bpy.ops.object.light_add(type="AREA", location=xyz)
    l = bpy.context.object
    l.data.energy = power
    l.data.shape = "DISK"
    l.data.size = size
    l.data.color = col
    aim(l, (0, 0, 60))
bpy.ops.object.camera_add(location=(385, -590, 430))
cam = bpy.context.object
S.camera = cam
cam.data.type = "ORTHO"
cam.data.clip_end = 4000
for sc in bpy.data.screens:
    for ar in sc.areas:
        if ar.type == "VIEW_3D":
            ar.spaces.active.region_3d.view_distance = 470
            ar.spaces.active.region_3d.view_location = (0, 0, 110)
            ar.spaces.active.shading.color_type = "MATERIAL"
            ar.spaces.active.overlay.show_floor = False
bpy.ops.object.select_all(action="DESELECT")
for title, f, w, h, scale, elev, z in [
    ("exploded", 90, 1100, 1450, 396, 295, 115),
    ("inside", 1, 1420, 1040, 338, 840, 24),
    ("body", 1, 1100, 860, 320, 610, 22),
    ("closed", 1, 1100, 860, 310, 530, 29),
]:
    plane.location.z = -0.1 if title == "body" else -29
    S.frame_set(f)
    S.render.resolution_x = w
    S.render.resolution_y = h
    for n, o in objs.items():
        o.hide_render = (title == "inside" and (n == "H02" or n.endswith("U"))) or (
            title == "body" and n != "H01"
        )
    cam.location.z = elev
    aim(cam, (0, 0, z))
    cam.data.ortho_scale = scale
    S.render.filepath = os.path.abspath(title + ".png")
    if title == "exploded":
        bpy.ops.wm.save_as_mainfile(
            filepath=os.path.abspath("AX72.blend"), compress=True
        )
    bpy.ops.render.render(write_still=True)
