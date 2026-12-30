"""Scene 2, shots 2A-2G, 24 fps, frames 1825-2832. Run on top of Leo_Ruby_Zack.blend.
Reuses the animation tools, cast, light and sky of scene1.py, so keep the two files together."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
S1 = open(os.path.join(HERE, "scene1.py"), encoding="utf8").read()
BAR = "# ================================================================ "


def part(a, b=None, swaps=()):
    i = S1.index(a)
    s = S1[i:S1.index(b, i)] if b else S1[i:]
    for x, y in swaps:
        assert x in s, x
        s = s.replace(x, y)
    return compile(s, "scene1.py", "exec")


exec(compile(S1[:S1.index(BAR + "SHOTS")], "scene1.py", "exec"))        # tools, town, cast
SHOTS.update({"2A": (1825, 1968), "2B": (1969, 2112), "2C": (2113, 2256), "2D": (2257, 2376), "2E": (2377, 2496), "2F": (2497, 2664), "2G": (2665, 2832)})
F = lambda s, k=0: SHOTS[s][0] + k
cam = {}
END = 2832


def window(o, spans):
    d = {0: (0, 1, 'CONSTANT')}
    for a, b in sorted(spans):
        d[a] = (a, 0, 'CONSTANT')
        d[b + 1] = (b + 1, 1, 'CONSTANT')
    bake(o, 'OBJECT', {("hide_render", 0): list(d.values()), ("hide_viewport", 0): list(d.values())}, o.name + "_vis")


def glow(m, keys):
    """Animate how strongly a material glows."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    i = b.inputs.find('Emission Strength')
    bake(nt, 'NODETREE', {(f'nodes["{b.name}"].inputs[{i}].default_value', 0): keys}, m.name)


def slide(o, axis, keys):
    bake(o, 'OBJECT', {("location", axis): keys}, o.name)


# ================================================================ fountain that opens
TOWN = bpy.data.collections["Town"]
for n in ("Town_Fountain_FountainStone", "Town_Fountain_Water", "Town_Ground"):
    bpy.data.objects.remove(bpy.data.objects[n])
ST, WA = town.T("FountainStone", "#CFC6B6"), town.T("Water", "#4FB7DA")
DARK = mat("Set_Shaft", "#4A4542", .9, "#5C554F", 1.2, bump=.4, bscale=4)
G.col, G.parent, G.prefix, G.xf = TOWN, None, "Town_", Matrix()
HX, Y0, Y1 = 2.5, -4.0, 3.4                              # the opening


def arc(name, poly, a0, a1, m, seg=60):
    """Solid of revolution between two angles, with flat cut faces."""
    n = len(poly)
    P = lambda a, q: V((q[0] * math.cos(a), q[0] * math.sin(a), q[1]))
    A = [rad(a0 + (a1 - a0) * i / seg) for i in range(seg + 1)]
    v = [P(a, q) for a in A for q in poly]
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(seg) for j in range(n)]
    f = [q for q in f if not (poly[q[0] % n][0] == 0 and poly[q[3] % n][0] == 0)]
    k = len(f)
    for a in (A[0], A[-1]):
        b = len(v)
        v += [P(a, q) for q in poly]
        f.append(tuple(range(b, b + n)))
    o = mk(name, v, f, m)
    for p in list(o.data.polygons)[k:]:
        p.use_smooth = False
    return o


RIM = [(5.7, -.1), (5.7, .35), (5.3, .4), (5.2, 1.3), (5.5, 1.45), (5.5, 1.85), (4.7, 1.85), (4.7, -.1)]
arc("Rim", RIM, -61, 241, ST, 90)
gate = arc("RimGate", RIM, -119, -61, ST, 24)
PED = [(0, -.32), (1.3, -.32), (1.3, 1.6), (.8, 2.0), (.6, 3.4), (1.0, 3.8), (2.7, 4.3), (2.8, 4.7), (2.4, 4.7), (2.3, 4.45), (.5, 4.4), (.35, 5.6), (.6, 5.9), (1.2, 6.2), (1.2, 6.45), (.3, 6.4), (.3, 6.8), (.02, 7.3), (0, 7.3)]
halves = []
for q, a0 in ((1, -90), (-1, 90)):
    h = empty("FountainHalf_" + ("R" if q > 0 else "L"))
    G.parent = h
    n = "R" if q > 0 else "L"
    arc("Pedestal" + n, PED, a0, a0 + 180, ST, 36)
    arc("TierWater" + n, [(0, 4.5), (2.38, 4.5), (2.38, 4.6), (0, 4.6)], a0, a0 + 180, WA, 30)
    g = Geo()
    box(g, (q * HX / 2, (Y0 + Y1) / 2, -.54), (HX, Y1 - Y0, .42))
    for i in range(4):                                   # ribs on the sliding slabs
        box(g, (q * HX / 2, Y0 + 1 + i * 1.8, -.31), (HX - .3, .5, .06))
    done("Slab" + n, g, ST, smooth=False, bevel=.04)
    halves.append((h, q))
G.parent = None
# ground and basin floor with a hole
ang = sorted({2 * pi * i / 96 for i in range(96)} | {math.atan2(y + .3, x) % (2 * pi) for x in (-HX, HX) for y in (Y0, Y1)})


def ringmesh(name, inner, outer, m):
    v, f = [], []
    for a in ang:
        v += [inner(a), outer(a)]
    n = len(ang)
    for i in range(n):
        j = (i + 1) % n
        f.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    return mk(name, v, f, m, smooth=False)


def to_rect(a, z):
    c, s = math.cos(a), math.sin(a)
    t = min(HX / abs(c) if abs(c) > 1e-6 else 1e9, ((Y1 + .3) / s if s > 0 else (Y0 + .3) / s) if abs(s) > 1e-6 else 1e9)
    return V((c * t, -.3 + s * t, z))


disc = lambda r, z: lambda a: V((r * math.cos(a), r * math.sin(a), z))
ringmesh("Ground", disc(5.5, -.09), disc(210, -.09), town.T("Mortar", "#7D7264"))
ringmesh("BasinFloor", lambda a: to_rect(a, -.04), disc(5.6, -.04), ST)
ringmesh("BasinFloorEdge", lambda a: to_rect(a, -.04), lambda a: to_rect(a, -.32), ST)
for o in [o for o in TOWN.objects if o.name.startswith("Town_Cobble") and abs(o.location.x) < 2 and abs(o.location.y) < 2]:
    o.data = o.data.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() + o.location).to_2d().length < 5.55], context='FACES')
    bm.to_mesh(o.data)
    bm.free()
# stairs
g = Geo()
for i in range(23):
    box(g, (0, Y0 + .37 + i * .74, -.62 * (i + 1) - 1.5 + .25), (HX * 2, .74, 3.0))
done("Stairs", g, DARK, smooth=False, bevel=.05)
g = Geo()
for q in (-1, 1):
    box(g, (q * (HX + .3), 5, -9.4), (.6, 18.4, 17.2))
    for i in range(6):
        box(g, (q * (HX - .06), Y0 + 1.2 + i * 2.6, -9), (.24, .4, 16))
box(g, (0, Y1 + 5.6, -1.25), (HX * 2 + 1, 11.2, 1))
box(g, (0, 13.6, -9), (HX * 2 + 1, .5, 18))
box(g, (0, Y0 - .3, -9), (HX * 2 + 1, .6, 16.4))
done("Shaft", g, DARK, smooth=False)
water = Geo()
town.lathe(water, [(4.75, 1.35), (.0, 1.4)], 72)
water = done("BasinWater", water, WA)

# keystone that rises out of the rim, with the keyhole on its sloping top
key = empty("Keystone")
G.parent, G.prefix = key, "Key_"
KF, KB = V((0, -5.6, 2.3)), V((0, -4.5, 3.3))
yz = [(-5.6, 1.5), (-5.6, 2.3), (-4.5, 3.3), (-4.5, 1.5)]
mk("Block", [(x, y, z) for x in (-1, 1) for y, z in yz], [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], ST, smooth=False, bevel=.07)
up = (KB - KF).normalized()
nrm = V((0, -up.z, up.y))
mid = (KF + KB) / 2


def on_slope(name, poly, off, m, th=.03):
    v = [mid + V((x, 0, 0)) + up * y + nrm * o for o in (off, off - th) for x, y in poly]
    n = len(poly)
    return mk(name, v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, smooth=False)


def keyhole(k):
    r = .3 * k
    a0 = rad(-62)
    c = [(r * math.cos(a0 + (2 * pi - 2 * (rad(90) + a0)) * i / 30), .2 + r * math.sin(a0 + (2 * pi - 2 * (rad(90) + a0)) * i / 30)) for i in range(31)]
    w = .27 * k
    return c + [(-w, -.48 - .06 * (k - 1) * 5), (w, -.48 - .06 * (k - 1) * 5)]


KG, KP = mat("FX_KeyGlow", "#7DF3FF", .5, emit=1), mat("FX_KeyRim", "#B65CFF", .5, emit=1)
on_slope("Plate", rrect(1.6, 1.24, .14), .015, mat("Set_KeyPlate", "#8E8678", .85, bump=.3, bscale=8))
on_slope("Rim", keyhole(1.32), .03, KP)
on_slope("Hole", keyhole(1), .045, KG)
for s in (-1, 1):                                        # glowing lines carved beside it
    on_slope("Line" + "LR"[s > 0], [(s * .56, -.45), (s * .62, -.45), (s * .62, .3), (s * .5, .48), (s * .44, .48), (s * .56, .28)], .03, KP)
G.parent, G.prefix = None, "Town_"
kh = F("2D", 58)                                         # the spark lands
key_objs = [o for o in TOWN.objects if o.name.startswith("Key_")]
f2 = F("2F")
for o in key_objs:
    window(o, [(kh, f2 + 128)])
slide(key, 2, [(kh, -1.35, 'BEZIER'), (kh + 22, 0, 'BEZIER'), (f2 + 84, 0, 'BEZIER'), (f2 + 128, -2.6, 'BEZIER')])
rnd = random.Random(4)
for m, a in ((KG, 1.0), (KP, .9)):
    glow(m, [(kh, 2.5, 'LINEAR')] + [(k, a * rnd.uniform(.7, 1.15), 'LINEAR') for k in range(kh + 6, f2 + 34, 5)] + [(f2 + 36, 3, 'LINEAR'), (f2 + 60, 1, 'LINEAR')])
# the opening itself
j = random.Random(8)
for h, q in halves:
    ks = [(f2 + 66, 0, 'LINEAR')] + [(f2 + 66 + k, q * (HX * (k / 64) ** 1.3 + (j.uniform(-.03, .03) if k < 62 else 0)), 'LINEAR') for k in range(4, 65, 4)]
    slide(h, 0, ks)
slide(gate, 2, [(f2 + 82, gate.location.z, 'BEZIER'), (f2 + 130, gate.location.z - 2.05, 'BEZIER')])
slide(water, 2, [(f2 + 42, water.location.z, 'BEZIER'), (f2 + 66, .02, 'BEZIER')])
window(water, [(1, f2 + 66)])
window(bpy.data.objects["Town_Fountain_Jets"], [(1, F("2E", 119))])

# ================================================================ a bigger crowd
S = solid
variant("Vance", "Banker", {"Suit": S("SuitTan", "#A48A66", .75), "SuitLapel": S("SuitTanL", "#B39A76", .75), "Tie": S("TieGreen", "#3F7A58", .5), "HairBlack": S("HairSilver", "#B9B6B0", .45), "BrowBlack": S("BrowSilver", "#87847E", .6)}, drop=("Badge", "FaceLines"))
variant("Zack", "Clerk", {"ZackTee": S("TeeTeal", "#3FA7A0"), "HairEspresso": S("HairSand", "#C79A55", .45), "BrowEspresso": S("BrowSand", "#8A6733", .6), "DenimBlue": S("Khaki", "#A8946C"), "ZackShoe": S("ShoeNavy", "#2C4468", .6)}, drop=("Board", "SkaterPrint", "DenimWear", "Seams"))
variant("Ruby", "Cafe", {"RubyHoodie": S("KnitMint", "#69B58C"), "RubyRib": S("KnitMintD", "#569E77"), "RubyHood": S("KnitMint", "#69B58C"), "HairDark": S("HairAuburn", "#8A3F24", .4), "DenimLight": S("Cream", "#F1E6D2"), "DenimCuff": S("CreamD", "#E2D5BC"),
                         "RubyShoe": S("ShoePlum", "#6B4A63", .6), "RubyTongue": S("ShoePlum", "#6B4A63", .6)}, drop=("Ticket", "HairTies", "Blush"), bob=True)
A.update({n: Actor(n, b, 0) for n, b in (("Banker", "Vance"), ("Clerk", "Zack"), ("Cafe", "Ruby"))})
leo, ruby, zack, suit, woman, runner, charm, banker, clerk, cafe = (A[n] for n in ("Leo", "Ruby", "Zack", "SuitMan", "Woman", "Runner", "Charm", "Banker", "Clerk", "Cafe"))
woman.special["Woman_Splat"] = True

RP_, RF_, RR_, RT_ = mat("TickPlate", "#7E0D15", .5, emit=.5), mat("TickFlash", "#FF4A3C", .5, emit=.85), mat("TickRim", "#FF3A3F", .4, emit=1), mat("TickText", "#FFF0EC", .4, emit=.95)


def ticker(a, label, v0, v1, shot, unit="%", z=9.25, steps=20):
    """Red bar over a townsperson that counts down through the shot."""
    G.col, G.parent, G.prefix, G.xf = bpy.data.collections[a.name], a.rig, a.name + "_Tick", Matrix()
    f0, f1 = SHOTS[shot]
    w = len(f"{label}: {v0}{unit}") * .3 + .75
    new = []
    for n, m, y in (("Plate", RP_, 0), ("Flash", RF_, -.004)):
        g = Geo()
        prism(g, rrect(w, .84, .16), -.02, .03, (0, y, z))
        new.append(done(n, g, m, smooth=False))
    frame("Rim", w, .84, .16, (0, -.03, z), .035, RR_)
    new.append(G.col.objects[a.name + "_TickRim"])
    vals = [round(v0 + (v1 - v0) * i / (steps - 1)) for i in range(steps)]
    for i, v in enumerate(vals):
        new.append(text(f"N{i}", f"{label}: {v}{unit}", .52, (0, -.06, z), RT_, extrude=.02, font='bahnschrift.ttf', offset=.01))
    for o in new:
        pin(o, a.rig, "Sign")
        a.meshes.append(o)
        a.special[o.name] = False
    for o in list(a.meshes):
        if o.name.startswith(a.name + "_Bar"):
            a.show(o.name[len(a.name) + 1:], f0, False)
    a.show("TickPlate", f0, True), a.show("TickRim", f0, True)
    off = hash(label) % 5
    for k in range(f0 + 4 + sum(map(ord, label)) % 7, f1 - 3, 12):
        a.show("TickFlash", k, True), a.show("TickFlash", k + 4, False)
    for i in range(steps):
        t = f0 + round((f1 - f0) * i / steps)
        a.show(f"TickN{i}", t, True)
        if i < steps - 1:
            a.show(f"TickN{i}", f0 + round((f1 - f0) * (i + 1) / steps), False)


for a, l, v0, v1, u, z_ in ((suit, "POWER: Level", 42, 9, "", 9.25), (woman, "LUCK", 12, 1, "%", 9.25), (runner, "STAMINA", 94, 31, "%", 9.5), (charm, "CHARISMA", 77, 22, "%", 9.25),
                            (banker, "WEALTH", 88, 27, "%", 9.25), (clerk, "FOCUS", 71, 19, "%", 9.5), (cafe, "CHARM", 64, 18, "%", 9.25)):
    ticker(a, l, v0, v1, "2A", u, z_)
bpy.data.objects.update() if hasattr(bpy.data.objects, "update") else None

# ---- Ruby's bar goes on falling: 72 to 35
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Ruby"], rr, "Ruby_Drop", Matrix()
z = 9.35
for v in range(71, 34, -1):
    numbers[v] = drop(text(f"N{v}", f"LUCK: {v}%", .72, (0, -.09, z), bpy.data.materials["CH_DropText"], extrude=.03, offset=.006, bevel=.004))
g = Geo()
prism(g, rrect(4.4, 1.08, .2), -.03, .06, (0, 0, z))
o = done("Orange", g, mat("DropOrange", "#E8641C", .5, emit=.75), smooth=False)
o.data.transform(Matrix.Translation((0, -.006, 0)))
drop(o)


def luck(f, v):
    for o in old_sign:
        ruby.show(o.name[5:], f, False)
    for o in newbar:
        n = o.name[5:]
        if n.startswith("DropN"):
            ruby.show(n, f, n == f"DropN{v}")
        elif n in ("DropPlate", "DropRim"):
            ruby.show(n, f, True)


def flicker(shot, seed=1, dens=.5):
    r_ = random.Random(seed)
    f, f1 = SHOTS[shot]
    while f < f1 - 4:
        n = r_.choice((2, 3, 4, 6))
        ruby.show("DropOrange", f, r_.random() < dens)
        f += n


# ---- Zack's bar: 85 to 41, the fill shrinks and the green dims
G.col, G.parent, G.prefix = bpy.data.collections["Zack"], zack.rig, "Zack_Spd"
src = bpy.data.objects["Zack_SpeedText"]
sv = list(range(85, 40, -2))
if sv[-1] != 41:
    sv.append(41)
for v in sv:
    o = text(f"N{v}", f"SPEED: {v}%", .44, (0, 0, 0), bpy.data.materials["CH_NeonLight"], extrude=.02, font='bahnschrift.ttf', offset=.008)
    o.matrix_basis = src.matrix_basis
    pin(o, zack.rig, "Sign")
    zack.meshes.append(o)
    zack.special[o.name] = False
fill = bpy.data.objects["Zack_BarFill"]
fill.shape_key_add(name="Basis")
sk = fill.shape_key_add(name="Drained")
x0 = min(p.co.x for p in sk.data)
for p in sk.data:
    p.co.x = x0 + (p.co.x - x0) * 41 / 85


def speed(f, v):
    zack.show("SpeedText", f, False)
    for q in sv:
        zack.show(f"SpdN{q}", f, q == v)


b0, b1 = F("2B", 24), F("2B", 104)
bake(fill.data.shape_keys, 'KEY', {('key_blocks["Drained"].value', 0): [(b0, 0, 'LINEAR'), (b1, 1, 'LINEAR')]}, "Zack_BarFill")
for n in ("NeonGreen", "NeonLight", "BarFill"):
    m = bpy.data.materials["CH_" + n]
    e = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value
    glow(m, [(b0, e, 'LINEAR'), (F("2B", 60), e * .75, 'LINEAR'), (F("2B", 64), e * .2, 'LINEAR'), (F("2B", 68), e * .7, 'LINEAR'), (F("2B", 84), e * .5, 'LINEAR'), (F("2B", 88), e * .1, 'LINEAR'), (F("2B", 92), e * .4, 'LINEAR'), (b1, e * .22, 'LINEAR')])

# ================================================================ SHOTS
for a in A.values():
    a.worried = True


def noise_mod(o, amp, scale):
    ad = o.animation_data
    for i, fc in enumerate(ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves):
        m = fc.modifiers.new('NOISE')
        m.strength, m.scale, m.phase = amp, scale, 7.3 * i + 1


# 2A  handheld chaos
cam["2A"] = Cam("2A", 24, [(0, (2.6, -37.5, 6.6), (1.6, -12, 3.6)), (143, (4.4, -36.4, 6.3), (2.4, -12, 3.5))], shake=[(0, 143, .012, 4)])
noise_mod(cam["2A"].aim, 1.5, 11)
for a in A.values():
    a.enter("2A")
f0, f1 = SHOTS["2A"]
runner.walk(f0, f1, (-26, -23), (22, -25), cycle=12, arms=46, lean=16, lift=1.0, bounce=.2)
charm.walk(f0, f1, (28, -17.4), (-19, -19.6), cycle=12, arms=40, lean=14, lift=.9, bounce=.2)
suit.walk(f0, f1, (-15, 2), (-13, -29), cycle=13, arms=30, lean=14, lift=.9, bounce=.2)
woman.walk(f0, f1, (13, 6), (21, -25), cycle=13, arms=0, lean=12, lift=.9, bounce=.2)
for side, k in (("L", 1), ("R", -1)):
    for f in (f0, f1):
        woman.reach(side, f, (k * 1.0, -1.15, 3.75), (-k * .35, -.75, .55))
clerk.walk(f0, f1, (14, 9), (-27, 7.5), cycle=12, arms=44, lean=15, lift=1.0, bounce=.2)
banker.walk(f0, f1, (-9, 12), (-21, -17), cycle=13, arms=36, lean=14, lift=.9, bounce=.2)
for a in (runner, charm, suit, woman, clerk, banker):
    a.show_open(f0, True)
    for k in range(0, 143, 16):
        a.turn("Head", f0 + k, x=-4, z=18 if (k // 16) % 2 else -18)
CP = (10.4, -21.8)
cafe.pos(f0, *CP, -14)
cafe.show_open(f0, True)
cafe.reach("R", f0, (-1.15, -1.35, 4.9), (.1, -.8, .35)), cafe.reach("R", f0 + 36, (-1.15, -1.35, 4.9), (.1, -.8, .35)), cafe.reach("R", f0 + 44, (-1.6, -1.0, 6.3), (-.1, -.2, 1)), cafe.reach("R", f1, (-1.5, -1.0, 6.4), (.1, -.2, 1))
cafe.rest_hand("L", f0 + 38), cafe.reach("L", f0 + 48, (1.6, -1.0, 6.3), (.1, -.2, 1)), cafe.reach("L", f1, (1.5, -1.0, 6.4), (-.1, -.2, 1))
cafe.turn("Head", f0, x=2), cafe.turn("Head", f0 + 30, x=-16), cafe.turn("Head", f0 + 44, x=-10), cafe.turn("Head", f0 + 58, x=22, z=-14), cafe.turn("Head", f0 + 90, x=18, z=-10), cafe.turn("Head", f0 + 110, x=-12, z=30), cafe.turn("Head", f1, x=-10, z=-24)
cafe.move("Hips", f0 + 36, (0, 0, 0)), cafe.move("Hips", f0 + 43, (0, 0, .1)), cafe.move("Hips", f0 + 52, (0, 0, -.3)), cafe.move("Hips", f0 + 66, (0, 0, 0))
leo.pos(f0, 0, -16, 6)
leo.show("Hand_R", f0, True), leo.show("Hand_L", f0, True), leo.show_open(f0, True)
for side, q in (("L", 1), ("R", -1)):
    leo.reach(side, f0, (q * 2.4, -.95, 4.6), (q * .7, -.5, .45)), leo.reach(side, f0 + 90, (q * 2.2, -.95, 4.2), (q * .7, -.5, .45)), leo.reach(side, f1, (q * 2.2, -.95, 4.2), (q * .7, -.5, .45))
leo.turn("Head", f0, x=-16), leo.turn("Head", f0 + 40, x=-4, z=-34), leo.turn("Head", f0 + 90, x=-4, z=34), leo.turn("Head", f1, x=-12)
ruby.pos(f0, 8.2, -13, -36), ruby.show_open(f0, True)
ruby.turn("Head", f0, x=-8), ruby.turn("Head", f0 + 60, x=0, z=36), ruby.turn("Head", f1, x=-12)
for i in range(18):
    luck(f0 + i * 8, 72 - i)
zack.pos(f0, -10, -14, 34), zack.show_open(f0, True), speed(f0, 85)
zack.turn("Head", f0, x=-8), zack.turn("Head", f0 + 70, z=-40), zack.turn("Head", f1, z=20)
for a in (leo, ruby, zack, cafe):                        # the ground is moving under them
    r_ = random.Random(a.name)
    for k in range(0, 144, 9):
        a.turn("Spine", f0 + k, x=r_.uniform(-6, 5), y=r_.uniform(-5, 5))

# 2B  wading through cement
cam["2B"] = Cam("2B", 35, [(0, (-15.5, -32, 2.3), (-15.8, -14, 5.3)), (60, (-9.5, -31.6, 2.2), (-10.2, -14, 5.3)), (143, (-6.4, -31, 2.2), (-7.4, -14, 5.4))], shake=.004, focus=zack.rig, fstop=1.2)
zack.enter("2B"), clerk.enter("2B"), charm.enter("2B")
clerk.walk(F("2B"), F("2B", 143), (18, 8), (-20, 9), cycle=16, arms=40, lean=14, lift=.9)
charm.walk(F("2B"), F("2B", 143), (-24, 4), (12, -9), cycle=22, arms=20, lean=16)
for a in (clerk, charm):                                 # they keep their fallen numbers
    for o in a.meshes:
        n = o.name[len(a.name) + 1:]
        if n.startswith("Bar"):
            a.show(n, F("2B"), False)
        elif n in ("TickPlate", "TickRim", "TickN19"):
            a.show(n, F("2B"), True)
    a.show_open(F("2B"), True)
zack.show_open(F("2B"), True)
for k in range(0, 144, 6):                               # fast, then slower and slower
    u = k / 143
    zack.loc.append((F("2B", k), V((-19 + 12 * (1 - (1 - u) ** 2.2), -14, 0)), 'LINEAR'))
zack.yaw.append((F("2B"), 8, 'BEZIER'))
zack.yaw.append((F("2B", 143), 12, 'BEZIER'))
for i, v in enumerate(sv):
    speed(round(b0 + (b1 - b0) * i / (len(sv) - 1)) if i else F("2B"), v)
fb = zack.neutral["IK_Foot.R"][0]
for k, dx, up_ in ((0, .5, 0), (12, -.9, 0), (20, -.4, .5), (28, .6, .1), (32, .6, 0), (56, -.8, 0), (74, -.3, .4), (92, .5, .12), (102, .5, 0), (143, -.5, 0)):
    zack.move("IK_Foot.R", F("2B", k), (dx, -.55, up_))
for k in range(0, 144, 143):
    zack.L.setdefault("IK_Foot.L", []).append((F("2B", k), V((-1.25, .75, .6)), 'BEZIER'))
for k, h, l in ((0, -.45, 12), (12, -.6, 18), (28, -.45, 14), (56, -.8, 26), (92, -.6, 20), (120, -.95, 34), (143, -.9, 32)):
    zack.L.setdefault("Hips", []).append((F("2B", k), V((-.45, .1, h)), 'BEZIER'))
    zack.turn("Spine", F("2B", k), x=l, y=5 if k in (56, 120) else -3)
for k, a_ in ((0, 24), (28, -20), (60, 26), (100, -18), (143, 14)):
    zack.turn("UpperArm.L", F("2B", k), x=a_, y=-24), zack.turn("UpperArm.R", F("2B", k), x=-a_, y=24)
zack.look = 0
zack.turn("Head", F("2B"), x=-6, z=20), zack.turn("Head", F("2B", 20), x=8, z=4)
zack.talk(F("2B", 34), F("2B", 122))
zack.turn("Head", F("2B", 128), x=-30), zack.turn("Head", F("2B", 143), x=-32)

# 2C  Ruby
RQ = (7, -14.5)
cam["2C"] = Cam("2C", 50, [(0, (5.6, -28.2, 6.2), (6.9, -14.5, 7.15)), (143, (5.8, -27.9, 6.2), (6.9, -14.5, 7.2))], shake=[(0, 143, .007, 3), (40, 58, .02, 2), (100, 120, .02, 2)], focus=ruby.rig, fstop=.8)
ruby.enter("2C"), runner.enter("2C")
runner.walk(F("2C"), F("2C", 143), (24, -4), (-10, -3 - 6.5), cycle=18, arms=34, lean=14, lift=.9)
for o in runner.meshes:
    n = o.name[7:]
    if n.startswith("Bar"):
        runner.show(n, F("2C"), False)
    elif n in ("TickPlate", "TickRim", "TickN19"):
        runner.show(n, F("2C"), True)
runner.show_open(F("2C"), True)
ruby.pos(F("2C"), *RQ, -10)
ruby.show_open(F("2C"), True)
luck(F("2C"), 35), flicker("2C", 3)
ruby.shake = [(F("2C"), F("2C", 143), .035)]
ruby.look = -4
ruby.turn("Head", F("2C"), x=-22), ruby.turn("Head", F("2C", 14), x=-20), ruby.turn("Head", F("2C", 24), x=4)
ruby.talk(F("2C", 22), F("2C", 118))
ruby.turn("Head", F("2C", 126), x=20, z=6), ruby.turn("Head", F("2C", 143), x=16, z=-8)
for k in range(0, 144, 6):
    q = 1 if (k // 6) % 2 else -1
    amp = 2.2 if 40 <= k <= 60 or 100 <= k <= 122 else .8
    ruby.turn("Spine", F("2C", k), x=3, y=q * amp), ruby.move("Hips", F("2C", k), (q * amp * .02, 0, -.1 - (.12 if amp > 1 else 0)))
ruby.turn("UpperArm.R", F("2C", 34)), ruby.turn("UpperArm.R", F("2C", 46), y=34), ruby.turn("UpperArm.R", F("2C", 70), y=16), ruby.turn("UpperArm.R", F("2C", 104), y=38), ruby.turn("UpperArm.R", F("2C", 143), y=20)

# 2D  rack focus from Leo to the fountain
cam["2D"] = Cam("2D", 50, [(0, (5.0, -27.6, 7.7), (1.3, -16, 8.0)), (34, (5.0, -27.5, 7.7), (1.35, -16, 7.95)), (60, (5.1, -27.1, 7.7), (1.9, -16, 6.6)), (119, (5.1, -26.6, 7.7), (2.0, -16, 6.4))], shake=.003)
fo = bpy.data.objects.new("Focus_2D", None)
CAMS.objects.link(fo)
bake(fo, 'OBJECT', {("location", i): [(F("2D"), (.3, -16.9, 7)[i], 'BEZIER'), (F("2D", 54), (.3, -16.9, 7)[i], 'BEZIER'), (F("2D", 74), (0, -5.2, 2.8)[i], 'BEZIER')] for i in range(3)}, "Focus_2D")
c = cam["2D"].ob.data
c.dof.use_dof, c.dof.focus_object, c.dof.aperture_fstop = True, fo, .32
leo.enter("2D")
leo.pos(F("2D"), 0, -16, 22)
leo.turn("Head", F("2D"), x=-14, z=6), leo.turn("Head", F("2D", 20), x=4, z=4), leo.turn("Head", F("2D", 44), x=5, z=2), leo.turn("Head", F("2D", 60), x=0, z=66), leo.turn("Head", F("2D", 119), x=4, z=70)
leo.turn("Chest", F("2D", 46)), leo.turn("Chest", F("2D", 64), z=26), leo.turn("Chest", F("2D", 119), z=28)
leo.shake = [(F("2D", 40), F("2D", 60), .12)]

# 2E  follow me
cam["2E"] = Cam("2E", 35, [(0, (8.4, -31.5, 6.2), (1.6, -15.4, 6.4)), (22, (6.6, -28.2, 6.0), (1.5, -15.4, 6.6)), (76, (6.4, -27.8, 6.0), (1.5, -15.2, 6.5)), (119, (6.2, -27.2, 5.8), (.6, -8, 5.4))], shake=.005)
leo.enter("2E")
leo.pos(F("2E"), 0, -16, 58), leo.pos(F("2E", 70), 0, -16, 58)
leo.look = -22
leo.turn("Head", F("2E"), z=60), leo.turn("Head", F("2E", 12), z=-18)
leo.show_open(F("2E"), True)
leo.talk(F("2E", 12), F("2E", 68))
leo.show("Hand_L", F("2E"), True), leo.show("Hand_R", F("2E"), True)
leo.rest_hand("L", F("2E", 6)), leo.reach("L", F("2E", 18), (2.75, .75, 6.0), (.85, .5, .05))
for k in (28, 40, 52, 66):
    leo.reach("L", F("2E", k), (2.75 + (.12 if k in (28, 52) else 0), .75, 6.0), (.85, .5, .05))
leo.rest_hand("L", F("2E", 80))
leo.turn("Head", F("2E", 80), x=4, z=0)
leo.walk(F("2E", 80), F("2E", 116), (0, -16), (0, -7.9), cycle=13, arms=48, lean=18, lift=1.0, bounce=.22)

# 2F  the keyhole
cam["2F"] = Cam("2F", 28, [(0, (4.05, -.3, 2.25), (.1, -6.4, 5.0)), (34, (3.75, -1.1, 2.35), (.1, -6.2, 4.7)), (62, (3.6, -1.4, 2.4), (.1, -6.1, 4.5)), (104, (5.0, -6.6, 7.2), (-.3, -.6, .2)), (167, (4.2, -7.2, 8.0), (0, -.2, -1.0))], shake=[(34, 48, .02, 2), (64, 136, .009, 2)])
leo.enter("2F")
LY = -7.35
leo.pos(F("2F"), 0, LY, 180), leo.pos(F("2F", 74), 0, LY, 180), leo.pos(F("2F", 96), 0, LY - 1.2, 180)
leo.show("Hand_R", F("2F"), True), leo.show("Hand_L", F("2F"), True), leo.show_open(F("2F"), True)
leo.reach("R", F("2F"), (-1.7, -1.3, 5.2), (0, -.7, .5)), leo.reach("R", F("2F", 22), (-1.2, -1.6, 5.3), (.1, -.7, .5)), leo.reach("R", F("2F", 33), (-.28, -1.72, 3.55), (.12, -.62, -.6))
leo.reach("R", F("2F", 62), (-.28, -1.72, 3.55), (.12, -.62, -.6)), leo.reach("R", F("2F", 78), (-1.9, -1.0, 4.8), (-.4, -.5, .6)), leo.reach("R", F("2F", 167), (-1.9, -.9, 4.4), (-.5, -.5, .4))
leo.rest_hand("L", F("2F", 62)), leo.reach("L", F("2F", 78), (1.9, -1.0, 4.8), (.4, -.5, .6)), leo.reach("L", F("2F", 167), (1.9, -.9, 4.4), (.5, -.5, .4))
for k, h, l in ((0, -.1, 6), (22, -.1, 2), (33, -.75, 24), (62, -.75, 24), (76, -.1, -10), (100, 0, 2), (167, 0, 10)):
    leo.move("Hips", F("2F", k), (0, 0, h)), leo.turn("Spine", F("2F", k), x=l)
leo.turn("Head", F("2F"), x=8), leo.turn("Head", F("2F", 33), x=-2), leo.turn("Head", F("2F", 62), x=-6), leo.turn("Head", F("2F", 80), x=6), leo.turn("Head", F("2F", 167), x=18)

# 2G  at the edge
cam["2G"] = Cam("2G", 35, [(0, (.4, -32.5, 11.4), (.6, -5.5, 4.3)), (167, (.6, -29, 11.0), (1.2, -5, 3.9))], shake=.003)
for a in (leo, ruby, zack):
    a.enter("2G")
leo.show_open(F("2G"), True), ruby.show_open(F("2G"), True), zack.show_open(F("2G"), True)
leo.walk(F("2G"), F("2G", 44), (-3.6, -10.4), (-3.5, -7.7), cycle=30, arms=0)
ruby.walk(F("2G"), F("2G", 56), (4.4, -13.5), (3.3, -7.9), cycle=28, arms=0)
leo.turn("Head", F("2G"), x=14), leo.turn("Head", F("2G", 70), x=18, z=-14), leo.turn("Head", F("2G", 120), x=14, z=-46), leo.turn("Head", F("2G", 150), x=18, z=-10)
ruby.turn("Head", F("2G"), x=14), ruby.turn("Head", F("2G", 70), x=20, z=10), ruby.turn("Head", F("2G", 112), x=4, z=-52), ruby.turn("Head", F("2G", 167), x=14, z=-20)
luck(F("2G"), 35), flicker("2G", 9)
speed(F("2G"), 41)
for o in zack.meshes:                                    # the board stays behind
    if "_Board_" in o.name:
        zack.show(o.name[5:], F("2G"), False)
zack.neutral["IK_Foot.R"] = (zack.neutral["IK_Foot.R"][0], Quaternion())
zack.walk(F("2G"), F("2G", 74), (9.6, -20), (7.5, -10.8), cycle=34, arms=8, lean=14, bounce=.05, lift=.35)
for k in range(0, 75, 17):                               # limp: drops onto the bad leg every other step
    zack.turn("Chest", F("2G", k), y=9 if (k // 17) % 2 else -3, x=4)
zack.reach("R", F("2G"), (-1.55, -.5, 3.3), (.2, -.6, -.6)), zack.reach("R", F("2G", 74), (-1.55, -.5, 3.3), (.2, -.6, -.6)), zack.rest_hand("R", F("2G", 88))
zack.look = 52
zack.turn("Head", F("2G"), x=10, z=10), zack.turn("Head", F("2G", 40), x=8, z=30)
zack.talk(F("2G", 56), F("2G", 146))
zack.rest_hand("L", F("2G", 78)), zack.reach("L", F("2G", 92), (1.9, -1.5, 4.7), (.3, -.8, .3)), zack.reach("L", F("2G", 124), (2.0, -1.5, 4.9), (.4, -.8, .4)), zack.rest_hand("L", F("2G", 146))

for a in A.values():
    r_ = random.Random(a.name + "2")
    for f0, f1 in a.shots:
        f = f0 + r_.randrange(12, 40)
        while f < f1 - 4:
            a.blink(f)
            f += r_.randrange(50, 95)
    a.finish(cam)
for e, sp in ((clock[0], 1.1), (clock[1], 13)):          # the clock is still running backwards
    bake(e, 'OBJECT', {("rotation_euler", 1): [(1825, 0, 'LINEAR'), (END, -2 * pi * sp * 5, 'LINEAR')]}, e.name)

# ================================================================ effects
G.col, G.parent, G.prefix, G.xf = FX, None, "FX_", Matrix()
exec(part("# digital sparks", "# embers and glowing", [('[SHOTS["1D"], SHOTS["1E"], SHOTS["1M"], SHOTS["1N"]]', '[SHOTS[q] for q in ("2A", "2D", "2E", "2G")]'), ('[SHOTS["1D"], SHOTS["1N"]]', '[SHOTS["2A"], SHOTS["2D"]]')]))
exec(part("# embers and glowing", "# lightning from", [('storm = [(F("1K"), SHOTS["1N"][1])]', 'storm = [(1825, 2832)]'), ('f = F("1K") - ', 'f = 1825 - '), ("1830", "2840")]))

# coffee: cup, splash, puddle, steam
CUP, LID, COF = mat("FX_Cup", "#F7F1E6", .6), mat("FX_CupSleeve", "#A8703F", .8), mat("FX_Coffee", "#5A3018", .15)
piv = empty("CoffeeCup", None)
G.parent = piv
g = Geo()
town.lathe(g, [(.0, -.42), (.22, -.42), (.31, .4), (.34, .4), (.34, .46), (.27, .46), (.0, .3)], 24)
done("CupBody", g, CUP)
g = Geo()
town.lathe(g, [(.262, -.18), (.275, -.18), (.305, .2), (.29, .2)], 24)
done("CupSleeve", g, LID)
G.parent = None
fa = F("2A")
R_ = Matrix.Rotation(rad(-14), 3, 'Z')
hold = V((*CP, 0)) + R_ @ (V((-1.1, -1.95, 5.15)) * .95)
land = V((hold.x + .3, hold.y - .8, .32))
path = [(0, hold), (37, hold), (41, hold + V((.06, -.2, .15)))] + [(41 + i * 2, V((hold.x + .3 * i / 7, hold.y - .2 - .6 * i / 7, hold.z + .15 - (hold.z - .17) * (i / 7) ** 2))) for i in range(1, 8)] + [(60, land + V((.35, -.2, .7))), (66, land + V((.7, -.4, 0))), (80, land + V((1.3, -.5, 0))), (143, land + V((1.35, -.5, 0)))]
bake(piv, 'OBJECT', {**{("location", i): [(fa + k, p[i], 'LINEAR') for k, p in path] for i in range(3)},
                     ("rotation_euler", 0): [(fa + 37, 0, 'LINEAR'), (fa + 55, 1.3, 'LINEAR'), (fa + 66, 1.57, 'LINEAR')], ("rotation_euler", 2): [(fa + 55, 0, 'LINEAR'), (fa + 82, 2.4, 'BEZIER')]}, "CoffeeCup")
for o in piv.children:
    window(o, [SHOTS["2A"]])
g = Geo()
town.blob(g, (0, 0, 0), 1.25, 5, .02, .5)
o = done("Puddle", g, COF)
o.location = land + V((.3, -.2, -.29))
bake(o, 'OBJECT', {("scale", i): [(fa + 54, .05, 'BEZIER'), (fa + 64, .8, 'BEZIER'), (fa + 110, 1.15, 'BEZIER')] for i in range(2)}, "Puddle")
window(o, [(fa + 54, SHOTS["2A"][1])])
rnd = random.Random(12)
for i in range(26):
    g = Geo()
    town.blob(g, (0, 0, 0), rnd.uniform(.05, .13), i, 1.3)
    o = done(f"Drop{i:02d}", g, COF)
    a_, v_, up_ = rnd.uniform(0, 6.28), rnd.uniform(.03, .13), rnd.uniform(.12, .32)
    n = int(2 * up_ / .022) + 1
    bake(o, 'OBJECT', {("location", q): [(fa + 54 + k, (land.x + math.cos(a_) * v_ * k, land.y + math.sin(a_) * v_ * k, .12 + up_ * k - .011 * k * k)[q], 'LINEAR') for k in range(n + 1)] for q in range(3)}, o.name)
    window(o, [(fa + 54, fa + 54 + n)])
STEAM = mat("FX_Steam", "#E9EEF5", 1, emit=.35, alpha=.13)
for i in range(12):
    g = Geo()
    town.blob(g, (0, 0, 0), .32, i, 1.1, .4)
    o = done(f"Steam{i:02d}", g, STEAM)
    s_ = fa + 56 + i * 5
    p = land + V((rnd.uniform(-.5, 1.1), rnd.uniform(-.6, .3), -.1))
    bake(o, 'OBJECT', {**{("location", q): [(s_, p[q], 'LINEAR'), (s_ + 50, (p + V((rnd.uniform(-.4, .4), 0, 3.2)))[q], 'LINEAR')] for q in range(3)}, **{("scale", q): [(s_, .2, 'BEZIER'), (s_ + 26, 1.3, 'BEZIER'), (s_ + 50, .1, 'BEZIER')] for q in range(3)}}, o.name)
    window(o, [(s_, min(s_ + 50, SHOTS["2A"][1]))])

window(bpy.data.objects["Town_Clouds_Cloud"], [(1, F("2B") - 1), (F("2C"), END)])

# pebbles thrown up by the rumble
PEB = [mat("FX_Pebble0", "#8F8374", .9), mat("FX_Pebble1", "#B5A793", .9)]
rnd = random.Random(31)
for i in range(110):
    g = Geo()
    town.blob(g, (0, 0, 0), rnd.uniform(.035, .12), i, .75, .5)
    o = done(f"Pebble{i:03d}", g, PEB[i % 2])
    x, y = rnd.uniform(1.5, 11), rnd.uniform(-23.5, -12)
    T = {}
    f = F("2C") - rnd.randrange(20)
    while f < F("2C", 143):
        big = 40 <= f - F("2C") <= 58 or 98 <= f - F("2C") <= 118
        up_ = rnd.uniform(.42, .6) if big else rnd.uniform(.25, .5)
        n = max(int(up_ / .0125), 4)
        dx, dy = rnd.uniform(-.02, .02), rnd.uniform(-.02, .02)
        for k in range(0, n + 1, 2):
            for q, val in enumerate((x + dx * k, y + dy * k, .05 + max(up_ * k - .0125 * k * k, 0))):
                T.setdefault(("location", q), []).append((f + k, val, 'LINEAR'))
        x, y, f = x + dx * n, y + dy * n, f + n + rnd.randrange(1, 9)
    T[("rotation_euler", 0)] = [(F("2C"), 0, 'LINEAR'), (F("2C", 143), rnd.uniform(10, 30), 'LINEAR')]
    bake(o, 'OBJECT', T, o.name)
    window(o, [SHOTS["2C"]])

# the spark that finds the keyhole
LM = [mat("FX_BoltPurple", "#B95BFF", .6, emit=1.0), mat("FX_BoltCyan", "#5CEBFA", .6, emit=1.0), mat("FX_BoltCore", "#FFFFFF", .6, emit=1.0)]


def bolt(name, p, q, spans, seed, n=2, sag=1.6, w=1.0):
    rnd = random.Random(seed)
    gs = [Geo(), Geo(), Geo()]
    for b in range(n):
        pts = []
        for j_ in range(13):
            u = j_ / 12
            e = math.sin(pi * u)
            pts.append(V(p).lerp(V(q), u) + V((rnd.uniform(-.5, .5) * e, rnd.uniform(-.3, .3) * e, sag * e * (.5 + .4 * b) + rnd.uniform(-.4, .4) * e)))
        tube(None, pts, [.04 * w] + [.075 * w] * 11 + [.05 * w], into=gs[b % 2], m=1, seg=6)
        tube(None, pts, [.03 * w] * 13, into=gs[2], m=1, seg=6)
    for g, m, k in zip(gs, LM, "pcw"):
        if g.v:
            window(done(name + k, g, m), spans)


bar_at = V((.9, -15.8, 9.5))
kp = V((0, -5.35, 1.95))
for i in range(4):
    bolt(f"KeyBolt{i}", bar_at, kp, [(F("2D", 47 + i * 2 + 8 * r_), F("2D", 48 + i * 2 + 8 * r_)) for r_ in (0, 1)], 40 + i)
for i in range(3):
    bolt(f"KeyBoltE{i}", bar_at, kp + V((0, 0, .9)), [(F("2E", 26 + i * 2), F("2E", 27 + i * 2)), (F("2E", 50 + i * 2), F("2E", 51 + i * 2))], 60 + i)
rnd = random.Random(77)                                  # chips and sparks where it lands
for i in range(30):
    g = Geo()
    s_ = rnd.uniform(.03, .09)
    box(g, (0, 0, 0), (s_, s_, s_))
    o = done(f"Hit{i:02d}", g, (LM + PEB[:1])[i % 4], smooth=False)
    T = {}
    for st, c_ in ((kh, kp), (F("2F", 34), V((0, -5.1, 2.9)))):
        a_, v_, up_ = rnd.uniform(0, 6.28), rnd.uniform(.02, .11), rnd.uniform(.06, .2)
        for k in range(0, 23, 2):
            for q, val in enumerate((c_.x + math.cos(a_) * v_ * k, c_.y + math.sin(a_) * v_ * k, c_.z + up_ * k - .009 * k * k)):
                T.setdefault(("location", q), []).append((st + k, val, 'LINEAR'))
    bake(o, 'OBJECT', T, o.name)
    window(o, [(kh, kh + 22), (F("2F", 34), F("2F", 56))])

# ring wave
for i, (m, d0, ti) in enumerate(((LM[1], 0, 0), (LM[0], 5, 14), (LM[2], 2, -10), (LM[0], 11, 4), (LM[1], 15, -6))):
    g = Geo()
    pts = [(math.cos(2 * pi * k / 72), math.sin(2 * pi * k / 72), 0) for k in range(73)]
    tube(None, pts, .02 if i != 2 else .008, into=g, m=1, seg=8)
    o = done(f"Ring{i}", g, m)
    o.location, o.rotation_euler = (0, -5.1, 3.0), (rad(ti), rad(ti * .6), 0)
    a_ = F("2F", 34 + d0)
    bake(o, 'OBJECT', {("scale", q): [(a_, .2, 'LINEAR'), (a_ + 10, 4.5 if q < 2 else 6, 'LINEAR'), (a_ + 30, 26 if q < 2 else 3, 'LINEAR')] for q in range(3)}, o.name)
    window(o, [(a_, a_ + 28)])

# grit falling off the slabs while they grind apart
for i in range(70):
    g = Geo()
    town.blob(g, (0, 0, 0), rnd.uniform(.03, .1), i, .8, .5)
    o = done(f"Grit{i:02d}", g, PEB[i % 2])
    T = {}
    f = F("2F", 66) + rnd.randrange(16)
    while f < F("2F", 134):
        u = max((f - F("2F", 66)) / 64, 0) ** 1.3
        x, y, z0 = rnd.choice((-1, 1)) * (HX * min(u, 1) + rnd.uniform(0, .25)), rnd.uniform(-1.3, 1.3) if i % 3 else rnd.uniform(Y0, Y1), rnd.choice((4.2, 1.5, -.3)) if i % 3 else -.3
        n = 14
        for k in range(0, n + 1, 2):
            for q, val in enumerate((x, y, z0 - .02 * k * k)):
                T.setdefault(("location", q), []).append((f + k, val, 'LINEAR'))
        f += n + 1 + rnd.randrange(6)
    bake(o, 'OBJECT', T, o.name)
    window(o, [(F("2F", 66), F("2F", 150))])

# red glow standing in the stairwell
red = bpy.data.materials.new("FX_RedGlow")
red.use_nodes = True
nt = red.node_tree
nt.nodes.clear()
N, L_ = nt.nodes.new, nt.links.new
tc, sp, mr, pw, ml, st, em, ou = (N('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'MapRange', 'Math', 'Math', 'Value', 'Emission', 'OutputMaterial'))
mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = -5.5, 5.5, 1, 0
pw.operation, ml.operation = 'POWER', 'MULTIPLY'
pw.inputs[1].default_value = 1.7
st.name = "Level"
em.inputs[0].default_value = lin("#FF3B1C")
L_(tc.outputs['Object'], sp.inputs[0]), L_(sp.outputs['Z'], mr.inputs['Value']), L_(mr.outputs[0], pw.inputs[0]), L_(pw.outputs[0], ml.inputs[0]), L_(st.outputs[0], ml.inputs[1]), L_(ml.outputs[0], em.inputs[1]), L_(em.outputs[0], ou.inputs['Volume'])
bake(nt, 'NODETREE', {('nodes["Level"].outputs[0].default_value', 0): [(F("2F", 84), 0, 'BEZIER'), (F("2F", 150), .035, 'BEZIER'), (F("2G"), .035, 'BEZIER'), (F("2G", 110), .2, 'BEZIER')]}, "RedGlow")
g = Geo()
box(g, (0, (Y0 + Y1) / 2, -2.0), (HX * 2 - .05, Y1 - Y0 - .05, 11))
o = done("RedGlow", g, red, smooth=False)
o.display_type = 'BOUNDS'
window(o, [(F("2F", 84), END)])

# ================================================================ light, sky and settings, continuing from the storm
exec(part(BAR + "light and sky", None, [('cam["1A"].ob', 'cam["2A"].ob'), ("24, 1, 1824", "24, 1825, 2832"), ("Scene1_TownSquare", "Scene2_FountainOpens"), ("scene.frame_set(1)", "scene.frame_set(1825)")]))
light("Key", 'POINT', (0, -5.7, 3.9), None, 0, "#9A7BFF", .3, [(kh - 1, 0, 'CONSTANT'), (kh, 700, 'LINEAR'), (kh + 10, 160, 'LINEAR'), (F("2E", 119), 130, 'LINEAR'), (F("2F"), 14, 'LINEAR'), (F("2F", 32), 14, 'LINEAR'), (F("2F", 35), 170, 'LINEAR'), (F("2F", 44), 60, 'LINEAR'), (F("2F", 62), 25, 'LINEAR'), (F("2F", 100), 0, 'LINEAR')], [(kh, "#9A7BFF"), (F("2F", 34), "#7DE8FF"), (F("2F", 60), "#9A7BFF")], shadow=False)
light("Below", 'POINT', (0, 1.5, -5.5), None, 0, "#FF3A1C", .8, [(F("2F", 76), 0, 'BEZIER'), (F("2F", 150), 700, 'BEZIER'), (F("2G"), 700, 'BEZIER'), (F("2G", 110), 2600, 'BEZIER')])
light("BelowDeep", 'POINT', (0, 9, -10), None, 0, "#FF2A14", .8, [(F("2F", 76), 0, 'BEZIER'), (F("2F", 150), 900, 'BEZIER'), (F("2G", 110), 2200, 'BEZIER')])
light("BelowSpill", 'POINT', (0, -2.5, 1.2), None, 0, "#FF4A24", 1.2, [(F("2F", 100), 0, 'BEZIER'), (F("2F", 160), 60, 'BEZIER'), (F("2G"), 60, 'BEZIER'), (F("2G", 110), 420, 'BEZIER')], shadow=False)
for a, c in ((banker, "#FF4A3C"), (clerk, "#FF4A3C"), (cafe, "#FF4A3C")):
    light("Glow_" + a.name, 'POINT', (0, -.9, 8.7), None, 20, c, .5, None, None, a.rig, False)
