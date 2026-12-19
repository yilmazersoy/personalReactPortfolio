"""
Modern desk setup | night, white LED, bloom
blender -b --factory-startup -P setup.py -- <outdir> [--samples N] [--res W H]
1 unit = 18.5 cm. Desk top surface at z = 0.
"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.dirname(__file__)
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 256
RES = (int(argv[argv.index("--res") + 1]), int(argv[argv.index("--res") + 2])) if "--res" in argv else (1600, 1000)
CHAR = argv[argv.index("--char") + 1] if "--char" in argv else None
SHOTS = argv[argv.index("--shots") + 1].split(",") if "--shots" in argv else ["main"]
# Poly Haven 2k texture sets (see art/blender/README.md); never committed
TEX = os.environ.get("PORTFOLIO_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures"))
U = 0.185                       # metres per unit
os.makedirs(OUT, exist_ok=True)

def srgb2lin(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

# ===================================================================== screen images (numpy)
class Canvas:
    """top-left origin drawing; flipped to Blender's bottom-up rows on export"""
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.img = np.empty((h, w, 3), np.float32); self.img[:] = bg
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float32)

    def rrect(self, x0, y0, x1, y1, r, color, alpha=1.0):
        X0, X1 = int(max(0, x0 - 2)), int(min(self.w, x1 + 2))
        Y0, Y1 = int(max(0, y0 - 2)), int(min(self.h, y1 + 2))
        if X1 <= X0 or Y1 <= Y0:
            return
        xx, yy = self.xx[Y0:Y1, X0:X1], self.yy[Y0:Y1, X0:X1]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
        qx, qy = np.abs(xx + 0.5 - cx) - hx, np.abs(yy + 0.5 - cy) - hy
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
        a = (np.clip(0.5 - d, 0, 1) * alpha)[..., None]
        reg = self.img[Y0:Y1, X0:X1]
        reg[:] = reg * (1 - a) + np.array(color, np.float32) * a

    def vgrad(self, x0, y0, x1, y1, c0, c1, r=0):
        for i, y in enumerate(range(int(y0), int(y1), 2)):
            t = (y - y0) / max(1, (y1 - y0))
            c = tuple(np.array(c0) * (1 - t) + np.array(c1) * t)
            self.rrect(x0, y, x1, y + 2, 0, c)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.rrect(cx - r, cy - r, cx + r, cy + r, r, color, alpha)

    def text(self, x, y, widths, color, h=9, gap=8, alpha=1.0):
        for w in widths:
            self.rrect(x, y, x + w, y + h, h / 2, color, alpha)
            x += w + gap

    def to_image(self, name):
        a = np.concatenate([np.clip(np.flipud(self.img), 0, 1), np.ones((self.h, self.w, 1), np.float32)], axis=2)
        im = bpy.data.images.new(name, self.w, self.h, alpha=False)
        im.pixels.foreach_set(a.ravel())
        im.filepath_raw = os.path.join(OUT, name + ".png"); im.file_format = "PNG"; im.save()
        return im

R = np.random.default_rng(5)
KW, STR, FN, VAR, CMT, TYP = (0.52, 0.74, 1.0), (0.62, 0.86, 0.60), (0.96, 0.86, 0.56), (0.86, 0.88, 0.92), (0.40, 0.45, 0.52), (0.45, 0.86, 0.86)

def code_editor():
    c = Canvas(1600, 900, (0.075, 0.080, 0.092))
    c.rrect(0, 0, 1600, 34, 0, (0.055, 0.060, 0.070))                     # title/tabs
    c.rrect(250, 0, 450, 34, 0, (0.075, 0.080, 0.092)); c.text(270, 13, [120], VAR, 8)
    c.text(470, 13, [110], CMT, 8); c.text(610, 13, [90], CMT, 8)
    c.rrect(0, 34, 250, 878, 0, (0.062, 0.067, 0.078))                      # file tree
    y = 54
    for i in range(26):
        ind = [0, 1, 1, 2, 2, 2, 1, 0][i % 8]
        col = VAR if i != 6 else (0.95, 0.97, 1.0)
        if i == 6:
            c.rrect(0, y - 6, 250, y + 16, 0, (0.11, 0.13, 0.17))
        c.rrect(18 + ind * 16, y, 28 + ind * 16, y + 10, 2, (0.45, 0.7, 1.0) if ind < 2 else CMT)
        c.text(36 + ind * 16, y + 1, [int(R.integers(50, 130))], col, 8, alpha=0.8)
        y += 30
    y = 56; indent = 0
    for ln in range(33):                                                    # code
        c.text(268, y, [14 if ln < 9 else 22], (0.30, 0.33, 0.38), 8)
        if R.random() < 0.13:
            y += 24; continue
        indent = int(np.clip(indent + R.integers(-1, 2), 0, 4))
        x = 330 + indent * 34
        if R.random() < 0.12:
            c.text(x, y, [int(R.integers(160, 420))], CMT, 9); y += 24; continue
        toks = int(R.integers(2, 7))
        for t in range(toks):
            w = int(R.integers(26, 150)); colr = [KW, FN, VAR, STR, TYP, VAR][int(R.choice(6, p=[.2, .15, .3, .15, .1, .1]))]
            if x + w > 1430:
                break
            c.rrect(x, y, x + w, y + 9, 4.5, colr); x += w + 12
        y += 24
    c.rrect(330 + 34, 56 + 24 * 14 - 3, 330 + 36, 56 + 24 * 14 + 13, 0, (0.95, 0.97, 1.0))  # cursor
    c.rrect(1480, 34, 1600, 878, 0, (0.068, 0.073, 0.084))                  # minimap
    for k in range(90):
        c.rrect(1492, 40 + k * 9, 1492 + int(R.integers(20, 95)), 44 + k * 9, 1, VAR, 0.18)
    c.rrect(1480, 120, 1600, 260, 0, (1, 1, 1), 0.05)
    c.rrect(0, 878, 1600, 900, 0, (0.13, 0.36, 0.62))                       # status bar
    c.text(14, 885, [60, 90], (0.92, 0.95, 1.0), 7)
    return c.to_image("screen_code")

def design_tool():
    c = Canvas(1470, 1000, (0.118, 0.118, 0.126))
    c.rrect(0, 0, 1470, 44, 0, (0.155, 0.155, 0.165))
    for i in range(6):
        c.rrect(16 + i * 40, 12, 36 + i * 40, 32, 5, (0.85, 0.86, 0.9) if i else (0.24, 0.55, 1.0), 0.9)
    c.rrect(0, 44, 220, 1000, 0, (0.165, 0.165, 0.175))
    for i in range(20):
        c.text(20 + (i % 3) * 14, 66 + i * 30, [int(R.integers(60, 140))], (0.80, 0.81, 0.85), 8, alpha=0.75)
    c.rrect(0, 66 + 4 * 30 - 8, 220, 66 + 4 * 30 + 16, 0, (0.24, 0.55, 1.0), 0.35)
    c.rrect(1250, 44, 1470, 1000, 0, (0.165, 0.165, 0.175))
    for i in range(14):
        c.text(1268, 70 + i * 34, [60, 70], (0.80, 0.81, 0.85), 8, alpha=0.7)
    for i, col in enumerate([(0.07, 0.08, 0.10), (0.96, 0.96, 0.95), (0.24, 0.55, 1.0), (0.30, 0.80, 0.62), (0.98, 0.82, 0.35)]):
        c.rrect(1268 + i * 36, 580, 1296 + i * 36, 608, 6, col)
    # artboard: a landing page being designed
    ax0, ay0, ax1, ay1 = 330, 100, 1140, 940
    c.rrect(ax0, ay0 - 20, ax0 + 80, ay0 - 12, 3, (0.6, 0.6, 0.65))
    c.rrect(ax0, ay0, ax1, ay1, 0, (0.965, 0.962, 0.955))
    c.text(ax0 + 30, ay0 + 26, [70], (0.08, 0.09, 0.11), 12)
    c.text(ax1 - 300, ay0 + 28, [50, 50, 50, 60], (0.35, 0.36, 0.40), 8, gap=18)
    c.rrect(ax0 + 40, ay0 + 110, ax0 + 420, ay0 + 150, 8, (0.08, 0.09, 0.11))
    c.rrect(ax0 + 40, ay0 + 166, ax0 + 340, ay0 + 206, 8, (0.08, 0.09, 0.11))
    c.text(ax0 + 40, ay0 + 236, [300], (0.45, 0.46, 0.5), 9); c.text(ax0 + 40, ay0 + 256, [250], (0.45, 0.46, 0.5), 9)
    c.rrect(ax0 + 40, ay0 + 300, ax0 + 190, ay0 + 344, 22, (0.08, 0.09, 0.11))
    c.rrect(ax0 + 470, ay0 + 90, ax1 - 40, ay0 + 380, 14, (0.85, 0.90, 0.96))
    c.vgrad(ax0 + 470, ay0 + 90, ax1 - 40, ay0 + 380, (0.70, 0.84, 1.0), (0.93, 0.96, 1.0))
    c.circle(ax0 + 640, ay0 + 230, 70, (0.24, 0.55, 1.0), 0.9)
    for i in range(3):
        x = ax0 + 40 + i * 250
        c.rrect(x, ay0 + 440, x + 230, ay0 + 700, 12, (1, 1, 1))
        c.rrect(x, ay0 + 440, x + 230, ay0 + 560, 12, [(0.88, 0.92, 0.97), (0.90, 0.95, 0.92), (0.97, 0.94, 0.86)][i])
        c.text(x + 18, ay0 + 584, [120], (0.1, 0.1, 0.12), 10); c.text(x + 18, ay0 + 608, [180], (0.5, 0.5, 0.55), 7)
        c.text(x + 18, ay0 + 624, [150], (0.5, 0.5, 0.55), 7)
    c.rrect(ax0, ay0 + 760, ax1, ay1, 0, (0.08, 0.09, 0.11))
    # selection
    sx0, sy0, sx1, sy1 = ax0 + 470, ay0 + 90, ax1 - 40, ay0 + 380
    for (a, b, cc, d) in ((sx0, sy0, sx1, sy0 + 2), (sx0, sy1 - 2, sx1, sy1), (sx0, sy0, sx0 + 2, sy1), (sx1 - 2, sy0, sx1, sy1)):
        c.rrect(a, b, cc, d, 0, (0.24, 0.55, 1.0))
    for (hx, hy) in ((sx0, sy0), (sx1, sy0), (sx0, sy1), (sx1, sy1)):
        c.rrect(hx - 6, hy - 6, hx + 6, hy + 6, 1, (1, 1, 1)); c.rrect(hx - 4, hy - 4, hx + 4, hy + 4, 0, (0.24, 0.55, 1.0))
    c.rrect(sx0, sy1 + 10, sx0 + 92, sy1 + 30, 4, (0.24, 0.55, 1.0)); c.text(sx0 + 8, sy1 + 16, [76], (1, 1, 1), 8)
    return c.to_image("screen_design")

def tablet_home():
    c = Canvas(1440, 1000, (0.1, 0.12, 0.15))
    c.vgrad(0, 0, 1440, 1000, (0.12, 0.17, 0.24), (0.05, 0.06, 0.08))
    c.circle(1150, 220, 420, (0.25, 0.45, 0.62), 0.25); c.circle(250, 900, 380, (0.18, 0.42, 0.40), 0.22)
    c.text(60, 40, [44], (1, 1, 1), 10); c.text(1290, 40, [30, 24, 34], (1, 1, 1), 10, gap=10)
    # widgets
    c.rrect(60, 100, 500, 420, 34, (1, 1, 1), 0.14)                           # clock
    for i, w in enumerate([110, 110]):
        c.rrect(100 + i * 180, 170, 100 + i * 180 + w, 330, 24, (1, 1, 1), 0.92)
    c.rrect(260, 220, 276, 236, 8, (1, 1, 1), 0.92); c.rrect(260, 266, 276, 282, 8, (1, 1, 1), 0.92)
    c.text(100, 360, [180], (1, 1, 1), 10, alpha=0.7)
    c.rrect(530, 100, 970, 420, 34, (1, 1, 1), 0.14)                          # music
    c.rrect(560, 130, 740, 310, 20, (0.2, 0.55, 0.85)); c.circle(650, 220, 60, (0.92, 0.95, 1.0), 0.85)
    c.text(770, 150, [150], (1, 1, 1), 12); c.text(770, 180, [110], (1, 1, 1), 9, alpha=0.6)
    c.rrect(560, 350, 940, 358, 4, (1, 1, 1), 0.25); c.rrect(560, 350, 760, 358, 4, (1, 1, 1), 0.9)
    c.rrect(1000, 100, 1380, 420, 34, (1, 1, 1), 0.14)                        # calendar
    c.text(1040, 140, [120], (0.98, 0.35, 0.35), 10)
    for r_ in range(5):
        for k in range(7):
            c.circle(1050 + k * 48, 210 + r_ * 42, 6, (1, 1, 1), 0.75 if (r_, k) != (2, 3) else 1.0)
    c.circle(1050 + 3 * 48, 210 + 2 * 42, 17, (0.98, 0.35, 0.35), 0.9)
    # app grid + dock
    for r_ in range(2):
        for k in range(8):
            c.rrect(90 + k * 165, 480 + r_ * 160, 190 + k * 165, 580 + r_ * 160, 24,
                    [(0.25, 0.55, 1.0), (0.30, 0.80, 0.55), (0.95, 0.95, 0.96), (0.98, 0.82, 0.30), (0.20, 0.22, 0.26), (0.95, 0.35, 0.35), (0.35, 0.75, 0.95), (0.55, 0.58, 0.62)][(k + r_ * 3) % 8])
    c.rrect(300, 860, 1140, 970, 36, (1, 1, 1), 0.2)
    for k in range(6):
        c.rrect(330 + k * 135, 875, 410 + k * 135, 955, 20, [(0.25, 0.55, 1.0), (0.30, 0.80, 0.55), (0.95, 0.95, 0.96), (0.2, 0.22, 0.26), (0.35, 0.75, 0.95), (0.98, 0.82, 0.30)][k])
    return c.to_image("screen_tablet")

IMG_CODE, IMG_DESIGN, IMG_TAB = code_editor(), design_tool(), tablet_home()
print("screens ok")

# ===================================================================== scene setup
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
for vt in ("Khronos PBR Neutral", "AgX"):
    try:
        scene.view_settings.view_transform = vt; break
    except TypeError:
        pass

def enable_gpu():
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return "CPU"
    for dt in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = dt
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == dt for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == dt
            scene.cycles.device = "GPU"
            return dt
    return "CPU"
print("device:", enable_gpu())

world = bpy.data.worlds.new("w"); scene.world = world
if world.node_tree is None:
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.021, 0.025, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.4

# ===================================================================== materials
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

def principled(name, color, rough, metal=0.0, coat=0.0, coat_rough=0.05, spec=0.5):
    m, nt, out, tc = new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*srgb2lin(color), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    set_in(b, "Coat Weight", coat); set_in(b, "Coat Roughness", coat_rough)
    set_in(b, "Specular IOR Level", spec)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m, nt, b, tc

def add_noise_bump(nt, tc, b, scale, strength, dist=0.002, socket="Normal"):
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs[socket])

def load_img(path, noncolor=False):
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    return im

def mat_pbr(name, prefix, size_units, rot_z=0.0, coat=0.0, tint=None, bump=0.3, rough_add=0.0, box=False):
    """Poly Haven texture set; object-space projection; size_units = world size of one texture tile"""
    m, nt, out, tc = new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size_units,) * 3
    mp.inputs["Rotation"].default_value = (0, 0, rot_z)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def tex(suffix, noncolor):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = load_img(f"{TEX}/{prefix}_{suffix}.jpg", noncolor)
        t.interpolation = "Cubic"
        if box:
            t.projection = "BOX"; t.projection_blend = 0.15
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    diff = tex("diff", False)
    col = diff.outputs["Color"]
    if tint is not None:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value, hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = tint
        nt.links.new(col, hsv.inputs["Color"]); col = hsv.outputs["Color"]
    nt.links.new(col, b.inputs["Base Color"])
    rough = tex("rough", True)
    if rough_add:
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.use_clamp = True
        ad.inputs[1].default_value = rough_add
        nt.links.new(rough.outputs["Color"], ad.inputs[0]); nt.links.new(ad.outputs[0], b.inputs["Roughness"])
    else:
        nt.links.new(rough.outputs["Color"], b.inputs["Roughness"])
    nor = tex("nor", True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    disp = tex("disp", True)
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.01
    nt.links.new(disp.outputs["Color"], bp.inputs["Height"]); nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    set_in(b, "Coat Weight", coat); set_in(b, "Coat Roughness", 0.22)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m

def mat_screen(name, image, strength):
    m, nt, out, tc = new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.002, 0.002, 0.003, 1)
    b.inputs["Roughness"].default_value = 0.05
    set_in(b, "Coat Weight", 1.0); set_in(b, "Coat Roughness", 0.015)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = image
    nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    set_in(b, "Emission Strength", strength)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m

def mat_emit(name, color, strength):
    m, nt, out, tc = new_mat(name)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m

M = {}
M["alu"], *_ = principled("alu_silver", (0.80, 0.81, 0.82), 0.30, metal=1.0)
M["alu_grey"], *_ = principled("alu_grey", (0.36, 0.37, 0.39), 0.32, metal=1.0)
M["glass_black"], *_ = principled("glass_black", (0.004, 0.004, 0.005), 0.04, coat=1.0, coat_rough=0.01)
M["plastic_black"], *_ = principled("plastic_black", (0.025, 0.025, 0.028), 0.55)
M["steel_black"], *_ = principled("steel_black", (0.03, 0.03, 0.032), 0.42, metal=0.6)
M["leather"], *_ = principled("leather", (0.03, 0.03, 0.032), 0.62)
M["pbt_light"], *_ = principled("pbt_light", (0.82, 0.81, 0.78), 0.58)
M["pbt_dark"], *_ = principled("pbt_dark", (0.24, 0.245, 0.26), 0.58)
M["pbt_accent"], *_ = principled("pbt_accent", (0.94, 0.94, 0.92), 0.5)
M["mouse"], *_ = principled("mouse", (0.90, 0.90, 0.89), 0.35)
M["trackpad"], *_ = principled("trackpad", (0.30, 0.305, 0.32), 0.42)
M["ceramic"], *_ = principled("ceramic_white", (0.92, 0.91, 0.89), 0.25, coat=1.0, coat_rough=0.03)
M["coffee"], *_ = principled("coffee", (0.09, 0.05, 0.03), 0.06)
M["speaker"], *_ = principled("speaker_body", (0.045, 0.045, 0.05), 0.38, coat=0.4, coat_rough=0.2)
M["cone"], *_ = principled("cone", (0.06, 0.06, 0.065), 0.7)
M["dome"], *_ = principled("dome", (0.55, 0.56, 0.58), 0.25, metal=1.0)
m, nt, b, tc = principled("felt", (0.065, 0.066, 0.072), 0.95); add_noise_bump(nt, tc, b, 220, 0.25); M["felt"] = m
m, nt, b, tc = principled("wall", (0.085, 0.083, 0.088), 0.88); add_noise_bump(nt, tc, b, 6, 0.15, 0.02); M["wall"] = m
M["walnut"] = mat_pbr("walnut", "wood_table_001", 1.5 / U, rot_z=math.pi / 2, coat=0.15, tint=(0.53, 0.70, 1.6), box=True)
M["parquet"] = mat_pbr("parquet", "herringbone_parquet", 3.4 / U, coat=0.1, tint=(0.5, 0.9, 0.75))
M["scr_code"] = mat_screen("scr_code", IMG_CODE, 2.2)
M["scr_design"] = mat_screen("scr_design", IMG_DESIGN, 1.7)
M["scr_tab"] = mat_screen("scr_tab", IMG_TAB, 1.5)
M["bar_emit"] = mat_emit("bar_emit", (1.0, 0.95, 0.88), 25)
M["led_emit"] = mat_emit("led_emit", (0.90, 0.95, 1.0), 40)

# ===================================================================== geometry helpers
def link(o):
    scene.collection.objects.link(o); return o

def assign(o, mat):
    if o.data.users > 1:
        if not o.data.materials:
            o.data.materials.append(mat)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    else:
        o.data.materials.clear(); o.data.materials.append(mat)
    return o

def bevel(o, width, segs=3, angle=50, harden=True):
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = width; bv.segments = segs
    bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(angle); bv.harden_normals = harden
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def rrect_slab(name, w, d, h, r, bev=0.008, seg=12, mat=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """rounded-rectangle slab, centred, thickness along Z"""
    r = max(1e-3, min(r, w / 2 - 1e-3, d / 2 - 1e-3))
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, -h / 2)) for x, y in pts]
    top = [bm.verts.new((x, y, h / 2)) for x, y in pts]
    bm.faces.new(list(reversed(bot))); bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.rotation_euler = rot
    if bev > 0:
        bevel(o, bev)
    else:
        for p in me.polygons:
            p.use_smooth = False
    if mat:
        assign(o, mat)
    return o

def box(name, size, loc, mat=None, bev=0.01, rot=(0, 0, 0)):
    return rrect_slab(name, size[0], size[1], size[2], 1e-3, bev=bev, seg=1, mat=mat, loc=loc, rot=rot)

def cylinder(name, r, depth, loc, mat=None, verts=64, bev=0.006, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    if bev > 0:
        bevel(o, bev, angle=40)
    if mat:
        assign(o, mat)
    return o

def screen_plane(name, w, h, mat, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1)
    return assign(o, mat)

def lathe(name, profile, verts=72, mat=None, loc=(0, 0, 0)):
    bm = bmesh.new(); rings = []
    for k in range(verts):
        a = 2 * math.pi * k / verts
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for k in range(verts):
        A, B = rings[k], rings[(k + 1) % verts]
        for i in range(len(profile) - 1):
            bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc
    for p in me.polygons:
        p.use_smooth = True
    if mat:
        assign(o, mat)
    return o

def group(name, objs, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    for o in objs:
        o.parent = e
    e.location = loc; e.rotation_euler = rot
    return e

def baked_mesh(o):
    """apply modifiers into the mesh, delete the object, return mesh (for instancing)"""
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    return me

def instance(me, name, loc, mat, scale=(1, 1, 1), rot=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    return assign(o, mat)

R = math.radians
FLOOR = -4.0
if CHAR:
    import json
    META = json.load(open(os.path.join(os.path.dirname(CHAR), "char_meta.json")))
    DESK_H = META["palm"][2] - META["floor_z"] - 0.075          # metres, palms hover over the keys
    FLOOR = -DESK_H / U
    print("desk height m", DESK_H)

# ===================================================================== room
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, -10, FLOOR)); assign(bpy.context.active_object, M["parquet"])
box("wall_back", (30, 0.3, 18), (0, 1.75, FLOOR + 9), M["wall"], bev=0)
box("skirting", (30, 0.06, 0.45), (0, 1.58, FLOOR + 0.22), M["plastic_black"], bev=0.005)

# ===================================================================== desk (walnut butcher block on black steel frame)
DW, DD, DT = 11.0, 4.0, 0.24
DY = -0.8
rrect_slab("desktop", DW, DD, DT, 0.05, bev=0.03, mat=M["walnut"], loc=(0, DY, -DT / 2))
for sx in (-1, 1):
    x = sx * (DW / 2 - 0.75)
    box("leg", (0.34, 0.22, -FLOOR - DT - 0.12), (x, DY, (FLOOR - DT - 0.12) / 2), M["steel_black"], bev=0.02)
    box("foot", (0.24, DD - 0.5, 0.16), (x, DY, FLOOR + 0.08), M["steel_black"], bev=0.02)
    box("rail", (0.22, DD - 0.6, 0.12), (x, DY, -DT - 0.06), M["steel_black"], bev=0.015)
box("crossbar", (DW - 1.5, 0.2, 0.22), (0, DY + 0.6, -DT - 0.4), M["steel_black"], bev=0.015)
rrect_slab("deskmat", 4.4, 1.7, 0.022, 0.10, bev=0.006, mat=M["felt"], loc=(0.25, -1.62, 0.011))

# ===================================================================== v2 helpers
def extrude_profile(name, pts_yz, width, bev=0.006, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), angle=30):
    """closed YZ outline extruded along X (centred)"""
    bm = bmesh.new()
    vs = [bm.verts.new((-width / 2, y, z)) for y, z in pts_yz]
    f = bm.faces.new(vs)
    res = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(width, 0, 0), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot
    if bev > 0:
        bevel(o, bev, segs=3, angle=angle)
    if mat:
        assign(o, mat)
    return o

def bent_plate(center, thick):
    """offset a YZ centre-polyline into a closed outline of given thickness"""
    c = [Vector(p) for p in center]
    nrm = []
    for i in range(len(c)):
        a = c[max(0, i - 1)]; b = c[min(len(c) - 1, i + 1)]
        d = (b - a).normalized()
        nrm.append(Vector((-d.y, d.x)))
    up = [tuple(p + n * thick / 2) for p, n in zip(c, nrm)]
    dn = [tuple(p - n * thick / 2) for p, n in zip(c, nrm)]
    return up + dn[::-1]

def rounded_corner_path(p0, k, p3, rad, n=14):
    p0, k, p3 = Vector(p0), Vector(k), Vector(p3)
    da = (k - p0).normalized(); db = (p3 - k).normalized()
    q0, q2 = k - da * rad, k + db * rad
    pts = [tuple(p0)]
    for i in range(n + 1):
        t = i / n
        q = (1 - t) ** 2 * q0 + 2 * (1 - t) * t * k + t * t * q2
        pts.append(tuple(q))
    pts.append(tuple(p3))
    return pts

def rrect_pts(w, d, r, seg=8, cx=0.0, cy=0.0):
    r = max(1e-4, min(r, w / 2 - 1e-4, d / 2 - 1e-4))
    pts = []
    for ox, oy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)))
    return pts

_KEYCACHE = {}
def keycap_mesh(w_u, h, pitch=0.105, gap=0.012, inset=0.013, back=0.004):
    """sculpted keycap: tapered rounded-rect loft, top edge rounded (baked)"""
    key = (round(w_u, 3), round(h, 4), pitch)
    if key in _KEYCACHE:
        return _KEYCACHE[key]
    wb, db = pitch * w_u - gap, pitch - gap
    wt, dt = wb - 2 * inset, db - 2 * inset - 0.004
    bot = rrect_pts(wb, db, 0.010)
    top = rrect_pts(wt, dt, 0.014, cy=back)
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, 0)) for x, y in bot]
    vt = [bm.verts.new((x, y, h)) for x, y in top]
    n = len(vb)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    bm.faces.new(vt); bm.faces.new(list(reversed(vb)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("keycap"); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new("kc_proto", me))
    bevel(o, 0.007, segs=4, angle=25)
    me = baked_mesh(o)
    _KEYCACHE[key] = me
    return me

def legend(txt, size, loc, mat, rot_z=0.0):
    cu = bpy.data.curves.new("lg", "FONT"); cu.body = txt; cu.size = size
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = link(bpy.data.objects.new("lg_" + txt, cu)); o.location = loc; o.rotation_euler = (0, 0, rot_z)
    o.data.materials.append(mat)
    return o

def grille_image(name, w, h, cols, rows):
    c = Canvas(w, h, (0.36, 0.37, 0.39))
    for i in range(cols):
        for j in range(rows):
            c.circle((i + 0.5) * w / cols, (j + 0.5) * h / rows, min(w / cols, h / rows) * 0.28, (0.02, 0.02, 0.02))
    return c.to_image(name)

def phone_lock():
    c = Canvas(480, 1000, (0.1, 0.1, 0.12))
    c.vgrad(0, 0, 480, 1000, (0.10, 0.22, 0.30), (0.03, 0.05, 0.08))
    c.circle(380, 260, 260, (0.30, 0.55, 0.65), 0.18); c.circle(60, 760, 240, (0.15, 0.35, 0.45), 0.18)
    def digit(x, y, n, s=34, t=10, col=(0.96, 0.97, 1.0)):
        segs = {0: "abcfed", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abfgcd"}[n]
        geo = {"a": (x, y, x + s, y + t), "g": (x, y + s, x + s, y + s + t), "d": (x, y + 2 * s, x + s, y + 2 * s + t),
               "f": (x, y, x + t, y + s + t), "b": (x + s - t, y, x + s, y + s + t),
               "e": (x, y + s, x + t, y + 2 * s + t), "c": (x + s - t, y + s, x + s, y + 2 * s + t)}
        for k in segs:
            c.rrect(*geo[k], t / 2, col)
    for i, n in enumerate((2, 1)):
        digit(120 + i * 56, 140, n)
    c.circle(240, 160, 6, (0.96, 0.97, 1.0)); c.circle(240, 190, 6, (0.96, 0.97, 1.0))
    for i, n in enumerate((3, 7)):
        digit(262 + i * 56, 140, n)
    c.text(170, 110, [140], (1, 1, 1), 9, alpha=0.7)
    for k in range(2):
        c.rrect(36, 560 + k * 120, 444, 660 + k * 120, 26, (1, 1, 1), 0.16)
        c.rrect(56, 584 + k * 120, 100, 628 + k * 120, 10, [(0.30, 0.80, 0.55), (0.25, 0.55, 1.0)][k])
        c.text(120, 590 + k * 120, [160], (1, 1, 1), 9); c.text(120, 612 + k * 120, [240], (1, 1, 1), 7, alpha=0.6)
    c.circle(90, 920, 34, (1, 1, 1), 0.18); c.circle(390, 920, 34, (1, 1, 1), 0.18)
    c.rrect(170, 968, 310, 976, 4, (1, 1, 1), 0.85)
    return c.to_image("screen_phone")

IMG_PHONE = phone_lock()
IMG_GRILLE = grille_image("lap_grille", 64, 512, 4, 34)

def mat_grille():
    m, nt, out, tc = new_mat("grille")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = IMG_GRILLE
    nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.35
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m

M["grille"] = mat_grille()
M["scr_phone"] = mat_screen("scr_phone", IMG_PHONE, 1.6)
M["alu_bead"], *_ = principled("alu_bead", (0.42, 0.43, 0.45), 0.38, metal=1.0)     # bead-blasted space grey
M["cap_cream"], *_ = principled("cap_cream", (0.86, 0.84, 0.79), 0.55)
M["cap_grey"], *_ = principled("cap_grey", (0.40, 0.41, 0.43), 0.55)
M["cap_char"], *_ = principled("cap_char", (0.12, 0.12, 0.13), 0.55)
M["ink_dark"], *_ = principled("ink_dark", (0.10, 0.10, 0.11), 0.6)
M["ink_light"], *_ = principled("ink_light", (0.88, 0.87, 0.84), 0.6)
M["lap_key"], *_ = principled("lap_key", (0.035, 0.035, 0.04), 0.48)
M["lens"], *_ = principled("lens", (0.01, 0.01, 0.012), 0.05, coat=1.0, coat_rough=0.0)
M["matte_glass"], *_ = principled("matte_glass", (0.004, 0.004, 0.005), 0.12, coat=1.0, coat_rough=0.12)

# ===================================================================== monitor v2: thin body, one bent-sheet stand
MW, MH, MT = 3.86, 2.20, 0.068
mon_z = 2.12
mon = []
mon.append(rrect_slab("mon_body", MW, MH, MT, 0.05, bev=0.02, mat=M["alu"], rot=(R(90), 0, 0)))
mon.append(rrect_slab("mon_glass", MW - 0.02, MH - 0.02, 0.004, 0.045, bev=0.0015, mat=M["matte_glass"], loc=(0, -MT / 2 - 0.001, 0), rot=(R(90), 0, 0)))
mon.append(screen_plane("mon_screen", MW - 0.085, MH - 0.085, M["scr_code"], (0, -MT / 2 - 0.0035, 0.0), rot=(R(90), 0, 0)))
mon.append(cylinder("mon_cam", 0.008, 0.004, (0, -MT / 2 - 0.0036, MH / 2 - 0.03), M["lens"], verts=24, bev=0.0, rot=(R(90), 0, 0)))
group("monitor", mon, (0, 0.20, mon_z))
stand_c = rounded_corner_path((-0.32, 0.0225), (0.58, 0.0225), (0.30, 1.66), 0.26, n=18)
extrude_profile("mon_stand", bent_plate(stand_c, 0.045), 0.70, bev=0.01, mat=M["alu"])
cylinder("mon_hinge", 0.055, 0.70, (0, 0.285, 1.68), M["alu"], rot=(0, R(90), 0), bev=0.008)
# light bar: bar + end caps + clamp with counterweight
LB_Z = mon_z + MH / 2 + 0.085
cylinder("bar", 0.048, 2.3, (0, 0.17, LB_Z), M["plastic_black"], rot=(0, R(90), 0), bev=0.01)
for sx in (-1, 1):
    cylinder("bar_cap", 0.05, 0.05, (sx * 1.15, 0.17, LB_Z), M["alu"], rot=(0, R(90), 0), bev=0.012)
box("bar_clip_top", (0.22, 0.24, 0.035), (0, 0.24, mon_z + MH / 2 + 0.018), M["plastic_black"], bev=0.01)
box("bar_clip_back", (0.22, 0.04, 0.32), (0, 0.32, mon_z + MH / 2 - 0.13), M["plastic_black"], bev=0.01)
box("bar_led", (2.2, 0.03, 0.006), (0, 0.15, LB_Z - 0.047), M["bar_emit"], bev=0.0)

# ===================================================================== keyboard v2 (75%, wedge alu case, sculpted caps, legends)
P = 0.105
LAYOUT = [
    [("Esc", 1, "c")] + [(f"F{i}", 1, "g") for i in range(1, 13)] + [("Del", 1, "g")],
    [(k, 1, "a") for k in "`1234567890-="] + [("Bksp", 2, "g"), ("Home", 1, "g")],
    [("Tab", 1.5, "g")] + [(k, 1, "a") for k in "QWERTYUIOP[]"] + [("\\", 1.5, "g"), ("PgUp", 1, "g")],
    [("Caps", 1.75, "g")] + [(k, 1, "a") for k in "ASDFGHJKL;'"] + [("Enter", 2.25, "c"), ("PgDn", 1, "g")],
    [("Shift", 2.25, "g")] + [(k, 1, "a") for k in "ZXCVBNM,./"] + [("Shift", 1.75, "g"), ("", 1, "g"), ("End", 1, "g")],
    [("Ctrl", 1.25, "g"), ("Win", 1.25, "g"), ("Alt", 1.25, "g"), ("", 6.25, "a"), ("Alt", 1, "g"), ("Fn", 1, "g"), ("Ctrl", 1, "g"), ("", 1, "g"), ("", 1, "g"), ("", 1, "g")],
]
ROW_H = [0.062, 0.062, 0.058, 0.056, 0.058, 0.060]
CAP = {"a": (M["cap_cream"], M["ink_dark"]), "g": (M["cap_grey"], M["ink_light"]), "c": (M["cap_char"], M["ink_light"])}
KBW, KBD = 16 * P + 0.12, 6 * P + 0.11
case = extrude_profile("kb_case", [(-KBD / 2, 0.0), (-KBD / 2, 0.075), (KBD / 2, 0.118), (KBD / 2, 0.0)], KBW, bev=0.02, mat=M["alu_bead"], angle=40)
tilt = math.atan2(0.043, KBD)
kb_keys = []
for ri, row in enumerate(LAYOUT):
    y = (6 * P) / 2 - P / 2 - ri * P + (0.012 if ri == 0 else 0)
    x = -16 * P / 2
    for label, wu, kind in row:
        cx = x + wu * P / 2
        me = keycap_mesh(wu, ROW_H[ri])
        cap_m, ink_m = CAP[kind]
        kb_keys.append(instance(me, "key", (cx, y, 0.0), cap_m))
        if label:
            sz = 0.03 if len(label) == 1 else (0.018 if len(label) <= 3 else 0.015)
            kb_keys.append(legend(label, sz, (cx, y + 0.004, ROW_H[ri] + 0.0007), ink_m))
        x += wu * P
knob = cylinder("kb_knob", 0.042, 0.06, (16 * P / 2 + 0.0, (6 * P) / 2 - P / 2 + 0.012, 0.03), M["alu"], bev=0.008)
keys_e = group("kb_keys", kb_keys + [knob], (0, 0, 0.075 + (0.118 - 0.075) / 2 - 0.016), (tilt, 0, 0))
KX, KY = -0.2, -1.62
group("keyboard", [case, keys_e], (KX, KY, 0.022), (0, 0, R(-1.5)))
# shift the knob to sit in the gap right of the F-row (14u row)
knob.location.x = -16 * P / 2 + 15.4 * P

bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(1.25, -1.6, 0.027))
mouse = bpy.context.active_object; mouse.name = "mouse"
for v in mouse.data.vertices:
    if v.co.z < -0.05:
        v.co.z = -0.05
    if v.co.y > 0:                       # fuller back, narrower nose
        v.co.z *= 1.0 + 0.25 * v.co.y
mouse.scale = (0.175, 0.32, 0.10)
bpy.ops.object.shade_smooth(); assign(mouse, M["mouse"])

# ===================================================================== laptop v2
LW_, LD_, LT_ = 1.68, 1.18, 0.046
LU = 0.098
lap = []
lap.append(rrect_slab("lap_base", LW_, LD_, LT_, 0.08, bev=0.014, mat=M["alu_bead"], loc=(0, 0, LT_ / 2)))
lap.append(rrect_slab("lap_well", 14.5 * LU + 0.03, 6 * LU + 0.03, 0.002, 0.02, bev=0.0, mat=M["plastic_black"], loc=(0, 0.17, LT_ + 0.0002)))
LROWS = [
    ([1.5] + [1] * 12 + [1], 0.5),
    ([1] * 13 + [1.5], 1), ([1.5] + [1] * 13, 1), ([1.75] + [1] * 11 + [1.75], 1), ([2.25] + [1] * 10 + [2.25], 1),
    ([1, 1, 1, 1.25, 5, 1.25, 1, 1, 1, 1], 1),
]
yk = 0.17 + 3 * LU - 0.25 * LU
for widths, hgt in LROWS:
    dy = LU * hgt
    x = -14.5 * LU / 2
    for wu in widths:
        kme = rrect_slab("lk", LU * wu - 0.014, dy - 0.014, 0.010, 0.012, bev=0.003)
        kme.location = (x + wu * LU / 2, yk - dy / 2, LT_ + 0.004)
        assign(kme, M["lap_key"]); lap.append(kme)
        x += wu * LU
    yk -= dy
for sx in (-1, 1):
    g = screen_plane("lap_grille", 0.10, 0.62, M["grille"], (sx * 0.78, 0.17, LT_ + 0.0003))
    lap.append(g)
lap.append(rrect_slab("lap_trackpad", 0.80, 0.46, 0.002, 0.03, bev=0.0, mat=M["trackpad"], loc=(0, -0.335, LT_ + 0.0004)))
lap.append(cylinder("lap_hinge", 0.022, 1.30, (0, LD_ / 2 - 0.02, LT_ + 0.004), M["plastic_black"], rot=(0, R(90), 0), bev=0.004))
for fx in (-0.65, 0.65):
    for fy in (-0.45, 0.45):
        lap.append(cylinder("lap_foot", 0.04, 0.008, (fx, fy, -0.002), M["plastic_black"], verts=24, bev=0.002))
LDL = LD_ - 0.02
lid = []
lid.append(rrect_slab("lap_lid", LW_, LDL, 0.024, 0.08, bev=0.01, mat=M["alu_bead"], loc=(0, -LDL / 2, 0.012)))
lid.append(rrect_slab("lap_bezel", LW_ - 0.015, LDL - 0.015, 0.002, 0.07, bev=0.0, mat=M["glass_black"], loc=(0, -LDL / 2, -0.001)))
Hs = LDL - 0.095
lid.append(screen_plane("lap_screen", LW_ - 0.07, Hs, M["scr_design"], (0, -(0.06 + Hs / 2), -0.0025), rot=(R(180), 0, 0)))
lid.append(cylinder("lap_cam", 0.008, 0.002, (0, -(LDL - 0.018), -0.0024), M["lens"], verts=24, bev=0.0))
lid_e = group("lap_lid_hinge", lid, (0, LD_ / 2 - 0.02, LT_ + 0.004), (R(-108), 0, 0))
lap.append(lid_e)
lap_e = group("laptop", lap)
stand = rrect_slab("lap_stand_top", 1.45, 1.0, 0.035, 0.08, bev=0.008, mat=M["alu"])
st_e = group("lap_stand", [stand, lap_e])
lap_e.location = (0, -0.02, 0.0185)
st_e.location = (3.75, -0.85, 0.18); st_e.rotation_euler = (R(16), 0, R(-14))
bpy.context.view_layer.update()
for ly, nm in ((0.42, "lap_stand_riser"),):
    p_ = st_e.matrix_world @ Vector((0, ly, -0.02))
    box(nm, (1.2, 0.07, p_.z), (p_.x, p_.y, p_.z / 2), M["alu"], bev=0.012, rot=(0, 0, R(-14)))

# ===================================================================== tablet v2 (flat edges, uniform bezel)
TW, TH, TT = 1.35, 0.97, 0.032
tab = []
tab.append(rrect_slab("tab_body", TW, TH, TT, 0.095, bev=0.005, mat=M["alu_bead"]))
tab.append(rrect_slab("tab_glass", TW - 0.01, TH - 0.01, 0.003, 0.09, bev=0.001, mat=M["glass_black"], loc=(0, 0, TT / 2 + 0.0005)))
tab.append(screen_plane("tab_screen", TW - 0.10, TH - 0.10, M["scr_tab"], (0, 0, TT / 2 + 0.0022)))
tab.append(cylinder("tab_cam", 0.008, 0.002, (0, TH / 2 - 0.025, TT / 2 + 0.0021), M["lens"], verts=24, bev=0.0))
tab.append(rrect_slab("tab_mount", 0.42, 0.42, 0.04, 0.2, bev=0.008, mat=M["alu"], loc=(0, 0, -TT / 2 - 0.02)))
TXp, TYp = -3.35, -0.55
group("tablet", tab, (TXp, TYp, 1.12), (R(72), 0, R(14)))
cylinder("tab_base", 0.36, 0.045, (TXp, TYp + 0.14, 0.0225), M["alu"], bev=0.012)
cylinder("tab_pole", 0.032, 0.95, (TXp, TYp + 0.14, 0.52), M["alu"], bev=0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=(TXp, TYp + 0.12, 1.02)); bpy.ops.object.shade_smooth()
assign(bpy.context.active_object, M["alu"])

# ===================================================================== phone on a stand (front-left)
PW_, PH_, PT_ = 0.39, 0.80, 0.044
ph = []
ph.append(rrect_slab("ph_body", PW_, PH_, PT_, 0.065, bev=0.004, mat=M["alu_bead"]))
ph.append(rrect_slab("ph_glass", PW_ - 0.006, PH_ - 0.006, 0.003, 0.062, bev=0.001, mat=M["glass_black"], loc=(0, 0, PT_ / 2 + 0.0005)))
ph.append(screen_plane("ph_screen", PW_ - 0.045, PH_ - 0.045, M["scr_phone"], (0, 0, PT_ / 2 + 0.0022)))
ph.append(cylinder("ph_punch", 0.011, 0.002, (0, PH_ / 2 - 0.05, PT_ / 2 + 0.0024), M["lens"], verts=24, bev=0.0))
for bz, bl in ((0.16, 0.12), (0.0, 0.07), (-0.1, 0.07)):
    ph.append(box("ph_btn", (0.012, bl, 0.018), (-PW_ / 2 - 0.003 if bz < 0.1 else PW_ / 2 + 0.003, bz, 0), M["alu_bead"], bev=0.004))
cam_mod = rrect_slab("ph_cam_mod", 0.17, 0.17, 0.012, 0.045, bev=0.004, mat=M["alu_bead"], loc=(-0.08, 0.27, -PT_ / 2 - 0.006))
ph.append(cam_mod)
PHX, PHY = -2.95, -1.55
ph_e = group("phone", ph, (0, 0, 0))
ps = []
ps.append(rrect_slab("ps_base", 0.50, 0.46, 0.03, 0.08, bev=0.008, mat=M["alu"], loc=(0, 0.02, 0.015)))
ps.append(rrect_slab("ps_back", 0.36, 0.70, 0.028, 0.06, bev=0.008, mat=M["alu"], loc=(0, 0.031, 0.354), rot=(R(68), 0, 0)))
ps.append(box("ps_brace", (0.30, 0.03, 0.41), (0, 0.155, 0.215), M["alu"], bev=0.01, rot=(R(24.7), 0, 0)))
ps.append(box("ps_lip", (0.44, 0.05, 0.06), (0, -0.16, 0.06), M["alu"], bev=0.01))
ph_e.location = (0, 0.03, 0.421); ph_e.rotation_euler = (R(68), 0, 0)
ps.append(ph_e)
group("phone_stand", ps, (PHX, PHY, 0.0), (0, 0, R(16)))


# ===================================================================== speakers (pair of compact monitors flanking the screen)
def speaker(x, toe):
    parts = [rrect_slab("spk_body", 0.56, 0.74, 0.92, 0.04, bev=0.025, mat=M["speaker"], rot=(0, 0, 0))]
    # body built lying: width x, depth y, height z  -> rrect in XY is (w, d), thickness = height
    parts[0].dimensions  # no-op, keep reference
    fy = -0.37 - 0.002
    ring = cylinder("woofer_ring", 0.205, 0.02, (0, fy, -0.14), M["alu"], rot=(R(90), 0, 0))
    cone = lathe("woofer_cone", [(0.0, -0.05), (0.06, -0.04), (0.18, -0.006), (0.19, 0.0)], mat=M["cone"])
    cone.rotation_euler = (R(90), 0, 0); cone.location = (0, fy, -0.14)
    tw_ring = cylinder("tweet_ring", 0.085, 0.016, (0, fy, 0.24), M["alu"], rot=(R(90), 0, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, fy - 0.0, 0.24)); bpy.ops.object.shade_smooth()
    dome = assign(bpy.context.active_object, M["dome"]); dome.scale = (1, 0.5, 1)
    led = cylinder("spk_led", 0.012, 0.01, (0, fy, -0.40), M["led_emit"], verts=16, bev=0.0, rot=(R(90), 0, 0))
    g = group("speaker", parts + [ring, cone, tw_ring, dome, led], (x, 0.55, 0.46), (0, 0, toe))
    return g
# rrect_slab makes thickness along Z: build body as w=0.56 (x), d=0.74 (y), h=0.92 (z) -> matches
speaker(-2.6, R(10)); speaker(2.6, R(-10))

# ===================================================================== headphones on a stand (far left, back)
HX, HY = -4.75, -0.35
rrect_slab("hp_base", 0.62, 0.62, 0.06, 0.25, bev=0.015, mat=M["walnut"], loc=(HX, HY, 0.03))
cylinder("hp_rod", 0.038, 1.52, (HX, HY, 0.06 + 0.76), M["alu"], bev=0.0)
cylinder("hp_saddle", 0.065, 0.36, (HX, HY, 1.60), M["alu"], rot=(R(90), 0, 0))
band_r, band_t = 0.50, 0.05
cz = 1.665 + band_t - band_r
bpy.ops.mesh.primitive_torus_add(major_radius=band_r, minor_radius=band_t, major_segments=96, minor_segments=24)
band = bpy.context.active_object; band.name = "hp_band"
bm = bmesh.new(); bm.from_mesh(band.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.06], context="VERTS")
bm.to_mesh(band.data); bm.free()
band.scale = (1, 1, 1.5)                      # wide, flat band
band.rotation_euler = (R(90), 0, 0); band.location = (HX, HY, cz)
bpy.ops.object.shade_smooth(); assign(band, M["alu"])
bpy.ops.mesh.primitive_torus_add(major_radius=band_r - 0.055, minor_radius=0.045, major_segments=96, minor_segments=24)
pad = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(pad.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.12 or abs(v.co.x) > 0.36], context="VERTS")
bm.to_mesh(pad.data); bm.free()
pad.scale = (1, 1, 0.9); pad.rotation_euler = (R(90), 0, 0); pad.location = (HX, HY, cz)
bpy.ops.object.shade_smooth(); assign(pad, M["leather"])
for sx in (-1, 1):
    x = HX + sx * (band_r - 0.01)
    box("hp_yoke", (0.05, 0.10, 0.22), (x, HY, cz - 0.06), M["alu"], bev=0.012)
    cylinder("hp_cup", 0.23, 0.13, (x - sx * 0.02, HY, cz - 0.30), M["plastic_black"], rot=(0, R(90), 0), bev=0.03)
    cylinder("hp_cup_ring", 0.235, 0.025, (x + sx * 0.06, HY, cz - 0.30), M["alu"], rot=(0, R(90), 0), bev=0.006)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.065, location=(x - sx * 0.115, HY, cz - 0.30), rotation=(0, R(90), 0))
    bpy.ops.object.shade_smooth(); assign(bpy.context.active_object, M["leather"])

# ===================================================================== mug
mug_prof = [(0.0, 0.0), (0.19, 0.0), (0.215, 0.02), (0.225, 0.08), (0.225, 0.47), (0.215, 0.49),
            (0.195, 0.49), (0.19, 0.46), (0.19, 0.05), (0.0, 0.05)]
lathe("mug", mug_prof, mat=M["ceramic"], loc=(-2.15, -1.75, 0.0))
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.03, location=(-2.15 + 0.25, -1.75, 0.26), rotation=(R(90), 0, 0))
bpy.ops.object.shade_smooth(); assign(bpy.context.active_object, M["ceramic"])
cylinder("coffee", 0.19, 0.01, (-2.15, -1.75, 0.40), M["coffee"], bev=0.0)

# ===================================================================== character + chair
if CHAR:
    with bpy.data.libraries.load(CHAR, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = link(bpy.data.objects.new("character_root", None))
    for o in dst.objects:
        if o is not None and o.get("char"):
            link(o)
            if o.parent is None:
                o.parent = root
    px, py, pz = META["palm"]
    root.scale = (1 / U,) * 3; root.rotation_euler = (0, 0, math.pi)
    root.location = (KX + px / U, (KY - 0.05) + py / U, FLOOR - META["floor_z"] / U)
    ANIM_META = os.path.join(os.path.dirname(CHAR), "anim_meta.json")
    ANIM = json.load(open(ANIM_META)) if os.path.exists(ANIM_META) else None
    _objs_before = set(bpy.data.objects.keys())
    if ANIM:
        scene.frame_start, scene.frame_end = 1, ANIM["frames"]; scene.render.fps = ANIM["fps"]
        root.location.z += ANIM["drop"] / U          # the rig stands on its rest floor; the seated drop is in the action
        scene.frame_set(ANIM["frames"])
        bpy.context.view_layer.update()
    seat_x, seat_y = root.location.x, root.location.y - META["seat_y"] / U
    seat_z = root.location.z + META["seat_z"] / U
    # ----------------------------------------------------------------- ergonomic office chair, fitted to the body
    # everything below is in scene units; Mm converts metres -> units
    Mm = 1.0 / U
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    char_objs = [o for o in dst.objects if o is not None and o.get("char")]
    clouds = []
    for o in char_objs:
        if o.type != "MESH":
            continue
        oe = o.evaluated_get(dg); me_ = oe.to_mesh()
        co_ = np.empty(len(me_.vertices) * 3); me_.vertices.foreach_get("co", co_)
        mw_ = np.array(o.matrix_world)
        clouds.append(co_.reshape(-1, 3) @ mw_[:3, :3].T + mw_[:3, 3])
        oe.to_mesh_clear()
    CV = np.concatenate(clouds)
    rig = next(o for o in char_objs if o.type == "ARMATURE")
    def bone_w(n, tail=False):
        pb = rig.pose.bones[n]
        return np.array(rig.matrix_world @ (pb.tail if tail else pb.head))
    hip = (bone_w("upperleg01.L") + bone_w("upperleg01.R")) / 2
    knee = (bone_w("lowerleg01.L") + bone_w("lowerleg01.R")) / 2
    cx = hip[0]
    # buttocks: back-most point and lowest point around the hips
    near_hip = (np.abs(CV[:, 0] - cx) < 0.2 * Mm) & (CV[:, 2] < hip[2] + 0.06 * Mm) & (CV[:, 2] > hip[2] - 0.25 * Mm)
    y_back = CV[near_hip & (CV[:, 1] < hip[1] + 0.05 * Mm), 1].min()
    y_front = knee[1] - 0.09 * Mm
    depth = float(np.clip(y_front - (y_back - 0.035 * Mm), 0.42 * Mm, 0.52 * Mm))
    y_front = y_back - 0.035 * Mm + depth
    scy = (y_front + y_back - 0.035 * Mm) / 2
    foot = (np.abs(CV[:, 0] - cx) < 0.25 * Mm) & (CV[:, 1] > y_back - 0.01 * Mm) & (CV[:, 1] < y_front) & (CV[:, 2] < hip[2])
    seat_top = CV[foot, 2].min() - 0.004 * Mm
    print("chair: seat height m", (seat_top - FLOOR) * U, "depth m", depth * U)

    FAB, ntf, bf, tcf = principled("chair_fabric", (0.045, 0.045, 0.05), 0.82, spec=0.3)
    set_in(bf, "Sheen Weight", 0.5); set_in(bf, "Sheen Roughness", 0.4)
    add_noise_bump(ntf, tcf, bf, 260, 0.25, 0.002)
    MESHM, ntm, bm_, tcm = principled("chair_mesh", (0.03, 0.03, 0.034), 0.7, spec=0.35)
    wv1 = ntm.nodes.new("ShaderNodeTexWave"); wv1.inputs["Scale"].default_value = 90; wv1.bands_direction = "X"
    wv2 = ntm.nodes.new("ShaderNodeTexWave"); wv2.inputs["Scale"].default_value = 90; wv2.bands_direction = "Z"
    for w_ in (wv1, wv2):
        ntm.links.new(tcm.outputs["Object"], w_.inputs["Vector"])
    mul = ntm.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    ntm.links.new(wv1.outputs["Fac"], mul.inputs[0]); ntm.links.new(wv2.outputs["Fac"], mul.inputs[1])
    bpm = ntm.nodes.new("ShaderNodeBump"); bpm.inputs["Strength"].default_value = 0.5; bpm.inputs["Distance"].default_value = 0.004
    ntm.links.new(mul.outputs[0], bpm.inputs["Height"]); ntm.links.new(bpm.outputs["Normal"], bm_.inputs["Normal"])
    PU, *_ = principled("chair_pu", (0.035, 0.035, 0.038), 0.45, spec=0.4)
    GLOSS, *_ = principled("chair_plastic", (0.02, 0.02, 0.022), 0.32, coat=0.3, coat_rough=0.15)
    POL, *_ = principled("chair_alu", (0.82, 0.82, 0.83), 0.16, metal=1.0)

    def mesh_obj(name, verts, faces, mat, smooth=True):
        me_ = bpy.data.meshes.new(name); me_.from_pydata([tuple(v) for v in verts], [], faces); me_.update()
        o = link(bpy.data.objects.new(name, me_))
        for p in me_.polygons:
            p.use_smooth = smooth
        assign(o, mat)
        return o
    def tube(name, pts, radius, mat, res=6):
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
        cu.bevel_depth = radius; cu.bevel_resolution = res; cu.use_fill_caps = True
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
        for bp_, p in zip(sp.bezier_points, pts):
            bp_.co = tuple(p); bp_.handle_left_type = bp_.handle_right_type = "AUTO"
        o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(mat)
        return o

    # ---- gaming chair: materials (black PU, quilted charcoal suede centre, white piping + stitching)
    def sm(e0, e1, x):
        t = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
    PU, ntp, bpu, tcp = principled("chair_pu", (0.028, 0.028, 0.03), 0.42, spec=0.45)
    add_noise_bump(ntp, tcp, bpu, 900, 0.18, 0.0008)
    SUEDE, nts, bsu, tcs = principled("chair_suede", (0.085, 0.086, 0.092), 0.92, spec=0.25)
    set_in(bsu, "Sheen Weight", 0.6); set_in(bsu, "Sheen Roughness", 0.35)
    sep = nts.nodes.new("ShaderNodeSeparateXYZ"); nts.links.new(tcs.outputs["Object"], sep.inputs[0])
    w_ = nts.nodes.new("ShaderNodeMath"); w_.operation = "ADD"; nts.links.new(sep.outputs["Y"], w_.inputs[0]); nts.links.new(sep.outputs["Z"], w_.inputs[1])
    def lin(a_sock, b_sock, sign):
        m_ = nts.nodes.new("ShaderNodeMath"); m_.operation = "ADD" if sign > 0 else "SUBTRACT"
        nts.links.new(a_sock, m_.inputs[0]); nts.links.new(b_sock, m_.inputs[1])
        k_ = nts.nodes.new("ShaderNodeMath"); k_.operation = "MULTIPLY"; k_.inputs[1].default_value = 2 * math.pi / (0.085 / U)
        nts.links.new(m_.outputs[0], k_.inputs[0])
        sn = nts.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; nts.links.new(k_.outputs[0], sn.inputs[0])
        return sn.outputs[0]
    qa, qb = lin(sep.outputs["X"], w_.outputs[0], 1), lin(sep.outputs["X"], w_.outputs[0], -1)
    qm = nts.nodes.new("ShaderNodeMath"); qm.operation = "MULTIPLY"; nts.links.new(qa, qm.inputs[0]); nts.links.new(qb, qm.inputs[1])
    qab = nts.nodes.new("ShaderNodeMath"); qab.operation = "ABSOLUTE"; nts.links.new(qm.outputs[0], qab.inputs[0])
    qp = nts.nodes.new("ShaderNodeMath"); qp.operation = "POWER"; qp.inputs[1].default_value = 0.35; nts.links.new(qab.outputs[0], qp.inputs[0])
    bq = nts.nodes.new("ShaderNodeBump"); bq.inputs["Strength"].default_value = 0.55; bq.inputs["Distance"].default_value = 0.006 / U
    nts.links.new(qp.outputs[0], bq.inputs["Height"])
    nz_ = nts.nodes.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 700; nts.links.new(tcs.outputs["Object"], nz_.inputs["Vector"])
    bq2 = nts.nodes.new("ShaderNodeBump"); bq2.inputs["Strength"].default_value = 0.2; bq2.inputs["Distance"].default_value = 0.0005 / U
    nts.links.new(nz_.outputs["Fac"], bq2.inputs["Height"]); nts.links.new(bq.outputs["Normal"], bq2.inputs["Normal"])
    nts.links.new(bq2.outputs["Normal"], bsu.inputs["Normal"])
    PIPE, *_ = principled("chair_piping", (0.86, 0.86, 0.85), 0.5, spec=0.4)

    def surface_obj(name, G, mats, mat_of, thick, offset):
        NV_, NU_ = G.shape[:2]
        verts = G.reshape(-1, 3)
        faces = [(j * NU_ + i, j * NU_ + i + 1, (j + 1) * NU_ + i + 1, (j + 1) * NU_ + i) for j in range(NV_ - 1) for i in range(NU_ - 1)]
        me_ = bpy.data.meshes.new(name); me_.from_pydata([tuple(v) for v in verts], [], faces); me_.update()
        o = link(bpy.data.objects.new(name, me_))
        for m_ in mats:
            me_.materials.append(m_)
        for k_, pl in enumerate(me_.polygons):
            j, i = divmod(k_, NU_ - 1)
            pl.material_index = mat_of((i + 0.5) / (NU_ - 1) * 2 - 1, (j + 0.5) / (NV_ - 1))
            pl.use_smooth = True
        so_ = o.modifiers.new("thick", "SOLIDIFY"); so_.thickness = thick; so_.offset = offset; so_.material_offset_rim = 0
        sub_ = o.modifiers.new("sub", "SUBSURF"); sub_.levels = 1; sub_.render_levels = 2
        return o

    def line_on(G, col_u, lift):
        NV_, NU_ = G.shape[:2]
        pts = []
        for j in range(NV_):
            x_ = np.interp(col_u, np.linspace(-1, 1, NU_), G[j, :, 0]); y_ = np.interp(col_u, np.linspace(-1, 1, NU_), G[j, :, 1])
            z_ = np.interp(col_u, np.linspace(-1, 1, NU_), G[j, :, 2])
            pts.append(Vector((x_, y_, z_)) + lift)
        return pts

    # ---- bucket seat: raised side bolsters, rolled front, quilted centre; fitted under the thighs
    SW = 0.56 * Mm; ST = 0.075 * Mm
    NUs, NVs = 30, 24
    y0s, y1s = y_back - 0.045 * Mm, y_front + 0.01 * Mm
    GS = np.zeros((NVs, NUs, 3))
    for j in range(NVs):
        v_ = j / (NVs - 1); y = y0s + (y1s - y0s) * v_
        for i in range(NUs):
            u_ = -1 + 2 * i / (NUs - 1); x = cx + u_ * SW / 2 * (1 - 0.06 * v_)
            z = seat_top + 0.055 * Mm * sm(0.55, 0.95, abs(u_)) ** 1.3 - 0.03 * Mm * sm(0.8, 1.0, v_)
            near = (np.abs(CV[:, 0] - x) < 0.03 * Mm) & (np.abs(CV[:, 1] - y) < 0.03 * Mm) & (CV[:, 2] > seat_top - 0.05 * Mm) & (CV[:, 2] < z + 0.12 * Mm)
            if near.any():
                z = min(z, CV[near, 2].min() - 0.006 * Mm)
            GS[j, i] = (x, y, z)
    seat_o = surface_obj("chair_seat", GS, [PU, SUEDE], lambda u_, v_: 1 if abs(u_) < 0.5 and v_ < 0.9 else 0, ST, -1)
    for cu_ in (-0.5, 0.5):
        tube("chair_seat_stitch", line_on(GS, cu_, Vector((0, 0, 0.0015 * Mm)))[:-2], 0.0014 * Mm, PIPE, res=2)
    mech_z = seat_top - ST - 0.022 * Mm - 0.032 * Mm
    rrect_slab("chair_shell", SW - 0.06 * Mm, depth - 0.05 * Mm, 0.022 * Mm, 0.07 * Mm, bev=0.006 * Mm, mat=GLOSS,
               loc=(cx, scy - 0.01 * Mm, seat_top - ST - 0.011 * Mm))
    box("chair_mech", (0.20 * Mm, 0.27 * Mm, 0.055 * Mm), (cx, scy - 0.02 * Mm, mech_z), GLOSS, bev=0.008 * Mm)
    cylinder("chair_lever", 0.007 * Mm, 0.16 * Mm, (cx + 0.14 * Mm, scy + 0.04 * Mm, mech_z), POL,
             rot=(0, R(90), R(-8)), bev=0.002 * Mm, verts=24)
    rrect_slab("chair_lever_tip", 0.05 * Mm, 0.022 * Mm, 0.018 * Mm, 0.009 * Mm, bev=0.004 * Mm, mat=GLOSS,
               loc=(cx + 0.235 * Mm, scy + 0.05 * Mm, mech_z))

    # gas lift + 5-star polished base + twin-wheel casters
    hub_z = FLOOR + 0.105 * Mm
    top_gas = mech_z - 0.0275 * Mm
    shroud_h = 0.20 * Mm
    cylinder("chair_shroud", 0.036 * Mm, shroud_h, (cx, scy, hub_z + shroud_h / 2), GLOSS, bev=0.004 * Mm)
    gas_h = top_gas - (hub_z + shroud_h) + 0.02 * Mm
    cylinder("chair_gas", 0.025 * Mm, gas_h, (cx, scy, hub_z + shroud_h + gas_h / 2 - 0.01 * Mm), POL, bev=0.002 * Mm)
    cylinder("chair_hub", 0.055 * Mm, 0.06 * Mm, (cx, scy, hub_z), POL, bev=0.008 * Mm)
    for k5 in range(5):
        a = R(90 + 72 * k5 + 36)
        ca, sa = math.cos(a), math.sin(a)
        prof = []           # (r, half-width, z-bottom, z-top)
        for t in np.linspace(0, 1, 10):
            r = (0.04 + 0.29 * t) * Mm
            hw = (0.028 - 0.012 * t) * Mm
            zt = hub_z + (0.028 - 0.03 * t) * Mm
            zb = zt - (0.05 - 0.02 * t) * Mm
            prof.append((r, hw, zb, zt))
        verts, faces = [], []
        for r, hw, zb, zt in prof:
            for (px, pz) in ((-hw, zb), (hw, zb), (hw * 0.8, zt), (-hw * 0.8, zt)):
                verts.append((cx + ca * r - sa * px, scy + sa * r + ca * px, pz))
        n_ = len(prof)
        for i in range(n_ - 1):
            for j in range(4):
                a0, a1 = i * 4 + j, i * 4 + (j + 1) % 4
                faces.append((a0, a1, a1 + 4, a0 + 4))
        faces.append((3, 2, 1, 0)); faces.append(tuple((n_ - 1) * 4 + j for j in range(4)))
        sp_ = mesh_obj("chair_spoke", verts, faces, POL)
        sp_.modifiers.new("sub", "SUBSURF").render_levels = 2
        tx_, ty_ = cx + ca * 0.315 * Mm, scy + sa * 0.315 * Mm
        cylinder("chair_caster_stem", 0.008 * Mm, 0.03 * Mm, (tx_, ty_, hub_z - 0.04 * Mm), POL, bev=0.001 * Mm, verts=24)
        rrect_slab("chair_caster_house", 0.045 * Mm, 0.06 * Mm, 0.035 * Mm, 0.02 * Mm, bev=0.006 * Mm, mat=GLOSS,
                   loc=(tx_ + ca * 0.012 * Mm, ty_ + sa * 0.012 * Mm, FLOOR + 0.05 * Mm), rot=(0, 0, a + R(90)))
        for side in (-1, 1):
            ox, oy = -sa * side * 0.016 * Mm, ca * side * 0.016 * Mm
            cylinder("chair_wheel", 0.03 * Mm, 0.016 * Mm, (tx_ + ca * 0.02 * Mm + ox, ty_ + sa * 0.02 * Mm + oy, FLOOR + 0.03 * Mm),
                     GLOSS, rot=(0, R(90), a + R(90)), bev=0.004 * Mm, verts=40)

    # armrests: pushed out past the hips, lowered under the elbows if needed
    band = (CV[:, 2] > seat_top) & (CV[:, 2] < seat_top + 0.32 * Mm) & (CV[:, 1] > y_back) & (CV[:, 1] < y_front)
    half = np.abs(CV[band, 0] - cx).max() if band.any() else 0.25 * Mm
    ax_ = max(0.29 * Mm, half + 0.045 * Mm)
    for s in (-1, 1):
        px = cx + s * ax_
        pad_y = scy - 0.02 * Mm
        col = (np.abs(CV[:, 0] - px) < 0.06 * Mm) & (np.abs(CV[:, 1] - pad_y) < 0.15 * Mm) & (CV[:, 2] > seat_top + 0.08 * Mm)
        pad_top = seat_top + 0.23 * Mm
        if col.any():
            pad_top = min(pad_top, CV[col, 2].min() - 0.012 * Mm)
        pad_top = max(pad_top, seat_top + 0.12 * Mm)
        rrect_slab("chair_armpad", 0.10 * Mm, 0.27 * Mm, 0.035 * Mm, 0.04 * Mm, bev=0.012 * Mm, mat=PU,
                   loc=(px, pad_y, pad_top - 0.015 * Mm))
        post_bot = mech_z - 0.01 * Mm
        box("chair_armpost", (0.04 * Mm, 0.075 * Mm, pad_top - 0.03 * Mm - post_bot), (px, pad_y - 0.03 * Mm, (pad_top - 0.03 * Mm + post_bot) / 2),
            GLOSS, bev=0.008 * Mm)
        box("chair_armbracket", (abs(px - cx) - 0.06 * Mm, 0.05 * Mm, 0.02 * Mm), ((px + cx) / 2 + s * 0.02 * Mm, pad_y - 0.03 * Mm, post_bot),
            POL, bev=0.004 * Mm)
        print("chair: armrest top m", (pad_top - FLOOR) * U, "x off m", ax_ * U)

    # ---- tall winged backrest with integrated headrest, fitted behind the body (hood included)
    NU, NVv = 32, 40
    b_lo, b_hi = seat_top - 0.01 * Mm, seat_top + 0.89 * Mm
    lumbar = (np.abs(CV[:, 0] - cx) < 0.14 * Mm) & (CV[:, 2] > seat_top + 0.15 * Mm) & (CV[:, 2] < seat_top + 0.28 * Mm)
    y_l = CV[lumbar, 1].min() - 0.014 * Mm
    grid = np.zeros((NVv, NU, 3))
    for j in range(NVv):
        v_ = j / (NVv - 1)
        z = b_lo + (b_hi - b_lo) * v_
        hw = np.interp(v_, [0.0, 0.25, 0.5, 0.6, 0.74, 0.84, 0.93, 1.0], [0.27, 0.255, 0.285, 0.282, 0.205, 0.18, 0.178, 0.155]) * Mm
        for i in range(NU):
            u_ = -1 + 2 * i / (NU - 1)
            x = cx + u_ * hw
            y = y_l - (z - (seat_top + 0.2 * Mm)) * math.tan(R(7))
            y += 0.016 * Mm * math.exp(-((v_ - 0.2) / 0.09) ** 2)                      # lumbar
            wing = sm(0.55, 1.0, abs(u_)) ** 1.4 * (0.04 + 0.06 * sm(0.76, 0.58, v_)) * Mm
            y += wing + 0.02 * Mm * u_ * u_
            near = (np.abs(CV[:, 0] - x) < 0.035 * Mm) & (np.abs(CV[:, 2] - z) < 0.035 * Mm) & (CV[:, 1] < y + 0.2 * Mm)
            if near.any():
                y = min(y, CV[near, 1].min() - 0.016 * Mm)
            grid[j, i] = (x, y, z)
    for _ in range(5):
        g2 = grid.copy()
        g2[1:-1, 1:-1, 1] = (grid[1:-1, 1:-1, 1] * 2 + grid[:-2, 1:-1, 1] + grid[2:, 1:-1, 1] + grid[1:-1, :-2, 1] + grid[1:-1, 2:, 1]) / 6
        grid[:, :, 1] = np.minimum(grid[:, :, 1], g2[:, :, 1])
    def back_mat(u_, v_):
        centre = abs(u_) < 0.48 and 0.04 < v_ < 0.66
        head = abs(u_) < 0.55 and 0.8 < v_ < 0.97
        return 1 if (centre or head) else 0
    bk = surface_obj("chair_back", grid, [PU, SUEDE], back_mat, 0.09 * Mm, 1)
    # white piping round the front edge + stitch lines along the centre panel
    ring = [grid[0, i] for i in range(NU)] + [grid[j, -1] for j in range(1, NVv)] + \
           [grid[-1, i] for i in range(NU - 2, -1, -1)] + [grid[j, 0] for j in range(NVv - 2, 0, -1)]
    ring = np.array(ring); nR = len(ring)
    for _ in range(3):
        ring = (np.roll(ring, 1, 0) + 2 * ring + np.roll(ring, -1, 0)) / 4
    cu_p = bpy.data.curves.new("chair_piping", "CURVE"); cu_p.dimensions = "3D"; cu_p.bevel_depth = 0.0045 * Mm; cu_p.bevel_resolution = 3
    sp_p = cu_p.splines.new("POLY"); sp_p.points.add(nR - 1)
    for k_, q_ in enumerate(ring):
        sp_p.points[k_].co = (q_[0], q_[1] + 0.004 * Mm, q_[2], 1)
    sp_p.use_cyclic_u = True
    pf = link(bpy.data.objects.new("chair_piping", cu_p)); pf.data.materials.append(PIPE)
    jlo, jhi = int(0.04 * (NVv - 1)) + 1, int(0.66 * (NVv - 1))
    for cu_ in (-0.48, 0.48):
        pts = line_on(grid[jlo:jhi], cu_, Vector((0, 0.0015 * Mm, 0)))
        tube("chair_back_stitch", pts, 0.0014 * Mm, PIPE, res=2)
    # harness slots (dark insets) at shoulder height, below the headrest
    jsl = int(0.7 * (NVv - 1))
    for su in (-0.42, 0.42):
        pp = line_on(grid[jsl:jsl + 1], su, Vector((0, 0.002 * Mm, 0)))[0]
        rrect_slab("chair_slot", 0.025 * Mm, 0.06 * Mm, 0.004 * Mm, 0.012 * Mm, bev=0.002 * Mm, mat=M["plastic_black"],
                   loc=tuple(pp), rot=(R(90 - 7), 0, 0))
    # neck pillow, only if it clears the head/neck
    jn = int(0.79 * (NVv - 1)); pc = grid[jn, NU // 2]
    pill_c = Vector((pc[0], pc[1] + 0.045 * Mm, pc[2]))
    clash = (np.abs(CV[:, 0] - pill_c.x) < 0.14 * Mm) & (np.abs(CV[:, 2] - pill_c.z) < 0.05 * Mm) & (CV[:, 1] < pill_c.y + 0.045 * Mm)
    if not clash.any():
        pl_ = rrect_slab("chair_neckpillow", 0.26 * Mm, 0.09 * Mm, 0.07 * Mm, 0.04 * Mm, bev=0.025 * Mm, mat=PU,
                         loc=tuple(pill_c), rot=(R(90 - 7), 0, 0))
        print("chair: neck pillow")
    # recline covers at the seat/back junction + the back's lower bracket
    for sx_ in (-1, 1):
        rrect_slab("chair_recline", 0.022 * Mm, 0.16 * Mm, 0.10 * Mm, 0.04 * Mm, bev=0.006 * Mm, mat=GLOSS,
                   loc=(cx + sx_ * (SW / 2 + 0.01 * Mm), y0s + 0.03 * Mm, seat_top - 0.03 * Mm))
    box("chair_backbracket", (0.08 * Mm, 0.03 * Mm, 0.18 * Mm), (cx, grid[0, NU // 2][1] - 0.06 * Mm, seat_top - 0.06 * Mm), GLOSS, bev=0.006 * Mm)
    print("chair: gaming back ok")
    if ANIM:
        croot = link(bpy.data.objects.new("chair_root", None))
        for o in [o for o in bpy.data.objects if o.name not in _objs_before and not o.get("char") and o != croot]:
            if o.parent is None and o.users_scene:
                o.parent = croot
        for i, r in enumerate(ANIM["roll"]):
            croot.location = (0, -ANIM["pull_m"] * (1 - r) / U, 0)
            croot.keyframe_insert("location", frame=i + 1)
        _rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("char"))
        for f in (1, 30, 60, 80, 100, ANIM["frames"]):
            scene.frame_set(f)
            print("root world f", f, tuple(round(c, 2) for c in (_rig.matrix_world @ _rig.pose.bones["root"].head)))
        scene.frame_set(ANIM["frames"])

# ===================================================================== room shell: walls, ceiling, door + hallway, LED strip
X_L, X_R, Y_B, Y_F = -8.5, 13.0, 1.75, -17.0          # wall centre lines (walls are 0.3 thick)
WT = 0.3
Z_C = FLOOR + 2.7 / U                                   # ceiling
DOOR_W, DOOR_H = 0.92 / U, 2.1 / U
door_y = -9.0
if CHAR and ANIM:
    _rp = [(_rig.matrix_world @ Vector(p_)) for p_ in ANIM["root_path"]]
    for a_, b_ in zip(_rp, _rp[1:]):
        if a_.x <= X_L < b_.x:
            door_y = a_.y + (b_.y - a_.y) * (X_L - a_.x) / (b_.x - a_.x); break
    print("door at y", round(door_y, 2), "start", tuple(round(c, 2) for c in _rp[0]))
y0d, y1d = door_y - DOOR_W / 2, door_y + DOOR_W / 2
HALL = 1.25 / U
HX = 12.0
# left wall in three pieces around the door opening
box("wall_left_a", (WT, y0d - (Y_F - 1), Z_C - FLOOR + 1), (X_L, (Y_F - 1 + y0d) / 2, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
box("wall_left_b", (WT, (Y_B + 1) - y1d, Z_C - FLOOR + 1), (X_L, (y1d + Y_B + 1) / 2, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
box("wall_left_head", (WT, DOOR_W, Z_C + 1 - (FLOOR + DOOR_H)), (X_L, door_y, (FLOOR + DOOR_H + Z_C + 1) / 2), M["wall"], bev=0)
box("wall_right", (WT, Y_B - Y_F + 2, Z_C - FLOOR + 1), (X_R, (Y_B + Y_F) / 2, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
box("wall_front", (X_R - X_L + 2, WT, Z_C - FLOOR + 1), ((X_L + X_R) / 2, Y_F, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
CEIL_M, *_ = principled("ceiling", (0.11, 0.108, 0.112), 0.9)
box("ceiling", (X_R - X_L + 16, Y_B - Y_F + 2, WT), ((X_L + X_R) / 2 - 7, (Y_B + Y_F) / 2, Z_C + WT / 2), CEIL_M, bev=0)
# skirting on the new walls (not across the door)
for nm_, sz_, lc_ in (("sk_left_a", (0.06, y0d - Y_F, 0.45), (X_L + WT / 2 + 0.03, (Y_F + y0d) / 2, FLOOR + 0.22)),
                      ("sk_left_b", (0.06, Y_B - y1d, 0.45), (X_L + WT / 2 + 0.03, (y1d + Y_B) / 2, FLOOR + 0.22)),
                      ("sk_right", (0.06, Y_B - Y_F, 0.45), (X_R - WT / 2 - 0.03, (Y_B + Y_F) / 2, FLOOR + 0.22)),
                      ("sk_front", (X_R - X_L, 0.06, 0.45), ((X_L + X_R) / 2, Y_F + WT / 2 + 0.03, FLOOR + 0.22))):
    box(nm_, sz_, lc_, M["plastic_black"], bev=0.005)
# door: black casing, matte charcoal leaf swung out into the hallway
CAS = 0.07 / U
for sy_ in (-1, 1):
    box("door_jamb", (WT + 0.12, CAS, DOOR_H + CAS), (X_L, door_y + sy_ * (DOOR_W / 2 + CAS / 2), FLOOR + (DOOR_H + CAS) / 2), M["plastic_black"], bev=0.01)
box("door_head", (WT + 0.12, DOOR_W + 2 * CAS, CAS), (X_L, door_y, FLOOR + DOOR_H + CAS / 2), M["plastic_black"], bev=0.01)
LEAF_M, *_ = principled("door_leaf", (0.06, 0.06, 0.065), 0.55)
th_ = math.radians(105)
hinge = Vector((X_L - WT / 2, y1d, 0))
dir_ = Vector((-math.sin(th_), -math.cos(th_), 0))
lc = hinge + dir_ * (DOOR_W / 2 - 0.05)
box("door_leaf", (0.22, DOOR_W - 0.08, DOOR_H - 0.06), (lc.x, lc.y, FLOOR + DOOR_H / 2), LEAF_M, bev=0.01, rot=(0, 0, -th_))
# hallway beyond the door
HX = 12.0
box("hall_wall_a", (HX, WT, Z_C - FLOOR + 1), (X_L - WT / 2 - HX / 2, door_y - HALL / 2 - WT / 2, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
box("hall_wall_b", (HX, WT, Z_C - FLOOR + 1), (X_L - WT / 2 - HX / 2, door_y + HALL / 2 + WT / 2, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
box("hall_end", (WT, HALL + 2 * WT, Z_C - FLOOR + 1), (X_L - WT / 2 - HX, door_y, (FLOOR + Z_C + 1) / 2), M["wall"], bev=0)
# LED strip: slim aluminium channel + glowing diffuser, 2.20 m above the floor, all around the room
Z_LED = FLOOR + 2.20 / U
CH_D, CH_H = 0.014 / U, 0.012 / U
M["led_strip"] = mat_emit("led_strip", (0.92, 0.955, 1.0), 38)
strip_runs = [  # (name, start, end, inward normal)
    ("back", Vector((X_L + WT / 2, Y_B - WT / 2, 0)), Vector((X_R - WT / 2, Y_B - WT / 2, 0)), Vector((0, -1, 0))),
    ("right", Vector((X_R - WT / 2, Y_B - WT / 2, 0)), Vector((X_R - WT / 2, Y_F + WT / 2, 0)), Vector((-1, 0, 0))),
    ("front", Vector((X_R - WT / 2, Y_F + WT / 2, 0)), Vector((X_L + WT / 2, Y_F + WT / 2, 0)), Vector((0, 1, 0))),
    ("left", Vector((X_L + WT / 2, Y_F + WT / 2, 0)), Vector((X_L + WT / 2, Y_B - WT / 2, 0)), Vector((1, 0, 0))),
]
for nm_, a_, b_, n_ in strip_runs:
    L_ = (b_ - a_).length; c_ = (a_ + b_) / 2
    along_x = abs((b_ - a_).x) > abs((b_ - a_).y)
    sz_ch = (L_, CH_D, CH_H) if along_x else (CH_D, L_, CH_H)
    sz_led = (L_ - 0.02, 0.006, CH_H * 0.55) if along_x else (0.006, L_ - 0.02, CH_H * 0.55)
    pch = c_ + n_ * (CH_D / 2)
    box(f"led_channel_{nm_}", sz_ch, (pch.x, pch.y, Z_LED), M["alu"], bev=0.004)
    pd = c_ + n_ * (CH_D + 0.003)
    box(f"led_diffuser_{nm_}", sz_led, (pd.x, pd.y, Z_LED), M["led_strip"], bev=0.0)
STRIP_LIGHTS = []
for nm_, a_, b_, n_ in strip_runs:
    L_ = (b_ - a_).length; c_ = (a_ + b_) / 2
    STRIP_LIGHTS.append((nm_, c_ + n_ * (CH_D + 0.05), L_, n_))

# ===================================================================== lighting
def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def area(name, loc, target, size, size_y, energy, color, glossy=True):
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"
    L.size = size; L.size_y = size_y; L.energy = energy; L.color = color
    o = link(bpy.data.objects.new(name, L)); o.location = loc; aim(o, target)
    o.visible_glossy = glossy
    return o

WHITE_LED = (0.92, 0.96, 1.0)
area("led_monitor", (0, 0.55, mon_z), (0, 3.0, mon_z), 3.0, 1.5, 1000, WHITE_LED)
area("led_monitor_hi", (0, 0.9, mon_z + 0.5), (0, 3.0, mon_z + 1.6), 1.2, 0.5, 260, WHITE_LED)
for nm_, c_, L_, n_ in STRIP_LIGHTS:
    _tgt = c_ + n_ * 3.0 + Vector((0, 0, -1.2))
    _L = area(f"led_strip_{nm_}", (c_.x, c_.y, Z_LED), tuple(_tgt), L_ - 0.2, 0.08, 14.0 * L_, WHITE_LED)
# dim hallway light so the doorway reads and the figure is rim-lit as he walks in
area("hall_light", (X_L - WT - 3.2, door_y, Z_C - 0.4), (X_L - WT - 3.2, door_y, FLOOR), 2.5, 1.6, 1100, (1.0, 0.97, 0.94))
area("led_desk", (0, DY + DD / 2 - 0.1, -0.34), (0, 3.0, -1.1), DW - 0.8, 0.2, 950, WHITE_LED)
area("led_under_front", (0, DY - DD / 2 + 0.3, -DT - 0.02), (0, DY - DD / 2, FLOOR), DW - 0.8, 0.15, 90, WHITE_LED)
area("bar_light", (0, 0.05, mon_z + MH / 2 + 0.03), (0, -1.6, 0.0), 2.2, 0.08, 175, (1.0, 0.96, 0.90), glossy=False)
area("ceiling", (0.5, -2.2, 9.0), (0.3, -1.0, 0.0), 7.0, 3.0, 520, (0.96, 0.97, 1.0), glossy=False)
area("key_right", (6.5, -5.0, 5.5), (0.5, -0.8, 0.5), 1.6, 1.6, 260, (0.96, 0.97, 1.0), glossy=False)
area("fill", (4.0, -13.0, 3.5), (0, -0.5, 0.6), 6, 4, 70, (0.95, 0.96, 1.0), glossy=False)
area("rim_left", (-7.8, -1.5, 3.5), (-4.5, -0.5, 1.0), 3, 2, 220, (0.92, 0.95, 1.0), glossy=True)

# ===================================================================== camera + compositor bloom
cam = bpy.data.cameras.new("cam"); cam.lens = 31
cam.dof.use_dof = True; cam.dof.aperture_fstop = 2.8
co = link(bpy.data.objects.new("cam", cam)); co.location = (1.3, -12.6, 2.55)
aim(co, (0.15, -0.3, 0.95)); cam.dof.focus_distance = (Vector((0, -0.2, 1.0)) - co.location).length
scene.camera = co

def setup_bloom():
    try:
        ng = bpy.data.node_groups.new("comp", "CompositorNodeTree")
        scene.compositing_node_group = ng
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        for v in ("Bloom", "BLOOM", "Fog Glow", "FOG_GLOW"):
            try:
                gl.inputs["Type"].default_value = v; break
            except (TypeError, ValueError):
                continue
        for v in ("High", "HIGH"):
            try:
                gl.inputs["Quality"].default_value = v; break
            except (TypeError, ValueError):
                continue
        set_in(gl, "Highlights Threshold", 0.8)
        set_in(gl, "Strength", 0.7)
        set_in(gl, "Size", 0.75)
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs[0], out.inputs[0])
        scene.render.use_compositing = True
        return "bloom: " + str(gl.inputs["Type"].default_value)
    except Exception as e:
        return f"bloom failed: {e}"
print(setup_bloom())

scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
VIEWS = {
    "main": ((1.3, -12.6, 2.55), (0.15, -0.3, 0.95), 31),
    "over": ((5.2, -11.5, 5.6), (-0.3, -0.6, 1.2), 32),
    "side": ((9.2, -4.2, 3.2), (-0.6, -2.6, 1.6), 30),
    "face": ((4.6, -1.4, 4.0), (0.0, -4.6, 3.2), 50),
    "hands": ((2.3, -0.35, 1.5), (-0.2, -2.0, 0.3), 42),
}
VIEWS["anim"] = ((10.5, -14.5, 4.4), (-0.8, -4.2, 1.3), 30)
VIEWS["wide"] = ((11.8, -16.2, 8.6), (-3.5, -3.0, 2.2), 18)
STEP = int(argv[argv.index("--step") + 1]) if "--step" in argv else 1
for shot in SHOTS:
    if shot == "none":
        continue
    loc, tgt, lens = VIEWS[shot]
    if shot == "anim":
        co.location = loc; aim(co, tgt); cam.lens = lens
        cam.dof.focus_distance = (Vector(tgt) - co.location).length
        if CHAR and ANIM:
            # camera opens on the doorway, then pans with him to the desk
            tg = link(bpy.data.objects.new("cam_tgt", None))
            door_t = Vector((X_L + 2.5, door_y + 1.5, FLOOR + 1.15 / U))
            for f_, p_ in ((1, door_t), (24, door_t), (105, Vector(tgt))):
                tg.location = p_; tg.keyframe_insert("location", frame=f_)
            tc_ = co.constraints.new("TRACK_TO"); tc_.target = tg
            tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"
            try:
                cam.dof.focus_object = _rig; cam.dof.focus_subtarget = "head"
            except Exception as ex_:
                print("focus", ex_)
            cam.dof.aperture_fstop = 4.0
        if "--frames" in argv:
            for f_ in [int(x) for x in argv[argv.index("--frames") + 1].split(",")]:
                scene.frame_set(f_)
                scene.render.filepath = os.path.join(OUT, f"anim_f{f_:03d}.png")
                bpy.ops.render.render(write_still=True)
            print("rendered anim stills")
            continue
        scene.frame_step = STEP
        scene.render.filepath = os.path.join(OUT, "frames", "f_####")
        bpy.ops.render.render(animation=True)
        print("rendered anim")
        continue
    co.location = loc; aim(co, tgt); cam.lens = lens
    cam.dof.focus_distance = (Vector(tgt) - co.location).length
    scene.render.filepath = os.path.join(OUT, f"setup_{shot}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", shot)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "setup.blend"))
print("rendered setup_night")
print("DONE")
