"""Retarget CMU BVH clips onto the MPFB rig: walk in (+ right turn) -> walk/turn/sit (adapted to a low chair)
-> blend into the saved typing pose while the chair rolls to the desk.

usage: blender -b <char.blend> -P anim.py -- <out_dir> <sit_bvh> [--walk <walk_bvh> --walk-t 0.3,2.6] [--pull 0.55]
writes <out_dir>/char.blend (character + action), char_meta.json, anim_meta.json
"""
import bpy, sys, os, json, math, shutil, importlib, addon_utils
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, BVH = argv[0], argv[1]
WALK = argv[argv.index("--walk") + 1] if "--walk" in argv else None
WALK_T = [float(x) for x in argv[argv.index("--walk-t") + 1].split(",")] if "--walk-t" in argv else [0.3, 2.6]
PULL = float(argv[argv.index("--pull") + 1]) if "--pull" in argv else 0.7
OFF = float(argv[argv.index("--off") + 1]) if "--off" in argv else 0.3      # walk path shifted toward the desk (clear of the chair)
os.makedirs(OUT, exist_ok=True)
SRC_DIR = os.path.dirname(bpy.data.filepath)
FPS = 24
T0, T_SEAT = 0.45, 4.95            # sit clip seconds: start, moment the subject is seated
XF = 0.5                           # walk -> sit crossfade (s)
BLEND_T, ROLL_T0, ROLL_T1, HOLD_T = 1.8, 0.5, 2.4, 1.0
SPEED = float(argv[argv.index("--speed") + 1]) if "--speed" in argv else 0.92   # <1 = slower, softer
SIGMA = float(argv[argv.index("--sigma") + 1]) if "--sigma" in argv else 1.8   # temporal smoothing (frames)

scene = bpy.context.scene
RIG = next(o for o in scene.objects if o.type == "ARMATURE" and o.get("char"))
SIT = json.load(open(os.path.join(SRC_DIR, "sit_pose.json")))
META_SIT = json.load(open(os.path.join(SRC_DIR, "char_meta.json")))
META_REST = json.load(open(os.path.join(SRC_DIR, "char_meta_rest.json")))
DROP = META_SIT["floor_z"] - META_REST["floor_z"]          # seated pose sits this much below the standing pose
print("drop", DROP)

def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ target rest data + T-pose
bones = RIG.data.bones
order = []
def walk(b):
    order.append(b)
    for c in b.children:
        walk(c)
for b in bones:
    if b.parent is None:
        walk(b)
REST = {b.name: b.matrix_local.copy() for b in bones}
REL = {b.name: (REST[b.parent.name].inverted() @ REST[b.name]) if b.parent else REST[b.name] for b in bones}

MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=True)
RS = importlib.import_module(MOD + ".services.rigservice").RigService
TDIR = os.path.join(bpy.utils.user_resource("EXTENSIONS"), "user_default", "mpfb", "data", "poses", "default_fk", "t-pose.json")
for o in scene.objects:
    o.select_set(False)
RIG.select_set(True); bpy.context.view_layer.objects.active = RIG
bpy.ops.object.mode_set(mode="POSE")
RS.set_pose_from_dict(RIG, json.load(open(TDIR)))
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()
TT = {pb.name: pb.matrix.to_3x3() for pb in RIG.pose.bones}
T_ANKLE = {s: RIG.pose.bones[f"foot.{s}"].head.copy() for s in "LR"}
T_ROOT = RIG.pose.bones["root"].head.copy()
for pb in RIG.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
tl = (T_ANKLE["R"] - T_ANKLE["L"]); tl.z = 0; tl.normalize()
TGT_FACE = Vector((0, 0, 1)).cross(tl).normalized()

HIDDEN = [o for o in scene.objects if not o.hide_viewport]
for o in HIDDEN:
    o.hide_viewport = True

# ------------------------------------------------------------------ source clips
MAP = {
    "root": "Hips", "pelvis.L": "LHipJoint", "pelvis.R": "RHipJoint",
    "spine05": "LowerBack", "spine04": "LowerBack", "spine03": "Spine", "spine02": "Spine", "spine01": "Spine1",
    "neck01": "Neck", "neck02": "Neck", "neck03": "Neck1", "head": "Head",
}
for s, S in (("L", "Left"), ("R", "Right")):
    MAP.update({f"upperleg01.{s}": f"{S}UpLeg", f"upperleg02.{s}": f"{S}UpLeg",
                f"lowerleg01.{s}": f"{S}Leg", f"lowerleg02.{s}": f"{S}Leg", f"foot.{s}": f"{S}Foot",
                f"clavicle.{s}": f"{S}Shoulder", f"shoulder01.{s}": f"{S}Shoulder",
                f"upperarm01.{s}": f"{S}Arm", f"upperarm02.{s}": f"{S}Arm",
                f"lowerarm01.{s}": f"{S}ForeArm", f"lowerarm02.{s}": f"{S}ForeArm", f"wrist.{s}": f"{S}Hand"})
SRC_NAMES = sorted(set(MAP.values()))
UPPER = {n for n in MAP if not any(k in n for k in ("leg", "foot", "pelvis", "root"))}
SF = 120.0

class Clip:
    def __init__(self, path):
        for o in scene.objects:
            o.select_set(False)
        bpy.ops.import_anim.bvh(filepath=path, axis_forward="-Z", axis_up="Y", global_scale=0.056444,
                                update_scene_fps=False, update_scene_duration=False, rotate_mode="QUATERNION")
        self.arm = bpy.context.active_object
        self.cache = {}
        st = self.raw(0.0, frame=1)
        self.STR = {n: st[n].to_3x3() for n in SRC_NAMES}
        lat = (st["RightUpLeg"].translation - st["LeftUpLeg"].translation); lat.z = 0; lat.normalize()
        self.face0 = Vector((0, 0, 1)).cross(lat).normalized()
        self.Y0 = self.face0.rotation_difference(TGT_FACE).to_matrix()
        self.scale = (T_ROOT.z - T_ANKLE["L"].z) / (st["Hips"].translation.z - st["_lfoot"].z)
        self.zoff = T_ANKLE["L"].z - self.scale * st["_lfoot"].z
        self.h_stand = st["Hips"].translation.z
        self.yaw = Matrix.Identity(3); self.tr = Vector((0, 0, 0))
        print("clip", os.path.basename(path), "scale", round(self.scale, 3))

    def raw(self, t, frame=None):
        f = frame if frame is not None else int(round(1 + t * SF))
        if f not in self.cache:
            scene.frame_set(f)
            mw = self.arm.matrix_world
            out = {n: (mw @ self.arm.pose.bones[n].matrix) for n in SRC_NAMES}
            out["_lfoot"] = mw @ self.arm.pose.bones["LeftFoot"].head
            self.cache[f] = out
        return self.cache[f]

    def local(self, t):
        """rotations / hips / facing in the Y0-aligned, unplaced target frame"""
        s = self.raw(t)
        R = {n: self.Y0 @ (s[MAP[n]].to_3x3() @ self.STR[MAP[n]].inverted()) @ self.Y0.inverted() @ TT[n] for n in MAP}
        hips = self.Y0 @ (s["Hips"].translation * self.scale) + Vector((0, 0, self.zoff))
        f = self.Y0 @ ((s["Hips"].to_3x3() @ self.STR["Hips"].inverted()) @ self.face0); f.z = 0; f.normalize()
        return R, hips, f, s["Hips"].translation.z

    def placed(self, t):
        R, hips, f, h = self.local(t)
        return ({n: self.yaw @ r for n, r in R.items()}, self.yaw @ hips + self.tr, self.yaw @ f, h)

def yaw_between(a, b):
    a = Vector((a.x, a.y, 0)).normalized(); b = Vector((b.x, b.y, 0)).normalized()
    ang = math.atan2(a.x * b.y - a.y * b.x, a.dot(b))
    return Matrix.Rotation(ang, 3, "Z")

SITC = Clip(BVH)
# sit clip placement: at T_SEAT the hips land at (root rest xy + pull) facing -Y
_, hips_s, f_s, H_SEATSRC = SITC.local(T_SEAT)
SITC.yaw = yaw_between(f_s, TGT_FACE)
REST_ROOT = REST["root"].translation
p = SITC.yaw @ hips_s
SITC.tr = Vector((REST_ROOT.x - p.x, REST_ROOT.y + PULL - p.y, 0))
SEAT_ROOT_Z = REST_ROOT.z - DROP
print("sit clip: hips stand", SITC.h_stand, "src seated", H_SEATSRC, "target seated", SEAT_ROOT_Z)

WALKC = None
if WALK:
    WALKC = Clip(WALK)
    wa0, wa1 = WALK_T                                  # walk clip start, crossfade start
    _, hw, fw, _ = WALKC.local(wa1)
    _, hs, fs, _ = SITC.placed(T0)
    WALKC.yaw = yaw_between(fw, fs)
    pw = WALKC.yaw @ hw
    WALKC.tr = Vector((hs.x - pw.x, hs.y - pw.y, 0))
    N_WALK = int(round((wa1 - wa0) / SPEED * FPS))
else:
    N_WALK = 0
N_XF = int(round(XF * FPS)) if WALKC else 0

ARM_SRC = [n for n in MAP if n.startswith(("clavicle", "shoulder01", "upperarm", "lowerarm", "wrist"))]
CHEST = "spine01"
def _arm_rel(t):
    R = SITC.placed(t)[0]
    ci = R[CHEST].inverted()
    return {n: (ci @ R[n]).to_quaternion() for n in ARM_SRC}
REL_HANG = _arm_rel(T0)                 # arms down, start of the sit clip
REL_THIGH = _arm_rel(T_SEAT + 1.0)      # seated, hands resting on the thighs

def pose_at(i):
    R, hp, f, ts, hraw = _pose_at(i)
    if ts is not None:                  # replace the mocap's reach-for-support with a calm arm path
        w = smooth(0.0, 0.9, (SITC.h_stand - hraw) / max(1e-6, SITC.h_stand - H_SEATSRC))
        o = smooth(T0 + 0.15, T0 + 0.8, ts)
        C = R[CHEST]
        for n in ARM_SRC:
            tgt = C @ REL_HANG[n].slerp(REL_THIGH[n], w).to_matrix()
            R[n] = R[n].to_quaternion().slerp(tgt.to_quaternion(), o).to_matrix()
    k = 1.0 if ts is None else 1.0 - smooth(2.2, 3.3, ts)      # step back toward the seat during the last steps
    return R, hp + Vector((0, -OFF * k, 0)), f, ts, hraw

def _pose_at(i):
    """blended placed pose for output frame i -> (R dict, hips, facing, sit-clip time, sit hips raw height)"""
    if WALKC and i < N_WALK:
        R, hp, f, _ = WALKC.placed(WALK_T[0] + i / FPS * SPEED)
        return R, hp, f, None, None
    ts = T0 + (i - N_WALK) / FPS * SPEED
    Rs, hs, fs, hraw = SITC.placed(min(ts, T_SEAT + 2.4))
    k = i - N_WALK
    if WALKC and k < N_XF:
        a = smooth(0, 1, (k + 1) / (N_XF + 1))
        Rw, hw, fw, _ = WALKC.placed(WALK_T[1] + k / FPS * SPEED)
        R = {n: Rw[n].to_quaternion().slerp(Rs[n].to_quaternion(), a).to_matrix() for n in Rs}
        return R, hw.lerp(hs, a), fw.lerp(fs, a).normalized(), ts, hraw
    return Rs, hs, fs, ts, hraw

def solve(R, hip_p, face, hraw, augment):
    w = 0.0
    if hraw is not None:
        w = smooth(0.12, 0.95, (SITC.h_stand - hraw) / max(1e-6, SITC.h_stand - H_SEATSRC))
    hp = hip_p.copy()
    if augment:
        hp.z -= (hp.z - SEAT_ROOT_Z) * w
    right = face.cross(Vector((0, 0, 1))).normalized()
    lean = Matrix.Rotation((0.38 * math.sin(math.pi * min(1.0, w * 1.05)) + 0.06 * w) if augment else 0.0, 3, right)
    M = {}
    for b in order:
        n = b.name
        base = (M[b.parent.name] @ REL[n]) if b.parent else REL[n].copy()
        if n in R:
            r = R[n]
            if augment and n in UPPER:
                r = lean @ r
            M[n] = Matrix.Translation(hp if n == "root" else base.translation) @ r.to_4x4()
        else:
            q = Quaternion((1, 0, 0, 0))
            if n.startswith("finger") and n in SIT:
                q = Quaternion((1, 0, 0, 0)).slerp(Quaternion(SIT[n]["quat"]), 0.55)
            M[n] = base @ q.to_matrix().to_4x4()
    return M, w

def leg_ik(M, Mfk):
    for s in "LR":
        u1, u2, l1, l2, ft = (f"upperleg01.{s}", f"upperleg02.{s}", f"lowerleg01.{s}", f"lowerleg02.{s}", f"foot.{s}")
        a = bones[u1].length + bones[u2].length
        bl = bones[l1].length + bones[l2].length
        Hp = M[u1].translation
        A = Mfk[ft].translation.copy()
        A.z = max(A.z, T_ANKLE[s].z * 0.9)
        Kfk = Mfk[l1].translation; Hfk = Mfk[u1].translation
        d_vec = A - Hp; d = min(d_vec.length, (a + bl) * 0.999); u = d_vec.normalized()
        pole = (Kfk - Hfk) - u * (Kfk - Hfk).dot(u)
        if pole.length < 1e-5:
            pole = Vector((0, -1, 0)) - u * Vector((0, -1, 0)).dot(u)
        v = pole.normalized()
        ca = max(-1.0, min(1.0, (a * a + d * d - bl * bl) / (2 * a * d)))
        K = Hp + u * (a * ca) + v * (a * math.sqrt(max(0.0, 1 - ca * ca)))
        thigh_fk = (Mfk[l1].translation - Mfk[u1].translation).normalized()
        shin_fk = (Mfk[ft].translation - Mfk[l1].translation).normalized()
        rt = thigh_fk.rotation_difference((K - Hp).normalized()).to_matrix()
        rs = shin_fk.rotation_difference((A - K).normalized()).to_matrix()
        for n in (u1, u2):
            M[n] = Matrix.Translation(M[n].translation) @ (rt @ Mfk[n].to_3x3()).to_4x4()
        M[u2] = Matrix.Translation(M[u1] @ Vector((0, bones[u1].length, 0))) @ M[u2].to_3x3().to_4x4()
        M[l1] = Matrix.Translation(K) @ (rs @ Mfk[l1].to_3x3()).to_4x4()
        M[l2] = Matrix.Translation(M[l1] @ Vector((0, bones[l1].length, 0))) @ (rs @ Mfk[l2].to_3x3()).to_4x4()
        M[ft] = Matrix.Translation(M[l2] @ Vector((0, bones[l2].length, 0))) @ Mfk[ft].to_3x3().to_4x4()
    for b in order:
        if b.parent and b.parent.name.startswith(("foot.", "toe")):
            M[b.name] = M[b.parent.name] @ REL[b.name]
    return M

def basis_from(M):
    out = {}
    for b in order:
        n = b.name
        base = (M[b.parent.name] @ REL[n]) if b.parent else REL[n]
        out[n] = base.inverted() @ M[n]
    return out

# ------------------------------------------------------------------ build frames
n_sit = int((T_SEAT - T0) / SPEED * FPS)
ARM_T0, ARM_T1 = ROLL_T1 - 0.35, ROLL_T1 + 0.75     # hands go to the keys only as the chair reaches the desk
ARM_PFX = ("clavicle", "shoulder01", "upperarm", "lowerarm", "wrist", "finger", "metacarpal")
n_b = int(max(BLEND_T, ROLL_T1, ARM_T1) * FPS) + 1
n_c = int(HOLD_T * FPS)
TOTAL = N_WALK + n_sit + n_b + n_c
SIT_Q = {n: Quaternion(v["quat"]) for n, v in SIT.items()}
SIT_L = {n: Vector(v["loc"]) for n, v in SIT.items()}
sit_pos = (REST["root"] @ (Matrix.Translation(SIT_L["root"]) @ SIT_Q["root"].to_matrix().to_4x4())).translation
frames, roll, prev_q, path = [], [], {}, []
for i in range(TOTAL):
    R, hp, face, ts, hraw = pose_at(i)
    Mfk, _ = solve(R, hp, face, hraw, False)
    M, w = solve(R, hp, face, hraw, True)
    M = leg_ik(M, Mfk)
    B = basis_from(M)
    tb = max(0.0, ((ts or 0) - T_SEAT) / SPEED)
    bl = smooth(0.0, BLEND_T, tb)
    rl = smooth(ROLL_T0, ROLL_T1, tb)
    roll.append(rl)
    fr = {}
    for b in order:
        n = b.name
        l, q, _ = B[n].decompose()
        if bl > 0:
            if n.startswith(ARM_PFX):
                ab = smooth(ARM_T0, ARM_T1, tb)
                q = q.slerp(SIT_Q[n], ab)
                l = l.lerp(SIT_L[n], ab)
                if n in prev_q and prev_q[n].dot(q) < 0:
                    q = -q
                prev_q[n] = q
                fr[n] = (l, q)
                continue
            q = q.slerp(SIT_Q[n], bl)
            if n == "root":
                tgt = sit_pos + Vector((0, PULL * (1 - rl), -DROP))
                pos = M["root"].translation.lerp(tgt, bl)
                l = REST["root"].inverted() @ pos
            else:
                l = l.lerp(SIT_L[n], bl)
        if n in prev_q and prev_q[n].dot(q) < 0:
            q = -q
        prev_q[n] = q
        fr[n] = (l, q)
    frames.append(fr)
    path.append(tuple(round(c, 3) for c in M["root"].translation))
    if i % 24 == 0:
        print("frame", i, "sit t", None if ts is None else round(ts, 2), "w", round(w, 2), "blend", round(bl, 2), "roll", round(rl, 2), "root", path[-1])

# ------------------------------------------------------------------ temporal smoothing (soft motion)
if SIGMA > 0:
    rad = int(math.ceil(3 * SIGMA))
    ker = [math.exp(-0.5 * (k / SIGMA) ** 2) for k in range(-rad, rad + 1)]
    nF = len(frames)
    sm = [dict() for _ in range(nF)]
    for b in order:
        n = b.name
        Ls = [fr[n][0] for fr in frames]; Qs = [fr[n][1] for fr in frames]
        for i in range(nF):
            acc_l = Vector((0, 0, 0)); acc_q = Vector((0, 0, 0, 0)); ws = 0.0
            for k, wk in zip(range(-rad, rad + 1), ker):
                j = min(nF - 1, max(0, i + k))
                q = Qs[j]
                if q.dot(Qs[i]) < 0:
                    q = -q
                acc_l += Ls[j] * wk; acc_q += Vector(q) * wk; ws += wk
            q = Quaternion(acc_q / ws); q.normalize()
            sm[i][n] = (acc_l / ws, q)
    frames = sm

# ------------------------------------------------------------------ keyframe
for c in [SITC] + ([WALKC] if WALKC else []):
    bpy.data.objects.remove(c.arm, do_unlink=True)
for o in HIDDEN:
    o.hide_viewport = False
act = bpy.data.actions.new("walk_sit")
RIG.animation_data_create(); RIG.animation_data.action = act
for pb in RIG.pose.bones:
    pb.rotation_mode = "QUATERNION"
for i, fr in enumerate(frames):
    f = i + 1
    for n, (l, q) in fr.items():
        pb = RIG.pose.bones[n]
        pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
        if n == "root" or l.length > 1e-6:
            pb.location = l; pb.keyframe_insert("location", frame=f, group=n)
scene.frame_start, scene.frame_end = 1, len(frames)
scene.render.fps = FPS
json.dump({"frames": len(frames), "fps": FPS, "pull_m": PULL, "drop": DROP, "roll": roll,
           "walk_frames": N_WALK, "seat_frame": N_WALK + n_sit + 1, "root_path": path},
          open(os.path.join(OUT, "anim_meta.json"), "w"))
shutil.copy(os.path.join(SRC_DIR, "char_meta.json"), os.path.join(OUT, "char_meta.json"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "char.blend"))
print("DONE frames", len(frames))
