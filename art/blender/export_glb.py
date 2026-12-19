"""Export the desk scene (no character) for the web.

Usage:
  blender -b <scene.blend> --factory-startup -P art/blender/export_glb.py -- <repo_root> [<screen_png_dir>]

Writes:
  public/models/desk-scene.glb      room + desk + devices, joined per group, Draco, WebP textures, metres, Y-up
  public/screens/*.webp             placeholder screen images (swapped for project screenshots later)
  src/three/sceneAnchors.ts         screen centres/normals and light placements, in three.js coordinates
"""
import bpy, bmesh, os, sys, math, json, re
import numpy as np
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
ROOT = ARGS[0]
SCREEN_SRC = ARGS[1] if len(ARGS) > 1 else os.path.dirname(bpy.data.filepath)   # folder with screen_*.png
U = 0.185                                   # scene unit -> metres
TEX_MAX = {"walnut": 1024, "parquet": 2048}
COAT_OVERRIDE = {"parquet": 0.0}                # a glossy floor coat mirrors the environment lights on the web
WEB_EMISSION_MAX = 6.0                      # Cycles needs strong emitters; on the web bloom does the rest
SCREENS = {"mon_screen": "monitor", "lap_screen": "laptop", "tab_screen": "tablet", "ph_screen": "phone"}
SCREEN_IMAGES = {"monitor": "screen_code", "laptop": "screen_design", "tablet": "screen_tablet", "phone": "screen_phone"}
LIGHTS = ["led_monitor", "led_monitor_hi", "bar_light", "led_desk", "led_under_front",
          "led_strip_back", "led_strip_right", "led_strip_front", "led_strip_left", "hall_light"]

scene = bpy.context.scene
scene.frame_set(scene.frame_end)            # chair at its final (pushed-in) position
os.makedirs(os.path.join(ROOT, "public", "models"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "public", "screens"), exist_ok=True)


def to_three(v):
    """Blender Z-up scene units -> three.js Y-up metres"""
    return [round(v.x * U, 4), round(v.z * U, 4), round(-v.y * U, 4)]


def dir_three(v):
    v = v.normalized()
    return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]


# ------------------------------------------------------------------ anchors (before anything moves)
anchors = {"screens": {}, "lights": {}}
for obj_name, key in SCREENS.items():
    o = bpy.data.objects[obj_name]
    mw = o.matrix_world
    verts = [mw @ v.co for v in o.data.vertices]
    c = sum(verts, Vector()) / len(verts)
    n = (mw.to_3x3() @ o.data.polygons[0].normal).normalized()
    ax_u = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    ax_v = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    ext = [max(v.dot(a) for v in verts) - min(v.dot(a) for v in verts) for a in (ax_u, ax_v)]
    anchors["screens"][key] = {"center": to_three(c), "normal": dir_three(n),
                               "size": [round(ext[0] * U, 4), round(ext[1] * U, 4)]}
for name in LIGHTS:
    lo = bpy.data.objects.get(name)
    if not lo:
        continue
    d = lo.data
    fwd = lo.matrix_world.to_3x3() @ Vector((0, 0, -1))
    entry = {"position": to_three(lo.matrix_world.translation), "direction": dir_three(fwd)}
    if d.type == "AREA":
        sx = d.size
        sy = d.size_y if d.shape in ("RECTANGLE", "ELLIPSE") else d.size
        s = lo.matrix_world.to_scale()
        entry["size"] = [round(sx * s.x * U, 4), round(sy * s.y * U, 4)]
    anchors["lights"][name] = entry

# ------------------------------------------------------------------ remove the character, cameras and lights
char_root = bpy.data.objects.get("character_root")
doomed = set()
if char_root:
    doomed |= {char_root, *char_root.children_recursive}
doomed |= {o for o in scene.objects if o.type in {"CURVES", "ARMATURE", "LIGHT", "CAMERA"}}
doomed |= {o for o in scene.objects if o.name.startswith("cam")}
for o in doomed:
    bpy.data.objects.remove(o, do_unlink=True)

chair_root = bpy.data.objects.get("chair_root")
chair_set = set(chair_root.children_recursive) if chair_root else set()

# ------------------------------------------------------------------ make everything a plain mesh (modifiers applied)
for o in scene.objects:
    o.select_set(False)
convertible = [o for o in scene.objects if o.type in {"MESH", "FONT", "CURVE"} and not o.hide_render]
for o in [o for o in scene.objects if o.type in {"MESH", "FONT", "CURVE"} and o.hide_render]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = convertible[0]
for o in convertible:
    o.select_set(True)
bpy.ops.object.make_single_user(object=True, obdata=True)
bpy.ops.object.convert(target="MESH")
meshes = [o for o in scene.objects if o.type == "MESH"]
chair_names = {o.name for o in meshes if o in chair_set}


# ------------------------------------------------------------------ textures: object-space projection -> real UVs
def tinted_image(src, hsv, max_px, name):
    im = bpy.data.images.load(src.filepath, check_existing=False)
    w, h = im.size
    if max(w, h) > max_px:
        im.scale(max_px, max_px * h // w)
    if hsv is not None:
        px = np.array(im.pixels[:], np.float32).reshape(-1, 4)
        rgb = px[:, :3]
        mx, mn = rgb.max(1), rgb.min(1)
        v, delta = mx, mx - mn
        s = np.where(mx > 1e-6, delta / np.maximum(mx, 1e-6), 0)
        hue, sat, val = hsv                         # Blender Hue/Saturation node: hue offset around 0.5
        s = np.clip(s * sat, 0, 1); v = v * val
        hh = np.zeros_like(mx)
        dm = np.maximum(delta, 1e-6)
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        hh = np.where(mx == r, ((g - b) / dm) % 6, np.where(mx == g, (b - r) / dm + 2, (r - g) / dm + 4)) / 6
        hh = (hh + hue - 0.5) % 1.0
        i = np.floor(hh * 6); f = hh * 6 - i
        p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
        i = i.astype(int) % 6
        out = np.select([(i == k)[:, None] for k in range(6)],
                        [np.stack(c, 1) for c in ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))])
        px[:, :3] = np.clip(out, 0, 1)
        im.pixels[:] = px.ravel()
    im.name = name
    im.pack()
    return im


def plain_image(src, max_px, name, noncolor):
    im = bpy.data.images.load(src.filepath, check_existing=False)
    w, h = im.size
    if max(w, h) > max_px:
        im.scale(max_px, max_px * h // w)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    im.name = name
    im.pack()
    return im


def pbr_info(mat):
    nt = mat.node_tree
    mp = next(n for n in nt.nodes if n.type == "MAPPING")
    imgs = {n.image.name.rsplit("_", 1)[-1].split(".")[0]: n for n in nt.nodes if n.type == "TEX_IMAGE"}
    hs = next((n for n in nt.nodes if n.type == "HUE_SAT"), None)
    return {
        "scale": mp.inputs["Scale"].default_value[0],
        "rot": mp.inputs["Rotation"].default_value[2],
        "box": any(n.projection == "BOX" for n in imgs.values()),
        "images": {k: n.image for k, n in imgs.items()},
        "hsv": tuple(hs.inputs[k].default_value for k in ("Hue", "Saturation", "Value")) if hs else None,
    }


def project_uvs(o, info, slot_index):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0]
    R = Matrix.Rotation(info["rot"], 3, "Z")
    for poly in me.polygons:
        if poly.material_index != slot_index:
            continue
        n = poly.normal
        ax = max(range(3), key=lambda k: abs(n[k])) if info["box"] else 2
        for li in poly.loop_indices:
            p = R @ (me.vertices[me.loops[li].vertex_index].co * info["scale"])
            uv.data[li].uv = {0: (p.y, p.z), 1: (p.x, p.z), 2: (p.x, p.y)}[ax]


pbr_mats = {}
for mat_name in TEX_MAX:
    m = bpy.data.materials.get(mat_name)
    if m:
        pbr_mats[mat_name] = pbr_info(m)
for o in meshes:
    for si, slot in enumerate(o.material_slots):
        if slot.material and slot.material.name in pbr_mats:
            project_uvs(o, pbr_mats[slot.material.name], si)


def rebuild_pbr(mat, info, max_px):
    nt = mat.node_tree
    old = {k: v for k, v in info["images"].items()}
    coat = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Coat Weight"].default_value
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Coat Weight"].default_value = COAT_OVERRIDE.get(mat.name, coat)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    diff = nt.nodes.new("ShaderNodeTexImage")
    diff.image = tinted_image(old["diff"], info["hsv"], max_px, f"{mat.name}_color")
    nt.links.new(diff.outputs["Color"], b.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeTexImage")
    rough.image = plain_image(old["rough"], max_px // 2, f"{mat.name}_rough", True)
    nt.links.new(rough.outputs["Color"], b.inputs["Roughness"])
    nor = nt.nodes.new("ShaderNodeTexImage")
    nor.image = plain_image(old["nor"], max_px, f"{mat.name}_normal", True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])


for name, info in pbr_mats.items():
    rebuild_pbr(bpy.data.materials[name], info, TEX_MAX[name])

# ------------------------------------------------------------------ simplify every other material to glTF-safe values
SUPPORTED = {"TEX_IMAGE", "NORMAL_MAP"}
for mat in bpy.data.materials:
    if not mat.node_tree or mat.name in pbr_mats:
        continue
    nt = mat.node_tree
    emit = next((n for n in nt.nodes if n.type == "EMISSION"), None)
    if emit:                                          # pure emission -> black principled + emissive
        col = tuple(emit.inputs["Color"].default_value)
        strength = min(emit.inputs["Strength"].default_value, WEB_EMISSION_MAX)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = strength
        nt.links.new(b.outputs[0], out.inputs["Surface"])
        continue
    for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        for inp in b.inputs:
            for link in list(inp.links):
                if link.from_node.type not in SUPPORTED:
                    nt.links.remove(link)

# screens: dark glass in the file, images are assigned at runtime from public/screens
for obj_name, key in SCREENS.items():
    o = bpy.data.objects[obj_name]
    m = bpy.data.materials.new(f"screen_{key}")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.002, 0.002, 0.003, 1)
    b.inputs["Roughness"].default_value = 0.08
    o.data.materials.clear(); o.data.materials.append(m)
    o.name = f"screen_{key}"
    src = os.path.join(SCREEN_SRC, f"{SCREEN_IMAGES[key]}.png")
    if os.path.exists(src):
        img = bpy.data.images.load(src)
        img.file_format = "WEBP"
        img.save(filepath=os.path.join(ROOT, "public", "screens", f"{key}.webp"), quality=88)

# ------------------------------------------------------------------ one UV layer named UVMap everywhere, then join per group
meshes = [o for o in scene.objects if o.type == "MESH"]
for o in meshes:
    me = o.data
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    me.uv_layers[0].name = "UVMap"


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    j.name = name
    return j


screen_objs = [bpy.data.objects[f"screen_{k}"] for k in SCREENS.values()]
groups = {"chair": [o for o in meshes if o.name in chair_names],
          "room": [o for o in meshes if o.name not in chair_names and o not in screen_objs]}
finals = [join(objs, name) for name, objs in groups.items() if objs] + screen_objs

for o in list(scene.objects):
    if o not in finals:
        bpy.data.objects.remove(o, do_unlink=True)
for o in finals:
    o.parent = None
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.data.transform(Matrix.Scale(U, 4))
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data); bm.free()

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in finals)
mats = sum(len(o.material_slots) for o in finals)
print("EXPORT objects", [o.name for o in finals], "triangles", tris, "material slots", mats)

# ------------------------------------------------------------------ export
glb = os.path.join(ROOT, "public", "models", "desk-scene.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_animations=False,
                          export_image_format="WEBP", export_jpeg_quality=85,
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)
print("EXPORT glb", round(os.path.getsize(glb) / 1e6, 2), "MB")

anchors["stats"] = {"triangles": tris, "materialSlots": mats}
ts = os.path.join(ROOT, "src", "three", "sceneAnchors.ts")
os.makedirs(os.path.dirname(ts), exist_ok=True)
with open(ts, "w", encoding="utf-8") as f:
    f.write("// Generated by art/blender/export_glb.py. Do not edit by hand.\n")
    f.write("// three.js coordinates (Y-up, metres).\n")
    body = json.dumps(anchors, indent=4)
    body = re.sub(r"\[\s+([-\d.,\s]+?)\s+\]", lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",")) + "]", body)
    f.write("export const SCENE_ANCHORS = " + body + " as const;\n")
print("EXPORT anchors", ts)
