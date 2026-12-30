"""Scene 5, shots 5A-5J, 24 fps, frames 5581-6948. Run on top of Leo_Ruby_Zack.blend.
Reuses scene1.py (tools, town, cast) and scene2.py (opened fountain, bigger crowd)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
S2 = open(os.path.join(HERE, "scene2.py"), encoding="utf8").read()
exec(compile(S2[:S2.index('woman.special["Woman_Splat"] = True')], "scene2.py", "exec"))
from mathutils import Euler, Vector
BEG, END = 5581, 6948
SHOTS.update({"5A": (5581, 5724), "5B": (5725, 5844), "5C": (5845, 5988), "5D": (5989, 6108), "5E": (6109, 6228), "5F": (6229, 6384), "5G": (6385, 6552), "5H": (6553, 6660), "5I": (6661, 6804), "5J": (6805, 6948)})
Rz = lambda a: Matrix.Rotation(rad(a), 3, 'Z')

# ---- two police officers and a very ordinary Mayor
for n, hair, brow in (("CopA", "#3A2A1E", "#2A1D14"), ("CopB", "#A9753C", "#6E4A22")):
    variant("Vance", n, {"Suit": S("PoliceNavy", "#27355C", .8), "SuitLapel": S("PoliceNavyL", "#31426E", .8), "Tie": S("PoliceTie", "#14192A", .6), "HairBlack": S("Hair" + n, hair, .5), "BrowBlack": S("Brow" + n, brow, .6)}, drop=("FaceLines",))
    r_ = bpy.data.objects[n + "_Rig"]
    G.col, G.parent, G.prefix, G.xf = bpy.data.collections[n], r_, n + "_Cap", Matrix()
    NV, BK, GD = S("PoliceCap", "#1F2B4D", .75), S("PoliceVisor", "#0E1018", .25), mat("Ex_CapBadge", "#E2B23C", .3, metal=.8)
    g = Geo()
    town.lathe(g, [(1.13, 7.55), (1.17, 7.95), (1.22, 8.0), (1.5, 8.42), (1.42, 8.62), (.9, 8.74), (.02, 8.78)], 40)
    pin(done("Crown", g, NV), r_, "Head")
    g = Geo()
    town.lathe(g, [(1.15, 7.55), (1.2, 7.56), (1.2, 7.82), (1.15, 7.83)], 40)
    v = [V((1.16 * math.sin(a), -1.16 * math.cos(a), 7.62)) for a in [rad(-62 + 124 * i / 16) for i in range(17)]]
    w = [V((q.x * 1.12, q.y - .52 * max(0, math.cos(rad(-62 + 124 * i / 16)) - .3) / .7, 7.38)) for i, q in enumerate(v)]
    top = v + w
    n0 = len(top)
    vs = top + [q - V((0, 0, .07)) for q in top]
    fs = [(i, i + 1, 17 + i + 1, 17 + i) for i in range(16)] + [(n0 + i, n0 + 17 + i, n0 + 17 + i + 1, n0 + i + 1) for i in range(16)] + [(17 + i, 17 + i + 1, n0 + 17 + i + 1, n0 + 17 + i) for i in range(16)]
    g.add(vs, fs)
    pin(done("Visor", g, BK), r_, "Head")
    g = Geo()
    town.lathe(g, [(.02, 0), (.2, 0), (.2, .06), (.02, .1)], 20)
    o = done("Badge", g, GD)
    o.data.transform(Matrix.Translation((0, -1.36, 8.2)) @ Matrix.Rotation(rad(62), 4, 'X') @ Matrix.Translation(-o.location) if o.location.length else Matrix.Translation((0, -1.36, 8.2)) @ Matrix.Rotation(rad(62), 4, 'X'))
    pin(o, r_, "Head")
    A[n] = Actor(n, "Vance", 0)
vb = bpy.data.objects["Vance_Brows"]                     # brows turned over: worried, no longer stern
vb.data = vb.data.copy()
for q in (-1, 1):
    vs = [v for v in vb.data.vertices if v.co.x * q + (0 if vb.location.length < .01 else 0) > 0]
    if vs:
        mid = (min(v.co.z for v in vs) + max(v.co.z for v in vs)) / 2
        for v in vs:
            v.co.z = 2 * mid - v.co.z
vr = bpy.data.objects["Vance_Rig"]
CH = mat("Ex_Cuff", "#C9CED6", .2, metal=1)
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Vance"], vr, "Vance_", Matrix()
for s_ in "LR":
    b = vr.data.bones["LowerArm." + s_]
    p, d = b.tail_local.lerp(b.head_local, .12), (b.tail_local - b.head_local).normalized()
    u = d.orthogonal().normalized()
    t = d.cross(u)
    g = Geo()
    tube(None, [p + (u * math.cos(a) + t * math.sin(a)) * .47 for a in [2 * pi * i / 32 for i in range(33)]], .09, into=g, m=1, seg=10)
    pin(done("Cuff" + s_, g, CH), vr, "LowerArm." + s_)
g = Geo()
for i in range(6):
    c = V((-.42 + i * .168, -1.62, 3.55 - .1 * math.sin(pi * i / 5)))
    ax = (V((1, 0, 0)), V((0, 0, 1))) if i % 2 else (V((1, 0, 0)), V((0, 1, 0)))
    tube(None, [c + ax[0] * .13 * math.cos(a) + ax[1] * .09 * math.sin(a) for a in [2 * pi * k / 14 for k in range(15)]], .028, into=g, m=1, seg=6)
pin(done("CuffChain", g, CH), vr, "Chest")
A["Vance"] = Actor("Vance", "Vance", YAW0["Vance"])
vance, copA, copB = A["Vance"], A["CopA"], A["CopB"]
for a in A.values():                                     # every stat bar is gone
    for o in a.meshes:
        if any(g_.name == "Sign" for g_ in o.vertex_groups):
            a.special[o.name] = False
woman.special["Woman_Splat"] = False
for o in vance.meshes:
    if "Badge" in o.name:
        vance.special[o.name] = False
if "Leo_Rig" in bpy.data.objects:
    pass

# ---- open, laughing mouths for Leo and Zack (Ruby's, moved to their faces) and softer brows
for a, dx, dy, dz in ((leo, -.05, -.03, .3), (zack, 0, -.03, .42)):
    for n in ("MouthEdge", "MouthInner", "Teeth", "Tongue"):
        src = bpy.data.objects["Ruby_" + n]
        o = src.copy()
        o.data = src.data.copy()
        o.animation_data_clear()
        if o.data.shape_keys:
            o.shape_key_clear()
        o.name = f"{a.name}_Laugh{n}"
        bpy.data.collections[a.name].objects.link(o)
        o.data.transform(Matrix.Translation((dx, dy, dz)) @ src.matrix_local)
        o.parent, o.matrix_local = a.rig, Matrix()
        for m in list(o.modifiers):
            if m.type == 'ARMATURE':
                o.modifiers.remove(m)
        o.vertex_groups.clear()
        pin(o, a.rig, "Head")
        a.meshes.append(o)
        a.special[o.name] = False


def soften(o, k):
    """Take most of the frown out of a pair of brows."""
    o.data = o.data.copy()
    cx = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)
    for q in (-1, 1):
        vs = [v for v in o.data.vertices if (v.co.x - cx) * q > 0]
        mx, mz = sum(v.co.x for v in vs) / len(vs), sum(v.co.z for v in vs) / len(vs)
        s_ = sum((v.co.x - mx) * (v.co.z - mz) for v in vs) / sum((v.co.x - mx) ** 2 for v in vs)
        for v in vs:
            v.co.z -= k * s_ * (v.co.x - mx)


for n, k in (("Zack", .9), ("Runner", 1.3), ("Clerk", 1.2)):
    soften(bpy.data.objects[n + "_Brows"], k)

# ---- flyer
G.col, G.parent, G.prefix, G.xf = FX, None, "Flyer_", Matrix()
fly = empty("Flyer", None)
G.parent = fly
g = Geo()
nx, nz = 6, 8
v = [V(((i / nx - .5) * 1.95, .10 * math.sin(i / nx * pi), (k / nz - .5) * 2.3)) for k in range(nz + 1) for i in range(nx + 1)]
v += [q + V((0, .02, 0)) for q in v]
m_ = (nx + 1) * (nz + 1)
f = [(k * (nx + 1) + i, k * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i) for k in range(nz) for i in range(nx)]
g.add(v, f + [tuple(m_ + q for q in reversed(t)) for t in f])
done("Paper", g, mat("Set_FlyerPaper", "#FFF1CF", .8))
text("Title", "BAKERY", .3, (0, -.02, .62), mat("Set_FlyerInk", "#C2452F", .7), extrude=.004)
text("L1", "FREE", .34, (0, -.02, .1), mat("Set_FlyerInk2", "#7A4A2B", .7), extrude=.004)
text("L2", "CUPCAKE!", .25, (0, -.02, -.3), bpy.data.materials["CH_Set_FlyerInk2"], extrude=.004)
G.parent = None
flyT = {}


def flyer(f, p, r=(0, 0, 0), it='BEZIER'):
    for i in range(3):
        flyT.setdefault(("location", i), []).append((f, p[i], it))
        flyT.setdefault(("rotation_euler", i), []).append((f, rad(r[i]), it))


# ---- helpers
def look(a, *ks):
    """(frame, up/down, side): negative x looks up"""
    for f, x, z in ks:
        a.turn("Head", f, x=x, z=z)


def laugh(a, f0, f1, seed=0):
    r = random.Random(a.name + str(f0) + str(seed))
    is_r = a.base == "Ruby"
    if not is_r:
        a.show_open(f0, False), a.show_open(f1 + 1, False)
        for n in ("Mouth", "MouthEdge", "MouthInner", "Teeth", "Tongue", "Grin", "ToothLines"):
            if bpy.data.objects.get(f"{a.name}_{n}"):
                a.show(n, f0, False)
        for n in ("MouthEdge", "MouthInner", "Teeth", "Tongue"):
            a.show("Laugh" + n, f0, True), a.show("Laugh" + n, f1 + 1, False)
    for n in (("MouthEdge", "MouthInner", "Teeth", "Tongue") if is_r else ("LaughMouthEdge", "LaughMouthInner", "LaughTeeth", "LaughTongue")):
        for k, f in enumerate(range(f0, f1 + 1, 4)):
            a.keysh.setdefault(n, []).append((f, .02 if k % 2 == 0 else .32, 'BEZIER'))
        a.keysh[n].append((f1 + 2, 0, 'BEZIER'))
    ph = r.randrange(4)
    for k, f in enumerate(range(f0, f1 + 1, 5)):
        up = (k + ph) % 2
        a.turn("Spine", f, x=-7 if up else 5), a.move("Hips", f, (0, 0, -.02 if up else -.16))
        if k % 2 == 0:
            a.turn("Head", f, x=r.uniform(-16, -6) if (k // 2) % 2 else r.uniform(4, 12), y=r.uniform(-7, 7), z=a.look + r.uniform(-6, 6))


def ground(y):
    """height of the Town Hall steps at x near 0"""
    k = (y - 36) / .9
    return 0 if y < 36 else min(2.03, .23 + .36 * int(k))


def on_steps(a, f0, f1):
    p0, p1 = at(a.loc, f0), at(a.loc, f1)
    a.loc = [k for k in a.loc if not f0 <= k[0] <= f1]
    for f in range(f0, f1 + 1, 3):
        p = p0.lerp(p1, (f - f0) / (f1 - f0))
        s_ = (ground(p.y - .5) + ground(p.y + .5)) / 2
        a.loc.append((f, V((p.x, p.y, s_)), 'LINEAR'))


def pocket_free(f):
    leo.show("Hand_R", f, True), leo.show("Hand_L", f, True)


A7, BC = V((math.cos(rad(17)), math.sin(rad(17)), 0)), V((-.72, .16, 0))
B0 = zack.bones["Skateboard"].bone.head_local


def board(f, on):
    for o in zack.meshes:
        if "_Board_" in o.name:
            zack.show(o.name[5:], f, on)


for a in A.values():
    a.worried = False
zfoot = zack.neutral["IK_Foot.R"]

# ================================================================ SHOTS
# 5A  snow of light
cam["5A"] = Cam("5A", 24, [(0, (4, -37, 21), (0, 24, 40)), (26, (4, -37, 21), (0, 24, 39)), (110, (3.4, -31, 8.6), (0, 2, 5.6)), (143, (3.2, -30, 8.0), (0, 2, 5.6))])
for a, p, q, yaw, st, en in ((suit, (-22, 6), (-13.5, 0), 14, 0, 92), (woman, (22, -14), (13.5, -12.5), -8, 0, 84), (runner, (-20, -17), (-12, -14.5), 24, 0, 76), (charm, (16, 8), (9.6, -3), -14, 0, 90), (banker, (21, 14), (15.5, 3), -20, 0, 88), (clerk, (-13, 16), (-7.6, 4), 10, 0, 96), (cafe, (-26, -6), (-18, -6.5), 20, 0, 80)):
    a.enter("5A")
    a.walk(F("5A", st), F("5A", en), p, q, cycle=30, arms=0 if a in (suit, banker, woman) else 12)
    a.pos(F("5A", en + 14), *q, yaw)
    r_ = random.Random(a.name)
    look(a, (F("5A"), 0, 0), (F("5A", 50 + r_.randrange(16)), -10, 0), (F("5A", 92), -26, r_.uniform(-14, 14)), (F("5A", 143), -28, r_.uniform(-14, 14)))
for a, x, yaw in ((ruby, -3.4, 6), (leo, .2, 0), (zack, 3.9, -8)):
    a.enter("5A"), a.pos(F("5A"), x, -10.4 - (a is leo) * .5, yaw)
    look(a, (F("5A"), -26, 0), (F("5A", 100), -24, 0), (F("5A", 122), 0, -20 if a is zack else 18 if a is ruby else 10), (F("5A", 143), 0, -20 if a is zack else 18 if a is ruby else 10))
board(F("5A"), False)

# 5B  empty air
cam["5B"] = Cam("5B", 50, [(0, (9.4, -31.5, 7.0), (9.2, -14, 7.2)), (119, (9.4, -29.0, 7.0), (9.2, -14, 7.3))], shake=.002, focus=runner.rig, fstop=1.6)
runner.enter("5B"), charm.enter("5B"), banker.enter("5B")
banker.pos(F("5B"), 14.6, -1, -16), look(banker, (F("5B"), -24, 8), (F("5B", 119), -26, -10))
runner.pos(F("5B"), 6.9, -14, 14), charm.pos(F("5B"), 11.4, -14.2, -16)
look(runner, (F("5B"), -8, 0), (F("5B", 14), -28, 0), (F("5B", 72), -26, 6), (F("5B", 86), 2, 26), (F("5B", 119), 0, 28))
look(charm, (F("5B"), -24, 4), (F("5B", 30), -28, -6), (F("5B", 76), -24, 0), (F("5B", 92), 0, -26), (F("5B", 119), 2, -28))
runner.rest_hand("R", F("5B", 14)), runner.reach("R", F("5B", 28), (-1.25, -.5, 7.9), (.2, 0, 1))
for k, x in ((38, -.8), (47, -1.6), (56, -.8), (64, -1.5)):
    runner.reach("R", F("5B", k), (x, -.5, 8.0), (.2, 0, 1))
runner.reach("R", F("5B", 86), (-1.9, -1.3, 4.7), (-.4, -.7, .3)), runner.reach("R", F("5B", 119), (-1.9, -1.3, 4.7), (-.4, -.7, .3))
charm.reach("L", F("5B", 24), (1.4, -.5, 7.4), (0, 0, 1)), charm.reach("L", F("5B", 40), (.9, -.5, 7.7), (0, 0, 1)), charm.reach("L", F("5B", 54), (1.5, -.5, 7.6), (0, 0, 1)), charm.reach("L", F("5B", 78), (1.3, -1.2, 5.0), (-.2, -.5, .7)), charm.reach("L", F("5B", 119), (1.3, -1.2, 5.0), (-.2, -.5, .7))
runner.show_open(F("5B"), True), runner.show_open(F("5B", 74), False)
laugh(charm, F("5B", 92), F("5B", 117))

# 5C  just an ordinary man
cam["5C"] = Cam("5C", 35, [(0, (4.2, 24.5, 3.4), (0, 40, 7.0)), (143, (3.4, 14.5, 4.4), (0, 30.5, 6.3))], shake=.003, focus=vance.rig, fstop=2.4)
for a, x in ((copA, -3.0), (vance, 0), (copB, 3.0)):
    a.enter("5C")
    a.walk(F("5C"), F("5C", 143), (x, 40.6), (x, 28.6), cycle=30 if a is vance else 28, arms=0, bounce=.06, lift=.45)
    on_steps(a, F("5C"), F("5C", 143))
vance.worried = True
for k in range(0, 144, 24):
    for s_, q in (("L", 1), ("R", -1)):
        vance.reach(s_, F("5C", k), (q * .62, -1.5, 3.62 + .05 * (k // 24 % 2)), (-q * .35, -.8, -.3))
vance.turn("Spine", F("5C"), x=7), vance.turn("Spine", F("5C", 143), x=8)
look(vance, (F("5C"), 12, 0), (F("5C", 40), 8, 22), (F("5C", 58), 6, -20), (F("5C", 76), -26, 0), (F("5C", 104), -28, 5), (F("5C", 122), 14, 0), (F("5C", 143), 16, 0))
vance.show_open(F("5C"), False), vance.show_open(F("5C", 72), True)
for a, s_, q in ((copA, "L", 1), (copB, "R", -1)):
    a.reach(s_, F("5C"), (q * 1.55, -.35, 4.5), (q * .8, -.3, .1)), a.reach(s_, F("5C", 143), (q * 1.55, -.35, 4.5), (q * .8, -.3, .1))
    o_ = "R" if s_ == "L" else "L"
    a.reach(o_, F("5C"), (-q * 1.65, -.1, 3.3), (0, -.2, -1)), a.reach(o_, F("5C", 143), (-q * 1.65, -.1, 3.3), (0, -.2, -1))
    look(a, (F("5C"), 2, 0), (F("5C", 60), 2, q * 14), (F("5C", 90), 0, 0))
for a, x, y, yaw in ((woman, -9.5, 32, 60), (cafe, 9.0, 33.5, -62)):
    a.enter("5C"), a.pos(F("5C"), x, y, yaw), look(a, (F("5C"), 0, 10), (F("5C", 143), 0, -24 if a is woman else 24))

# 5D  walking and laughing
LY, RY, ZY = -16.0, -11.7, -20.0
cam["5D"] = Cam("5D", 35, [(0, (-20.5, -16.6, 5.0), (-4, -16, 6.0), 'LINEAR'), (119, (-31.5, -16.6, 5.0), (-15, -16, 6.0), 'LINEAR')], shake=.004)
for a, y, x0 in ((leo, LY, -3.6), (ruby, RY, -4.0), (zack, ZY, -4.2)):
    a.enter("5D")
    a.walk(F("5D"), F("5D", 119), (x0, y), (x0 - 11, y), cycle=30 if a is not zack else 32, arms=0 if a is leo else 12, bounce=.1)
    for tr in (a.loc,):
        tr[-1] = (tr[-1][0], tr[-1][1], 'LINEAR')
ruby.look, leo.look, zack.look = -22, 6, 26
board(F("5D"), True)
hold = (Matrix.Rotation(rad(80), 3, 'Y') @ Matrix.Rotation(rad(-17), 3, 'Z')).to_quaternion()


def carry(f0, f1):
    for f in (f0, f1):
        zack.L.setdefault("Skateboard", []).append((f, V((-2.1, -.4, 3.2)) - B0, 'BEZIER')), zack.R.setdefault("Skateboard", []).append((f, hold, 'BEZIER'))
        zack.reach("R", f, (-1.95, -.4, 3.6), (0, -.2, -1))


carry(F("5D"), F("5D", 119))
laugh(ruby, F("5D", 8), F("5D", 60)), laugh(leo, F("5D", 26), F("5D", 84)), laugh(zack, F("5D", 14), F("5D", 74))
for a in (leo, ruby, zack):                              # keep the walk's own hips, only the chest and head laugh
    f0, f1 = SHOTS["5D"]
    ks = [k for k in a.L["Hips"] if f0 <= k[0] <= f1]
    a.L["Hips"] = [k for k in a.L["Hips"] if not f0 <= k[0] <= f1] + [k for k in ks if abs((k[0] - f0) / (a is zack and 4 or 3.75) % 1) < 1e-6]
look(ruby, (F("5D", 90), 0, -24), (F("5D", 119), 0, -10)), look(leo, (F("5D", 100), 0, 14), (F("5D", 119), 0, 0)), look(zack, (F("5D", 90), 0, 24), (F("5D", 119), 0, 6))

# 5E  kickflip
ZL = -19.0
cam["5E"] = Cam("5E", 28, [(0, (-15.5, -36, 3.2), (-11, -19, 5.2)), (34, (-15.5, -36, 3.2), (-11.5, -19, 5.2)), (74, (-16.5, -36, 3.2), (-17, -19, 6.4)), (100, (-18, -36, 3.2), (-21, -19, 5.4)), (119, (-18.4, -36, 3.2), (-22, -19, 5.4))], shake=.003)
zack.enter("5E"), leo.enter("5E"), ruby.enter("5E")
board(F("5E"), True)
leo.pos(F("5E"), -20.4, -11.6, -4), ruby.pos(F("5E"), -16.6, -11.8, 6)
look(leo, (F("5E"), 4, 34), (F("5E", 40), 4, 30), (F("5E", 70), -4, 12), (F("5E", 98), 4, -10)), look(ruby, (F("5E"), 4, 22), (F("5E", 40), 4, 20), (F("5E", 70), -4, -8), (F("5E", 98), 4, -30))
laugh(leo, F("5E", 86), F("5E", 112)), laugh(ruby, F("5E", 84), F("5E", 114))
X = lambda k: -10.5 - 11.5 * (0 if k < 34 else (1 - (1 - min((k - 34) / 76, 1)) ** 1.7))
for k in range(0, 120, 3):
    u = (k - 54) / 28
    h = 4 * u * (1 - u) * 3.1 if 0 <= u <= 1 else 0
    f = F("5E", k)
    zack.loc.append((f, V((X(k), ZL, h)), 'LINEAR'))
zack.yaw.append((F("5E"), -17, 'BEZIER'))
carry(F("5E"), F("5E", 8))
for k, p, q in ((18, V((-.72, .0, .75)), Matrix.Rotation(rad(14), 3, 'Y').to_quaternion()), (22, B0 + V((0, 0, .16)), Matrix.Rotation(rad(-6), 3, 'Y').to_quaternion()), (25, B0, Quaternion()), (56, B0, Quaternion())):
    zack.L["Skateboard"].append((F("5E", k), p - B0, 'BEZIER')), zack.R["Skateboard"].append((F("5E", k), q, 'BEZIER'))
for k in range(58, 79, 2):
    w = min(max((k - 59) / 16, 0), 1)
    zack.R["Skateboard"].append((F("5E", k), Matrix.Rotation(rad(-360 * w), 3, A7).to_quaternion(), 'LINEAR')), zack.L["Skateboard"].append((F("5E", k), V((0, 0, -.35 * math.sin(pi * w))), 'LINEAR'))
zack.reach("R", F("5E", 14), (-1.7, -.9, 3.2), (0, -.4, -1)), zack.rest_hand("R", F("5E", 28))
NL, NR = zack.neutral["IK_Foot.L"][0], zfoot[0]
for k, l, r in ((0, V((0, 0, 0)), V((0, 0, .1))), (8, V((0, 0, 0)), V((0, 0, .1))), (14, V((0, 0, 0)), V((.5, .5, .5))), (26, V((0, 0, 0)), V((.4, .4, .3))), (30, V((-.3, .5, 1.0)), V((0, 0, .62))), (34, V((-.72, 1.0, .6)), V((0, 0, .6)))):
    zack.L.setdefault("IK_Foot.L", []).append((F("5E", k), NL + l, 'BEZIER')), zack.L.setdefault("IK_Foot.R", []).append((F("5E", k), NR + r, 'BEZIER'))
for k, hip, tuck in ((0, 0, 0), (26, -.1, 0), (36, -.5, 0), (50, -1.0, 0), (56, -.2, .1), (68, -.35, .75), (78, -.2, .15), (84, -1.05, 0), (96, -.45, 0), (119, -.3, 0)):
    f = F("5E", k)
    zack.L.setdefault("Hips", []).append((f, V((-.5 if k >= 36 else -.1, .15, hip)), 'BEZIER'))
    if k > 34:
        zack.L["IK_Foot.R"].append((f, NR + V((0, 0, .6 + tuck)), 'BEZIER')), zack.L["IK_Foot.L"].append((f, NL + V((-.72, 1.0, .6 + tuck)), 'BEZIER'))
        out = 32 if 50 < k < 86 else 16
        zack.turn("UpperArm.L", f, y=-out - 18), zack.turn("UpperArm.R", f, y=out + 22)
    zack.turn("Spine", f, x=14 if hip < -.4 else 4)
look(zack, (F("5E"), 12, -8), (F("5E", 24), 22, -14), (F("5E", 40), 4, -40), (F("5E", 70), 14, -20), (F("5E", 90), 2, -30), (F("5E", 106), -2, 14), (F("5E", 119), -2, 16))

# 5F  never needed the number
cam["5F"] = Cam("5F", 50, [(0, (-19.4, -33.6, 6.8), (-21.9, -19, 7.1)), (155, (-19.9, -31.6, 6.9), (-21.9, -19, 7.3))], shake=.002, focus=zack.rig, fstop=1.6)
zack.enter("5F"), leo.enter("5F"), ruby.enter("5F")
board(F("5F"), True)
leo.pos(F("5F"), -28.2, -12.6, 24), ruby.pos(F("5F"), -18.4, -11.8, -16)
look(leo, (F("5F"), 0, 0), (F("5F", 155), 0, 4)), look(ruby, (F("5F"), 0, 0), (F("5F", 155), 0, -4))
zack.pos(F("5F"), -22, ZL, 6)
for s_, o in (("L", V((-.72, 1.0, .6))), ("R", V((0, 0, .6)))):
    n = zack.neutral["IK_Foot." + s_][0]
    zack.L["IK_Foot." + s_].append((F("5F"), n + o, 'BEZIER'))
zack.L["Hips"].append((F("5F"), V((-.5, .15, -.12)), 'BEZIER'))
zack.look = 8
look(zack, (F("5F"), 0, 6), (F("5F", 12), -24, 0), (F("5F", 34), -26, 6), (F("5F", 46), 0, 8))
zack.show_open(F("5F"), False)
zack.talk(F("5F", 14), F("5F", 24)), zack.talk(F("5F", 32), F("5F", 86), 1), zack.talk(F("5F", 98), F("5F", 142), 2)
zack.rest_hand("R", F("5F", 34)), zack.rest_hand("L", F("5F", 34))
for k, y, z in ((50, -1.4, 4.9), (84, -1.5, 5.0), (104, -1.3, 5.3), (140, -1.3, 5.2)):
    for s_, q in (("L", 1), ("R", -1)):
        zack.reach(s_, F("5F", k), (q * 2.2, y, z), (q * .5, -.6, .6))
for s_, q in (("L", 1), ("R", -1)):
    zack.reach(s_, F("5F", 155), (q * 1.9, -.8, 4.2), (q * .4, -.7, -.2))

# 5G  the flyer
RP, LP5 = V((-20.6, -13.2, 0)), V((-24.6, -13.0, 0))
cam["5G"] = Cam("5G", 50, [(0, (-22.4, -30.5, 6.6), (-22.5, -13, 6.9)), (128, (-22.2, -28.6, 6.7), (-22.3, -13, 7.0)), (167, (-22.0, -28.2, 6.7), (-22.2, -13, 7.0))], shake=.002, focus=ruby.rig, fstop=1.8)
ruby.enter("5G"), leo.enter("5G")
YR, YL = -26, 24
ruby.pos(F("5G"), RP.x, RP.y, YR), leo.pos(F("5G"), LP5.x, LP5.y, YL)
ruby.look = -16
look(ruby, (F("5G"), -4, -14), (F("5G", 10), -22, -4), (F("5G", 30), -20, 0), (F("5G", 42), 0, -18))
ruby.talk(F("5G", 6), F("5G", 48)), ruby.talk(F("5G", 60), F("5G", 126), 1)
look(leo, (F("5G"), 0, 18), (F("5G", 60), 2, 20), (F("5G", 120), 0, 18), (F("5G", 142), 0, 22), (F("5G", 154), 4, 24))
face = lambda yaw, P, y=-1.02, z=6.9: P + Rz(yaw) @ (V((0, y, z)) * .95)
fp = face(YR - 14, RP)
for k, p, r in ((0, V((-6, -19, 1.2)), (80, 0, 0)), (112, V((-6, -19, 1.2)), (80, 0, 0)), (122, V((-11, -18, 5.2)), (200, 60, 30)), (130, V((-14, -17.5, 9.6)), (330, 150, 80)), (138, V((-17.4, -16.6, 8.0)), (360, 260, 40)), (145, fp, (360, 360, YR - 14))):
    flyer(F("5G", k), p, r, 'BEZIER')
flyer(F("5G", 167), fp, (354, 366, YR - 14))
for k, x, s_ in ((143, 0, 0), (147, -16, -7), (156, -8, -3), (167, -6, -2)):
    ruby.turn("Head", F("5G", k), x=x, z=-14), ruby.turn("Spine", F("5G", k), x=s_)
ruby.reach("R", F("5G", 142), (-2.0, -.9, 3.4), (-.2, -.7, -.5)), ruby.reach("R", F("5G", 150), (-2.1, -1.2, 5.6), (-.4, -.5, .7)), ruby.reach("R", F("5G", 167), (-2.1, -1.2, 5.5), (-.4, -.5, .7))
leo.show_open(F("5G", 146), True)

# 5H  laughing
cam["5H"] = Cam("5H", 35, [(0, (-20.6, -30.2, 6.4), (-20.8, -13, 6.4)), (107, (-20.6, -28.4, 6.4), (-20.8, -13, 6.6))], shake=.004)
for a in (leo, ruby, zack):
    a.enter("5H")
ruby.pos(F("5H"), RP.x, RP.y, -6), leo.pos(F("5H"), LP5.x, LP5.y, 22), zack.pos(F("5H"), -16.4, -13.4, -22)
board(F("5H"), False)
fh = face(-6, RP)
hd = RP + Rz(-6) @ (V((-1.75, -1.75, 5.0)) * .95)
flyer(F("5H"), fh, (0, 0, -6)), flyer(F("5H", 14), fh, (0, 0, -6)), flyer(F("5H", 24), hd + V((0, 0, .8)), (-14, 8, 10)), flyer(F("5H", 107), hd + V((0, 0, .8)), (-10, 4, 6))
ruby.reach("R", F("5H"), (-2.1, -1.2, 5.6), (-.3, -.5, .7)), ruby.reach("R", F("5H", 12), (-.75, -1.45, 6.4), (.3, .1, .9)), ruby.reach("R", F("5H", 24), (-1.75, -1.7, 4.9), (.1, -.3, .9)), ruby.reach("R", F("5H", 107), (-1.75, -1.7, 4.9), (.1, -.3, .9))
look(ruby, (F("5H"), -6, 0), (F("5H", 14), -4, 0), (F("5H", 22), 14, -20))
ruby.look, leo.look, zack.look = 0, 16, -16
laugh(ruby, F("5H", 32), F("5H", 106)), laugh(leo, F("5H", 8), F("5H", 102)), laugh(zack, F("5H", 4), F("5H", 106))
for k in (0, 107):
    for s_, q in (("L", 1), ("R", -1)):
        zack.reach(s_, F("5H", k), (q * .8, -1.15, 4.2), (-q * .7, -.1, .1))

# 5I  our own luck
cam["5I"] = Cam("5I", 50, [(0, (-22.6, -27.4, 6.4), (-24.2, -13, 7.1)), (143, (-23.2, -24.4, 6.5), (-24.3, -13, 7.3))], shake=.002, focus=leo.rig, fstop=1.2)
leo.enter("5I"), ruby.enter("5I")
leo.pos(F("5I"), LP5.x, LP5.y, -14), ruby.pos(F("5I"), RP.x + .4, RP.y + 1.5, -34)
leo.look = -12
look(leo, (F("5I"), 6, 6), (F("5I", 22), -12, -14), (F("5I", 34), -14, -16))
leo.talk(F("5I", 38), F("5I", 84))
look(leo, (F("5I", 96), -14, -16), (F("5I", 143), -18, -18))
look(ruby, (F("5I"), 0, -10), (F("5I", 60), -4, -6), (F("5I", 110), -14, -10))

# 5J  into the sunset
cam["5J"] = Cam("5J", 24, [(0, (-9.5, -14.0, 5.2), (-30, -13.4, 6.4)), (40, (-9.0, -14.2, 5.6), (-31, -13.4, 6.6)), (143, (5.5, -16.5, 21.5), (-36, -12.6, 15.2))])
for a, y, x0, c in ((ruby, -10.2, -18.6, 30), (leo, -13.2, -18.2, 30), (zack, -16.2, -18.8, 32)):
    a.enter("5J")
    a.walk(F("5J"), F("5J", 143), (x0, y), (x0 - 12.5, y + (.4 if a is zack else -.6 if a is ruby else 0)), cycle=c, arms=0 if a is leo else 12, bounce=.09, yaw=-90)
board(F("5J"), True), carry(F("5J"), F("5J", 143))
look(leo, (F("5J"), 0, 0), (F("5J", 30), 0, -26), (F("5J", 62), 0, 24), (F("5J", 90), -6, 0)), look(ruby, (F("5J"), 0, 10), (F("5J", 40), 0, 30), (F("5J", 90), 0, 0)), look(zack, (F("5J"), 0, -10), (F("5J", 60), 0, -28), (F("5J", 100), 0, 0))

for a in A.values():
    if not a.shots:
        for o in a.meshes:
            o.hide_render = o.hide_viewport = True
        continue
    r_ = random.Random(a.name + "5")
    for f0, f1 in a.shots:
        f = f0 + r_.randrange(12, 40)
        while f < f1 - 4:
            a.blink(f)
            f += r_.randrange(50, 95)
    a.finish(cam)
g5, h5 = F("5G", 144), F("5H", 14)
for k_ in list(flyT):
    flyT[k_] = [q for q in flyT[k_] if not g5 <= q[0] <= h5]
prev = None
hb = ruby.rig.pose.bones["Head"]
for f in list(range(g5, SHOTS["5G"][1] + 1)) + list(range(F("5H"), h5 + 1)):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    M = ruby.rig.matrix_world @ hb.matrix @ hb.bone.matrix_local.inverted()
    base_ = Vector((rad(360), rad(360), rad(YR - 14))) if f < F("5H") else Vector((0, 0, rad(-6)))
    e_ = M.to_quaternion().to_euler('XYZ', Euler(prev or base_)) if f != F("5H") else M.to_quaternion().to_euler('XYZ', Euler(base_))
    prev = tuple(e_)
    P_ = M @ V((.05, -1.2, 6.95))
    for i in range(3):
        flyT[("location", i)].append((f, P_[i], 'LINEAR')), flyT[("rotation_euler", i)].append((f, e_[i], 'LINEAR'))
bake(fly, 'OBJECT', flyT, "Flyer")
for o in fly.children_recursive:
    window(o, [(F("5G", 114), SHOTS["5H"][1])])
clock[0].rotation_euler[1], clock[1].rotation_euler[1] = rad(200), rad(240)

# ================================================================ glowing snow
G.col, G.parent, G.prefix, G.xf = FX, None, "FX_", Matrix()
rnd = random.Random(31)
SN = [mat("FX_Snow" + n, c, .6, emit=1.1) for n, c in (("Gold", "#FFD873"), ("White", "#FFF6E0"), ("Cyan", "#9FEFFF"), ("Purple", "#D7A8FF"))]
LAST = SHOTS["5D"][1]
for i in range(16):
    g = Geo()
    for k in range(70):
        s_ = rnd.uniform(.03, .085)
        q = (rnd.uniform(-34, 34), rnd.uniform(-34, 40), rnd.uniform(1, 46))
        if any(math.hypot(q[0] - x, q[1] - y) < 9 for x, y in ((9.4, -28), (3.6, 22), (3.4, 15), (3.6, -31), (-20, -16.6), (-29, -16.6))):
            continue
        town.blob(g, q, s_, k, 1, .1)
    o = done(f"Snow{i:02d}", g, SN[i % 4])
    z0 = o.location.z
    sp_, x_ = rnd.uniform(.035, .06), rnd.uniform(-3, 3)
    bake(o, 'OBJECT', {("location", 2): [(BEG, z0, 'LINEAR'), (LAST, z0 - sp_ * (LAST - BEG), 'LINEAR')], ("location", 0): [(BEG + q * 88, o.location.x + x_ * math.sin(q * 1.3), 'BEZIER') for q in range(7)]}, o.name)
    vis = []                                             # they twinkle, and thin out as the shots go by
    stop = BEG + 150 + int((LAST - BEG - 150) * i / 15)
    f = BEG
    while f < stop:
        n = rnd.randrange(14, 40)
        vis.append((f, min(f + n, stop)))
        f += n + 3
    window(o, vis)

# ================================================================ golden hour
i = S1.index("def light(")
exec(compile(S1[i:S1.index("s0, s1 =", i)], "scene1.py", "exec"))
light("Sun", 'SUN', (-24, -15, 11), (0, 0, 0), 4.4, "#FFB067", 1.6)
light("SkyFill", 'SUN', (10, -24, 20), (0, 0, 0), .85, "#E9C9E6", 25, shadow=False)
light("Rim", 'SUN', (-20, 20, 12), (0, 0, 0), .9, "#FF9C6B", 6, shadow=False)
light("East", 'SUN', (26, -6, 14), (0, 0, 0), .5, "#B9B4F0", 20, shadow=False)
for o in TOWN.objects:                                   # low sun would leave the whole square in the shops' shade
    if any(k in o.name for k in ("Bakery", "Books", "Toys", "Cafe", "Hats", "Music", "Tailor")):
        o.visible_shadow = False
w = bpy.data.worlds.new("Sunset_Sky")
w.use_nodes = True
G.col, G.parent, G.prefix, G.xf = FX, None, "FX_", Matrix()
g = Geo()
town.blob(g, (0, 0, 0), 17, 1, 1, 0)
sun_ = done("SunDisc", g, mat("FX_SunDisc", "#FFF0B8", 1, emit=1.6))
sun_.location, sun_.visible_shadow = (-396, 22, 62), False
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
N, L = nt.nodes.new, nt.links.new
tc, sp, r, dt, r2, mx = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeVectorMath'), N('ShaderNodeValToRGB'), N('ShaderNodeMix')
L(tc.outputs['Generated'], sp.inputs[0]), L(sp.outputs['Z'], r.inputs[0])
e = r.color_ramp.elements
e[0].position, e[0].color, e[1].position, e[1].color = 0, lin("#FFC07A"), 1, lin("#5B6BB8")
for p, c in ((.1, "#FFA673"), (.26, "#F08E8E"), (.5, "#B683BE")):
    e.new(p).color = lin(c)
dt.operation = 'DOT_PRODUCT'
dt.inputs[1].default_value = V((-40, 2.6, 5)).normalized()
L(tc.outputs['Generated'], dt.inputs[0]), L(dt.outputs['Value'], r2.inputs[0])
e = r2.color_ramp.elements
e[0].position, e[0].color, e[1].position, e[1].color = .72, (0, 0, 0, 1), 1, (1, 1, 1, 1)
mx.data_type = 'RGBA'
L(r2.outputs[0], mx.inputs[0]), L(r.outputs[0], mx.inputs[6]), L(mx.outputs[2], bg.inputs[0])
mx.inputs[7].default_value = (1.75, .8, .3, 1)
bg.inputs[1].default_value = .62
cl = bpy.data.materials.get("CH_Set_Cloud") or next(m for m in bpy.data.materials if m.name.endswith("Cloud"))
b = next(n for n in cl.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Emission Color'].default_value = lin("#FFB08A")
hz = bpy.data.materials.new("FX_Haze")
hz.use_nodes = True
hz.node_tree.nodes.clear()
vol, vo = hz.node_tree.nodes.new('ShaderNodeVolumeScatter'), hz.node_tree.nodes.new('ShaderNodeOutputMaterial')
vol.inputs['Color'].default_value = lin("#FFD2A0")
vol.inputs['Density'].default_value = .0009
hz.node_tree.links.new(vol.outputs[0], vo.inputs['Volume'])
g = Geo()
box(g, (0, 0, 22), (110, 125, 44.5))
done("Haze", g, hz, smooth=False).display_type = 'BOUNDS'
scene.world = w

t = S1[S1.index(BAR + "output settings"):]
exec(compile(t.replace('"Scene1_TownSquare"', '"Scene5_Sunset"').replace("scene.frame_end = 24, 1, 1824", "scene.frame_end = 24, BEG, END").replace('cam["1A"]', 'cam["5A"]').replace("scene.frame_set(1)", "scene.frame_set(BEG)"), "scene1.py", "exec"))
