"""Adds one armature per character, weights every mesh to it, and sets up FK/IK controls.
The rest pose is the modelled pose, and no geometry is changed."""
import bpy, math
from mathutils import Vector, Matrix

V = Vector


def mirror(p):
    return tuple((-x, y, z) for x, y, z in p)


# joint positions in character space (facing -Y, +X is the character's left)
_leo_arm = ((1.0, .03, 5.6), (1.56, .05, 4.32), (1.2, -.6, 3.89), (.88, -.62, 3.66))
_zack_arm = ((.95, 0, 5.75), (1.51, 0, 4.58), (1.68, -.07, 3.5), (1.85, -.16, 2.6))
_boss_arm = ((1.25, .02, 5.3), (1.7, .45, 4.34), (1.2, 1.14, 3.74), (.55, 1.32, 3.4))
_boss_leg = ((.56, 0, 3.0), (.68, -.05, 1.7), (.76, -.0, .62))
_leo_leg = ((.55, 0, 3.0), (.62, -.05, 1.75), (.7, 0, .6))
SPEC = {
    "Leo": dict(spine=(3.0, 3.7, 4.8, 5.92), chin=6.25, arm=dict(L=_leo_arm, R=mirror(_leo_arm)), leg=dict(L=_leo_leg, R=mirror(_leo_leg)),
                shoe=dict(L=((.73, -.15, 0), 14), R=((-.73, -.15, 0), -14)), sign=9.5),
    "Ruby": dict(spine=(3.0, 3.6, 4.6, 5.7), chin=6.0,
                 arm=dict(R=((-.9, 0, 5.4), (-1.55, -.08, 4.6), (-2.08, -.22, 3.52), (-2.42, -.3, 2.7)), L=((.9, 0, 5.4), (1.62, -.16, 4.7), (2.28, -.43, 5.5), (2.45, -.5, 6.25))),
                 leg=dict(R=((-.52, .02, 3.0), (-.7, 0, 1.75), (-.9, .26, .75)), L=((.52, -.02, 3.0), (.65, -.13, 1.7), (.71, -.12, .72))),
                 shoe=dict(R=((-.93, .32, .1), -20), L=((.72, -.12, 0), 8)), sign=9.35),
    "Zack": dict(spine=(3.45, 4.0, 4.9, 6.08), chin=6.4, arm=dict(L=_zack_arm, R=mirror(_zack_arm)),
                 leg=dict(R=((-.5, 0, 3.45), (-.92, -.38, 2.2), (-.96, .02, 1.22)), L=((.5, 0, 3.45), (.77, -.32, 1.85), (.95, -.42, .62))),
                 shoe=dict(R=((-.98, -.04, .62), -14), L=((.99, -.52, 0), 8)), sign=9.45),
    "Vance": dict(spine=(3.0, 3.6, 4.6, 5.7), chin=5.98, arm=dict(L=_boss_arm, R=mirror(_boss_arm)), leg=dict(L=_boss_leg, R=mirror(_boss_leg)),
                 shoe=dict(L=((.77, -.12, 0), 12), R=((-.77, -.12, 0), -12)), sign=9.3),
}


def smooth(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- weights: each returns {bone: weight}
def chain(p, pts, names, width):
    """Blend along a joint chain; the plane at each joint bisects the two bones."""
    w = [1.0] * len(names)
    for i in range(1, len(names)):
        a = (pts[i] - pts[i - 1]).normalized()
        b = (pts[i + 1] - pts[i]).normalized()
        t = smooth((p - pts[i]).dot((a + b).normalized()) / (2 * width[i - 1]) + .5)
        for j in range(i):
            w[j] *= 1 - t
        for j in range(i, len(names)):
            w[j] *= t
    return dict(zip(names, w))


def torso_w(S):
    z0, z1, z2, z3 = S['spine']

    def f(p):
        a = smooth((p.z - (z1 - .35)) / .7)
        b = smooth((p.z - (z2 - .5)) / 1.0)
        return {"Hips": 1 - a, "Spine": a * (1 - b), "Chest": a * b}
    return f


def leg_w(S, side=None, hipless=False):
    def f(p):
        if side is None and abs(p.x) < .12:
            return {"Hips": 1}
        s = side or ("L" if p.x > 0 else "R")
        h, k, a = (V(q) for q in S['leg'][s])
        t = smooth((h.z + .12 - p.z) / .62)                 # stays with the hips at the very top
        w = chain(p, (h, k, a), (f"UpperLeg.{s}", f"LowerLeg.{s}"), (.42,))
        r = {n: q * t for n, q in w.items()}
        r["Hips"] = 1 - t
        return r
    return f


def foot_w(S, s):
    loc, ang = S['shoe'][s]
    d = Matrix.Rotation(math.radians(ang), 3, 'Z') @ V((0, -1, 0))

    def f(p):
        t = smooth(((p - V(loc)).dot(d) - .42) / .3)
        return {f"Foot.{s}": 1 - t, f"Toe.{s}": t}
    return f


def sock_w(S, s):
    a = V(S['leg'][s][2])

    def f(p):
        t = smooth((a.z + .12 - p.z) / .24)
        return {f"LowerLeg.{s}": 1 - t, f"Foot.{s}": t}
    return f


def arm_w(S, s):
    a = [V(q) for q in S['arm'][s]]
    return lambda p: chain(p, a[:3], (f"UpperArm.{s}", f"LowerArm.{s}"), (.36,))


def rule(char, name, S, kind):
    """Pick the weighting for a mesh from its name."""
    n = name[len(char) + 1:]
    one = lambda b: (lambda p: {b: 1})
    if kind == "Sign":
        return one("Sign")
    if kind == "Head":
        return one("Head")
    if kind == "Ticket":
        return one("Ticket")
    if n.startswith("Board_"):
        return one("Skateboard")
    if n == "Neck":
        return one("Neck")
    side = "L" if n.endswith("_L") or "_L_" in n or n.startswith("L_") else "R" if n.endswith("_R") or "_R_" in n or n.startswith("R_") else None
    base = n.replace("_L", "").replace("_R", "")
    if n.startswith("Shoe_"):
        return foot_w(S, side)
    if base == "Sock":
        return sock_w(S, side)
    if base in ("JeansSeams", "ShortsSeams"):
        return leg_w(S)
    if base in ("Jeans", "JeansHem", "Shorts", "ShortsCuff", "Leg", "Trousers", "Crease") or n.endswith("DenimWear"):
        return leg_w(S, side)
    if base in ("Hips", "ShortsHips"):
        return one("Hips")
    if side:
        if base == "Sleeve":
            return one(f"UpperArm.{side}") if char == "Zack" else arm_w(S, side)
        if base in ("UpperArm", "Elbow"):
            return one(f"UpperArm.{side}")
        if base in ("ForeArm", "ElbowCore", "Cuff", "CuffButtons"):
            return one(f"LowerArm.{side}")
        if base == "Wrist":
            return one(f"LowerArm.{side}" if char != "Leo" else f"Hand.{side}")
        if base == "Hand":
            return one(f"Hand.{side}")
    return torso_w(S)


# ---------------------------------------------------------------- control shapes
def shapes():
    out = {}

    def add(name, v, e):
        me = bpy.data.meshes.get("CTRL_" + name) or bpy.data.meshes.new("CTRL_" + name)
        me.clear_geometry()
        me.from_pydata(v, e, [])
        o = bpy.data.objects.get("CTRL_" + name) or bpy.data.objects.new("CTRL_" + name, me)
        o.use_fake_user = True
        out[name] = o
    c = lambda f: [f(math.cos(2 * math.pi * i / 40), math.sin(2 * math.pi * i / 40)) for i in range(40)]
    E = [(i, (i + 1) % 40) for i in range(40)]
    add("Ring", c(lambda a, b: (a, 0, b)), E)
    s = c(lambda a, b: (a, 0, b)) + c(lambda a, b: (a, b, 0)) + c(lambda a, b: (0, a, b))
    add("Ball", s, [(i + k, j + k) for k in (0, 40, 80) for i, j in E])
    q = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    add("Box", q, [(i, j) for i in range(8) for j in range(i) if sum(a != b for a, b in zip(q[i], q[j])) == 1])
    return out


# ---------------------------------------------------------------- one character
def signed_angle(u, v, n):
    a = u.angle(v)
    return -a if u.cross(v).dot(n) > 0 else a      # Blender's pole angle runs clockwise


def rig_character(scene, char, S, SH):
    col = scene.collection.children[char]
    ob = lambda n: bpy.data.objects.get(f"{char}_{n}")
    hidden = [o for o in col.objects if o.hide_viewport]     # hidden objects have stale matrices
    for o in hidden:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    body = ob("Body")
    M = body.matrix_world.copy()
    Mi = M.inverted()
    headM = Mi @ ob("Head").matrix_world

    arm = bpy.data.armatures.new(char + "_Rig")
    rig = bpy.data.objects.new(char + "_Rig", arm)
    rig.matrix_world = M
    rig.show_in_front = True
    arm.display_type = 'WIRE'
    col.objects.link(rig)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones

    def bone(name, a, b, parent=None, connect=False, z=None, deform=True):
        e = eb.new(name)
        e.head, e.tail = V(a), V(b)
        if parent:
            e.parent = eb[parent]
            e.use_connect = connect
        e.align_roll(V(z) if z else V((0, -1, 0)))
        e.use_deform = deform
        return e
    z0, z1, z2, z3 = S['spine']
    chin = S['chin']
    bone("Root", (0, 0, 0), (0, -1.2, 0), z=(0, 0, 1), deform=False)
    bone("Hips", (0, 0, z0), (0, 0, z1), "Root")
    bone("Spine", (0, 0, z1), (0, 0, z2), "Hips", True)
    bone("Chest", (0, 0, z2), (0, 0, z3), "Spine", True)
    bone("Neck", (0, .03, z3), (0, .03, chin), "Chest")
    bone("Head", (0, .03, chin), headM @ V((0, 0, 2.0)), "Neck")
    poles = {}
    for s in "LR":
        for limb, root, up, lo, end, ik, pole, dist in (("arm", "Chest", "UpperArm", "LowerArm", "Hand", "IK_Hand", "Pole_Elbow", 1.7),
                                                         ("leg", "Hips", "UpperLeg", "LowerLeg", "Foot", "IK_Foot", "Pole_Knee", 2.0)):
            a, b, c = (V(q) for q in S[limb][s][:3])
            ax = (c - a).normalized()
            bend = b - (a + ax * (b - a).dot(ax))
            bend.normalize()
            bone(f"{up}.{s}", a, b, root, z=bend)
            bone(f"{lo}.{s}", b, c, f"{up}.{s}", True, z=bend)
            if limb == "arm":
                tip = V(S['arm'][s][3])
                bone(f"{end}.{s}", c, tip, f"{lo}.{s}", True, z=bend)
            else:
                loc, ang = S['shoe'][s]
                d = Matrix.Rotation(math.radians(ang), 3, 'Z') @ V((0, -1, 0))
                ball = V(loc) + d * .55 + V((0, 0, .16))
                bone(f"{end}.{s}", c, ball, f"{lo}.{s}", True, z=(0, 0, 1))
                bone(f"Toe.{s}", ball, ball + d * .5, f"{end}.{s}", True, z=(0, 0, 1))
            e = eb[f"{end}.{s}"]
            k = bone(f"{ik}.{s}", e.head, e.tail, "Root", deform=False)
            k.roll = e.roll
            p = b + bend * dist
            bone(f"{pole}.{s}", p, p + V((0, 0, .3)), "Root", deform=False)
            # pole angle that leaves the modelled pose exactly as it is
            u, l = eb[f"{up}.{s}"], eb[f"{lo}.{s}"]
            pn = (l.tail - u.head).cross(p - u.head)
            pr = pn.cross(u.tail - u.head)
            poles[f"{lo}.{s}"] = (f"{ik}.{s}", f"{pole}.{s}", signed_angle(u.x_axis, pr, u.tail - u.head), f"{end}.{s}", limb)
    sg = Mi @ (ob("Sign").matrix_world @ V((0, 0, S['sign'])))
    bone("Sign", sg, sg + V((0, 0, .8)), "Root")
    if char == "Ruby":
        t = ob("Ticket")
        tm = Mi @ t.matrix_world
        bone("Ticket", tm @ V((0, 0, -.55)), tm @ V((0, 0, .55)), "Hand.L")
        for s, k in (("L", 1), ("R", -1)):
            c = [headM @ V((k * x, .12, z)) for x, z in ((.95, 1.72), (1.66, 1.2), (1.54, .55), (1.7, -.4))]
            for i in range(3):
                bone(f"Pigtail{i + 1}.{s}", c[i], c[i + 1], f"Pigtail{i}.{s}" if i else "Head", bool(i))
    if char == "Zack":
        bone("Skateboard", (-.72, .16, .3), (-.72 + math.cos(math.radians(17)), .16 + math.sin(math.radians(17)), .3), "Root", z=(0, 0, 1))
    bpy.ops.object.mode_set(mode='OBJECT')

    # ---- weights
    pig = None
    if char == "Ruby":
        pig = {s: [headM @ V((k * x, .12, z)) for x, z in ((.95, 1.72), (1.66, 1.2), (1.54, .55), (1.7, -.4))] for s, k in (("L", 1), ("R", -1))}
    for o in [o for o in col.objects if o.type == 'MESH']:
        kind = o.parent.name[len(char) + 1:] if o.parent else ""
        L = Mi @ o.matrix_world
        w = rule(char, o.name, S, kind)
        co = [L @ v.co for v in o.data.vertices]
        ws = [w(p) for p in co]
        if o.name == "Ruby_Hair":                       # whole pigtail clumps follow their own chain
            par = list(range(len(co)))

            def find(i):
                while par[i] != i:
                    par[i] = par[par[i]]
                    i = par[i]
                return i
            for e in o.data.edges:
                a, b = find(e.vertices[0]), find(e.vertices[1])
                par[a] = b
            isl = {}
            for i in range(len(co)):
                isl.setdefault(find(i), []).append(i)
            hi = headM.inverted()
            for ids in isl.values():
                cx = sum((hi @ co[i]).x for i in ids) / len(ids)
                if abs(cx) > 1.12:
                    s = "L" if cx > 0 else "R"
                    for i in ids:
                        ws[i] = chain(co[i], pig[s], [f"Pigtail{j}.{s}" for j in (1, 2, 3)], (.35, .35))
        groups = {}
        for i, d in enumerate(ws):
            for b, q in d.items():
                if q > .001:
                    groups.setdefault(b, {}).setdefault(round(q, 3), []).append(i)
        o.vertex_groups.clear()
        for b, byw in groups.items():
            g = o.vertex_groups.new(name=b)
            for q, ids in byw.items():
                g.add(ids, q, 'REPLACE')
        # remember undeformed positions so fabric and hair textures stick while posing
        at = o.data.attributes.get("rest_co") or o.data.attributes.new("rest_co", 'FLOAT_VECTOR', 'POINT')
        buf = [0.0] * (3 * len(o.data.vertices))
        o.data.vertices.foreach_get("co", buf)
        at.data.foreach_set("vector", buf)
        o.parent = rig
        o.matrix_parent_inverse = Matrix()
        o.matrix_basis = L
        md = o.modifiers.new("Skeleton", 'ARMATURE')
        md.object = rig
        o.modifiers.move(len(o.modifiers) - 1, 0)
    for n in ("Ticket", "Head", "Sign", "Body"):
        if ob(n) and ob(n).type == 'EMPTY':
            bpy.data.objects.remove(ob(n))
    r = bpy.data.objects.get(char)
    if r and r.type == 'EMPTY':
        bpy.data.objects.remove(r)

    for o in hidden:
        o.hide_viewport = o.hide_render = True

    # ---- constraints and switches
    pb = rig.pose.bones

    def switch(con, ctrl):
        d = con.driver_add("influence").driver
        d.type = 'AVERAGE'
        v = d.variables.new()
        v.targets[0].id = rig
        v.targets[0].data_path = f'pose.bones["{ctrl}"]["IK"]'
    for lo, (ik, pole, ang, end, limb) in poles.items():
        pb[ik]["IK"] = 1.0 if limb == "leg" else 0.0
        pb[ik].id_properties_ui("IK").update(min=0, max=1, soft_min=0, soft_max=1, description="1 = limb follows this control, 0 = rotate the limb bones directly")
        c = pb[lo].constraints.new('IK')
        c.target, c.subtarget, c.pole_target, c.pole_subtarget = rig, ik, rig, pole
        c.pole_angle, c.chain_count, c.use_stretch = ang, 2, False
        switch(c, ik)
        c = pb[end].constraints.new('COPY_ROTATION')
        c.target, c.subtarget = rig, ik
        switch(c, ik)
    if char == "Leo":
        for s in "LR":
            h = pb[f"Hand.{s}"]
            h["In pocket"] = 1
            h.id_properties_ui("In pocket").update(min=0, max=1, description="Set to 0 to show the full hand once it leaves the pocket")
            for path in ("hide_viewport", "hide_render"):
                d = bpy.data.objects[f"Leo_Hand_{s}"].driver_add(path).driver
                d.type = 'AVERAGE'
                v = d.variables.new()
                v.targets[0].id = rig
                v.targets[0].data_path = f'pose.bones["Hand.{s}"]["In pocket"]'

    # ---- how it looks and is organised
    cols = {n: arm.collections.new(n) for n in ("Body", "Arms", "Legs", "IK controls", "Extras")}
    for b in pb:
        n = b.name
        b.rotation_mode = 'QUATERNION' if n.startswith(("IK", "Hand", "UpperArm", "UpperLeg")) else 'XYZ'
        L = b.bone.length
        b.use_custom_shape_bone_size = False
        shape, sc, t, group, theme = "Ring", .8, .5, "Body", 'THEME09'
        if n == "Root":
            sc, t = 2.3, 0
        elif n in ("Hips", "Spine", "Chest"):
            sc = {"Hips": 1.6, "Spine": 1.45, "Chest": 1.5}[n]
        elif n == "Neck":
            sc = .75
        elif n == "Head":
            sc = 1.5
        elif n.startswith(("IK_", "Pole_")):
            group = "IK controls"
            shape = "Box" if n.startswith("IK") else "Ball"
            sc = .55 if n.startswith("IK") else .14
        elif n.startswith(("UpperArm", "LowerArm", "Hand")):
            group, sc = "Arms", .65
        elif n.startswith(("UpperLeg", "LowerLeg", "Foot", "Toe")):
            group, sc = "Legs", .85
        else:
            group, sc = "Extras", {"Sign": .35, "Skateboard": .7, "Ticket": .5}.get(n, .42)
        if group in ("Arms", "Legs", "IK controls"):
            theme = 'THEME04' if n.endswith(".L") else 'THEME01'
        elif group == "Extras":
            theme = 'THEME06'
        b.custom_shape = SH[shape]
        b.custom_shape_scale_xyz = (sc,) * 3
        b.custom_shape_translation = (0, L * t, 0)
        b.color.palette = theme
        cols[group].assign(b.bone)
        if n in ("UpperLeg.L", "UpperLeg.R", "LowerLeg.L", "LowerLeg.R"):
            pass
    return rig


def stick_textures():
    """Swap live object coordinates for stored rest positions in character materials."""
    for m in bpy.data.materials:
        if not m.name.startswith("CH_") or not m.node_tree or m.name.startswith(("CH_Stone", "CH_Mortar", "CH_Backdrop")):
            continue
        nt = m.node_tree
        links = [l for l in nt.links if l.from_node.type == 'TEX_COORD' and l.from_socket.name == 'Object']
        if links:
            a = nt.nodes.new('ShaderNodeAttribute')
            a.attribute_name = "rest_co"
            for s in [l.to_socket for l in links]:
                nt.links.new(a.outputs['Vector'], s)


def rig_all(scene):
    for a in [a for a in bpy.data.armatures if a.users == 0]:
        bpy.data.armatures.remove(a)
    bpy.context.view_layer.update()
    SH = shapes()
    rigs = [rig_character(scene, c, S, SH) for c, S in SPEC.items() if c in scene.collection.children]
    stick_textures()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.update()
    return rigs
