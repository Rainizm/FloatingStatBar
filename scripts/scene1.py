"""Scene 1, shots 1A-1N, 24 fps, frames 1-1824. Run on top of Leo_Ruby_Zack.blend."""
import bpy, math, random, importlib, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import charkit
importlib.reload(charkit)
from charkit import *
import town
importlib.reload(town)
from mathutils import Quaternion

scene = bpy.data.scenes["Characters"]
WIN = bpy.data.window_managers[0].windows[0]
WIN.scene = scene
SHOTS = {"1A": (1, 144), "1B": (145, 264), "1C": (265, 408), "1D": (409, 552), "1E": (553, 720), "1F": (721, 864), "1G": (865, 1008),
         "1H": (1009, 1152), "1I": (1153, 1224), "1J": (1225, 1344), "1K": (1345, 1464), "1L": (1465, 1560), "1M": (1561, 1656), "1N": (1657, 1824)}
YAW0 = {"Leo": -17, "Ruby": -6, "Zack": -10, "Vance": -4}
CHIN = {"Leo": 6.25, "Ruby": 6.0, "Zack": 6.4, "Vance": 5.98}
rad = math.radians


# ================================================================ writing animation curves
def bake(idb, idtype, tracks, name):
    """tracks: {(data_path, index): [(frame, value, 'BEZIER'|'LINEAR'|'CONSTANT')]}"""
    if not tracks:
        return
    ad = idb.animation_data or idb.animation_data_create()
    act = ad.action
    if act is None:
        act = bpy.data.actions.new(name)
        ad.action = act
    if not act.slots:
        act.slots.new(idtype, name)
    slot = act.slots[0]
    ad.action_slot = slot
    layer = act.layers[0] if act.layers else act.layers.new("Layer")
    strip = layer.strips[0] if layer.strips else layer.strips.new(type='KEYFRAME')
    cb = strip.channelbag(slot, ensure=True)
    for (path, idx), keys in tracks.items():
        keys = sorted({round(k[0], 2): k for k in keys}.values())
        fc = cb.fcurves.find(path, index=idx) or cb.fcurves.new(path, index=idx)
        n0 = len(fc.keyframe_points)
        fc.keyframe_points.add(len(keys))
        for kp, (f, v, it) in zip(list(fc.keyframe_points)[n0:], keys):
            kp.co = (f, float(v))
            kp.interpolation = it
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()


# ================================================================ townsfolk: recoloured variants sharing the heroes' meshes
def solid(name, color, rough=.8, color2=None):
    m = mat("Ex_" + name, color, rough, color2, 1.2)
    nt = m.node_tree
    for l in [l for l in nt.links if l.from_node.type == 'TEX_COORD']:
        s = l.to_socket
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = "rest_co"
        nt.links.new(a.outputs['Vector'], s)
    return m


def statbar(rig, prefix, body, color, dark, w=None, z=9.25):
    G.parent, G.prefix, G.xf = rig, prefix, Matrix()
    w = w or len(body) * .3 + .75
    N = len(G.col.objects)
    before = set(G.col.objects)
    g = Geo()
    prism(g, rrect(w, .84, .16), -.02, .03, (0, 0, z))
    done("Panel", g, mat("Bar_" + dark, dark, .6, emit=.4), smooth=False)
    frame("Rim", w, .84, .16, (0, -.03, z), .035, mat("BarRim_" + color, color, .5, emit=.9))
    text("Text", body, .52, (0, -.06, z), mat("BarText", "#FFFFFF", .4, emit=.9), extrude=.02, font='bahnschrift.ttf', offset=.01)
    new = [o for o in G.col.objects if o not in before]
    for o in new:
        pin(o, rig, "Sign")
    return new


def pin(o, rig, bone):
    """Attach an object that was built in the rig's space to one bone."""
    o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1, 'REPLACE')
    md = o.modifiers.new("Skeleton", 'ARMATURE')
    md.object = rig
    o.modifiers.move(len(o.modifiers) - 1, 0)


def variant(src, name, swaps, drop=(), bob=False):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    old = bpy.data.objects[src + "_Rig"]
    rig = old.copy()
    rig.name = name + "_Rig"
    col.objects.link(rig)
    for b in rig.pose.bones:
        for c in b.constraints:
            c.target = rig
            if c.type == 'IK':
                c.pole_target = rig
    for d in (rig.animation_data.drivers if rig.animation_data else []):
        for v in d.driver.variables:
            v.targets[0].id = rig
    signs = ("Sign",)
    for o in list(bpy.data.collections[src].objects):
        if o.type != 'MESH' or any(k in o.name for k in drop) or any(vg.name == "Sign" for vg in o.vertex_groups):
            continue
        n = o.copy()
        n.name = o.name.replace(src, name, 1)
        n.animation_data_clear()
        col.objects.link(n)
        n.parent = rig
        for m in n.modifiers:
            if m.type == 'ARMATURE':
                m.object = rig
        for sl in n.material_slots:
            key = sl.material.name[3:]
            if key in swaps:
                new = swaps[key]
                sl.link = 'OBJECT'
                sl.material = new
        if o.name.endswith("_Hair") and bob:            # drop the pigtail clumps, keep the rest
            me = o.data.copy()
            n.data = me
            ids = {vg.index for vg in o.vertex_groups if vg.name.startswith("Pigtail")}
            bm = bmesh.new()
            bm.from_mesh(me)
            dl = bm.verts.layers.deform.active
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if any(i in ids for i in v[dl].keys())], context='VERTS')
            bm.to_mesh(me)
            bm.free()
        if "Mouth" in o.name or "Eye" in o.name or o.name.endswith(("Teeth", "Tongue")):
            n.data = o.data.copy()
    G.col = col
    return rig


# ================================================================ performers
class Actor:
    """Collects poses per shot, then writes them out. All offsets are in character space (facing -Y)."""
    all = {}

    def __init__(s, name, base, yaw0=0):
        s.name, s.rig, s.base = name, bpy.data.objects[name + "_Rig"], base
        s.scale = s.rig.matrix_world.to_scale().x
        s.yaw0, s.chin = yaw0, CHIN[base]
        s.rig.rotation_mode = 'XYZ'
        s.rig.rotation_euler, s.rig.scale = (0, 0, 0), (s.scale,) * 3
        s.bones = {b.name: b for b in s.rig.pose.bones}
        for b in s.rig.pose.bones:
            b.rotation_mode = 'QUATERNION'
        s.L, s.R, s.P = {}, {}, {}       # bone -> [(f, value, interp)]
        s.loc, s.yaw = [], []
        s.shots = []
        s.vis = {}
        s.meshes = [o for o in bpy.data.collections[name].objects if o.type == 'MESH']
        s.special = {}                   # object -> default visibility
        for o in s.meshes:
            if "_MouthO" in o.name or (base == "Leo" and o.name.endswith(("_Hand_L", "_Hand_R"))):
                s.special[o.name] = False
        s.keysh = {}
        Actor.all[name] = s
        s.neutral = {k: (V(l), Quaternion()) for k, l in NEUTRAL[base].items()}
        if base == "Ruby":
            s.neutral["IK_Foot.R"] = (s.neutral["IK_Foot.R"][0], Matrix.Rotation(rad(-13), 3, 'X').to_quaternion())

    # ---- keys
    def pos(s, f, x, y, yaw=None, z=0, it='BEZIER'):
        s.loc.append((f, V((x, y, z)), it))
        if yaw is not None:
            s.yaw.append((f, yaw, it))

    def move(s, bone, f, v, it='BEZIER'):
        n = s.neutral.get(bone, (V((0, 0, 0)),))[0]
        s.L.setdefault(bone, []).append((f, n + V(v), it))

    def turn(s, bone, f, x=0, y=0, z=0, it='BEZIER'):
        q = (Matrix.Rotation(rad(z), 3, 'Z') @ Matrix.Rotation(rad(y), 3, 'Y') @ Matrix.Rotation(rad(x), 3, 'X')).to_quaternion()
        n = s.neutral.get(bone, (0, Quaternion()))[1]
        s.R.setdefault(bone, []).append((f, q @ n, it))

    def reach(s, side, f, target, point=None, on=1.0, it='BEZIER'):
        """Hand to a place in character space; point = direction the fingers face."""
        b = s.bones["IK_Hand." + side].bone
        s.L.setdefault("IK_Hand." + side, []).append((f, V(target) - b.head_local, it))
        q = (b.tail_local - b.head_local).rotation_difference(V(point)) if point else Quaternion()
        s.R.setdefault("IK_Hand." + side, []).append((f, q, it))
        s.prop("IK_Hand." + side, "IK", f, on, it)

    def rest_hand(s, side, f):
        s.L.setdefault("IK_Hand." + side, []).append((f, V((0, 0, 0)), 'BEZIER'))
        s.R.setdefault("IK_Hand." + side, []).append((f, Quaternion(), 'BEZIER'))
        s.prop("IK_Hand." + side, "IK", f, 0.0)

    def prop(s, bone, key, f, v, it='BEZIER'):
        s.P.setdefault((bone, key), []).append((f, v, it))

    def show(s, name, f, on):
        s.vis.setdefault(f"{s.name}_{name}", []).append((f, on))

    # ---- shots
    def enter(s, shot):
        f0, f1 = SHOTS[shot]
        s.shots.append((f0, f1))

    def talk(s, f0, f1, seed=0):
        rnd = random.Random(seed + f0)
        ruby = s.base == "Ruby" and not getattr(s, 'worried', False)
        names = ("MouthEdge", "MouthInner", "Teeth", "Tongue") if ruby else ("MouthO", "MouthOIn", "MouthOTongue")
        if not ruby:
            s.show_open(f0, True)
            s.show_open(f1 + 1, getattr(s, 'worried', False))
        f, opened = f0, False
        while f < f1 - 2:
            v = rnd.uniform(.35, .6) if opened and ruby else rnd.uniform(.55, .95) if opened else rnd.uniform(0, .25)
            if rnd.random() < .08:
                v = .62 if ruby else .97
            for n in names:
                s.keysh.setdefault(n, []).append((f, v, 'BEZIER'))
            f += rnd.choice((2, 3, 3, 4))
            opened = not opened
        for n in names:
            s.keysh.setdefault(n, []).append((f1, .15 if ruby or getattr(s, 'worried', False) else .95, 'BEZIER'))
        # small nods while speaking
        for g in range(f0 + 6, f1 - 6, 15):
            s.turn("Head", g, x=rnd.uniform(-1, 6), y=rnd.uniform(-5, 5), z=s.look + rnd.uniform(-5, 5))
            s.turn("Chest", g + 3, x=rnd.uniform(-2, 3), y=rnd.uniform(-2, 2), z=rnd.uniform(-4, 4))

    look = 0

    def show_open(s, f, on):
        for n in ("MouthO", "MouthOIn", "MouthOTongue"):
            s.show(n, f, on)
        for n in ("Mouth", "MouthEdge", "MouthInner", "Teeth", "Tongue", "Grin", "ToothLines"):
            if bpy.data.objects.get(f"{s.name}_{n}"):
                s.show(n, f, not on)

    def blink(s, f):
        for n in ("Eyes", "EyeShine"):
            s.keysh.setdefault(n, []).extend([(f - 3, 0, 'BEZIER'), (f, 1, 'BEZIER'), (f + 3, 0, 'BEZIER')])

    def walk(s, f0, f1, a, b, cycle=24, arms=16, yaw=None, bounce=.1, lift=.55, lean=0):
        a, b = V((*a, 0)), V((*b, 0))
        d = b - a
        ang = math.degrees(math.atan2(d.x, -d.y)) if yaw is None else yaw
        s.pos(f0, a.x, a.y, ang, it='LINEAR')
        s.pos(f1, b.x, b.y, ang, it='BEZIER')
        S = d.length / s.scale / (f1 - f0) * cycle / 4
        step = max(cycle / 8, 1)
        n = int((f1 - f0) / step)
        for i in range(n + 1):
            f = f0 + i * step
            ph = i / 8
            k = min(1, i / 3, (n - i) / 3) if n > 6 else 1
            for side, off in (("L", 0), ("R", .5)):
                u = (ph + off) % 1
                if u < .5:
                    y, z, r = -S + 4 * S * u, 0, 0
                else:
                    w = (u - .5) * 2
                    y, z, r = S - 2 * S * w, math.sin(pi * w) * lift, 28 * math.sin(pi * min(w * 1.6, 1))
                s.move("IK_Foot." + side, f, (0, y * k, z * k), 'LINEAR')
                s.turn("IK_Foot." + side, f, x=r * k, it='LINEAR')
                sw = math.cos(2 * pi * (ph + off)) * arms * k
                if arms:
                    s.turn("UpperArm." + side, f, x=sw)
            s.move("Hips", f, (0, 0, (-.12 - bounce * math.cos(4 * pi * ph)) * k))
            s.turn("Spine", f, x=lean * k)
            s.turn("Chest", f, z=5 * math.cos(2 * pi * ph) * k)
        return ang

    # ---- output
    def finish(s, cams):
        for f0, f1 in s.shots:                           # every used bone starts and ends each shot with a key
            for b in s.bones:
                if s.bones[b].bone.name.startswith("Pole"):
                    continue
                n = s.neutral.get(b, (V((0, 0, 0)), Quaternion()))
                for tr, d in ((s.L, n[0]), (s.R, n[1])):
                    ks = tr.setdefault(b, [])
                    inside = sorted([k for k in ks if f0 <= k[0] <= f1], key=lambda k: k[0])
                    if not inside:
                        ks.append((f0, d, 'CONSTANT'))
                    else:
                        if inside[0][0] > f0:
                            ks.append((f0, d if inside[0][0] - f0 > 3 else inside[0][1], 'BEZIER'))
                        ks.append((f1 + .5, inside[-1][1], 'CONSTANT'))
            for side in "LR":
                ks = s.P.setdefault(("IK_Hand." + side, "IK"), [])
                inside = sorted([k for k in ks if f0 <= k[0] <= f1], key=lambda k: k[0])
                if not inside:
                    ks.append((f0, 0.0, 'CONSTANT'))
                else:
                    if inside[0][0] > f0:
                        ks.append((f0, 0.0, 'BEZIER'))
                    ks.append((f1 + .5, inside[-1][1], 'CONSTANT'))
            # hold position at the cut
            for tr in (s.loc, s.yaw):
                inside = sorted([k for k in tr if f0 <= k[0] <= f1], key=lambda k: k[0])
                if inside[0][0] > f0:
                    tr.append((f0, inside[0][1], 'CONSTANT'))
                tr.append((f1 + .5, inside[-1][1], 'CONSTANT'))
        # stat bar bobs and always faces the camera of its shot
        s.L["Sign"], sg, s.R["Sign"] = [], s.L.get("Sign", []), []
        for sh, cam in cams.items():
            f0, f1 = SHOTS[sh]
            if (f0, f1) not in s.shots:
                continue
            step = 3 if s.base == "Leo" and s.name == "Leo" else 8
            rnd = random.Random(f0)
            for f in range(f0, f1 + 1, step):
                P = at(s.loc, f)
                yaw = at(s.yaw, f)
                C = cam.at(f)
                want = math.degrees(math.atan2(C.x - P.x, -(C.y - P.y)))
                b = (want - yaw + s.yaw0 + 180) % 360 - 180
                s.R["Sign"].append((f, Matrix.Rotation(rad(b), 3, 'Z').to_quaternion(), 'LINEAR'))
                z = .1 * math.sin(f * 2 * pi / 60 + s.yaw0)
                j = V((0, 0, 0))
                if step == 3:                             # Leo's bar glitches
                    if rnd.random() < .35:
                        j = V((rnd.uniform(-.14, .14), 0, rnd.uniform(-.06, .06)))
                for q0, q1, amp in getattr(s, 'shake', []):
                    if q0 <= f <= q1:
                        j = V((rnd.uniform(-amp, amp), 0, rnd.uniform(-amp, amp)))
                s.L["Sign"].append((f, V((0, 0, z)) + j, 'CONSTANT' if step == 3 else 'BEZIER'))
                if getattr(s, 'shake', None):
                    for q0, q1, amp in s.shake:
                        for g in range(max(f, q0), min(f + step, q1 + 1), 2):
                            s.L["Sign"].append((g, V((rnd.uniform(-amp, amp), 0, z + rnd.uniform(-amp, amp))), 'LINEAR'))
        T = {}
        for b, ks in s.L.items():
            Bi = s.bones[b].bone.matrix_local.to_3x3().inverted()
            for f, v, it in ks:
                v = Bi @ v
                for i in range(3):
                    T.setdefault((f'pose.bones["{b}"].location', i), []).append((f, v[i], it))
        for b, ks in s.R.items():
            B = s.bones[b].bone.matrix_local.to_3x3()
            Bi, prev = B.inverted(), None
            for f, q, it in sorted({round(k[0], 2): k for k in ks}.values(), key=lambda k: k[0]):
                q = (Bi @ q.to_matrix() @ B).to_quaternion()
                if prev and q.dot(prev) < 0:
                    q.negate()
                prev = q
                for i in range(4):
                    T.setdefault((f'pose.bones["{b}"].rotation_quaternion', i), []).append((f, q[i], it))
        for (b, k), ks in s.P.items():
            T[(f'pose.bones["{b}"]["{k}"]', 0)] = ks
        for i in range(3):
            T[("location", i)] = [(f, v[i], it) for f, v, it in s.loc]
        T[("rotation_euler", 2)] = [(f, rad(v), it) for f, v, it in s.yaw]
        bake(s.rig, 'OBJECT', T, s.name)
        # visibility
        for o in s.meshes:
            base = s.special.get(o.name, True)
            ev = sorted(s.vis.get(o.name, []), key=lambda e: e[0])
            keys = [(0, 1, 'CONSTANT')]
            for f0, f1 in s.shots:
                st = [base] + [on for f, on in ev if f0 <= f <= f0]
                keys.append((f0, 0 if st[-1] else 1, 'CONSTANT'))
                keys += [(f, 0 if on else 1, 'CONSTANT') for f, on in ev if f0 < f <= f1]
            for f0, f1 in s.shots:
                if not any(a == f1 + 1 for a, _ in s.shots):
                    keys.append((f1 + 1, 1, 'CONSTANT'))
            if o.animation_data:
                for d in list(o.animation_data.drivers):
                    o.animation_data.drivers.remove(d)
            bake(o, 'OBJECT', {("hide_render", 0): keys, ("hide_viewport", 0): keys}, o.name + "_vis")
        for n, ks in s.keysh.items():
            o = bpy.data.objects.get(f"{s.name}_{n}")
            if o is None:
                continue
            ref = s.chin + (.97 if n.startswith("Eye") else .56 if n in ("MouthEdge", "MouthInner", "Teeth", "Tongue") else .47)
            shape(o, ref)
            bake(o.data.shape_keys, 'KEY', {('key_blocks["Shut"].value', 0): ks}, o.name + "_shut")


def shape(o, ref):
    if o.data.shape_keys:
        return
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Shut")
    zr = ref - o.location.z
    for p in k.data:
        p.co.z = zr + (p.co.z - zr) * .1
    k.value = 0


def at(keys, f):
    """Sample a loc or yaw track (keys sorted on demand)."""
    ks = sorted(keys, key=lambda k: k[0])
    prev = ks[0]
    for k in ks:
        if k[0] > f:
            if prev[0] > f or prev[2] == 'CONSTANT':
                return prev[1]
            u = (f - prev[0]) / (k[0] - prev[0])
            if prev[2] == 'BEZIER':
                u = u * u * (3 - 2 * u)
            return prev[1] + (k[1] - prev[1]) * u
        prev = k
    return prev[1]


NEUTRAL = {
    "Leo": {"Hips": (0, 0, -.04)},
    "Vance": {"Hips": (0, 0, -.04)},
    "Ruby": {"IK_Foot.R": (.16, -.36, -.06), "Hips": (0, 0, -.04)},
    "Zack": {"IK_Foot.R": (.02, -.44, -.6), "IK_Foot.L": (-.05, 0, 0), "Hips": (0, -.1, -.06)},
}


# ================================================================ cameras
class Cam:
    def __init__(s, shot, lens, keys, shake=0, lens_keys=None, focus=None, fstop=1.2):
        """keys: (frame offset, location, look-at, interpolation)"""
        f0, f1 = SHOTS[shot]
        s.f0, s.keys = f0, keys
        c = bpy.data.cameras.new("Cam_" + shot)
        s.ob = bpy.data.objects.new("Cam_" + shot, c)
        s.aim = bpy.data.objects.new("Aim_" + shot, None)
        s.aim.empty_display_size = .5
        CAMS.objects.link(s.ob)
        CAMS.objects.link(s.aim)
        c.lens, c.clip_start, c.clip_end = lens, .2, 700
        t = s.ob.constraints.new('TRACK_TO')
        t.target, t.track_axis, t.up_axis = s.aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
        for o, k in ((s.ob, 1), (s.aim, 2)):
            o.location = keys[0][k]
            bake(o, 'OBJECT', {("location", i): [(f0 + q[0], q[k][i], q[3] if len(q) > 3 else 'BEZIER') for q in keys] for i in range(3)}, o.name)
        T = {}
        if lens_keys:
            T[("lens", 0)] = [(f0 + a, b, 'BEZIER') for a, b in lens_keys]
        if shake:
            rnd = random.Random(f0)
            sk = shake if isinstance(shake, list) else [(0, f1 - f0, shake, 6)]
            for a, b, amp, st in sk:
                for i in range(2):
                    T.setdefault(("shift_x" if i == 0 else "shift_y", 0), []).extend((f0 + g, rnd.uniform(-amp, amp), 'BEZIER') for g in range(a, b + 1, st))
        bake(c, 'CAMERA', T, "Cam_" + shot + "_lens")
        if focus:
            c.dof.use_dof = True
            c.dof.focus_object = focus
            c.dof.aperture_fstop = fstop
        m = scene.timeline_markers.new(shot, frame=f0)
        m.camera = s.ob

    def at(s, f):
        return at([(s.f0 + q[0], V(q[1]), q[3] if len(q) > 3 else 'BEZIER') for q in s.keys], f)


# ================================================================ build
scene.timeline_markers.clear()
for c in [c for c in bpy.data.collections if c.name == "Stage"]:
    for o in list(c.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
clock = town.build_town(scene)
CAMS = bpy.data.collections.new("Cameras")
FX = bpy.data.collections.new("Effects")
LIGHTS = bpy.data.collections.new("Lights")
for c in (CAMS, FX, LIGHTS):
    scene.collection.children.link(c)

# ---- townsfolk
S = solid
variant("Vance", "SuitMan", {"Suit": S("SuitBlue", "#3C5578", .7), "SuitLapel": S("SuitBlueL", "#456187", .7), "Tie": S("TieRed", "#A8323A", .5), "HairBlack": S("HairChestnut", "#6B4227", .45),
                             "BrowBlack": S("BrowChestnut", "#4A2C1A", .6)}, drop=("Badge", "FaceLines"))
statbar(bpy.data.objects["SuitMan_Rig"], "SuitMan_Bar", "POWER: Level 42", "#4FA8FF", "#0D3568")
variant("Ruby", "Woman", {"RubyHoodie": S("KnitCoral", "#E58A72"), "RubyRib": S("KnitCoralD", "#CF7460"), "RubyHood": S("KnitCoral", "#E58A72"), "DenimLight": S("Linen", "#EFE4CF"),
                          "DenimCuff": S("LinenD", "#E0D2B8"), "HairDark": S("HairBlonde", "#E8BE62", .42, "#F3D387"), "RubyShoe": S("ShoeTan", "#B98A5E", .6), "RubyTongue": S("ShoeTan", "#B98A5E", .6)},
        drop=("Ticket", "HairTies", "Blush"), bob=True)
statbar(bpy.data.objects["Woman_Rig"], "Woman_Bar", "LUCK: 12%", "#C9A24A", "#4A3A1C")
variant("Zack", "Runner", {"ZackTee": S("TeeOrange", "#F08A35"), "HairEspresso": S("HairGinger", "#A6502A", .45), "BrowEspresso": S("BrowGinger", "#6E3218", .6), "DenimBlue": S("TrackGrey", "#4A5058"),
                           "ZackShoe": S("ShoeRed", "#C03A36", .6)}, drop=("Board", "SkaterPrint", "DenimWear", "Seams"))
statbar(bpy.data.objects["Runner_Rig"], "Runner_Bar", "STAMINA: 94%", "#FF9A3C", "#6A3208", z=9.5)
variant("Ruby", "Charm", {"RubyHoodie": S("KnitPlum", "#7E5AA8"), "RubyRib": S("KnitPlumD", "#6A4893"), "RubyHood": S("KnitPlum", "#7E5AA8"), "HairDark": S("HairInk", "#231C22", .35),
                          "RubyShoe": S("ShoeCream", "#EFE6DA", .6), "RubyTongue": S("ShoeCream", "#EFE6DA", .6), "DenimLight": S("Charcoal", "#3B3F47"), "DenimCuff": S("CharcoalL", "#4A4F58")},
        drop=("Ticket", "HairTies"), bob=True)
statbar(bpy.data.objects["Charm_Rig"], "Charm_Bar", "CHARISMA: 77%", "#FF7CC4", "#6B1D4C")

# ---- groceries for the woman
wr = bpy.data.objects["Woman_Rig"]
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Woman"], wr, "Woman_", Matrix()
bag = Geo()
loft(None, [(0, -1.35, 3.5, .62, .42, 6), (0, -1.35, 4.4, .64, .44, 6), (0, -1.35, 4.95, .66, .46, 6)], None, into=bag, flat=True, cap=.03, m=3)
pin(done("GroceryBag", bag, solid("Paper", "#C89B66", .9, "#B98A55")), wr, "Chest")
g = Geo()
tube(None, [(.25, -1.3, 4.7), (.42, -1.3, 5.9)], .13, into=g, seg=14)
tube(None, [(.05, -1.2, 4.7), (.12, -1.2, 5.7)], .12, into=g, seg=14)
pin(done("Baguette", g, solid("Baguette", "#D9A55B", .7, "#C08843")), wr, "Chest")
g = Geo()
for i in range(9):
    town.blob(g, (-.3 + .1 * (i % 3), -1.35 + .1 * (i // 3 - 1), 5.05 + .08 * (i % 2)), .2, i, .9, .35)
pin(done("Greens", g, solid("Greens", "#6FA84A", .8, "#8CC45F")), wr, "Chest")
g = Geo()
splat = hit(charkit.bvh([wr.matrix_world.inverted() @ bpy.data.objects["Woman_Sleeve_L"].matrix_world @ v.co for v in bpy.data.objects["Woman_Sleeve_L"].data.vertices],
                        [tuple(p.vertices) for p in bpy.data.objects["Woman_Sleeve_L"].data.polygons]), 1.15, -.08, 'top')[0]
for i in range(8):
    a = i * pi / 4
    town.blob(g, splat + V((math.cos(a) * .13, math.sin(a) * .13, -.03)), .1 + .03 * (i % 3), i, .5)
town.blob(g, splat, .2, 3, .5)
pin(done("Splat", g, solid("Splat", "#F6F6EE", .3)), wr, "UpperArm.L")

A = {n: Actor(n, b, YAW0.get(n, 0)) for n, b in (("Leo", "Leo"), ("Ruby", "Ruby"), ("Zack", "Zack"), ("SuitMan", "Vance"), ("Woman", "Ruby"), ("Runner", "Zack"), ("Charm", "Ruby"))}
leo, ruby, zack, suit, woman, runner, charm = (A[n] for n in ("Leo", "Ruby", "Zack", "SuitMan", "Woman", "Runner", "Charm"))
woman.special["Woman_Splat"] = False
for o in bpy.data.collections["Vance"].objects:          # the Mayor is not in this scene
    o.hide_render = o.hide_viewport = True

# ================================================================ extra bars for the drop (1L onwards)
rr = ruby.rig
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Ruby"], rr, "Ruby_Drop", Matrix()
z = 9.35
old_sign = [o for o in bpy.data.collections["Ruby"].objects if o.type == 'MESH' and any(v.name == "Sign" for v in o.vertex_groups)]
tilt = Matrix.Rotation(rad(6), 4, 'Z')                   # same facing as the bar it replaces
newbar = []
def drop(o):
    o.matrix_basis = tilt @ o.matrix_basis
    pin(o, rr, "Sign")
    ruby.meshes.append(o)
    ruby.special[o.name] = False
    newbar.append(o)
    return o
g = Geo()
prism(g, rrect(4.4, 1.08, .2), -.03, .06, (0, 0, z))
drop(done("Plate", g, mat("DropPlate", "#8E0E17", .5, emit=.55), smooth=False))
drop_flash = done("Flash", g, mat("DropFlash", "#FF4A4A", .5, emit=.9), smooth=False)
drop_flash.data.transform(Matrix.Translation((0, -.004, 0)))
drop(drop_flash)
frame("Rim", 4.4, 1.08, .2, (0, -.03, z), .055, mat("DropRim", "#FF3A3F", .4, emit=1))
drop(G.col.objects["Ruby_DropRim"])
g = Geo()
prism(g, rrect(5.0, .68, .14), -.02, .04, (0, 0, z + .96))
drop(done("WarnPlate", g, mat("DropWarnPlate", "#1E0306", .6, emit=.3), smooth=False))
frame("WarnRim", 5.0, .68, .14, (0, -.03, z + .96), .03, mat("DropRim", "#FF3A3F", .4, emit=1))
drop(G.col.objects["Ruby_DropWarnRim"])
drop(text("Warn", "DROPPING!  98% \u2192 72%", .46, (0, -.07, z + .96), mat("DropWarn", "#FFE3DC", .4, emit=1), extrude=.02, offset=.008))
numbers = {}
for v in range(98, 71, -1):
    numbers[v] = drop(text(f"N{v}", f"LUCK: {v}%", .72, (0, -.09, z), mat("DropText", "#FFF0EC", .4, emit=.95), extrude=.03, offset=.006, bevel=.004))


def ruby_bar(f, state):
    """state: 'gold', or the red number to show."""
    for o in old_sign:
        ruby.show(o.name[5:], f, state == 'gold')
    for o in newbar:
        n = o.name[5:]
        if n.startswith("DropN"):
            ruby.show(n, f, state != 'gold' and n == f"DropN{state}")
        elif n != "DropFlash":
            ruby.show(n, f, state != 'gold')


# ================================================================ SHOTS
F = lambda s, k=0: SHOTS[s][0] + k
cam = {}
LP, RP = (0, -16), (4.9, -16.4)                          # where Leo and Ruby stand and talk

# 1A  crane down over the square
cam["1A"] = Cam("1A", 24, [(0, (15, -43, 31), (0, 14, 6)), (143, (7, -31, 9.5), (0, 0, 5.5))])
for a in (suit, woman, runner, charm):
    a.enter("1A")
suit.walk(F("1A"), F("1A", 143), (-16, 4), (-14, -15), arms=0)
woman.walk(F("1A"), F("1A", 143), (18, -20), (7, -10), arms=0)
runner.walk(F("1A"), F("1A", 143), (24, 14), (-12, 13), cycle=16, arms=30, lean=8, lift=.8)
charm.walk(F("1A"), F("1A", 143), (-2, -22), (13, -8), arms=14)

# 1B  tracking past the bakery
cam["1B"] = Cam("1B", 35, [(0, (-14, -11, 3.2), (-26, -21, 6.2), 'LINEAR'), (119, (-14, 6, 3.2), (-26, -4, 6.2), 'LINEAR')], focus=suit.rig, fstop=.9)
suit.enter("1B"), charm.enter("1B")
suit.walk(F("1B"), F("1B", 119), (-26, -21.5), (-26, -4.5), arms=0, bounce=.13)
suit.turn("Head", F("1B"), x=-3, z=-14)
suit.turn("Head", F("1B", 60), x=-5, z=-24)
suit.turn("Head", F("1B", 100), x=-3, z=-16)
charm.walk(F("1B"), F("1B", 119), (-30.5, 6), (-30.5, -16), arms=14)

# 1C  the unlucky woman
cam["1C"] = Cam("1C", 50, [(0, (11, -32.5, 6.6), (19.2, -14, 7.3)), (143, (11.4, -32, 6.8), (19, -14.5, 7.2))], shake=.004, focus=woman.rig, fstop=.7)
woman.enter("1C"), runner.enter("1C")
runner.walk(F("1C"), F("1C", 143), (31, 8), (31, -24), cycle=16, arms=30, lean=8, lift=.8)
woman.walk(F("1C"), F("1C", 66), (21.5, -5.5), (19, -14.5), arms=0)
for q in ("1A", "1C"):
    for side, k in (("L", 1), ("R", -1)):
        for f in SHOTS[q]:
            woman.reach(side, f, (k * 1.0, -1.15, 3.75), (-k * .35, -.75, .55))
woman.look = -5
woman.pos(F("1C", 80), 19, -14.5, -22)
hit_f = F("1C", 66)
woman.show("Splat", hit_f, True)
woman.move("Hips", hit_f + 3, (0, 0, -.22)), woman.move("Hips", hit_f + 10, (0, 0, 0))
woman.turn("Head", hit_f, x=0), woman.turn("Head", hit_f + 4, x=10, z=8), woman.turn("Head", hit_f + 16, x=12, z=38), woman.turn("Head", hit_f + 26, x=12, z=36)
woman.worried = True
woman.show_open(hit_f, True)
woman.keysh.update({n: [(F("1C"), .9, 'BEZIER'), (hit_f, .1, 'BEZIER'), (hit_f + 8, .5, 'BEZIER')] for n in ("MouthO", "MouthOIn", "MouthOTongue")})
woman.turn("Chest", hit_f + 30, x=-3), woman.turn("Chest", hit_f + 42, x=9), woman.turn("Head", hit_f + 32, x=-8), woman.turn("Head", hit_f + 44, x=18, z=-4)
woman.talk(F("1C", 112), F("1C", 132))

# 1D  sneakers to cap
cam["1D"] = Cam("1D", 50, [(0, (1.6, -23.5, 1.3), (0, -10.5, .9)), (52, (1.6, -29, 1.7), (0, -15.6, 1.2)), (96, (1.5, -33, 4.2), (0, -16, 7.6)), (143, (1.4, -32.4, 4.6), (0, -16, 7.7))], focus=leo.rig, fstop=.7)
leo.enter("1D")
leo.walk(F("1D"), F("1D", 62), (-.6, -8.6), LP, arms=0)
f = F("1D", 84)
leo.show("Hand_R", f + 6, True)
leo.rest_hand("R", f)
leo.reach("R", f + 9, (-1.9, -1.0, 4.6), (-.2, -.3, 1))
leo.reach("R", f + 20, (-1.15, -.95, 7.3), (.35, .15, 1))
leo.reach("R", f + 34, (-1.12, -1.0, 7.02), (.35, .1, 1))
leo.reach("R", F("1D", 143), (-1.12, -1.0, 7.02), (.35, .1, 1))
leo.turn("Head", f), leo.turn("Head", f + 20, x=2), leo.turn("Head", f + 34, x=17), leo.turn("Head", F("1D", 143), x=13, z=6)

# 1E  Ruby arrives
def dialogue_ruby(a, f0, f1, up=.0):                     # waves the coupon while talking
    for i, g in enumerate(range(f0, f1, 9)):
        a.turn("LowerArm.L", g, y=(14 if i % 2 else -14))
        a.turn("UpperArm.L", g, x=-6 if i % 2 else 4, y=-up)
        a.turn("Pigtail1.L", g + 2, y=(-7 if i % 2 else 7)), a.turn("Pigtail1.R", g + 2, y=(-7 if i % 2 else 7))
cam["1E"] = Cam("1E", 35, [(0, (2.2, -37.5, 6.4), (2.5, -16, 6.0)), (167, (2.1, -33.5, 6.5), (2.5, -16, 6.4))], focus=leo.rig, fstop=.9)
leo.enter("1E"), ruby.enter("1E"), charm.enter("1E")
charm.walk(F("1E"), F("1E", 167), (-15, 7), (-14, -4), arms=14)
leo.pos(F("1E"), *LP, 8), leo.pos(F("1E", 24), *LP, 8), leo.pos(F("1E", 42), *LP, 30)
leo.turn("Head", F("1E"), x=12), leo.turn("Head", F("1E", 22), x=8), leo.turn("Head", F("1E", 34), x=0, z=22), leo.turn("Head", F("1E", 90), x=2, z=20, y=5), leo.turn("Head", F("1E", 150), x=5, z=24)
ruby.walk(F("1E"), F("1E", 40), (19, -14.5), RP, cycle=14, arms=0, lean=12, lift=.9, bounce=.2)
ruby.pos(F("1E", 52), *RP, -38)
ruby.look = -14
dialogue_ruby(ruby, F("1E", 6), F("1E", 160))
for k in (48, 60, 72):
    ruby.move("Hips", F("1E", k), (0, 0, -.18)), ruby.move("Hips", F("1E", k + 6), (0, 0, .06))
ruby.talk(F("1E", 36), F("1E", 162))

# 1F  over Ruby's shoulder onto Leo
cam["1F"] = Cam("1F", 50, [(0, (13, -24.5, 7.5), (1.0, -15.7, 7.7)), (143, (12.4, -24.1, 7.5), (1.0, -15.7, 7.7))], focus=leo.rig, fstop=.6)
leo.enter("1F"), ruby.enter("1F")
leo.pos(F("1F"), *LP, 48)
ruby.pos(F("1F"), 5.3, -14.9, -72)
leo.look = 6
leo.turn("Chest", F("1F"), z=0)
leo.turn("Head", F("1F"), x=4), leo.turn("Head", F("1F", 12), x=10, y=6)
leo.talk(F("1F", 16), F("1F", 104))
leo.turn("Head", F("1F", 112), x=13, z=-14), leo.turn("Head", F("1F", 143), x=12, z=-10)
ruby.turn("Head", F("1F"), z=-4), ruby.turn("Head", F("1F", 70), y=6, z=-4), ruby.turn("Head", F("1F", 143), y=-3, z=-4)

# 1G  over Leo's shoulder onto Ruby
cam["1G"] = Cam("1G", 50, [(0, (-10, -25, 7.6), (2.6, -16, 7.3)), (143, (-9.4, -24.6, 7.6), (2.6, -16, 7.3))], focus=ruby.rig, fstop=.6)
leo.enter("1G"), ruby.enter("1G")
leo.pos(F("1G"), -1.6, -14.7, 78)
ruby.pos(F("1G"), 3.7, -16.4, -50)
ruby.look = -6
ruby.turn("Head", F("1G"), z=-6)
dialogue_ruby(ruby, F("1G", 30), F("1G", 132))
ruby.talk(F("1G", 6), F("1G", 134))
ruby.turn("UpperArm.R", F("1G", 4)), ruby.turn("UpperArm.R", F("1G", 14), x=-42, z=-12), ruby.turn("UpperArm.R", F("1G", 20), x=-52, z=-20), ruby.turn("UpperArm.R", F("1G", 26), x=-42), ruby.turn("UpperArm.R", F("1G", 44))
leo.turn("Chest", F("1G", 18)), leo.turn("Chest", F("1G", 22), y=-6), leo.turn("Chest", F("1G", 32))
leo.turn("Head", F("1G"), x=8), leo.turn("Head", F("1G", 80), x=2, y=5), leo.turn("Head", F("1G", 143), x=4)

# 1H  Zack skates through
cam["1H"] = Cam("1H", 28, [(0, (0, -30, 5.4), (-24, -9, 5.6)), (18, (0, -30, 5.4), (-21, -9, 5.8), 'BEZIER'), (62, (0, -30, 5.4), (-7.5, -9, 7.4), 'BEZIER'), (116, (0, -30, 5.4), (12, -9, 5.8)), (143, (0, -30, 5.4), (18, -9, 5.8))],
                 shake=.004, focus=zack.rig, fstop=2)
zack.enter("1H"), leo.enter("1H"), ruby.enter("1H")
leo.pos(F("1H"), 6.6, -6.4, 4), ruby.pos(F("1H"), 10.8, -6.6, -4)
for a in (leo, ruby):
    a.turn("Head", F("1H"), z=-46), a.turn("Head", F("1H", 88), z=-40), a.turn("Head", F("1H", 106), z=10), a.turn("Head", F("1H", 124), z=42)
x0, x1 = -34.5, 23.5
for k in range(0, 144, 4):
    x = x0 + (x1 - x0) * k / 143
    u = (k - 46) / 34                                    # kickflip over the bench
    h = 4 * u * (1 - u) * 3.5 if 0 <= u <= 1 else 0
    fq = F("1H", k)
    zack.loc.append((fq, V((x, -9.2, h)), 'LINEAR'))
    q = Matrix.Rotation(rad(-360 * min(max((k - 52) / 20, 0), 1)), 3, V((math.cos(rad(17)), math.sin(rad(17)), 0)))
    if 48 <= k <= 80:
        zack.R.setdefault("Skateboard", []).append((fq, q.to_quaternion(), 'LINEAR'))
        zack.L.setdefault("Skateboard", []).append((fq, V((0, 0, -.35 if 52 <= k <= 72 else 0)), 'LINEAR'))
zack.yaw.append((F("1H"), -17, 'BEZIER'))
for k, hip, tuck in ((0, -.55, 0), (30, -.6, 0), (42, -1.0, 0), (48, -.2, .1), (62, -.35, .75), (74, -.2, .15), (80, -1.05, 0), (92, -.5, 0), (143, -.55, 0)):
    fq = F("1H", k)
    zack.L.setdefault("Hips", []).append((fq, V((-.5, .15, hip)), 'BEZIER'))
    zack.L.setdefault("IK_Foot.R", []).append((fq, V((0, 0, tuck)), 'BEZIER'))
    zack.L.setdefault("IK_Foot.L", []).append((fq, V((-.72, 1.0, .6 + tuck)), 'BEZIER'))
    out = 30 if 42 < k < 80 else 14
    zack.turn("UpperArm.L", fq, y=-out - 18), zack.turn("UpperArm.R", fq, y=out + 22)
    zack.turn("Spine", fq, x=14 if hip < -.4 else 4)
    zack.turn("Chest", fq, y=6 if k in (62, 74) else 0)
zack.turn("Head", F("1H"), z=30), zack.turn("Head", F("1H", 60), z=6), zack.turn("Head", F("1H", 98), z=-6)
zack.look = -38
zack.talk(F("1H", 108), F("1H", 140))

# 1I  reactions, then the chime
cam["1I"] = Cam("1I", 35, [(0, (2.1, -33.8, 6.4), (2.5, -16, 6.3)), (71, (2.1, -33.2, 6.4), (2.5, -16, 6.4))], shake=[(40, 71, .008, 3)], focus=leo.rig, fstop=.9)
leo.enter("1I"), ruby.enter("1I")
leo.pos(F("1I"), *LP, 26), ruby.pos(F("1I"), *RP, -30)
ruby.look = -18
ruby.talk(F("1I", 2), F("1I", 38))
ruby.turn("UpperArm.L", F("1I", 2)), ruby.turn("UpperArm.L", F("1I", 20), y=-16)
leo.turn("Head", F("1I"), z=46, x=6), leo.turn("Head", F("1I", 16), z=22, x=3), leo.turn("Head", F("1I", 38), z=20)
for a, t in ((leo, 40), (ruby, 42)):                     # flinch, look up and round to the tower
    a.move("Hips", F("1I", t), (0, 0, 0)), a.move("Hips", F("1I", t + 4), (0, 0, -.25)), a.move("Hips", F("1I", t + 11), (0, 0, 0))
    a.turn("Head", F("1I", t + 6), x=-12, z=30 if a is leo else -28), a.turn("Head", F("1I", t + 20), x=-24, z=58 if a is leo else -58), a.turn("Head", F("1I", 71), x=-24, z=60 if a is leo else -60)
    a.turn("Chest", F("1I", t + 2)), a.turn("Chest", F("1I", t + 20), z=22 if a is leo else -22)
ruby.worried = True

# 1J  snap tilt to the clock, sky turns
cam["1J"] = Cam("1J", 24, [(0, (5.5, 11, 1.6), (0, 45, 5)), (8, (5.5, 11, 1.6), (0, 45, 5.5)), (20, (5.5, 11, 1.6), (0, 47, 37)), (26, (5.5, 11, 1.6), (0, 47, 34.6)), (119, (4.6, 14, 1.6), (0, 47, 35))], shake=[(20, 119, .006, 3)])
for e, turns, start in ((clock[0], 2.2, 270), (clock[1], 26, 0)):    # 9:00, then backwards and faster
    ks = [(1, rad(start), 'LINEAR'), (F("1J", 22), rad(start), 'BEZIER')]
    for k in range(23, 600, 3):
        u = min((k - 22) / 70, 1)
        ks.append((F("1J", k), rad(start) - 2 * pi * turns * ((k - 22) / 97) * (.25 + .75 * u), 'LINEAR'))
    bake(e, 'OBJECT', {("rotation_euler", 1): ks}, e.name)

# 1K  Zack stops
cam["1K"] = Cam("1K", 35, [(0, (8.6, -31.5, 5.6), (8.4, -14, 6.3)), (119, (8.5, -30.6, 5.7), (8.4, -14, 6.4))], shake=.009, focus=zack.rig, fstop=.9)
zack.enter("1K")
zack.pos(F("1K"), 2.5, -14, -30, it='BEZIER'), zack.pos(F("1K", 20), 8.4, -14, -14), zack.pos(F("1K", 34), 8.4, -14, -4)
for k, hip, back in ((0, -.6, 14), (12, -.75, -8), (24, -.3, 6), (36, 0, 0)):
    zack.L.setdefault("Hips", []).append((F("1K", k), V((-.1, 0, hip)), 'BEZIER')), zack.turn("Spine", F("1K", k), x=back)
for b in ("IK_Foot.R", "IK_Foot.L"):                      # one foot stays on the board
    zack.L.setdefault(b, []).append((F("1K"), V((0, 0, 0)), 'CONSTANT'))
zack.turn("UpperArm.L", F("1K"), y=-40), zack.turn("UpperArm.L", F("1K", 30)), zack.turn("UpperArm.R", F("1K"), y=40), zack.turn("UpperArm.R", F("1K", 30))
zack.look = 14
zack.turn("Head", F("1K"), z=0), zack.turn("Head", F("1K", 26), x=-14, z=18)
zack.talk(F("1K", 26), F("1K", 108))
zack.reach("R", F("1K", 60), (-1.7, -.9, 4.4), (-.3, -.5, .8), on=0), zack.reach("R", F("1K", 72), (-1.9, -1.2, 6.2), (-.1, .1, 1)), zack.reach("R", F("1K", 104), (-1.9, -1.1, 6.3), (-.1, .1, 1))

# 1L  crash zoom on Ruby
cam["1L"] = Cam("1L", 45, [(0, (5.4, -39, 6.8), (4.9, -16.4, 6.6)), (14, (5.4, -39, 6.8), (4.9, -16.4, 6.6)), (30, (5.2, -39.5, 7.2), (4.9, -16.4, 7.65)), (95, (5.2, -38, 7.2), (4.9, -16.4, 7.7))],
                 lens_keys=[(0, 45), (14, 45), (30, 85), (95, 88)], shake=[(16, 95, .005, 2)], focus=ruby.rig, fstop=.7)
ruby.enter("1L")
ruby.pos(F("1L"), *RP, 4)
ruby.show_open(F("1L"), True)
for n in ("MouthO", "MouthOIn", "MouthOTongue"):
    ruby.keysh.setdefault(n, []).extend([(F("1L"), .8, 'BEZIER'), (F("1L", 14), .8, 'BEZIER'), (F("1L", 22), 0, 'BEZIER'), (F("1L", 60), .35, 'BEZIER'), (F("1L", 95), .1, 'BEZIER')])
ruby_bar(F("1L"), 'gold')
ruby.shake = [(F("1L", 8), F("1L", 90), .09), (F("1M"), F("1M", 40), .05)]
seq = list(range(98, 71, -1))
for i, v in enumerate(seq):
    ruby_bar(F("1L", 16 + round(i * 2.55)), v)
for k in range(16, 95, 8):
    ruby.show("DropFlash", F("1L", k), True), ruby.show("DropFlash", F("1L", k + 3), False)
ruby.turn("Head", F("1L"), z=-4), ruby.turn("Head", F("1L", 16), x=-4), ruby.turn("Head", F("1L", 26), x=-13), ruby.turn("Head", F("1L", 60), x=-10, y=4), ruby.turn("Head", F("1L", 95), x=-6, z=-8)
ruby.move("Hips", F("1L", 14), (0, 0, 0)), ruby.move("Hips", F("1L", 19), (0, 0, -.2)), ruby.move("Hips", F("1L", 30), (0, 0, 0))

# 1M  Ruby points at Leo
cam["1M"] = Cam("1M", 50, [(0, (4.2, -33, 6.6), (4.2, -16.5, 7.4)), (44, (4.0, -33, 6.6), (4.0, -16.5, 7.4)), (62, (1.6, -33, 6.5), (.2, -16, 7.6)), (95, (1.4, -32.4, 6.5), (.1, -16, 7.7))], shake=.006, focus=ruby.rig, fstop=1.4)
ruby.enter("1M"), leo.enter("1M")
ruby.pos(F("1M"), *RP, -18)
ruby_bar(F("1M"), 72)
ruby.show_open(F("1M"), True)
ruby.look = -30
ruby.turn("Head", F("1M"), x=-6, z=-8), ruby.turn("Head", F("1M", 8), x=-8, z=-32)
ruby.rest_hand("R", F("1M")), ruby.reach("R", F("1M", 9), (-2.6, -1.3, 6.4), (-1, -.2, .55))
for k in range(14, 90, 8):
    ruby.reach("R", F("1M", k), (-2.55 - .18 * (k // 8 % 2), -1.3, 6.4 + .12 * (k // 8 % 2)), (-1, -.2, .55))
ruby.talk(F("1M", 6), F("1M", 48))
leo.worried = True
leo.pos(F("1M"), *LP, 20)
leo.turn("Head", F("1M"), z=20), leo.turn("Head", F("1M", 52), z=22), leo.turn("Head", F("1M", 66), x=-20, z=4), leo.turn("Head", F("1M", 95), x=-24, z=0)
leo.show_open(F("1M"), True)
for n in ("MouthO", "MouthOIn", "MouthOTongue"):
    leo.keysh.setdefault(n, []).extend([(F("1M"), .75, 'BEZIER'), (F("1M", 58), .8, 'BEZIER'), (F("1M", 68), .15, 'BEZIER'), (F("1M", 95), .3, 'BEZIER')])

# 1N  lightning
cam["1N"] = Cam("1N", 24, [(0, (4.2, -25.5, 1.6), (0, -15, 6.6)), (90, (-3.5, -31, 2.0), (0, -12, 7.2)), (167, (-9.5, -35.5, 2.8), (.6, -9, 7.2))], shake=[(0, 167, .007, 3)])
leo.enter("1N"), ruby.enter("1N"), zack.enter("1N"), runner.enter("1N"), charm.enter("1N")
leo.pos(F("1N"), *LP, 6)
leo.show("Hand_R", F("1N"), True), leo.show("Hand_L", F("1N"), True)
leo.show_open(F("1N"), True)
leo.look = -4
for k, lift in ((0, 0), (14, .5), (60, .9), (120, .7), (167, 1.0)):
    for side, q in (("L", 1), ("R", -1)):
        leo.reach(side, F("1N", k), (q * (2.45 + .1 * lift), -.95, 4.2 + lift), (q * .7, -.5, .45))
leo.turn("Head", F("1N"), x=-18), leo.turn("Head", F("1N", 24), x=-14)
leo.talk(F("1N", 26), F("1N", 78))
leo.turn("Head", F("1N", 90), x=-16, z=8), leo.turn("Head", F("1N", 167), x=-18, z=-6)
for k in range(0, 168, 7):
    leo.turn("Spine", F("1N", k), x=(-5 if k // 7 % 2 else -8), y=(1.5 if k // 7 % 2 else -1.5))
ruby_bar(F("1N"), 72)
ruby.show_open(F("1N"), True)
ruby.pos(F("1N"), 7.2, -13.5, -36), ruby.pos(F("1N", 30), 8.2, -13, -36)
ruby.turn("Head", F("1N"), x=-8, z=-10)
ruby.turn("Spine", F("1N")), ruby.turn("Spine", F("1N", 24), x=-7)
zack.pos(F("1N"), -10, -14, 40)
zack.turn("Head", F("1N"), x=-8), zack.turn("Spine", F("1N", 20), x=-6), zack.turn("UpperArm.L", F("1N", 20), x=-35, y=-20), zack.turn("UpperArm.R", F("1N", 20), x=-35, y=20)
zack.show_open(F("1N"), True)
runner.pos(F("1N"), -14, 6, 40), charm.pos(F("1N"), 14, 3, -40)
for a in (runner, charm):
    a.turn("Head", F("1N"), x=-10), a.show_open(F("1N"), True)

for a in A.values():                                     # blinks
    rnd = random.Random(a.name)
    for f0, f1 in a.shots:
        f = f0 + rnd.randrange(12, 40)
        while f < f1 - 4:
            a.blink(f)
            f += rnd.randrange(50, 95)
    a.finish(cam)

# ================================================================ effects
G.col, G.parent, G.prefix, G.xf = FX, None, "FX_", Matrix()


def window(o, spans):
    ks = [(0, 1, 'CONSTANT')]
    for a, b in spans:
        ks += [(a, 0, 'CONSTANT'), (b + 1, 1, 'CONSTANT')]
    bake(o, 'OBJECT', {("hide_render", 0): ks, ("hide_viewport", 0): ks}, o.name + "_vis")


# pigeon
PG, PD = mat("FX_Pigeon", "#8C95A3", .7), mat("FX_PigeonDark", "#5B6472", .7)
piv = empty("Pigeon", None)
G.parent, G.prefix = piv, "Pigeon_"
parts = [loft("Body", [(0, -.55, .1, .12, .12, 2), (0, -.3, 0, .3, .28, 2), (0, .2, 0, .32, .28, 2), (0, .7, .05, .14, .1, 2), (0, 1.1, .08, .22, .04, 2)], PG, front=(0, 0, 1), cap=.08)]
loft("Head", [(0, -.75, .2, .15, .15, 2), (0, -.6, .28, .2, .2, 2), (0, -.45, .2, .16, .16, 2)], PD, front=(0, 0, 1), cap=.12)
loft("Beak", [(0, -.85, .22, .06, .05, 2), (0, -1.08, .18, .015, .015, 2)], mat("FX_Beak", "#E9A03C", .5), front=(0, 0, 1), cap=.01)
wings = []
for q in (1, -1):
    w = empty("Pigeon_Wing" + ("L" if q > 0 else "R"), piv, (q * .22, 0, .12))
    G.parent = w
    mk("WingMesh" + ("L" if q > 0 else "R"), [(0, -.4, 0), (q * .8, -.35, 0), (q * 1.5, .15, 0), (q * .8, .5, 0), (0, .45, 0)], [(0, 1, 2, 3, 4)], PD, solid=.05)
    bake(w, 'OBJECT', {("rotation_euler", 1): [(F("1C", k), rad(q * (-48 if k // 4 % 2 else 42)), 'BEZIER') for k in range(0, 144, 4)]}, w.name)
    wings.append(w)
p0, pm, p1 = V((31, -3, 12.6)), V((20.2, -13.9, 10.7)), V((8, -21, 11.6))
piv.rotation_euler[2] = math.atan2((p1 - p0).x, -(p1 - p0).y)
bake(piv, 'OBJECT', {("location", i): [(F("1C", 8), p0[i], 'LINEAR'), (F("1C", 56), pm[i], 'LINEAR'), (F("1C", 106), p1[i], 'LINEAR')] for i in range(3)}, "Pigeon")
for o in FX.objects:
    if o.type == 'MESH':
        window(o, [(F("1C", 8), F("1C", 106))])
G.parent, G.prefix = None, "FX_"
g = Geo()
town.blob(g, (0, 0, 0), .14, 1, 1.5)
o = done("Dropping", g, bpy.data.materials["CH_Ex_Splat"])
window(o, [(F("1C", 56), hit_f - 1)])
land = V((19, -14.5, 0)) + V((1.0, .2, 6.0 * .95))
bake(o, 'OBJECT', {("location", i): [(F("1C", 56), pm[i] - (.3 if i == 2 else 0), 'LINEAR'), (hit_f, land[i], 'LINEAR')] for i in range(3)}, "Dropping")

# Zack's green speed ribbon
GN = mat("FX_SpeedTrail", "#2BEA4C", .6, emit=.9, alpha=.55)
G.parent = zack.rig
g = Geo()
rnd = random.Random(2)
for i in range(16):
    zz, L = 9.15 + rnd.uniform(-.35, .6), rnd.uniform(3, 9)
    box(g, (-2.0 - L / 2, rnd.uniform(-.2, .2), zz), (L, .03, rnd.uniform(.03, .1)))
for i in range(9):
    zz, L = rnd.uniform(.15, .8), rnd.uniform(2.5, 6)
    box(g, (-2.4 - L / 2, rnd.uniform(-.3, .5), zz), (L, .03, rnd.uniform(.03, .08)))
o = done("SpeedTrail", g, GN, smooth=False)
o.rotation_euler[2] = rad(17)                            # rider is turned, the trail runs straight back
window(o, [SHOTS["1H"]])
G.parent = None

# digital sparks popping off Leo's bar
cols_ = [mat("FX_SparkPurple", "#C04DFF", .6, emit=1), mat("FX_SparkCyan", "#35DDF0", .6, emit=1)]
rnd = random.Random(6)
G.parent = leo.rig
for i in range(26):
    g = Geo()
    s_ = rnd.uniform(.04, .1)
    box(g, (0, 0, 0), (s_, s_, s_))
    o = done(f"Spark{i:02d}", g, cols_[i % 2], smooth=False)
    T, per = {}, rnd.randrange(18, 30)
    spans = [SHOTS["1D"], SHOTS["1E"], SHOTS["1M"], SHOTS["1N"]] if i < 14 else [SHOTS["1D"], SHOTS["1N"]]
    for a, b in spans:
        f = a + rnd.randrange(per)
        while f < b:
            p = V((rnd.choice((-1, 1)) * rnd.uniform(.6, 2.1), rnd.uniform(-.2, .2), 9.5 + rnd.uniform(-.5, .5)))
            q = p + V((rnd.uniform(-.8, .8), rnd.uniform(-.4, .4), rnd.uniform(-.9, .7)))
            for k in range(3):
                T.setdefault(("location", k), []).extend([(f, p[k], 'LINEAR'), (f + per - 1, q[k], 'CONSTANT')])
                T.setdefault(("scale", k), []).extend([(f, 1, 'LINEAR'), (f + per - 1, 0.01, 'CONSTANT')])
            f += per
    bake(o, 'OBJECT', T, o.name)
    window(o, spans)
G.parent = None

# embers and glowing cracks, 1K to the end
EM = mat("FX_Ember", "#FF7A1F", .6, emit=1)
CR = mat("FX_Crack", "#FF6A14", .6, emit=1)
g = Geo()
rnd = random.Random(9)
for i in range(30):
    p = V((rnd.uniform(-16, 20), rnd.uniform(-25, -7), .03))
    pts, a = [p], rnd.uniform(0, 6.28)
    for j in range(rnd.randrange(3, 7)):
        a += rnd.uniform(-.8, .8)
        pts.append(pts[-1] + V((math.cos(a), math.sin(a), 0)) * rnd.uniform(.3, .7))
    tube(None, pts, [.012] + [.04] * (len(pts) - 2) + [.01], into=g, m=1, seg=6)
o = done("Cracks", g, CR)
storm = [(F("1K"), SHOTS["1N"][1])]
window(o, storm)
for i in range(70):
    g = Geo()
    s_ = rnd.uniform(.035, .085)
    box(g, (0, 0, 0), (s_, s_, s_ * 1.4), Matrix.Rotation(rnd.uniform(0, 1.5), 3, 'Y'))
    o = done(f"Ember{i:02d}", g, EM, smooth=False)
    T, per = {}, rnd.randrange(70, 130)
    f = F("1K") - rnd.randrange(per)
    while f < 1830:
        p = V((rnd.uniform(-12, 17), rnd.uniform(-25, -9), 0))
        q = p + V((rnd.uniform(-1.5, 1.5), rnd.uniform(-1, 1), rnd.uniform(6, 11)))
        for k in range(3):
            T.setdefault(("location", k), []).extend([(f, p[k], 'LINEAR'), (f + per - 1, q[k], 'CONSTANT')])
            T.setdefault(("scale", k), []).extend([(f, 1, 'LINEAR'), (f + per - 1, 0.05, 'CONSTANT')])
        f += per
    bake(o, 'OBJECT', T, o.name)
    window(o, storm)

# lightning from the glitch bar to the fountain
rnd = random.Random(21)
arcs = []
LM = [mat("FX_BoltPurple", "#B95BFF", .6, emit=1.0), mat("FX_BoltCyan", "#5CEBFA", .6, emit=1.0), mat("FX_BoltCore", "#FFFFFF", .6, emit=1.0)]
for i in range(9):
    gs = [Geo(), Geo(), Geo()]
    for b in range(4):
        p = V((LP[0] + rnd.uniform(-1.5, 1.5), LP[1] + .1, 9.5 + rnd.uniform(-.35, .35)))
        q = V((rnd.uniform(-1.3, 1.3), rnd.uniform(-1.6, .2), rnd.uniform(4.4, 7.0)))
        pts = []
        for j in range(12):
            u = j / 11
            e = math.sin(pi * u)
            pts.append(p.lerp(q, u) + V((rnd.uniform(-.7, .7) * e, rnd.uniform(-.4, .4) * e, 2.4 * e * (.4 + .25 * b) + rnd.uniform(-.5, .5) * e)))
        tube(None, pts, [.05] + [.085] * 10 + [.03], into=gs[b % 2], m=1, seg=6)
        tube(None, pts, [.03] * 12, into=gs[2], m=1, seg=6)
        for _ in range(3):
            c = pts[rnd.randrange(2, 9)]
            d = [c]
            for j in range(4):
                d.append(d[-1] + V((rnd.uniform(-.6, .6), rnd.uniform(-.2, .7), rnd.uniform(-.7, .35))))
            tube(None, d, [.045, .035, .025, .015, .006], into=gs[b % 2], m=1, seg=6)
    arcs.append([done(f"Bolt{i}_{k}", g, m) for k, (g, m) in enumerate(zip(gs, LM))])
spans = {i: [] for i in range(9)}
f, last = F("1N", 6), -1
while f < SHOTS["1N"][1]:
    i = rnd.choice([k for k in range(9) if k != last])
    last = i
    n = rnd.choice((2, 2, 3))
    spans[i].append((f, f + n - 1))
    f += n if rnd.random() < .85 else n + 2
for i, os_ in enumerate(arcs):
    for o in os_:
        ks = [(0, 1, 'CONSTANT')]
        for a, b in sorted(spans[i]):
            ks += [(a, 0, 'CONSTANT'), (b + 1, 1, 'CONSTANT')]
        d = {}
        for k in ks:
            d[k[0]] = k if k[0] not in d or k[1] == 0 else d[k[0]]
        bake(o, 'OBJECT', {("hide_render", 0): list(d.values()), ("hide_viewport", 0): list(d.values())}, o.name + "_vis")

# ================================================================ light and sky
def light(name, kind, loc, target, energy, color, size=1, keys=None, ckeys=None, parent=None, shadow=True):
    l = bpy.data.lights.new("S1_" + name, kind)
    l.energy, l.color, l.use_shadow = energy, lin(color)[:3], shadow
    if kind == 'SUN':
        l.angle = rad(size)
    elif kind == 'AREA':
        l.size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new("S1_" + name, l)
    o.location = loc
    if target:
        o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.parent = parent
    LIGHTS.objects.link(o)
    T = {}
    if keys:
        T[("energy", 0)] = keys
    if ckeys:
        for i in range(3):
            T[("color", i)] = [(f, lin(c)[i], 'BEZIER') for f, c in ckeys]
    bake(l, 'LIGHT', T, l.name)
    return o


s0, s1 = F("1J", 18), F("1J", 70)                        # gold morning turns to storm
light("Sun", 'SUN', (16, -22, 22), (0, 0, 0), 4.0, "#FFDDAE", 2.5, [(1, 4.0, 'BEZIER'), (s0, 4.0, 'BEZIER'), (s1, 1.7, 'BEZIER')], [(1, "#FFDDAE"), (s0, "#FFDDAE"), (s1, "#94AEE6")])
light("Bounce", 'SUN', (-14, -20, 12), (0, 0, 0), .7, "#CFE0FF", 20, [(1, .7, 'BEZIER'), (s0, .7, 'BEZIER'), (s1, 1.4, 'BEZIER')], shadow=False)
light("Rim", 'SUN', (-10, 26, 18), (0, 0, 0), .8, "#FFE9C8", 5, [(1, .8, 'BEZIER'), (s0, .8, 'BEZIER'), (s1, .7, 'BEZIER')], [(1, "#FFE9C8"), (s0, "#FFE9C8"), (s1, "#8FA9E8")], shadow=False)
for a, c, e in ((leo, "#A65CFF", 40), (ruby, "#FFC54A", 30), (zack, "#35F255", 22), (suit, "#4FA8FF", 30), (woman, "#FFC54A", 12), (runner, "#FF9A3C", 20), (charm, "#FF7CC4", 20)):
    keys = ckeys = None
    if a is ruby:
        ckeys = [(1, c), (F("1L", 14), c), (F("1L", 18), "#FF2A2A")]
        keys = [(1, e, 'LINEAR'), (F("1L", 14), e, 'LINEAR')] + [(F("1L", k), 90 if k // 4 % 2 else 25, 'LINEAR') for k in range(16, 96, 4)] + [(F("1M"), 45, 'LINEAR')]
    if a is leo:
        rnd = random.Random(3)
        keys = [(1, e, 'LINEAR'), (F("1M"), e, 'LINEAR'), (F("1M", 95), 110, 'LINEAR')] + [(F("1N", k), rnd.uniform(140, 420), 'LINEAR') for k in range(0, 168, 3)]
    light("Glow_" + a.name, 'POINT', (0, -.9, 8.7), None, e, c, .5, keys, ckeys, a.rig, False)
rnd = random.Random(5)
light("Glow_Fountain", 'POINT', (0, -3, 7.5), None, 0, "#8F7BFF", 1, [(1, 0, 'CONSTANT'), (F("1N", 5), 0, 'LINEAR')] + [(F("1N", k), rnd.uniform(300, 1100), 'LINEAR') for k in range(6, 168, 3)], shadow=False)

w = bpy.data.worlds.new("Scene1_Sky")
w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
tc, sp, mx, st = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeMix'), nt.nodes.new('ShaderNodeValue')
nt.links.new(tc.outputs['Generated'], sp.inputs[0])
ramps = []
for stops in (((0, "#FBE3BF"), (.07, "#E9E2D2"), (.28, "#8CC4F0"), (1, "#4F97DB")), ((0, "#4A5670"), (.15, "#3C4A68"), (.5, "#27324E"), (1, "#1A2238"))):
    r = nt.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = stops[0][0], lin(stops[0][1]), stops[-1][0], lin(stops[-1][1])
    for p, c in stops[1:-1]:
        e.new(p).color = lin(c)
    nt.links.new(sp.outputs['Z'], r.inputs[0])
    ramps.append(r)
mx.data_type = 'RGBA'
st.name = st.label = "Storm"
nt.links.new(st.outputs[0], mx.inputs[0])
nt.links.new(ramps[0].outputs[0], mx.inputs[6])
nt.links.new(ramps[1].outputs[0], mx.inputs[7])
nt.links.new(mx.outputs[2], bg.inputs[0])
bg.inputs[1].default_value = .6
bake(nt, 'NODETREE', {('nodes["Storm"].outputs[0].default_value', 0): [(1, 0, 'BEZIER'), (s0, 0, 'BEZIER'), (s1, 1, 'BEZIER')]}, "Storm")
hz = bpy.data.materials.new("FX_Haze")                    # light morning haze, only inside the square
hz.use_nodes = True
hz.node_tree.nodes.clear()
vol, vo = hz.node_tree.nodes.new('ShaderNodeVolumeScatter'), hz.node_tree.nodes.new('ShaderNodeOutputMaterial')
vol.inputs['Color'].default_value = lin("#FFE7C6")
vol.inputs['Density'].default_value = .0006
hz.node_tree.links.new(vol.outputs[0], vo.inputs['Volume'])
g = Geo()
box(g, (0, 0, 22), (110, 125, 44.5))
haze = done("Haze", g, hz, smooth=False)
haze.display_type = 'BOUNDS'
scene.world = w

# ================================================================ output settings
scene.name = "Scene1_TownSquare"
r = scene.render
r.fps, scene.frame_start, scene.frame_end = 24, 1, 1824
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
scene.view_settings.exposure = 0
ev = scene.eevee
ev.taa_render_samples = 48
ev.volumetric_end = 160
scene.camera = cam["1A"].ob
for a in WIN.screen.areas:
    if a.type == 'VIEW_3D':
        a.spaces.active.region_3d.view_perspective = 'CAMERA'
        a.spaces.active.overlay.show_extras = False
scene.frame_set(1)
