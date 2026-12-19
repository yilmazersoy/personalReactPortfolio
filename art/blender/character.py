"""
Self-character test: MPFB2 base (CC0) + procedural hair/beard/brows (hair curves), eyes, hoodie, joggers, sneakers, earbuds.
blender -b --factory-startup -P char.py -- <outdir> [--samples N] [--shots portrait,full]
Metres, Z up, character faces -Y.
"""
import bpy, bmesh, sys, os, math, importlib, addon_utils
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 128
SHOTS = argv[argv.index("--shots") + 1].split(",") if "--shots" in argv else ["portrait", "full"]
POSE = argv[argv.index("--pose") + 1] if "--pose" in argv else "stand"
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(7)
HEIGHT = 2.00

def srgb2lin(c):
    c = np.asarray(c, dtype=np.float64)
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))

def smooth(e0, e1, x):
    t = np.clip((np.asarray(x, dtype=np.float64) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

# ===================================================================== scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
for vt in ("Khronos PBR Neutral", "AgX"):
    try:
        scene.view_settings.view_transform = vt; break
    except TypeError:
        pass
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"; prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
except Exception as e:
    print("gpu", e)
scene.render.hair_type = "STRIP" if False else scene.render.hair_type
world = bpy.data.worlds.new("w"); scene.world = world
if world.node_tree is None:
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.036, 0.04, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def link(o):
    scene.collection.objects.link(o); return o

def set_in(node, name, val):
    try:
        node.inputs[name].default_value = val
    except KeyError:
        pass

def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeTexCoord")

# ===================================================================== MPFB human
MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=True)
HS = importlib.import_module(MOD + ".services.humanservice").HumanService
TS = importlib.import_module(MOD + ".services.targetservice").TargetService
TDIR = os.path.join(bpy.utils.user_resource("EXTENSIONS"), "user_default", "mpfb", "data", "targets")

macro = {"gender": 1.0, "age": 0.5, "muscle": 0.62, "weight": 0.5, "proportions": 0.8, "height": 0.85,
         "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.08, "caucasian": 0.84, "african": 0.08}}
H = HS.create_human(macro_detail_dict=macro)
FACE = {  # likeness tuning from the reference photos
    "head/head-oval": 0.3, "head/head-fat-decr": 0.2, "head/head-scale-vert-incr": 0.12,
    "chin/chin-width-incr": 0.1, "chin/chin-prominent-incr": 0.2, "chin/chin-height-incr": 0.25,
    "nose/nose-scale-vert-incr": 0.35, "nose/nose-hump-incr": 0.15, "nose/nose-point-width-incr": 0.2,
    "nose/nose-volume-incr": 0.15, "nose/nose-scale-depth-incr": 0.1,
    "mouth/mouth-lowerlip-volume-incr": 0.45, "mouth/mouth-upperlip-volume-incr": 0.3,
    "mouth/mouth-scale-horiz-incr": 0.1,
    "eyebrows/eyebrows-trans-down": 0.1,
    **{f"eyes/{sd}-eye-{t}": w for sd in "lr" for t, w in (("height1-incr", 0.3), ("height2-incr", 0.38),
       ("height3-incr", 0.22), ("eyefold-up", 0.2), ("trans-up", 0.08), ("bag-incr", 0.25))},
    "cheek/l-cheek-bones-incr": 0.2, "cheek/r-cheek-bones-incr": 0.2,
    "ears/l-ear-scale-incr": 0.1, "ears/r-ear-scale-incr": 0.1,
}
for t, w in FACE.items():
    p = os.path.join(TDIR, t + ".target.gz")
    if os.path.exists(p):
        TS.load_target(H, p, weight=w)
    else:
        print("missing target", t)
TS.bake_targets(H)
import gzip
_eg = H.vertex_groups.new(name="ear_w")
for _f in ("l-ear-trans-up", "r-ear-trans-up"):
    _d = []
    for _ln in gzip.open(os.path.join(TDIR, "ears", _f + ".target.gz"), "rt"):
        if _ln.strip() and not _ln.startswith("#"):
            _a = _ln.split(); _d.append((int(_a[0]), math.sqrt(sum(float(x) ** 2 for x in _a[1:4]))))
    _m = max(x[1] for x in _d)
    for _i, _v in _d:
        _eg.add([_i], _v / _m, "REPLACE")

me = H.data
CO = np.array([v.co[:] for v in me.vertices])
def grp(name, thr=0.5):
    idx = H.vertex_groups[name].index
    return np.array([v.index for v in me.vertices if any(e.group == idx and e.weight > thr for e in v.groups)], dtype=int)
BODY = grp("body")
k = HEIGHT / CO[BODY, 2].max()
CO *= k
LM = {}
for g in ("helper-l-eye", "helper-r-eye", "joint-head", "joint-head-2", "joint-neck", "joint-l-hand", "joint-r-hand",
          "joint-l-elbow", "joint-r-elbow", "joint-pelvis", "joint-l-ankle", "joint-r-ankle", "joint-l-knee", "joint-r-knee",
          "joint-l-shoulder", "joint-r-shoulder"):
    c = CO[grp(g)]
    LM[g] = (c.mean(0), np.linalg.norm(c - c.mean(0), axis=1).mean())
H.scale = (k, k, k)
bpy.context.view_layer.objects.active = H; H.select_set(True)
bpy.ops.object.transform_apply(scale=True)
for md in list(H.modifiers):
    H.modifiers.remove(md)
RIG = HS.add_builtin_rig(H, "default")
ARM = [m for m in H.modifiers if m.type == "ARMATURE"][0]
ARM.show_viewport = False; ARM.show_render = False
bpy.context.view_layer.objects.active = H
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
keep = np.zeros(len(bm.verts), bool); keep[BODY] = True
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context="VERTS")
bm.to_mesh(me); bm.free()
for p in me.polygons:
    p.use_smooth = True
sd = H.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
bpy.ops.object.modifier_move_to_index(modifier="sub", index=0)
bpy.ops.object.modifier_apply(modifier="sub")
H.name = "yilmaz_body"
print("body ok; verts", len(me.vertices), "k", k)

# ---------------------------------------------------------------- landmarks
V = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices])
EYE_L, EYE_R = LM["helper-l-eye"][0], LM["helper-r-eye"][0]
EYE_RAD = LM["helper-l-eye"][1]
EZ = EYE_L[2]
headmask = V[:, 2] > LM["joint-neck"][0][2] - 0.02
nose_i = np.where(headmask)[0][np.argmin(V[headmask, 1])]
NOSE = V[nose_i]
C = np.array([0.0, EYE_L[1] + 0.088, EZ + 0.008])           # head centre
print("eye", EYE_L, "rad", EYE_RAD, "nose", NOSE, "C", C)
rel = V - C
horiz = np.hypot(rel[:, 0], rel[:, 1])
PHI = np.degrees(np.arctan2(np.abs(rel[:, 0]), -rel[:, 1]))   # 0 = front, 180 = back
THETA = np.degrees(np.arctan2(rel[:, 2], horiz))
DIST = np.linalg.norm(rel, axis=1)
near_head = (DIST < 0.195) & headmask
_BVH0 = BVHTree.FromObject(H, bpy.context.evaluated_depsgraph_get())
EYE_OPEN = {}
for _k, _E in (("L", EYE_L), ("R", EYE_R)):
    _r = EYE_RAD * 0.92; st_ = 0.0004
    xs = np.arange(_E[0] - 2 * _r, _E[0] + 2 * _r, st_); zs = np.arange(_E[2] - 1.6 * _r, _E[2] + 1.6 * _r, st_)
    upp, low, pix = [], [], []
    for x in xs:
        col = []
        for z in zs:
            dd = (x - _E[0]) ** 2 + (z - _E[2]) ** 2
            if dd >= _r * _r:
                continue
            ey = _E[1] + 0.0012 - math.sqrt(_r * _r - dd)
            hit = _BVH0.ray_cast(Vector((x, _E[1] - 0.1, z)), Vector((0, 1, 0)))
            if hit[0] is None or hit[0].y > ey - 0.0004:
                col.append(z); pix.append((x, ey, z))
        if len(col) >= 3:
            for zz, lst in ((max(col) + st_, upp), (min(col) - st_, low)):
                h = _BVH0.ray_cast(Vector((x, _E[1] - 0.1, zz)), Vector((0, 1, 0)))
                if h[0] is not None:
                    lst.append(tuple(h[0]))
    pix = np.array(pix)
    EYE_OPEN[_k] = (pix.mean(0), np.array(upp), np.array(low))
    print("eye opening", _k, pix.mean(0) - _E, len(pix), "w", np.ptp(pix[:, 0]), "h", np.ptp(pix[:, 2]))

# ---------------------------------------------------------------- region densities
def interp_table(tbl, x):
    xs, ys = zip(*tbl); return np.interp(x, xs, ys)
HAIRLINE = [(0, 31), (30, 31), (44, 25), (50, 18), (54, 6), (57, -12), (63, -16), (68, -3), (100, -3), (108, -30), (125, -38), (150, -42), (180, -44)]
thr = interp_table(HAIRLINE, PHI) + 1.6 * np.sin(np.radians(PHI) * 9.0 + 0.7) + 0.9 * np.sin(np.radians(PHI) * 23.0)
_egi = H.vertex_groups["ear_w"].index
EARW = np.zeros(len(V))
for _v in me.vertices:
    for _e in _v.groups:
        if _e.group == _egi:
            EARW[_v.index] = _e.weight
ear = (EARW > 0.97) & headmask
print("ear verts", int(ear.sum()), "PHI", PHI[ear].min(), PHI[ear].max(), "THETA", THETA[ear].min(), THETA[ear].max())
front = PHI < 89
_ekd = KDTree(int(ear.sum()))
for _i, _p in enumerate(V[ear]):
    _ekd.insert(Vector(_p), _i)
_ekd.balance()
EAR_D = np.full(len(V), 1.0)
for _i in np.where(near_head & (np.abs(V[:, 0]) > 0.04))[0]:
    EAR_D[_i] = _ekd.find(Vector(V[_i]))[2]
ear_near = EAR_D < 0.007
ear_zone = np.zeros(len(V), bool)
EAR_C = {}
for _sd in (1, -1):
    _sel = ear & (np.sign(V[:, 0]) == _sd)
    _ec = V[_sel].mean(0); EAR_C[_sd] = _ec
    _ry = np.where(V[:, 1] < _ec[1], 0.021, 0.03)
    _ez = ((V[:, 1] - _ec[1]) / _ry) ** 2 + ((V[:, 2] - (_ec[2] - 0.007)) / 0.041) ** 2
    ear_zone |= (_ez < 1.0) & (np.sign(V[:, 0]) == _sd) & (np.abs(V[:, 0]) > np.abs(_ec[0]) - 0.022)
print("ear zone verts", int(ear_zone.sum()))
_hfw = np.interp(PHI, [0, 40, 56, 180], [11, 11, 5.5, 6.5])
hair_w = smooth(thr - 1.5, thr + _hfw, THETA) ** 1.4 * near_head * (~ear) * smooth(0.0015, 0.0065, EAR_D)
hair_w *= smooth(-0.118, -0.098, rel[:, 2])            # soft nape edge instead of a hard cut
# beard back edge: a line in front of each ear that runs down-forward to the jaw angle below the lobe
beard_back = np.ones(len(V))
for _sd in (1, -1):
    _ev = V[ear & (np.sign(V[:, 0]) == _sd)]
    _fy = np.percentile(_ev[:, 1], 4); _bz = _ev[:, 2].min(); _tz = _ev[:, 2].max()
    _gap = 0.007 + 0.003 * smooth(_tz - 0.012, _bz, V[:, 2]) + 0.08 * np.clip(_bz + 0.004 - V[:, 2], 0, None)
    _w = smooth(0.0, 0.005, (_fy - _gap) - V[:, 1])
    _side = (np.sign(V[:, 0]) == _sd) & (np.abs(V[:, 0]) > 0.035)
    beard_back = np.where(_side, np.minimum(beard_back, _w), beard_back)
    print("ear", _sd, "front y", _fy - C[1], "z", _bz - EZ, _tz - EZ)

# mouth line + chin from the mid-face profile (front-most point per height)
_mid = headmask & (np.abs(V[:, 0]) < 0.004) & (V[:, 1] < NOSE[1] + 0.05)
_zs = np.arange(NOSE[2] - 0.095, NOSE[2] - 0.012, 0.001)
_prof = np.array([V[_mid & (np.abs(V[:, 2] - z) < 0.0012), 1].min() if (_mid & (np.abs(V[:, 2] - z) < 0.0012)).any() else np.nan for z in _zs])
_prof = np.convolve(np.nan_to_num(_prof, nan=np.nanmax(_prof)), np.ones(3) / 3, "same")
_up = (_zs > NOSE[2] - 0.05) & (_zs < NOSE[2] - 0.02)
UPLIP_Z = _zs[_up][np.argmin(_prof[_up])]
_lo = (_zs < UPLIP_Z - 0.006) & (_zs > UPLIP_Z - 0.03)
LOWLIP_Z = _zs[_lo][np.argmin(_prof[_lo])]
_slit = (_zs < UPLIP_Z) & (_zs > LOWLIP_Z)
LIP_Z = _zs[_slit][np.argmax(_prof[_slit])] if _slit.any() else (UPLIP_Z + LOWLIP_Z) / 2
_ch = (_zs < LOWLIP_Z - 0.012) & (_zs > LOWLIP_Z - 0.06)
CHIN_Z = _zs[_ch][np.argmin(_prof[_ch])] - 0.012
print("mouth: upper lip", UPLIP_Z - NOSE[2], "slit", LIP_Z - NOSE[2], "lower lip", LOWLIP_Z - NOSE[2], "chin", CHIN_Z - NOSE[2])
beard_top = np.interp(PHI, [0, 20, 40, 48, 54, 60, 70], [NOSE[2] - 0.0115, NOSE[2] - 0.018, NOSE[2] - 0.027, NOSE[2] - 0.008, EZ - 0.026, EZ - 0.008, EZ - 0.006])
print("NOSE-EZ", NOSE[2] - EZ)
beard_bot = np.interp(PHI, [0, 30, 55, 68, 80], [CHIN_Z - 0.03, CHIN_Z - 0.026, CHIN_Z - 0.016, EZ - 0.1, EZ - 0.094])
beard_w = smooth(0.0, 0.009, beard_top - V[:, 2]) * smooth(0.0, 0.02, V[:, 2] - beard_bot) * front * near_head * (~ear) * (~ear_near) * (~ear_zone) * beard_back
beard_w *= (rel[:, 1] < 0.01)
_lt, _lb = UPLIP_Z + 0.0008, LOWLIP_Z - 0.0065
LIP_C = (_lt + _lb) / 2; LIP_H = (_lt - _lb) / 2
lip_w = np.clip(1 - ((V[:, 0] / 0.027) ** 2 + ((V[:, 2] - LIP_C) / LIP_H) ** 2), 0, 1) * (V[:, 1] < NOSE[1] + 0.045)
lip_mask = (lip_w > 0.0)
beard_w *= (~lip_mask) * smooth(0.0, 0.07, ((V[:, 0] / 0.029) ** 2 + ((V[:, 2] - LIP_C) / (LIP_H + 0.0012)) ** 2) - 1.0)

brow_w = np.zeros(len(V))
for E in (EYE_L, EYE_R):
    s = np.sign(E[0])
    u = (V[:, 0] - E[0]) * s                                     # + = outward
    zc = E[2] + 0.0175 + 0.003 * np.cos(np.clip((u - 0.004) / 0.03, -1.4, 1.4)) - 0.002 * smooth(0.01, 0.025, u)
    half = 0.0042 - 0.0018 * smooth(0.005, 0.026, u)
    w = smooth(-0.019, -0.013, u) * smooth(0.028, 0.022, u) * smooth(half, half * 0.5, np.abs(V[:, 2] - zc))
    brow_w = np.maximum(brow_w, w * (V[:, 1] < E[1] + 0.012) * (V[:, 1] > E[1] - 0.03))

def put_attr(name, vals):
    a = me.color_attributes.new(name, "FLOAT_COLOR", "POINT")
    cols = np.zeros((len(vals), 4), np.float32); cols[:, :3] = np.asarray(vals)[:, None]; cols[:, 3] = 1
    a.data.foreach_set("color", cols.ravel())
put_attr("m_hair", hair_w); put_attr("m_beard", beard_w); put_attr("m_lip", lip_w); put_attr("m_brow", brow_w)
def blob(cen, rad):
    return np.exp(-np.sum(((V - np.asarray(cen)) / np.asarray(rad)) ** 2, axis=1))
red_w = np.zeros(len(V)); dark_w = np.zeros(len(V))
for E in (EYE_L, EYE_R):
    sx_ = np.sign(E[0])
    red_w += 0.75 * blob(E + np.array([0.010 * sx_, -0.006, -0.032]), (0.022, 0.03, 0.02))
    dark_w += blob(E + np.array([0.0, -0.004, -0.013]), (0.017, 0.02, 0.0065))
    dark_w += 0.55 * blob(E + np.array([0.0, -0.003, 0.010]), (0.017, 0.02, 0.0045))
red_w += 0.9 * blob(NOSE + np.array([0, 0.006, 0.002]), (0.011, 0.016, 0.012))
red_w += 0.55 * ear
red_w = np.clip(red_w, 0, 1) * near_head
dark_w = np.clip(dark_w, 0, 1) * near_head
oil_w = np.clip(blob((0, NOSE[1] + 0.022, EZ + 0.05), (0.03, 0.05, 0.022)) + blob(NOSE, (0.012, 0.03, 0.03)), 0, 1) * near_head
put_attr("m_red", red_w); put_attr("m_dark", dark_w); put_attr("m_oil", oil_w)

# ===================================================================== skin material
def skin_mat():
    m, nt, out, tc = new_mat("skin")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L = nt.links.new
    def attr(n):
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = n; return a.outputs["Fac"]
    def math_(op, a, b_=None, v=None):
        mn = nt.nodes.new("ShaderNodeMath"); mn.operation = op
        L(a, mn.inputs[0]) if not isinstance(a, float) else None
        if isinstance(a, float):
            mn.inputs[0].default_value = a
        if b_ is not None:
            L(b_, mn.inputs[1])
        if v is not None:
            mn.inputs[1].default_value = v
        return mn.outputs[0]
    def noise(scale, detail=4, rough=0.5):
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = rough
        L(tc.outputs["Object"], nz.inputs["Vector"]); return nz.outputs["Fac"]
    def mix_into(prev, fac_sock, color, amount):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L(math_("MULTIPLY", fac_sock, v=amount), mx.inputs["Factor"])
        L(prev, mx.inputs["A"]); mx.inputs["B"].default_value = (*srgb2lin(color), 1)
        return mx.outputs["Result"]
    # light olive base with low-frequency mottling
    base = nt.nodes.new("ShaderNodeMix"); base.data_type = "RGBA"
    base.inputs["A"].default_value = (*srgb2lin((0.84, 0.64, 0.51)), 1)
    base.inputs["B"].default_value = (*srgb2lin((0.79, 0.585, 0.47)), 1)
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
    L(noise(22, 5, 0.6), mr.inputs["Value"]); L(mr.outputs["Result"], base.inputs["Factor"])
    col = base.outputs["Result"]
    # tiny melanin spots
    sp = nt.nodes.new("ShaderNodeTexVoronoi"); sp.inputs["Scale"].default_value = 420; L(tc.outputs["Object"], sp.inputs["Vector"])
    spot = nt.nodes.new("ShaderNodeMapRange"); spot.inputs["From Min"].default_value = 0.12; spot.inputs["From Max"].default_value = 0.0
    L(sp.outputs["Distance"], spot.inputs["Value"])
    col = mix_into(col, spot.outputs["Result"], (0.66, 0.47, 0.37), 0.22)
    col = mix_into(col, attr("m_red"), (0.80, 0.50, 0.44), 0.42)
    col = mix_into(col, attr("m_dark"), (0.56, 0.42, 0.37), 0.4)
    col = mix_into(col, attr("m_lip"), (0.68, 0.42, 0.38), 0.7)
    col = mix_into(col, attr("m_beard"), (0.48, 0.38, 0.32), 0.5)
    col = mix_into(col, attr("m_hair"), (0.14, 0.11, 0.095), 0.82)
    col = mix_into(col, attr("m_brow"), (0.40, 0.31, 0.26), 0.4)
    col = mix_into(col, attr("m_knuckle"), (0.70, 0.47, 0.41), 0.35)
    L(col, b.inputs["Base Color"])
    try:
        b.subsurface_method = "RANDOM_WALK_SKIN"
    except Exception:
        pass
    b.inputs["Subsurface Weight"].default_value = 0.5
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.55, 0.36)
    b.inputs["Subsurface Scale"].default_value = 0.0035
    set_in(b, "Specular IOR Level", 0.5)
    set_in(b, "Sheen Weight", 0.18); set_in(b, "Sheen Roughness", 0.35)
    # roughness: oily T-zone, drier cheeks, micro variation
    rv = nt.nodes.new("ShaderNodeMapRange"); rv.inputs["To Min"].default_value = 0.38; rv.inputs["To Max"].default_value = 0.54
    L(noise(140, 6), rv.inputs["Value"])
    rough = math_("SUBTRACT", rv.outputs["Result"], math_("MULTIPLY", attr("m_oil"), v=0.12))
    L(rough, b.inputs["Roughness"])
    # micro relief: pores (pits) -> fine creases -> mid-scale unevenness, chained bumps
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 2300; L(tc.outputs["Object"], vo.inputs["Vector"])
    pit = nt.nodes.new("ShaderNodeMapRange"); pit.inputs["From Min"].default_value = 0.0; pit.inputs["From Max"].default_value = 0.42
    L(vo.outputs["Distance"], pit.inputs["Value"])
    b1 = nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.6; b1.inputs["Distance"].default_value = 0.00025
    L(pit.outputs["Result"], b1.inputs["Height"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.22; b2.inputs["Distance"].default_value = 0.0003
    L(noise(380, 10, 0.62), b2.inputs["Height"]); L(b1.outputs["Normal"], b2.inputs["Normal"])
    b3 = nt.nodes.new("ShaderNodeBump"); b3.inputs["Strength"].default_value = 0.2; b3.inputs["Distance"].default_value = 0.0012
    L(noise(38, 4), b3.inputs["Height"]); L(b2.outputs["Normal"], b3.inputs["Normal"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "Y"; wv.inputs["Scale"].default_value = 520
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3
    L(tc.outputs["Object"], wv.inputs["Vector"])
    kn = attr("m_knuckle")
    b4 = nt.nodes.new("ShaderNodeBump"); b4.inputs["Distance"].default_value = 0.0004
    L(kn, b4.inputs["Strength"]); L(wv.outputs["Fac"], b4.inputs["Height"]); L(b3.outputs["Normal"], b4.inputs["Normal"])
    L(b4.outputs["Normal"], b.inputs["Normal"])
    L(b.outputs[0], out.inputs["Surface"])
    return m
H.data.materials.clear(); H.data.materials.append(skin_mat())

# ===================================================================== eyes
def eye_mat():
    m, nt, out, tc = new_mat("eye")
    L = nt.links.new
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    sc = nt.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 1.0 / EYE_R_
    L(tc.outputs["Object"], sc.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(sc.outputs[0], sep.inputs[0])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); L(sep.outputs["X"], cmb.inputs["X"]); L(sep.outputs["Z"], cmb.inputs["Y"])
    rl = nt.nodes.new("ShaderNodeVectorMath"); rl.operation = "LENGTH"; L(cmb.outputs[0], rl.inputs[0])
    r = rl.outputs["Value"]
    # radial fibres: unit direction (cos,sin) at high freq, radius at low freq
    nv = nt.nodes.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"; L(cmb.outputs[0], nv.inputs[0])
    sc2 = nt.nodes.new("ShaderNodeVectorMath"); sc2.operation = "SCALE"; sc2.inputs["Scale"].default_value = 28.0; L(nv.outputs[0], sc2.inputs[0])
    rz = nt.nodes.new("ShaderNodeCombineXYZ"); rz.inputs["X"].default_value = 0
    mr_ = nt.nodes.new("ShaderNodeMath"); mr_.operation = "MULTIPLY"; mr_.inputs[1].default_value = 4.0; L(r, mr_.inputs[0]); L(mr_.outputs[0], rz.inputs["Z"])
    ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; L(sc2.outputs[0], ad.inputs[0]); L(rz.outputs[0], ad.inputs[1])
    fib = nt.nodes.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 1.0; fib.inputs["Detail"].default_value = 8
    fib.inputs["Roughness"].default_value = 0.65; L(ad.outputs[0], fib.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    stops = [(0.0, (0.008, 0.008, 0.008)), (0.165, (0.008, 0.008, 0.008)), (0.18, (0.16, 0.09, 0.04)), (0.26, (0.30, 0.18, 0.08)),
             (0.33, (0.19, 0.105, 0.05)), (0.42, (0.11, 0.065, 0.035)), (0.465, (0.06, 0.04, 0.03)), (0.50, (0.70, 0.64, 0.60)),
             (0.56, (0.84, 0.80, 0.76)), (1.0, (0.84, 0.79, 0.75))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*srgb2lin(stops[0][1]), 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*srgb2lin(stops[-1][1]), 1)
    for pos, c in stops[1:-1]:
        e = cr.elements.new(pos); e.color = (*srgb2lin(c), 1)
    jit = nt.nodes.new("ShaderNodeMath"); jit.operation = "MULTIPLY_ADD"; jit.inputs[1].default_value = 0.035; jit.inputs[2].default_value = -0.017
    L(fib.outputs["Fac"], jit.inputs[0])
    rj = nt.nodes.new("ShaderNodeMath"); rj.operation = "ADD"; L(r, rj.inputs[0]); L(jit.outputs[0], rj.inputs[1])
    # back half of the ball -> sclera colour (iris only on the front pole, -Y)
    front = nt.nodes.new("ShaderNodeMath"); front.operation = "GREATER_THAN"; front.inputs[1].default_value = 0.0; L(sep.outputs["Y"], front.inputs[0])
    rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MAXIMUM"; L(rj.outputs[0], rr.inputs[0]); L(front.outputs[0], rr.inputs[1])
    L(rr.outputs[0], ramp.inputs["Fac"])
    # fibres modulate iris brightness; sclera gets warmer/redder towards the corners
    fm = nt.nodes.new("ShaderNodeMapRange"); fm.inputs["To Min"].default_value = 0.6; fm.inputs["To Max"].default_value = 1.25
    L(fib.outputs["Fac"], fm.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    L(ramp.outputs["Color"], mul.inputs["A"])
    fc = nt.nodes.new("ShaderNodeCombineXYZ"); [L(fm.outputs["Result"], fc.inputs[k]) for k in ("X", "Y", "Z")]
    irismask = nt.nodes.new("ShaderNodeMath"); irismask.operation = "LESS_THAN"; irismask.inputs[1].default_value = 0.47; L(rr.outputs[0], irismask.inputs[0])
    mfac = nt.nodes.new("ShaderNodeMix"); mfac.data_type = "RGBA"; L(irismask.outputs[0], mfac.inputs["Factor"])
    mfac.inputs["A"].default_value = (1, 1, 1, 1); L(fc.outputs[0], mfac.inputs["B"])
    L(mfac.outputs["Result"], mul.inputs["B"])
    red = nt.nodes.new("ShaderNodeMapRange"); red.inputs["From Min"].default_value = -0.45; red.inputs["From Max"].default_value = 0.2
    L(sep.outputs["Y"], red.inputs["Value"])
    rmix = nt.nodes.new("ShaderNodeMix"); rmix.data_type = "RGBA"
    rm2 = nt.nodes.new("ShaderNodeMath"); rm2.operation = "MULTIPLY"; rm2.inputs[1].default_value = 0.55; L(red.outputs["Result"], rm2.inputs[0])
    L(rm2.outputs[0], rmix.inputs["Factor"]); L(mul.outputs["Result"], rmix.inputs["A"])
    rmix.inputs["B"].default_value = (*srgb2lin((0.74, 0.56, 0.52)), 1)
    L(rmix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.4); b.inputs["Subsurface Scale"].default_value = 0.002
    L(b.outputs[0], out.inputs["Surface"])
    return m

def cornea_mat():
    m, nt, out, tc = new_mat("cornea")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 0.0
    set_in(b, "Transmission Weight", 1.0); set_in(b, "IOR", 1.376)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m

EYE_R_ = EYE_RAD * 0.92
EM = eye_mat(); CM = cornea_mat()
HEAD_OBJS_EYES = []
for key, E in (("L", EYE_L), ("R", EYE_R)):
    O = EYE_OPEN[key][0]
    gaze = Vector(tuple(O - E)).normalized()
    gaze = (gaze + Vector((-np.sign(E[0]) * 0.035, 0, -0.02))).normalized()      # slight convergence, look a bit down
    q = Vector((0, -1, 0)).rotation_difference(gaze)
    for nm, rad, mat in (("eyeball", EYE_R_, EM), ("cornea", EYE_R_ * 1.004, CM)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=rad, location=tuple(E + np.array([0, 0.0012, 0])))
        eo = bpy.context.active_object; eo.name = nm; bpy.ops.object.shade_smooth()
        if nm == "cornea":
            for v in eo.data.vertices:
                c_ = -v.co.y / rad
                if c_ > 0.8:
                    v.co += v.co.normalized() * rad * 0.075 * ((c_ - 0.8) / 0.2) ** 1.5
            eo.visible_shadow = False
        eo.rotation_mode = "QUATERNION"; eo.rotation_quaternion = q
        eo.data.materials.append(mat); HEAD_OBJS_EYES.append(eo)

# ===================================================================== hair curves
HEAD_OBJS = []
BVH_BODY = BVHTree.FromObject(H, bpy.context.evaluated_depsgraph_get())
TRI = np.array([[l.vertices[0], l.vertices[1], l.vertices[2]] for l in me.loop_triangles]) if me.loop_triangles else None
me.calc_loop_triangles()
TRI = np.array([lt.vertices[:] for lt in me.loop_triangles])

def sample_roots(weight, n):
    w = weight[TRI].mean(1)
    a = V[TRI[:, 1]] - V[TRI[:, 0]]; b_ = V[TRI[:, 2]] - V[TRI[:, 0]]
    area = 0.5 * np.linalg.norm(np.cross(a, b_), axis=1)
    p = w * area
    if p.sum() <= 0:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0)
    idx = RNG.choice(len(TRI), size=n, p=p / p.sum())
    r1, r2 = RNG.random(n), RNG.random(n)
    flip = r1 + r2 > 1; r1[flip], r2[flip] = 1 - r1[flip], 1 - r2[flip]
    t = TRI[idx]
    pos = V[t[:, 0]] * (1 - r1 - r2)[:, None] + V[t[:, 1]] * r1[:, None] + V[t[:, 2]] * r2[:, None]
    nrm = N[t[:, 0]] * (1 - r1 - r2)[:, None] + N[t[:, 1]] * r1[:, None] + N[t[:, 2]] * r2[:, None]
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    wt = weight[t].mean(1)
    return pos, nrm, wt

def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def grow(roots, nrms, lengths, flow, lift, npts, jitter, min_off):
    """vectorised strand growth with surface push-out"""
    S = len(roots)
    pts = np.zeros((S, npts, 3)); pts[:, 0] = roots
    d = norm(flow - nrms * (flow * nrms).sum(1)[:, None])
    v = norm(nrms * lift[:, None] + d)
    step = lengths / (npts - 1)
    for i in range(1, npts):
        v = norm(v + d * 0.35 + RNG.normal(0, jitter, (S, 3)))
        p = pts[:, i - 1] + v * step[:, None]
        for s in range(S):
            loc, nn, _, dist = BVH_BODY.find_nearest(Vector(p[s]))
            if loc is None:
                continue
            q = np.array(loc); nv = np.array(nn)
            off = (p[s] - q) @ nv
            if off < min_off[s]:
                p[s] = p[s] + nv * (min_off[s] - off)
        pts[:, i] = p
    return pts

def make_curves(name, strands, r_root, r_tip, mat):
    S, P, _ = strands.shape
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([P] * S)
    cv.position_data.foreach_set("vector", strands.reshape(-1).astype(np.float32))
    rad = np.tile(np.linspace(r_root, r_tip, P), S).astype(np.float32)
    a = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT")
    a.data.foreach_set("value", rad)
    cv.materials.append(mat)
    o = link(bpy.data.objects.new(name, cv))
    HEAD_OBJS.append(o)
    return o

def hair_mat(name, melanin, redness, rough, rand=0.15):
    m, nt, out, tc = new_mat(name)
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    try:
        h.parametrization = "MELANIN"
    except Exception:
        pass
    set_in(h, "Melanin", melanin); set_in(h, "Melanin Redness", redness)
    set_in(h, "Roughness", rough); set_in(h, "Radial Roughness", 0.45); set_in(h, "Coat", 0.0)
    set_in(h, "Random Color", rand); set_in(h, "Random Roughness", 0.15)
    nt.links.new(h.outputs[0], out.inputs["Surface"])
    return m

HAIR_M = hair_mat("hair", 0.955, 0.1, 0.34, 0.22)
BEARD_M = hair_mat("beard", 0.955, 0.18, 0.38, 0.18)

# ---- scalp: side part on the character's left (+x), combed along the scalp surface
PART_X = C[0] + 0.03
PART_Y1 = C[1] + 0.045                                   # part runs from the front hairline back to the crown
def scalp_fields(pos):
    r = pos - C
    phi = np.degrees(np.arctan2(np.abs(r[:, 0]), -r[:, 1]))
    th = np.degrees(np.arctan2(r[:, 2], np.hypot(r[:, 0], r[:, 1])))
    top = smooth(14, 42, th)
    frontf = smooth(70, 20, phi) * smooth(10, 35, th)
    crown = smooth(-0.01, 0.06, pos[:, 1] - C[1]) * top
    _px = PART_X + 0.004 * np.sin(pos[:, 1] * 210.0 + 1.3) + RNG.normal(0, 0.0028, len(pos))
    side = np.where(pos[:, 0] > _px, 1.0, -1.0)          # +1 = small side, -1 = sweep side (soft, layered part)
    return r, phi, th, top, frontf, crown, side

def groom_params(pos):
    r, phi, th, top, frontf, crown, side = scalp_fields(pos)
    n = len(pos)
    big = side < 0
    # comb direction (world), projected onto the scalp while growing
    top_dir = np.zeros((n, 3))
    top_dir[:, 0] = np.where(big, -0.42 - 0.25 * frontf, 0.75)
    top_dir[:, 1] = np.where(big, 1.0, 0.75)
    top_dir[:, 2] = np.where(big, 0.35 * frontf, -0.35)
    side_dir = np.zeros((n, 3)); side_dir[:, 0] = np.sign(r[:, 0]) * 0.15; side_dir[:, 1] = 0.55; side_dir[:, 2] = -1.0
    back_dir = np.zeros((n, 3)); back_dir[:, 1] = 0.35; back_dir[:, 2] = -1.0; back_dir[:, 0] = np.sign(r[:, 0]) * 0.1
    blend_top = top * (1 - crown * 0.6)
    flow = top_dir * blend_top[:, None] + side_dir * (1 - blend_top)[:, None]
    flow = flow * (1 - crown * 0.5)[:, None] + back_dir * (crown * 0.5)[:, None]
    hl = interp_table(HAIRLINE, phi)
    taper = smooth(hl, hl + 50, th)
    side_len = 0.0035 + 0.021 * taper ** 1.25
    length = (side_len * (1 - top) + 0.012 * top + top * np.where(big, 0.040, 0.03) + 0.016 * frontf * big - 0.010 * crown) * RNG.uniform(0.86, 1.08, n)
    vol = 0.0007 + 0.0014 * taper + top * (0.009 + np.where(big, 0.016, 0.006) * frontf)
    lift = 0.25 + top * (0.7 + 2.2 * frontf * big)
    return flow, length, vol, lift, side

def comb(roots, nrms, flow, lengths, vol, lift, npts, jit):
    S = len(roots); P = np.zeros((S, npts, 3)); P[:, 0] = roots
    step = lengths / (npts - 1)
    for s in range(S):
        p = roots[s].copy(); f = flow[s]; pv = None
        for i in range(1, npts):
            t = i / (npts - 1)
            loc, nn, _, _ = BVH_BODY.find_nearest(Vector(p))
            n_ = np.array(nn) if nn is not None else nrms[s]
            d = f - n_ * (f @ n_); d /= max(np.linalg.norm(d), 1e-9)
            v = d + n_ * lift[s] * max(0.0, 1.0 - 2.4 * t)
            v /= np.linalg.norm(v)
            if pv is not None:
                v = pv * 0.45 + v * 0.55; v /= np.linalg.norm(v)
            v = v + RNG.normal(0, jit, 3); v /= np.linalg.norm(v)
            p = p + v * step[s]
            loc, nn, _, _ = BVH_BODY.find_nearest(Vector(p))
            if loc is not None:
                q_ = np.array(loc); n2 = np.array(nn); off = (p - q_) @ n2
                tgt = vol[s] * min(1.0, t * 2.2)
                if off < tgt:
                    p = p + n2 * (tgt - off)
                elif off > tgt * 1.5 + 0.0025:
                    p = p - n2 * (off - tgt * 1.5 - 0.0025)
            P[s, i] = p; pv = v
    return P

# no roots in the parting itself
r_, phi_, th_, top_, *_ = scalp_fields(V)
part_gap = (np.abs(V[:, 0] - PART_X) < 0.0015) & (V[:, 1] < PART_Y1) & (top_ > 0.3)
hair_w = hair_w * (1.0 - 0.35 * part_gap)
NG, NS, NP = 2000, 200000, 12
groots, gn, _ = sample_roots(hair_w, NG)
gflow, glen, gvol, glift, gside = groom_params(groots)
_gt = smooth(10, 40, scalp_fields(groots)[3])
gflow = gflow + RNG.normal(0, 0.32, gflow.shape) * (0.35 + 0.65 * _gt)[:, None]
glen = glen * RNG.uniform(0.7, 1.28, NG); gvol = gvol * RNG.uniform(0.55, 1.5, NG); glift = glift * RNG.uniform(0.6, 1.4, NG)
GP = comb(groots, gn, gflow, glen, gvol, glift, NP, 0.03)
print("guides ok")
sroots, sn, sw = sample_roots(hair_w, NS)
s_top = scalp_fields(sroots)[3]
_, _, svol, _, sside = groom_params(sroots)
strands = np.zeros((NS, NP, 3))
t = np.linspace(0, 1, NP)[None, :, None]
for sd_ in (-1.0, 1.0):
    gi_ = np.where(gside == sd_)[0]; si_ = np.where(sside == sd_)[0]
    if len(gi_) == 0 or len(si_) == 0:
        continue
    kd = KDTree(len(gi_))
    for j, gidx in enumerate(gi_):
        kd.insert(Vector(groots[gidx]), j)
    kd.balance()
    for sidx in si_:
        hits = kd.find_n(Vector(sroots[sidx]), 3)
        w_ = np.array([1.0 / (h[2] + 0.002) for h in hits]); w_ /= w_.sum()
        rel = sum(w_[k] * (GP[gi_[h[1]]] - GP[gi_[h[1]]][0]) for k, h in enumerate(hits))
        base = sroots[sidx] + rel
        g0 = GP[gi_[hits[0][1]]]
        tt = t[0, :, 0][:, None]
        cf = 0.14 + 0.61 * s_top[sidx] + RNG.uniform(-0.08, 0.08)
        strands[sidx] = base + (g0 - base) * cf * tt ** 1.1
strands += RNG.normal(0, 0.0003, strands.shape) * t
fly = RNG.random(NS) < 0.002
strands[fly] += RNG.normal(0, 0.0012, (fly.sum(), NP, 3)) * t[0] ** 2
strands[:, 0] = sroots
scale_ = (RNG.uniform(0.78, 1.0, NS) * (0.35 + 0.65 * smooth(0.15, 0.85, sw)))[:, None, None]
strands = sroots[:, None, :] + (strands - sroots[:, None, :]) * scale_
# keep every point outside the scalp
flat = strands.reshape(-1, 3); minoff = np.repeat(0.0005 + 0.5 * svol, NP)
for k_ in range(len(flat)):
    if k_ % NP == 0:
        continue
    loc, nn, _, _ = BVH_BODY.find_nearest(Vector(flat[k_]))
    if loc is None:
        continue
    off = (flat[k_] - np.array(loc)) @ np.array(nn)
    if off < minoff[k_]:
        flat[k_] += np.array(nn) * (minoff[k_] - off)
strands = flat.reshape(NS, NP, 3)
make_curves("hair", strands, 0.00004, 0.000008, HAIR_M)
print("hair ok", NS)

# ---- eyelashes along the lid rims
LASH_M = hair_mat("lash", 1.0, 0.05, 0.45, 0.02)
lash_all = []
for key, E in (("L", EYE_L), ("R", EYE_R)):
    O, RU, RL = EYE_OPEN[key]
    sx_ = np.sign(E[0])
    for upper in (True, False):
        pts = RU if upper else RL
        u = (pts[:, 0] - O[0]) * sx_
        order = np.argsort(u); pts = pts[order]; u = u[order]
        if len(pts) < 3:
            continue
        nl = 110 if upper else 45
        us = np.sort(RNG.uniform(u.min() + (u.max() - u.min()) * 0.14, u.max() - (u.max() - u.min()) * 0.03, nl))
        rootsl = np.stack([np.interp(us, u, pts[:, k]) for k in range(3)], 1)
        s01 = (us - u.min()) / (u.max() - u.min())
        rootsl += np.array([0, -0.0007, 0.0004 if upper else -0.0004])
        up = np.array([0, 0, 1.0 if upper else -1.0])
        outw = np.array([sx_, 0, 0])
        Ln = (0.0085 if upper else 0.0036) * (0.55 + 0.45 * np.sin(np.pi * np.clip(s01 * 0.9 + 0.1, 0, 1))) * RNG.uniform(0.8, 1.1, nl)
        for k in range(nl):
            d0 = np.array([0, -1.0, 0]) + up * (0.35 if upper else 0.55) + outw * (0.25 * s01[k])
            d0 /= np.linalg.norm(d0)
            pp = [rootsl[k]]
            for i in range(1, 6):
                tt_ = i / 5
                d = d0 + up * (1.3 if upper else 0.4) * tt_ + RNG.normal(0, 0.04, 3)
                d /= np.linalg.norm(d)
                pp.append(pp[-1] + d * Ln[k] / 5)
            lash_all.append(pp)
LA = np.array(lash_all)
make_curves("lashes", LA, 0.00009, 0.00002, LASH_M)
print("lashes ok", len(LA))

# ---- beard
NB = 58000
broots, bn, bw = sample_roots(beard_w, NB)
br = broots - C
mous = (np.abs(br[:, 0]) < 0.03) & (broots[:, 2] > LIP_Z)
bflow = np.zeros_like(broots); bflow[:, 2] = -1.0
bflow[:, 0] = np.sign(br[:, 0]) * np.where(mous, 0.5, 0.1)
bflow[:, 1] = np.where(mous, 0.0, 0.15)
chin_b = smooth(LIP_Z - 0.014, LIP_Z - 0.04, broots[:, 2]) * smooth(42, 12, np.degrees(np.arctan2(np.abs(br[:, 0]), -br[:, 1])))
_bphi = np.degrees(np.arctan2(np.abs(br[:, 0]), -br[:, 1]))
_sbf = 1.0 - smooth(46, 56, _bphi) * (1.0 - smooth(EZ - 0.002, EZ - 0.04, broots[:, 2]))   # sideburn fade
blen = (0.0007 + (0.0014 + 0.0008 * bw + 0.0026 * chin_b + 0.0011 * mous) * _sbf) * RNG.uniform(0.7, 1.15, NB)
bflow[:, 1] -= 0.35 * chin_b
B = grow(broots, bn, blen, bflow, np.full(NB, 0.15), 4, 0.16, np.full(NB, 0.0005))
make_curves("beard", B, 0.000033, 0.000012, BEARD_M)
print("beard ok")

# ---- eyebrows
NBR = 2600
eroots, en, ew = sample_roots(brow_w, NBR)
u = np.abs(eroots[:, 0]) - np.abs(EYE_L[0])
eflow = np.zeros_like(eroots)
eflow[:, 0] = np.sign(eroots[:, 0]) * smooth(-0.016, -0.004, u)
eflow[:, 2] = 0.25 + 1.2 * smooth(-0.004, -0.016, u)
elen = (0.006 + 0.005 * ew) * RNG.uniform(0.8, 1.2, NBR)
EB = grow(eroots, en, elen, eflow, np.full(NBR, 0.12), 4, 0.12, np.full(NBR, 0.0005))
make_curves("brows", EB, 0.00005, 0.00002, BEARD_M)
print("brows ok")

# ===================================================================== earbuds (stem-style, no branding)
def plain_mat(name, color, rough, metal=0.0, coat=0.0, sss=0.0):
    m, nt, out, tc = new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*srgb2lin(color), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; set_in(b, "Coat Weight", coat); set_in(b, "Coat Roughness", 0.04)
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = 0.001
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m, nt, b, tc
BUD_M, *_ = plain_mat("bud_white", (0.94, 0.94, 0.93), 0.14, coat=0.9, sss=0.15)
SIL_M, *_ = plain_mat("bud_silicone", (0.88, 0.88, 0.86), 0.5, sss=0.3)
MET_M, *_ = plain_mat("bud_metal", (0.78, 0.78, 0.80), 0.28, metal=1.0)
GR_M, ntg, bg, tcg = plain_mat("bud_grille", (0.025, 0.025, 0.028), 0.55)
_w1 = ntg.nodes.new("ShaderNodeTexWave"); _w1.inputs["Scale"].default_value = 1800; _w1.bands_direction = "X"
_w2 = ntg.nodes.new("ShaderNodeTexWave"); _w2.inputs["Scale"].default_value = 1800; _w2.bands_direction = "Y"
for _w in (_w1, _w2):
    ntg.links.new(tcg.outputs["Object"], _w.inputs["Vector"])
_mx = ntg.nodes.new("ShaderNodeMath"); _mx.operation = "MULTIPLY"
ntg.links.new(_w1.outputs["Fac"], _mx.inputs[0]); ntg.links.new(_w2.outputs["Fac"], _mx.inputs[1])
_bp = ntg.nodes.new("ShaderNodeBump"); _bp.inputs["Distance"].default_value = 0.0002
ntg.links.new(_mx.outputs[0], _bp.inputs["Height"]); ntg.links.new(_bp.outputs["Normal"], bg.inputs["Normal"])

def rr_ring(w, d, r, z, seg=6):
    pts = []
    for cx_, cy_, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx_ + r * math.cos(a), cy_ + r * math.sin(a), z))
    return pts

def loft(name, rings, mat, cap_bot=True, cap_top=True):
    bm = bmesh.new(); vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for A, B_ in zip(vr[:-1], vr[1:]):
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B_[(i + 1) % n], B_[i]))
    if cap_bot:
        bm.faces.new(list(reversed(vr[0])))
    if cap_top:
        bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = link(bpy.data.objects.new(name, me_))
    for pl in me_.polygons:
        pl.use_smooth = True
    o.data.materials.append(mat)
    return o

def earbud(side, centre):
    """local frame: x = outward from the head, y = forward(-Y face) is -y, z = up; stem runs down"""
    parts = []
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.0082)
    hd = bpy.context.active_object; hd.name = "bud_head"; hd.scale = (0.86, 1.0, 0.95)
    bpy.ops.object.transform_apply(scale=True); bpy.ops.object.shade_smooth(); hd.data.materials.append(BUD_M); parts.append(hd)
    # silicone tip going into the canal (towards the head = -x)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.0052, location=(-0.0068, -0.0015, 0.0012))
    tp = bpy.context.active_object; tp.name = "bud_tip"; tp.scale = (0.75, 1.0, 1.0)
    bpy.ops.object.transform_apply(scale=True); bpy.ops.object.shade_smooth(); tp.data.materials.append(SIL_M); parts.append(tp)
    # outer sensor window + top mic slot (dark grilles flush on the shell)
    for nm, loc, r_, sc_ in (("bud_sensor", (0.0068, -0.0035, 0.0015), 0.0021, (1, 1.25, 1)), ("bud_vent", (0.0045, 0.0042, 0.0042), 0.0014, (1, 1.8, 1))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r_, depth=0.0016, location=loc, rotation=(0, math.radians(90), 0))
        g = bpy.context.active_object; g.name = nm; g.scale = sc_; bpy.ops.object.shade_smooth(); g.data.materials.append(GR_M); parts.append(g)
    # stem: rounded-rect loft, slightly tapered
    rings = []
    for k in range(9):
        t = k / 8
        z = -0.0035 - 0.0275 * t
        rings.append(rr_ring(0.0049 - 0.0005 * t, 0.0058 - 0.0006 * t, 0.0022 - 0.0002 * t, z))
    st = loft("bud_stem", rings, BUD_M); parts.append(st)
    sub_ = st.modifiers.new("sub", "SUBSURF"); sub_.render_levels = 2
    # stem mic slit on the outer face and metal foot with a dark mic mesh
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0011, depth=0.0012, location=(0.0024, 0, -0.0095), rotation=(0, math.radians(90), 0))
    ms = bpy.context.active_object; ms.name = "bud_mic"; ms.scale = (1, 2.4, 1); bpy.ops.object.shade_smooth(); ms.data.materials.append(GR_M); parts.append(ms)
    foot = loft("bud_foot", [rr_ring(0.0044, 0.0052, 0.002, -0.0310), rr_ring(0.0044, 0.0052, 0.002, -0.0322)], MET_M); parts.append(foot)
    mesh_ = loft("bud_footmesh", [rr_ring(0.0030, 0.0038, 0.0014, -0.03222), rr_ring(0.0030, 0.0038, 0.0014, -0.03230)], GR_M); parts.append(mesh_)
    # place: stem tilted forward along the jaw, outer face looking out
    Rm = Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Rotation(math.radians(8 * side), 4, "Y")
    if side < 0:
        Rm = Rm @ Matrix.Scale(-1, 4, Vector((1, 0, 0)))
    T = Matrix.Translation(Vector(tuple(centre))) @ Rm
    for o in parts:
        o.data.transform(T @ o.matrix_world); o.matrix_world = Matrix.Identity(4)
        if side < 0:
            o.data.flip_normals()
        HEAD_OBJS.append(o)

for s in (1, -1):
    sel = ear & (np.sign(V[:, 0]) == s)
    if sel.sum() == 0:
        continue
    ec = V[sel].mean(0)
    earbud(s, ec + np.array([-s * 0.003, -0.010, -0.004]))
print("earbuds ok")


# ===================================================================== rest-pose clothing masks (indices survive posing)
PELV = LM["joint-pelvis"][0]; NECK = LM["joint-neck"][0]
def beyond(p, a, b, margin):
    d = (b - a) / np.linalg.norm(b - a)
    return (p - b) @ d - margin
HEM_Z = PELV[2] - 0.035
wrist_L = beyond(V, LM["joint-l-elbow"][0], LM["joint-l-hand"][0], -0.015)
wrist_R = beyond(V, LM["joint-r-elbow"][0], LM["joint-r-hand"][0], -0.015)
neck_cut = NECK[2] + 0.005 - 0.03 * smooth(0.0, -0.06, V[:, 1] - NECK[1])
HOOD_MASK = (V[:, 2] > HEM_Z) & (V[:, 2] < neck_cut) & (wrist_L < 0) & (wrist_R < 0)
forearm = (beyond(V, LM["joint-l-shoulder"][0], LM["joint-l-elbow"][0], 0.0) > 0) | (beyond(V, LM["joint-r-shoulder"][0], LM["joint-r-elbow"][0], 0.0) > 0)
PANTS_MASK = (V[:, 2] < PELV[2] + 0.09) & (V[:, 2] > LM["joint-l-ankle"][0][2] + 0.03) & (np.abs(V[:, 0]) < 0.34)
SHOE_MASK = V[:, 2] < LM["joint-l-ankle"][0][2] + 0.045
RIB = (V[:, 2] < HEM_Z + 0.055)
for side in ("l", "r"):
    RIB |= beyond(V, LM[f"joint-{side}-elbow"][0], LM[f"joint-{side}-hand"][0], -0.075) > 0
ra = me.attributes.new("rib", "FLOAT", "POINT"); ra.data.foreach_set("value", RIB.astype(np.float32))

# ===================================================================== pose
def pose_sit(rig):
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    pbs = rig.pose.bones
    def point(name, d):
        bpy.context.view_layer.update()
        pb = pbs[name]
        cur = (pb.tail - pb.head).normalized()
        q = cur.rotation_difference(Vector(d).normalized())
        M = pb.matrix.copy(); loc = M.to_translation()
        R = q.to_matrix().to_4x4() @ M.to_3x3().to_4x4(); R.translation = loc
        pb.matrix = R
    def twist(name, ang):
        bpy.context.view_layer.update()
        pb = pbs[name]
        ax = (pb.tail - pb.head).normalized()
        M = pb.matrix.copy(); loc = M.to_translation()
        R = Matrix.Rotation(ang, 4, ax) @ M.to_3x3().to_4x4(); R.translation = loc
        pb.matrix = R
    def d(x, y, z):
        return Vector((x, y, z))
    spines = sorted([pb.name for pb in pbs if pb.name.startswith("spine")], key=lambda n: pbs[n].head.z)
    for i, n in enumerate(spines):
        a = math.radians(3 + 2.5 * i)
        point(n, d(0, -math.sin(a), math.cos(a)))
    for n in ("neck01", "neck02", "neck03"):
        if n in pbs:
            point(n, d(0, -math.sin(math.radians(16)), math.cos(math.radians(16))))
    point("head", d(0, -0.02, 1))
    for s_, x in (("L", 1), ("R", -1)):
        for n in ("upperleg01", "upperleg02"):
            point(f"{n}.{s_}", d(0.13 * x, -1, -0.10))
        for n in ("lowerleg01", "lowerleg02"):
            point(f"{n}.{s_}", d(0.04 * x, -0.18, -1))
        point(f"foot.{s_}", d(0.06 * x, -1, -0.45))
        for n in ("upperarm01", "upperarm02"):
            point(f"{n}.{s_}", d(0.20 * x, -0.42, -1))
        for n in ("lowerarm01", "lowerarm02"):
            point(f"{n}.{s_}", d(-0.32 * x, -1, 0.10))
        twist(f"lowerarm02.{s_}", ARM_TWIST * x)
        point(f"wrist.{s_}", d(-0.16 * x, -1, -0.10))
        for seg, (ax_, ay_, az_) in ((1, (-0.45, -0.75, -0.30)), (2, (-0.38, -0.9, -0.38)), (3, (-0.32, -0.9, -0.5))):
            n = f"finger1-{seg}.{s_}"
            if n in pbs:
                point(n, d(ax_ * x, ay_, az_))
        for f in (2, 3, 4, 5):
            for seg, dz in ((1, -0.22 - 0.03 * (f - 2)), (2, -0.62), (3, -0.92)):
                n = f"finger{f}-{seg}.{s_}"
                if n in pbs:
                    point(n, d(-0.06 * x + 0.04 * (f - 3.5) * x, -1, dz))
    bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")

V_REST = V.copy()
ARM_TWIST = math.radians(float(argv[argv.index("--twist") + 1])) if "--twist" in argv else math.radians(-60)
HEAD_MAT = Matrix.Identity(4)
SIT_POSE = None
if POSE == "rig":
    pose_sit(RIG)
    SIT_POSE = {}
    for _pb in RIG.pose.bones:
        _l, _q, _s = _pb.matrix_basis.decompose()
        SIT_POSE[_pb.name] = {"loc": list(_l), "quat": list(_q)}
    for _pb in RIG.pose.bones:
        _pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
if POSE == "sit":
    pose_sit(RIG)
    pb = RIG.pose.bones["head"]
    HEAD_MAT = RIG.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ RIG.matrix_world.inverted()
for o in HEAD_OBJS + HEAD_OBJS_EYES:
    o.matrix_world = HEAD_MAT @ o.matrix_world
ARM.show_viewport = True; ARM.show_render = True
bpy.context.view_layer.objects.active = H; H.select_set(True)
if POSE != "rig":
    bpy.ops.object.modifier_apply(modifier=ARM.name)
    H.parent = None
bpy.context.view_layer.update()
V = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices])
BVH_BODY = BVHTree.FromObject(H, bpy.context.evaluated_depsgraph_get())
pbn = RIG.pose.bones["neck01"]
NECK_P = np.array(RIG.matrix_world @ pbn.head)
sd = H.modifiers.new("sub", "SUBSURF"); sd.levels = 0; sd.render_levels = 1
print("posed", POSE)

# ---- hands: knuckle crease mask + fingernail plates
_m, _nt, _out, _tc = new_mat("nail_mat")
_b = _nt.nodes.new("ShaderNodeBsdfPrincipled")
_at = _nt.nodes.new("ShaderNodeAttribute"); _at.attribute_name = "tipw"
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = "RGBA"
_mx.inputs["A"].default_value = (*srgb2lin((0.84, 0.66, 0.62)), 1); _mx.inputs["B"].default_value = (*srgb2lin((0.93, 0.89, 0.85)), 1)
_nt.links.new(_at.outputs["Fac"], _mx.inputs["Factor"]); _nt.links.new(_mx.outputs["Result"], _b.inputs["Base Color"])
_b.inputs["Roughness"].default_value = 0.22; set_in(_b, "Coat Weight", 0.7); set_in(_b, "Coat Roughness", 0.08)
_b.inputs["Subsurface Weight"].default_value = 0.3; _b.inputs["Subsurface Scale"].default_value = 0.001
_nt.links.new(_b.outputs[0], _out.inputs["Surface"]); NAIL_M = _m
pbs_ = RIG.pose.bones; mwr = RIG.matrix_world
joints = []
for sd_ in ("L", "R"):
    for f in range(1, 6):
        for seg in (1, 2, 3):
            n = f"finger{f}-{seg}.{sd_}"
            if n in pbs_ and not (f == 1 and seg == 1):
                joints.append(np.array(mwr @ pbs_[n].head))
joints = np.array(joints)
handish = np.zeros(len(V), bool)
for sd_ in ("L", "R"):
    handish |= np.linalg.norm(V - np.array(mwr @ pbs_[f"wrist.{sd_}"].head), axis=1) < 0.25
kn_w = np.zeros(len(V))
hi_ = np.where(handish)[0]
if len(hi_):
    dd = np.linalg.norm(V[hi_, None, :] - joints[None, :, :], axis=2).min(1)
    kn_w[hi_] = np.exp(-(dd / 0.0075) ** 2) * smooth(-0.1, 0.4, N[hi_, 2])
put_attr("m_knuckle", np.clip(kn_w * 1.2, 0, 1))
nail_parts = []
for sd_, x_ in (("L", 1), ("R", -1)):
    for f in range(1, 6):
        n = f"finger{f}-3.{sd_}"
        if n not in pbs_:
            continue
        h_ = mwr @ pbs_[n].head; t_ = mwr @ pbs_[n].tail
        ax = (t_ - h_); L_ = ax.length; ax.normalize()
        dors = Vector((0, 0, 1)) if f > 1 else Vector((-x_ * 0.75, 0, 0.65))
        dors = (dors - ax * dors.dot(ax)).normalized()
        c_ = h_ + ax * (L_ * 0.62)
        hit = BVH_BODY.ray_cast(c_ + dors * 0.03, -dors)
        if hit[0] is None:
            continue
        P0, nrm = Vector(hit[0]), Vector(hit[1])
        across = ax.cross(nrm).normalized(); along = nrm.cross(across).normalized()
        if along.dot(ax) < 0:
            along = -along
        w_ = 0.0118 if f > 1 else 0.0145; l_ = min(0.0125 if f > 1 else 0.0145, L_ * 0.62)
        NUa, NVa = 7, 6
        verts, faces, tipw = [], [], []
        for j in range(NVa):
            tt = j / (NVa - 1) - 0.5
            for i in range(NUa):
                ss = (i / (NUa - 1)) * 2 - 1
                lift = 0.00035 - 0.0021 * ss * ss - (0.0006 if tt < -0.4 else 0.0)
                q = P0 + across * (ss * w_ / 2 * (0.88 + 0.12 * (tt + 0.5))) + along * (tt * l_) + nrm * lift
                verts.append(tuple(q)); tipw.append(1.0 if tt > 0.33 else 0.0)
        for j in range(NVa - 1):
            for i in range(NUa - 1):
                faces.append((j * NUa + i, j * NUa + i + 1, (j + 1) * NUa + i + 1, (j + 1) * NUa + i))
        me_n = bpy.data.meshes.new("nail"); me_n.from_pydata(verts, [], faces); me_n.update()
        ca = me_n.color_attributes.new("tipw", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", np.repeat(np.array(tipw, np.float32), 4) * np.tile([1, 1, 1, 0], len(tipw)) + np.tile([0, 0, 0, 1.0], len(tipw)))
        on = link(bpy.data.objects.new("nail", me_n)); on.data.materials.append(NAIL_M)
        for pl in me_n.polygons:
            pl.use_smooth = True
        sl = on.modifiers.new("thick", "SOLIDIFY"); sl.thickness = 0.0006; sl.offset = 1
        sb = on.modifiers.new("sub", "SUBSURF"); sb.render_levels = 2
        nail_parts.append(on)
print("nails", len(nail_parts))

# ===================================================================== clothing from the body surface
def region_copy(name, vmask):
    o = H.copy(); o.data = H.data.copy(); o.name = name; link(o)
    for md in list(o.modifiers):
        o.modifiers.remove(md)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not vmask[v.index]], context="VERTS")
    bm.to_mesh(o.data); bm.free()
    for a in list(o.data.color_attributes):
        o.data.color_attributes.remove(a)
    o.data.materials.clear()
    return o

def loosen(o, smooth_iter, push, min_gap, noise=0.0, noise_scale=0.06):
    """smooth away anatomy, inflate, keep outside body by min_gap"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for _ in range(smooth_iter):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.6,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bnd = [v for v in bm.verts if v.is_boundary]
    for _ in range(6):
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, c in new.items():
            v.co = c
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * push(v.co)
    for v in bm.verts:
        loc, nn, _, _ = BVH_BODY.find_nearest(v.co)
        if loc is None:
            continue
        off = (v.co - loc).dot(nn)
        g = min_gap(v.co)
        if off < g:
            v.co += nn * (g - off)
    bm.to_mesh(o.data); bm.free()
    if noise > 0:
        tx = bpy.data.textures.new(o.name + "_wr", "CLOUDS"); tx.noise_scale = noise_scale; tx.noise_depth = 2
        d = o.modifiers.new("wrinkle", "DISPLACE"); d.texture = tx; d.strength = noise; d.mid_level = 0.5
        d.texture_coords = "OBJECT"
    return o

def fabric_mat(name, color, rough=0.85, sheen=0.6, rib=False, scale=900):
    m, nt, out, tc = new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*srgb2lin(color), 1)
    b.inputs["Roughness"].default_value = rough
    set_in(b, "Sheen Weight", sheen); set_in(b, "Sheen Roughness", 0.45)
    set_in(b, "Specular IOR Level", 0.3)
    if rib:
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "X"
        w.inputs["Scale"].default_value = 430
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); h = w.outputs["Fac"]
        st = 0.2
    else:
        w = nt.nodes.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = scale; w.inputs["Detail"].default_value = 2
        nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); h = w.outputs["Fac"]
        st = 0.25
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = st; bp.inputs["Distance"].default_value = 0.0006
    nt.links.new(h, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m

hoodie = region_copy("hoodie", HOOD_MASK)

def push_hoodie(co):
    z = co.z
    belly = 0.020 + 0.012 * smooth(PELV[2] + 0.25, PELV[2], z)
    return belly
def gap_hoodie(co):
    return 0.007 + 0.006 * smooth(PELV[2] + 0.3, PELV[2], co.z)
loosen(hoodie, 14, push_hoodie, gap_hoodie, noise=0.008, noise_scale=0.03)
import mathutils.noise as mnoise
def add_folds(o):
    me_ = o.data
    P = np.array([v.co[:] for v in me_.vertices]); Nn = np.array([v.normal[:] for v in me_.vertices])
    nz = np.array([mnoise.noise(Vector(tuple(q * 30.0))) for q in P])
    nz2 = np.array([mnoise.noise(Vector(tuple(q * 8.0 + 3.1))) for q in P])
    disp = np.zeros(len(P))
    pbs = RIG.pose.bones; mw = RIG.matrix_world
    def bw(n):
        return np.array(mw @ pbs[n].head)
    for sd in ("L", "R"):
        sh, el, wr = bw(f"upperarm01.{sd}"), bw(f"lowerarm01.{sd}"), bw(f"wrist.{sd}")
        for a, b_, amp in ((el, wr, lambda t: 0.0042 * smooth(0.4, 0.0, t) + 0.0052 * smooth(0.55, 1.0, t)),
                           (sh, el, lambda t: 0.0038 * smooth(0.5, 1.0, t) + 0.0015)):
            d = b_ - a; L = np.linalg.norm(d); u = d / L
            t = np.clip(((P - a) @ u) / L, 0, 1)
            proj = a + np.outer(t * L, u); rv = P - proj; dist = np.linalg.norm(rv, axis=1)
            ref = np.cross(u, [0, 0, 1.0]); ref /= np.linalg.norm(ref) + 1e-9; ref2 = np.cross(u, ref)
            th = np.arctan2(rv @ ref2, rv @ ref)
            ph = 2 * np.pi * t * L / 0.027 + 1.2 * th + 2.4 * nz + 1.5 * nz2
            disp += amp(t) * smooth(0.09, 0.065, dist) * np.sin(ph)
    zb = P[:, 2] - PELV[2]
    belly = smooth(0.0, 0.04, zb) * smooth(0.26, 0.12, zb) * (np.abs(P[:, 0]) < 0.21)
    disp += 0.0055 * belly * np.sin(2 * np.pi * zb / 0.034 + 2.0 * nz + 4.0 * nz2 + 9.0 * P[:, 0] * nz2)
    # drape: soft vertical folds hanging from the shoulders on the back
    back = (P[:, 1] > NECK_P[1] - 0.02) * smooth(NECK_P[2] - 0.05, NECK_P[2] - 0.2, P[:, 2]) * smooth(PELV[2] + 0.05, PELV[2] + 0.2, P[:, 2])
    disp += 0.003 * back * np.sin(2 * np.pi * P[:, 0] / 0.06 + 2.0 * nz2)
    co_ = P + Nn * disp[:, None]
    me_.vertices.foreach_set("co", co_.ravel()); me_.update()
add_folds(hoodie)
def heather_mat(name, c1, c2):
    m, nt, out, tc = new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); L = nt.links.new
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1400; nz.inputs["Detail"].default_value = 3
    L(tc.outputs["Object"], nz.inputs["Vector"])
    st_ = nt.nodes.new("ShaderNodeMapping"); st_.inputs["Scale"].default_value = (1.0, 1.0, 6.0)
    L(tc.outputs["Object"], st_.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 900; L(st_.outputs[0], nz2.inputs["Vector"])
    mxf = nt.nodes.new("ShaderNodeMath"); mxf.operation = "MULTIPLY"; L(nz.outputs["Fac"], mxf.inputs[0]); L(nz2.outputs["Fac"], mxf.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.15; mr.inputs["From Max"].default_value = 0.45
    L(mxf.outputs[0], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs["Result"], mx.inputs["Factor"])
    mx.inputs["A"].default_value = (*srgb2lin(c1), 1); mx.inputs["B"].default_value = (*srgb2lin(c2), 1)
    L(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95; set_in(b, "Sheen Weight", 0.45); set_in(b, "Sheen Roughness", 0.5)
    set_in(b, "Specular IOR Level", 0.25)
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.0005
    L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    L(b.outputs[0], out.inputs["Surface"])
    return m
HOODIE_M = heather_mat("fleece_heather", (0.115, 0.118, 0.128), (0.19, 0.193, 0.205))
RIB_M = fabric_mat("rib", (0.045, 0.046, 0.05), rib=True)
hoodie.data.materials.append(HOODIE_M); hoodie.data.materials.append(RIB_M)
rib_v = np.zeros(len(hoodie.data.vertices), np.float32); hoodie.data.attributes["rib"].data.foreach_get("value", rib_v); rib_v = rib_v > 0.5
for p in hoodie.data.polygons:
    p.material_index = 1 if all(rib_v[i] for i in p.vertices) else 0
    p.use_smooth = True
so = hoodie.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.004; so.offset = 1
ss = hoodie.modifiers.new("sub", "SUBSURF"); ss.levels = 1; ss.render_levels = 2

# collar: rolled hood edge around the neckline + folded hood on the back
bmh = bmesh.new(); bmh.from_mesh(hoodie.data); bmh.verts.ensure_lookup_table()
bound = [v for v in bmh.verts if v.is_boundary and v.co.z > NECK_P[2] - 0.12]
loop = np.array([v.co[:] for v in bound]); bmh.free()
ang = np.arctan2(loop[:, 0], loop[:, 1] - NECK_P[1]); order = np.argsort(ang); loop = loop[order]
kern = np.ones(15) / 15
loop = np.stack([np.convolve(np.r_[loop[-7:, j], loop[:, j], loop[:7, j]], kern, 'valid') for j in range(3)], 1)[::3]
cu = bpy.data.curves.new("collar", "CURVE"); cu.dimensions = "3D"
sp = cu.splines.new("POLY"); sp.points.add(len(loop) - 1)
for i, p in enumerate(loop):
    sp.points[i].co = (*p, 1)
sp.use_cyclic_u = True
cu.bevel_depth = 0.014; cu.bevel_resolution = 6
cu.splines[0].type = 'POLY'
co_ = link(bpy.data.objects.new("collar", cu)); co_.data.materials.append(HOODIE_M)
# hood: a draped fleece layer lying on the upper back (U-shaped lower edge)
hx = V[:, 0] / 0.115
hood_mask = (V[:, 1] > NECK_P[1] + 0.015) & (np.abs(hx) < 1.0) & \
            (V[:, 2] < NECK_P[2] - 0.05 - 0.03 * hx ** 2) & (V[:, 2] > NECK_P[2] - 0.27 + 0.13 * hx ** 2)
hood = region_copy("hood", hood_mask)
loosen(hood, 12, lambda co: 0.044 - 0.012 * smooth(NECK_P[2] - 0.05, NECK_P[2] - 0.25, co.z), lambda co: 0.03, noise=0.006, noise_scale=0.025)
for p_ in hood.data.polygons:
    p_.use_smooth = True
hood.data.materials.append(HOODIE_M)
so = hood.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.007; so.offset = 0
ss = hood.modifiers.new("sub", "SUBSURF"); ss.levels = 1; ss.render_levels = 2
print("hood verts", len(hood.data.vertices))
# drawstrings
CORD_M = fabric_mat("cord", (0.80, 0.80, 0.78), rough=0.7, sheen=0.3)
for sx in (-1, 1):
    pts = []
    for j in range(12):
        z = NECK_P[2] - 0.075 - j * 0.02
        y = -0.6
        hit = BVH_BODY.ray_cast(Vector((sx * 0.038, -0.6, z)), Vector((0, 1, 0)))
        yy = hit[0].y - 0.03 if hit[0] is not None else NECK_P[1] - 0.12
        pts.append((sx * (0.036 + 0.002 * j), yy, z))
    cu = bpy.data.curves.new("cord", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0025; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    o = link(bpy.data.objects.new("cord", cu)); o.data.materials.append(CORD_M)

# kangaroo pocket: a patch lifted off the hoodie front with slanted hand openings
bmp = bmesh.new(); bmp.from_mesh(hoodie.data); bmp.verts.ensure_lookup_table(); bmp.normal_update()
def in_pocket(f):
    c = f.calc_center_median(); zz = c.z - PELV[2]
    half = 0.15 - 0.045 * smooth(0.12, 0.2, zz)
    return f.normal.y < -0.35 and 0.03 < zz < 0.2 and abs(c.x) < half
keepf = [f for f in bmp.faces if in_pocket(f)]
if keepf:
    bmesh.ops.delete(bmp, geom=[f for f in bmp.faces if f not in set(keepf)], context="FACES")
    for v in bmp.verts:
        v.co += v.normal * 0.0042
    pk_me = bpy.data.meshes.new("pocket"); bmp.to_mesh(pk_me)
    pk = link(bpy.data.objects.new("pocket", pk_me)); pk.data.materials.append(HOODIE_M)
    for pl in pk_me.polygons:
        pl.use_smooth = True
    so = pk.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.0025; so.offset = 1
    ss = pk.modifiers.new("sub", "SUBSURF"); ss.render_levels = 2
bmp.free()
# small embroidered chest mark on the left chest
MARK_M = fabric_mat("embroidery", (0.72, 0.72, 0.70), rough=0.6, sheen=0.4, scale=3000)
_hb = BVHTree.FromObject(hoodie, bpy.context.evaluated_depsgraph_get())
hit = _hb.ray_cast(Vector((-0.08, -0.8, NECK_P[2] - 0.115)), Vector((0, 1, 0)))
if hit[0] is not None:
    tcu = bpy.data.curves.new("chest_mark", "FONT"); tcu.body = "</>"; tcu.size = 0.026; tcu.extrude = 0.0005
    tcu.align_x = "CENTER"; tcu.align_y = "CENTER"
    tm = link(bpy.data.objects.new("chest_mark", tcu)); tm.data.materials.append(MARK_M)
    nrm = Vector(hit[1]); rot = Vector((0, 0, 1)).rotation_difference(nrm)
    tm.rotation_mode = "QUATERNION"; tm.rotation_quaternion = rot @ Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1)))
    # keep text upright: rotate around the normal so local Y points up
    up_local = rot @ Vector((0, 1, 0)); want = (Vector((0, 0, 1)) - nrm * nrm.z).normalized()
    ang = up_local.angle(want); sgn = 1 if up_local.cross(want).dot(nrm) > 0 else -1
    tm.rotation_quaternion = Matrix.Rotation(sgn * ang, 4, nrm).to_quaternion() @ rot
    tm.location = Vector(hit[0]) + nrm * 0.0052
# metal aglets on the drawstring ends
AGL_M = fabric_mat("aglet", (0.75, 0.75, 0.76), rough=0.3, sheen=0.0)
AGL_M.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
for o in [o for o in scene.objects if o.name.startswith("cord")]:
    pts_ = o.data.splines[0].points
    a_, b_ = Vector(pts_[-2].co[:3]), Vector(pts_[-1].co[:3])
    d_ = (b_ - a_).normalized()
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0031, depth=0.018, location=b_ + d_ * 0.006)
    ag = bpy.context.active_object; ag.name = "aglet"; ag.rotation_mode = "QUATERNION"
    ag.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_); bpy.ops.object.shade_smooth(); ag.data.materials.append(AGL_M)
CORD_M.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb2lin((0.86, 0.86, 0.84)), 1)

# joggers
pants = region_copy("joggers", PANTS_MASK)
loosen(pants, 10, lambda co: 0.016, lambda co: 0.006, noise=0.009, noise_scale=0.035)
pants.data.materials.append(fabric_mat("jogger", (0.13, 0.135, 0.145), sheen=0.4))
for p in pants.data.polygons:
    p.use_smooth = True
so = pants.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 1
ss = pants.modifiers.new("sub", "SUBSURF"); ss.levels = 1; ss.render_levels = 2

# sneakers
shoes = region_copy("sneakers", SHOE_MASK)
loosen(shoes, 18, lambda co: 0.012, lambda co: 0.008)
SH = shoes.data
FLOOR_Z = min(v.co.z for v in SH.vertices)
for v in SH.vertices:
    if v.co.z < FLOOR_Z + 0.012:
        v.co.z = FLOOR_Z
SH.materials.append(fabric_mat("leather_white", (0.90, 0.90, 0.88), rough=0.45, sheen=0.1, scale=1500))
SH.materials.append(fabric_mat("sole", (0.82, 0.81, 0.78), rough=0.6, sheen=0.0))
for p in SH.polygons:
    p.use_smooth = True
    p.material_index = 1 if p.center.z < FLOOR_Z + 0.03 else 0
ss = shoes.modifiers.new("sub", "SUBSURF"); ss.levels = 1; ss.render_levels = 2

# ===================================================================== lights + cameras
def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def area(name, loc, target, size, energy, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA"); L.size = size; L.energy = energy; L.color = color
    o = link(bpy.data.objects.new(name, L)); o.location = loc; aim(o, target); return o

def hp(p):
    return tuple(HEAD_MAT @ Vector(tuple(p)))
NOSE_P, EYE_RP, EYE_LP = hp(NOSE), hp(EYE_R), hp(EYE_L)
EZP = (EYE_RP[2] + EYE_LP[2]) / 2
FACE_C = (0, NOSE_P[1] + 0.05, EZP - 0.02)
if POSE == "sit":
    butt = V[(np.abs(V_REST[:, 2] - PELV[2]) < 0.14) & (V_REST[:, 1] > PELV[1] - 0.02)]
    seat_z = butt[:, 2].min()
    by = butt[:, 1].mean()
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, by + 0.02, seat_z - 0.04))
    ch = bpy.context.active_object; ch.name = "test_seat"; ch.scale = (0.5, 0.5, 0.08)
    print("seat_z", seat_z, "floor", FLOOR_Z, "hands", V[(wrist_L > 0.03) | (wrist_R > 0.03)][:, 2].mean())

area("key", (-1.1, -1.6, 2.6), FACE_C, 1.2, 150, (1.0, 0.97, 0.93))
area("fill", (1.4, -1.9, 1.9), FACE_C, 1.6, 35, (0.92, 0.95, 1.0))
area("rim", (0.9, 1.2, 2.4), FACE_C, 0.8, 220, (0.92, 0.96, 1.0))
area("rim2", (-1.0, 1.0, 2.2), FACE_C, 0.8, 140, (0.92, 0.96, 1.0))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, FLOOR_Z if POSE == "sit" else 0))
fl = bpy.context.active_object; fl.name = "floor"
fm, nt, out, tc = new_mat("floor"); bb = nt.nodes.new("ShaderNodeBsdfPrincipled")
bb.inputs["Base Color"].default_value = (0.03, 0.03, 0.033, 1); bb.inputs["Roughness"].default_value = 0.6
nt.links.new(bb.outputs[0], out.inputs["Surface"]); fl.data.materials.append(fm)

def shoot(name, loc, target, lens, res, fstop=None, focus=None):
    cam = bpy.data.cameras.new(name); cam.lens = lens
    co = link(bpy.data.objects.new(name, cam)); co.location = loc; aim(co, target)
    if fstop:
        cam.dof.use_dof = True; cam.dof.aperture_fstop = fstop
        cam.dof.focus_distance = (Vector(focus) - co.location).length
    scene.camera = co
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = os.path.join(OUT, f"char_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)

if "portrait" in SHOTS:
    shoot("portrait", (-0.42, NOSE_P[1] - 1.1, EZP + 0.02), (0, NOSE_P[1] + 0.06, EZP - 0.035), 85, (1200, 1500), 4.0, EYE_RP)
if "hands" in SHOTS:
    _hc = np.array(mwr @ pbs_["wrist.R"].head) + np.array([0.02, -0.09, 0.0])
    shoot("hands", tuple(_hc + np.array([-0.34, -0.42, 0.3])), tuple(_hc), 70, (1500, 1100), 5.6, tuple(_hc))
if "hair" in SHOTS:
    shoot("hair", (-0.5, NOSE_P[1] - 0.72, EZP + 0.38), (0, NOSE_P[1] + 0.1, EZP + 0.05), 85, (1200, 1200), 5.6, hp(C))
if "ear" in SHOTS:
    shoot("ear", hp(C + np.array([-0.42, -0.02, 0.0])), hp(C + np.array([-0.07, -0.01, -0.025])), 85, (1200, 1200), 5.6, hp(C + np.array([-0.075, 0.0, -0.02])))
if "back" in SHOTS:
    shoot("back", hp(C + np.array([-0.22, 0.42, 0.05])), hp(C + np.array([0.0, 0.05, -0.035])), 85, (1200, 1200), 5.6, hp(C + np.array([0.0, 0.08, 0.0])))
if "front" in SHOTS:
    shoot("front", (0.0, NOSE_P[1] - 1.2, EZP - 0.01), (0, NOSE_P[1] + 0.06, EZP - 0.035), 85, (1200, 1500), 4.0, EYE_RP)
if "side" in SHOTS:
    shoot("side", (-3.2, -2.6, 1.3), (0, -0.25, 0.85), 50, (1500, 1200))
if "full" in SHOTS:
    shoot("full", (-1.5, -5.0, 1.15), (0, 0, 1.0), 50, (1000, 1500))
def rig_finalize():
    import json as _json
    skip = {"floor", "test_seat"}
    head_set = set(o.name for o in HEAD_OBJS + HEAD_OBJS_EYES)
    # curves / text -> meshes so they can be skinned (hair curves stay curves and ride the head bone)
    for o in list(scene.objects):
        if o.type in ("CURVE", "FONT") and o.name not in skip and o.name not in head_set:
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.convert(target="MESH")
    bpy.context.view_layer.update()
    bone_names = set(b.name for b in RIG.data.bones)
    gidx = {g.index: g.name for g in H.vertex_groups if g.name in bone_names}
    HV = H.data.vertices
    W = [{gidx[e.group]: e.weight for e in v.groups if e.group in gidx and e.weight > 0.001} for v in HV]
    mwH = H.matrix_world
    kd = KDTree(len(HV))
    for v in HV:
        kd.insert(mwH @ v.co, v.index)
    kd.balance()
    hb = RIG.data.bones["head"]
    for o in list(scene.objects):
        if o.name in skip or o == H or o == RIG or o.type not in ("MESH", "CURVES"):
            continue
        mw = o.matrix_world.copy()
        if o.name in head_set:
            o.parent = RIG; o.parent_type = "BONE"; o.parent_bone = "head"
            bpy.context.view_layer.update()
            o.matrix_world = mw
            continue
        if o.type != "MESH":
            continue
        has = any(g.name in bone_names for g in o.vertex_groups)
        if not has:
            for v in o.data.vertices:
                acc = {}
                hits = kd.find_n(mw @ v.co, 4)
                ws = [1.0 / (h[2] + 1e-4) for h in hits]
                for (co_, idx, d_), wk in zip(hits, ws):
                    for n, w in W[idx].items():
                        acc[n] = acc.get(n, 0.0) + w * wk
                tot = sum(acc.values()) or 1.0
                for n, w in acc.items():
                    g = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
                    g.add([v.index], w / tot, "REPLACE")
        am = o.modifiers.new("rig", "ARMATURE"); am.object = RIG
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_move_to_index(modifier="rig", index=0)
        if o.parent != RIG:
            o.parent = RIG; o.parent_type = "OBJECT"
            bpy.context.view_layer.update()
            o.matrix_world = mw
    _json.dump(SIT_POSE, open(os.path.join(OUT, "sit_pose.json"), "w"))
    print("rig finalize ok; bones", len(bone_names))

if POSE == "rig":
    rig_finalize()
import json
hands = V[(np.abs(V_REST[:, 0]) > 0.3) & (V_REST[:, 2] > PELV[2] - 0.15) & ((beyond(V_REST, LM["joint-l-elbow"][0], LM["joint-l-hand"][0], 0.0) > 0.0) | (beyond(V_REST, LM["joint-r-elbow"][0], LM["joint-r-hand"][0], 0.0) > 0.0))]
meta = {"floor_z": float(FLOOR_Z), "palm": hands.mean(0).tolist(), "palm_min_z": float(hands[:, 2].min()),
        "seat_z": float(seat_z) if POSE == "sit" else None, "seat_y": float(by) if POSE == "sit" else None,
        "head": list(hp(C))}
json.dump(meta, open(os.path.join(OUT, "char_meta.json" if POSE != "rig" else "char_meta_rest.json"), "w"), indent=1)
print("meta", meta)
for o in scene.objects:
    if o.type in ("MESH", "CURVES", "CURVE", "FONT", "ARMATURE") and o.name not in ("floor", "test_seat"):
        o["char"] = 1
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "char.blend"))
print("DONE")
