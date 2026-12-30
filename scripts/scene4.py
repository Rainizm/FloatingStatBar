"""Scene 4, shots 4A-4M, 24 fps, frames 4153-5436. Run on top of Leo_Ruby_Zack.blend.
Reuses scene1.py (animation tools), scene3.py (vault dressing, bars, fog, lights) and vault.py. Shot 4N is scene4n.py."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
S3 = open(os.path.join(HERE, "scene3.py"), encoding="utf8").read()


def part3(a, b=None, swaps=()):
    i = S3.index(a) if a else 0
    t = S3[i:S3.index(b, i)] if b else S3[i:]
    for q, r in swaps:
        assert q in t, q
        t = t.replace(q, r)
    exec(compile(t, "scene3.py", "exec"), globals())


part3(None, "# ================================================================ SHOTS", [
    ("BEG, END = 2833, 4152", "BEG, END = 4153, 5436"),
    ('.read()\n', '.read()\nS1 = S1.replace("        T = {}\\n        for b, ks in s.L.items():", "        s.fix_sign(cams)\\n        T = {}\\n        for b, ks in s.L.items():")\nassert "fix_sign" in S1\n')])
SHOTS.update({"4A": (4153, 4272), "4B": (4273, 4344), "4C": (4345, 4428), "4D": (4429, 4548), "4E": (4549, 4668), "4F": (4669, 4740), "4G": (4741, 4812), "4H": (4813, 4896),
              "4I": (4897, 5016), "4J": (5017, 5112), "4K": (5113, 5304), "4L": (5305, 5364), "4M": (5365, 5436)})
C = vault.C
Rz, Rx = lambda a: Matrix.Rotation(rad(a), 3, 'Z'), lambda a: Matrix.Rotation(rad(a), 3, 'X')
Actor.tilt = None


def fix_sign(s, cams):
    """When the whole body is tipped over, keep the stat bar upright above the head and facing the camera."""
    for sh, c in cams.items():
        f0, f1 = SHOTS[sh]
        if not s.tilt or (f0, f1) not in s.shots or not any(f0 <= k[0] <= f1 for k in s.tilt):
            continue
        for tr in (s.R, s.L):
            tr["Sign"] = [k for k in tr["Sign"] if not f0 <= k[0] <= f1 + .6]
        p0 = s.bones["Sign"].bone.head_local
        for f in range(f0, f1 + 1, 2):
            P, yaw, x, K = at(s.loc, f), at(s.yaw, f), at(s.tilt, f), c.at(f)
            Rr = Rz(yaw) @ Rx(x)
            W = P + s.scale * (Rr @ V((0, 0, 7.0))) + V((0, 0, 2.5 * s.scale))
            r = Rr.inverted() @ Rz(math.degrees(math.atan2(K.x - W.x, -(K.y - W.y))) + s.yaw0)
            s.R["Sign"].append((f, r.to_quaternion(), 'LINEAR'))
            s.L["Sign"].append((f, Rr.inverted() @ (W - P) / s.scale - r @ (V((0, 0, 9.4)) - p0) - p0, 'LINEAR'))


Actor.fix_sign = fix_sign


def lean(a, f, x):
    a.tilt = (a.tilt or []) + [(f, x, 'BEZIER')]


def fists(a, f, y=3.75, x=1.75, fwd=-.7):
    for side, q in (("L", 1), ("R", -1)):
        a.reach(side, f, (q * x, fwd, y), (-q * .15, -.55, -.75))


def both(a, f, x, y, z, p):
    for side, q in (("L", 1), ("R", -1)):
        a.reach(side, f, (q * x, y, z), (q * p[0], p[1], p[2]))


def feet(a, f, x, y, z, rx=0):
    for side, q in (("L", 1), ("R", -1)):
        a.move("IK_Foot." + side, f, (q * x, y, z)), a.turn("IK_Foot." + side, f, x=rx)


# ---- Ruby's falling numbers and Zack's board
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Ruby"], rr, "Ruby_Drop", Matrix()
for v in (19, 16, 13, 10, 7, 5, 3, 2, 1):
    numbers[v] = drop(text(f"N{v}", f"LUCK: {v}%", .72, (0, -.09, 9.35), bpy.data.materials["CH_DropText"], extrude=.03, offset=.006, bevel=.004))


def luck(f, v=1):
    for o in old_sign:
        ruby.show(o.name[5:], f, False)
    for o in newbar:
        n = o.name[5:]
        ruby.show(n, f, n in ("DropPlate", "DropRim", f"DropN{v}"))


def board(f, on):
    for o in zack.meshes:
        if "_Board_" in o.name:
            zack.show(o.name[5:], f, on)


def leo_bar(f, on):
    for o in leo.meshes:
        if any(g.name == "Sign" for g in o.vertex_groups):
            leo.show(o.name[4:], f, on)


for a in (leo, ruby, zack):
    a.worried = True
A7 = V((math.cos(rad(17)), math.sin(rad(17)), 0))        # the board's long axis, in Zack's space
BC = V((-.72, .16, 0))
FOOT = {s_: zack.bones["IK_Foot." + s_].bone.head_local for s_ in "LR"}


def ride(f, P, heading, slope=0, hip=-.6, air=0, it='LINEAR'):
    """Zack on the board: P is where the wheels are, heading in degrees, slope of what he rides on."""
    yaw = heading - 17
    b = Rz(yaw) @ BC
    zack.loc.append((f, V(P) - b, it)), zack.yaw.append((f, yaw, it))
    side = V((-A7.y, A7.x, 0))
    zack.R.setdefault("Skateboard", []).append((f, Matrix.Rotation(rad(-slope), 3, side).to_quaternion(), it))
    zack.L.setdefault("Skateboard", []).append((f, V((0, 0, 0)), it))
    for s_, o in (("L", V((-.72, 1.0, .6))), ("R", V((0, 0, 0)))):
        n = zack.neutral["IK_Foot." + s_][0]
        d = (FOOT[s_] + n + o - BC).dot(A7) * math.tan(rad(slope))
        if s_ == "R":
            o = V((0, 0, .6))
        zack.L.setdefault("IK_Foot." + s_, []).append((f, n + o + V((0, 0, d + air)), it))
    zack.L.setdefault("Hips", []).append((f, V((-.5, .15, hip)), it))


# ================================================================ SHOTS
CHEST = V((0, -7.2, 5.4))
STAND = (0, -7.8)

# 4A  Ruby dives in
cam["4A"] = Cam("4A", 28, [(0, (9.5, -21.5, 3.0), (-3.6, -8.4, 6.3)), (56, (8.6, -21.2, 2.8), (-2.6, -8.6, 6.0)), (76, (8.2, -21, 2.2), (-2.4, -9, 4.6)), (119, (7.6, -20.6, 2.0), (-2.2, -9, 4.4))], shake=[(0, 54, .008, 3), (56, 74, .018, 2), (74, 119, .008, 3)])
leo.enter("4A"), ruby.enter("4A")


def braced(f0, f1, z=0):
    leo.show("Hand_R", f0, True), leo.show("Hand_L", f0, True), leo.show_open(f0, True)
    for f in range(f0, f1 + 1, 12):
        j = (f // 12 % 2) * .12
        both(leo, f, .75, -1.45 - j, 6.3 + j, (.1, -.35, .9))
        leo.move("Hips", f, (0, 0, -.72 - j)), leo.turn("Spine", f, x=6 + 20 * j), leo.turn("Head", f, x=14 - 20 * j)
        feet(leo, f, .25, .9, 0)


leo.pos(F("4A"), *STAND, 180), braced(F("4A"), F("4A", 119))
leo.shake = [(F("4A"), F("4I", 46), .1)]
ry = math.degrees(math.atan2(9.5, 4.0))
ruby.walk(F("4A"), F("4A", 54), (-17, -5.2), (-7.5, -9.2), cycle=14, arms=38, bounce=.16, lift=.9, lean=16)
ruby.talk(F("4A", 6), F("4A", 50))
D4 = V((math.sin(rad(ry)), -math.cos(rad(ry)), 0))
for k, d, z, t in ((54, 0, 0, 0), (60, 1.4, .7, 34), (68, 2.6, .35, 84), (74, 3.4, .75, 80), (82, 4.0, .4, 86), (119, 4.1, .4, 86)):
    p = V((-7.5, -9.2, 0)) + D4 * d
    ruby.pos(F("4A", k), p.x, p.y, ry, z), lean(ruby, F("4A", k), t)
lean(ruby, F("4A"), 0)
PR = V((-7.5, -9.2, 0)) + D4 * 4.1
for k, y, z, x in ((56, -1.2, 5.2, 1.2), (66, -1.3, 7.6, 1.2), (119, -1.0, 7.9, 1.3)):
    both(ruby, F("4A", k), x, y, z, (.1, -.3, 1))
for k, y, z in ((56, .4, .5), (62, 1.6, 1.4), (72, 1.4, .8), (84, .2, .1)):
    feet(ruby, F("4A", k), 0, y, z, 40 if k < 80 else 30)
ruby.turn("Head", F("4A", 66), x=-20), ruby.turn("Head", F("4A", 80), x=8), ruby.turn("Head", F("4A", 119), x=-30)
for v, k in zip((22, 19, 16, 13, 10, 7, 5, 3, 2, 1), (0, 16, 22, 27, 32, 36, 40, 44, 48, 52)):
    luck(F("4A", k), v)
ruby.show_open(F("4A"), True)

# 4B  Luck: 1%
hd = PR + D4 * 6
cam["4B"] = Cam("4B", 50, [(0, tuple(hd + D4 * 13 + V((1.2, -.6, 1.6))), tuple(hd + V((0, 0, 2.6)))), (71, tuple(hd + D4 * 11.6 + V((1.2, -.6, 1.4))), tuple(hd + V((0, 0, 3.0))))], shake=.004, focus=ruby.rig, fstop=3)
ruby.enter("4B"), ruby.pos(F("4B"), PR.x, PR.y, ry, .4), ruby.show_open(F("4B"), True)
for k, t in ((0, 84), (30, 72), (71, 70)):
    lean(ruby, F("4B", k), t)
feet(ruby, F("4B"), 0, .2, .1, 30), feet(ruby, F("4B", 71), 0, .2, .1, 30)
ruby.turn("Head", F("4B"), x=-6), ruby.turn("Head", F("4B", 26), x=-52), ruby.turn("Head", F("4B", 71), x=-56, z=6)
ruby.turn("Spine", F("4B"), x=0), ruby.turn("Spine", F("4B", 30), x=-10), ruby.turn("Spine", F("4B", 71), x=-10)
ruby.reach("L", F("4B"), (1.6, -1.4, 6.4), (.1, -.3, 1)), ruby.reach("L", F("4B", 71), (1.6, -1.6, 6.2), (.1, -.3, 1))
ruby.reach("R", F("4B"), (-1.5, -1.2, 6.6), (-.1, -.3, 1)), ruby.reach("R", F("4B", 34), (-1.2, .6, 8.1), (0, .1, 1)), ruby.reach("R", F("4B", 71), (-1.1, .9, 8.3), (0, .1, 1))
r_ = random.Random(4)
f = F("4B")
while f < SHOTS["4B"][1]:
    luck(f, 1)
    n_ = f + r_.choice((5, 7, 11))
    for n in ("DropPlate", "DropN1"):
        ruby.show(n, n_, False)
    f = n_ + 2

# 4C  the lever
LV = V((-41.6, 16, 23.6))
cam["4C"] = Cam("4C", 35, [(0, (15.5, -16.5, 7.6), (2, -7, 7.4)), (24, (15.3, -16.3, 7.8), (4, -6, 7.8)), (38, (15.1, -16.1, 8.6), (-41, 16, 23)), (83, (14.8, -15.9, 9.0), (-41, 16, 23.6))], lens_keys=[(0, 35), (38, 35), (56, 110), (83, 118)], shake=[(0, 83, .003, 4)])
zack.enter("4C"), leo.enter("4C")
leo.pos(F("4C"), *STAND, 180), braced(F("4C"), F("4C", 83))
zack.pos(F("4C"), 9.8, -11, 226), zack.pos(F("4C", 24), 9.8, -11, 232), zack.pos(F("4C", 40), 9.8, -11, 244)
for o in zack.meshes:
    if any(g.name == "Sign" for g in o.vertex_groups):
        zack.show(o.name[5:], F("4C", 44), False)
board(F("4C"), False), zack.show_open(F("4C"), True)
zack.turn("Head", F("4C"), z=24), zack.turn("Head", F("4C", 22), z=24, x=-2), zack.turn("Head", F("4C", 36), z=8, x=-20), zack.turn("Head", F("4C", 83), z=8, x=-20)

# 4D  one last boost
ZD = (4.4, -18.5)
cam["4D"] = Cam("4D", 26, [(0, (9.6, -31.6, 3.0), (4.3, -18.5, 5.0)), (30, (9.5, -31.4, 3.0), (4.3, -18.5, 5.0)), (64, (8.4, -29.4, 4.6), (4.3, -18.5, 6.6)), (119, (7.6, -27.6, 5.2), (4.3, -18.5, 7.3))], shake=.004, focus=zack.rig, fstop=2.4)
zack.enter("4D")
zack.pos(F("4D"), *ZD, 20), zack.show_open(F("4D"), True)
board(F("4D"), True)
hold = Matrix.Rotation(rad(80), 3, 'Y') @ Matrix.Rotation(rad(-17), 3, 'Z')
B0 = zack.bones["Skateboard"].bone.head_local
for k, p, q in ((0, V((-2.1, -.5, 3.2)), hold.to_quaternion()), (12, V((-2.1, -.7, 3.4)), hold.to_quaternion()), (22, V((-1.0, -.9, .3)), Matrix.Rotation(rad(8), 3, 'Y').to_quaternion()), (25, V((-1.0, -.9, .55)), Matrix.Rotation(rad(-5), 3, 'Y').to_quaternion()), (28, V((-1.0, -.9, .3)), Quaternion()), (119, V((-1.0, -.9, .3)), Quaternion())):
    zack.L.setdefault("Skateboard", []).append((F("4D", k), p - B0, 'BEZIER')), zack.R.setdefault("Skateboard", []).append((F("4D", k), q, 'BEZIER'))
zack.reach("R", F("4D"), (-1.95, -.5, 3.6), (0, -.2, -1)), zack.reach("R", F("4D", 12), (-1.95, -.7, 3.8), (0, -.2, -1)), zack.reach("R", F("4D", 24), (-1.8, -.9, 3.2), (0, -.4, -1)), zack.rest_hand("R", F("4D", 40))
for k, z in ((30, 0), (36, 1.0), (42, .62), (47, 1.0), (52, .62), (57, 1.0), (62, .62), (119, .62)):
    zack.L.setdefault("IK_Foot.R", []).append((F("4D", k), zack.neutral["IK_Foot.R"][0] + V((0, -.5 if z else 0, z + .1 if z else 0)), 'BEZIER'))
zack.turn("Head", F("4D"), x=10), zack.turn("Head", F("4D", 34), x=22, z=-8), zack.turn("Head", F("4D", 60), x=12)
zack.look = 10
zack.talk(F("4D", 34), F("4D", 100))
zack.turn("Head", F("4D", 108), x=-10, z=14), zack.turn("Head", F("4D", 119), x=-12, z=16)
for k, x in ((0, 0), (22, 8), (40, 3), (90, 5), (108, 18), (119, 20)):
    zack.turn("Spine", F("4D", k), x=x)
zack.move("Hips", F("4D", 90), (0, 0, -.1)), zack.move("Hips", F("4D", 119), (0, 0, -.55))

# 4E  up the cable
K0, K1 = V((4, -28, .9)), V((-36, 15.5, 25.4))
KD = K1 - K0
HEAD = math.degrees(math.atan2(KD.y, KD.x))
SLOPE = math.degrees(math.atan2(KD.z, V((KD.x, KD.y)).length))


def path(k):
    u = max(0, min(1, k / 119))
    return K0.lerp(K1, .03 + .94 * (.35 * u + .65 * u ** 1.8))


ck = []
for k in range(0, 120, 7):
    p, u = path(k), k / 119
    off = V((11.5, 5, 1.2)).lerp(V((12.5, -7.5, 1.5)), min(1, u * 1.6)).lerp(V((14, -8.5, -2)), max(0, u * 1.5 - .5))
    ck.append((k, tuple(p + off * 1.22), tuple(p + V((-1, 1, 5.7)))))
cam["4E"] = Cam("4E", 28, ck, shake=.009)
zack.enter("4E")
board(F("4E"), True), zack.show_open(F("4E"), True)
for k in range(0, 120, 3):
    ride(F("4E", k), path(k) + V((0, 0, .42)), HEAD, SLOPE, -.75 + .1 * math.sin(k * .8))
for k in range(0, 120, 10):
    s_ = math.sin(k * .5) * 7
    zack.turn("UpperArm.L", F("4E", k), y=-48 + s_), zack.turn("UpperArm.R", F("4E", k), y=56 + s_), zack.turn("Spine", F("4E", k), x=16 + s_ * .4, y=10)
zack.turn("Head", F("4E"), z=40), zack.turn("Head", F("4E", 70), z=20, x=-4), zack.turn("Head", F("4E", 119), z=52, x=-8)

# 4F  the kick
cam["4F"] = Cam("4F", 24, [(0, (-39.2, 29, 22.8), (-36.6, 14, 27.4)), (40, (-39.0, 28.2, 22.7), (-38.8, 15.5, 26.2)), (71, (-38.8, 27.6, 22.6), (-38.6, 15.5, 24.2))], shake=[(0, 40, .003, 4), (41, 56, .028, 2), (57, 71, .006, 3)])
zack.enter("4F"), zack.show_open(F("4F"), True), board(F("4F"), False)
KICK = 41


def lever(k):
    """Lever angle from upright, leaning out from the wall."""
    return 20 if k < KICK else min(112, 20 + (k - KICK) * 15.5)


tip = lambda a: LV + V((math.sin(rad(a)), 0, math.cos(rad(a)))) * 2.9
for k in range(0, 72, 3):
    u = min(k / KICK, 1)
    t = -8 - 40 * u if k <= KICK else -48 + (k - KICK) * .5
    Rr = Rz(-90) @ Rx(t)
    end = tip(lever(k)) - Rr @ V((0, -2.5, 1.5)) + V((0, 0, .5))
    p = V((-31.5, 12.5, 26.0)).lerp(end, u) + V((0, 0, 4.2 * u * (1 - u)))
    if k > KICK + 7:                                     # bounces off, back over the rail
        w = (k - KICK - 7) / 24
        p += V((5.5 * w, -.6 * w, 3 * w - 5 * w * w))
    zack.pos(F("4F", k), p.x, p.y, -90, p.z, it='LINEAR'), lean(zack, F("4F", k), t)
for k, x, y, z in ((0, -.2, -.4, 1.4), (22, -.35, -.6, 2.0), (KICK - 3, -.4, -2.2, 1.2), (KICK, -.4, -2.5, 1.0), (KICK + 8, -.4, -2.4, .9), (71, -.1, -1.5, 1.0)):
    feet(zack, F("4F", k), x, y, z, -35)
for k, q in ((0, 60), (24, 95), (KICK, 70), (71, 110)):
    zack.turn("UpperArm.L", F("4F", k), y=-q), zack.turn("UpperArm.R", F("4F", k), y=q)
zack.turn("Spine", F("4F"), x=10), zack.turn("Spine", F("4F", 24), x=20), zack.turn("Spine", F("4F", KICK), x=24), zack.turn("Spine", F("4F", 71), x=4)
zack.turn("Head", F("4F"), x=10), zack.turn("Head", F("4F", KICK), x=26), zack.turn("Head", F("4F", 71), x=10)

# 4G  the shield drops
cam["4G"] = Cam("4G", 28, [(0, (11.5, -11, 5.0), (0, 24, 15.5)), (71, (10.5, -9, 5.0), (0, 24, 15.5))], shake=[(0, 40, .012, 2), (41, 71, .004, 3)])
vance.enter("4G")
vance.pos(F("4G"), -3.4, 6.5, 14), vance.pos(F("4G", 12), -3.4, 6.5, 18), vance.pos(F("4G", 26), -3.4, 6.5, 142)
vance.turn("Head", F("4G", 8)), vance.turn("Head", F("4G", 18), z=50), vance.turn("Head", F("4G", 32), x=-22), vance.turn("Head", F("4G", 71), x=-20)
vance.rest_hand("L", F("4G", 14)), vance.rest_hand("R", F("4G", 14)), both(vance, F("4G", 34), 2.6, -.9, 5.4, (.5, -.4, .7)), both(vance, F("4G", 71), 2.5, -.8, 5.6, (.5, -.4, .7))

# 4H  crates
ZC = V((-31.8, 14.3, 8))
cam["4H"] = Cam("4H", 24, [(0, (-23.4, 3.2, 12.6), (-31.8, 14.3, 15.4)), (15, (-23.4, 3.2, 12.6), (-31.8, 14.3, 13.0)), (83, (-24.6, 4.6, 12.4), (-31.8, 14.3, 13.0))], shake=[(0, 12, .004, 3), (14, 26, .026, 2), (27, 83, .006, 4)])
zack.enter("4H"), zack.show_open(F("4H"), True), board(F("4H"), False)
for k, z, t in ((0, 14, -34), (14, 0, -30), (20, .9, -24), (26, 0, -18), (44, 0, -4), (83, 0, -2)):
    zack.pos(F("4H", k), ZC.x, ZC.y, 48, 8 + z, it='LINEAR' if k == 0 else 'BEZIER'), lean(zack, F("4H", k), t)
    zack.move("Hips", F("4H", k), (0, .2, -1.2 if k < 14 else -2.55)), feet(zack, F("4H", k), .15, -2.3, .5 if k < 14 else .12, -20)
for k, q in ((0, 120), (14, 90), (26, 40)):
    zack.turn("UpperArm.L", F("4H", k), y=-q), zack.turn("UpperArm.R", F("4H", k), y=q)
zack.rest_hand("R", F("4H", 26)), zack.reach("R", F("4H", 38), (-1.35, -2.2, 5.6), (.1, -1, .1)), zack.reach("R", F("4H", 83), (-1.3, -2.3, 5.7), (.1, -1, .1))
zack.look = 0
zack.turn("Head", F("4H"), x=-10), zack.turn("Head", F("4H", 16), x=26), zack.turn("Head", F("4H", 32), x=-4)
zack.talk(F("4H", 36), F("4H", 66)), zack.turn("Head", F("4H", 83), x=-4)
zack.turn("Spine", F("4H", 14), x=-6), zack.turn("Spine", F("4H", 36), x=14), zack.turn("Spine", F("4H", 83), x=14)

# 4I  the ring
BOOM = F("4I", 46)
cam["4I"] = Cam("4I", 24, [(0, (3.4, 1.8, 2.6), (0, -7.6, 6.2)), (44, (3.2, 1.0, 2.4), (0, -7.6, 6.6)), (58, (5.4, 6.4, 1.8), (0, -7.6, 6.7)), (119, (6.2, 8.0, 1.6), (0, -7.6, 6.7))], shake=[(0, 44, .008, 2), (45, 66, .026, 2), (67, 119, .006, 3)])
leo.enter("4I"), leo.pos(F("4I"), *STAND, 180), braced(F("4I"), F("4I", 40))
both(leo, F("4I", 45), .7, -1.5, 5.6, (.0, -.4, .8)), both(leo, F("4I", 52), 2.5, -.5, 5.0, (.7, -.4, -.3)), both(leo, F("4I", 119), 2.5, -.6, 4.9, (.7, -.4, -.3))
for k, h, x, y in ((45, -1.0, 16, 20), (54, .0, -12, -14), (80, 0, -4, -2), (119, 0, -2, 0)):
    leo.move("Hips", F("4I", k), (0, 0, h)), leo.turn("Spine", F("4I", k), x=x), leo.turn("Head", F("4I", k), x=y)
feet(leo, F("4I", 45), .25, .9, 0), feet(leo, F("4I", 54), .3, 0, 0)
leo_bar(BOOM, False)

# 4J  not just numbers
cam["4J"] = Cam("4J", 50, [(0, (2.9, 4.2, 5.2), (0, -7.8, 6.9)), (95, (1.9, 1.0, 5.4), (0, -7.8, 7.2))], shake=.006, focus=leo.rig, fstop=1.4)
for sh in ("4J", "4K", "4L", "4M"):
    leo.enter(sh), leo.show("Hand_R", F(sh), True), leo.show("Hand_L", F(sh), True), leo.show_open(F(sh), True), leo_bar(F(sh), False)
leo.pos(F("4J"), *STAND, 180)
fists(leo, F("4J"), 4.4, 1.9, -.9), fists(leo, F("4J", 50), 4.7, 2.0, -1.1), fists(leo, F("4J", 95), 4.6, 2.0, -1.1)
leo.worried, leo.look = True, 4
leo.turn("Head", F("4J"), x=8), leo.talk(F("4J", 10), F("4J", 70)), leo.turn("Head", F("4J", 80), x=2), leo.turn("Head", F("4J", 95), x=4)
for n in ("MouthO", "MouthOIn", "MouthOTongue"):         # shouting: wide open on the big words
    leo.keysh.setdefault(n, []).extend([(F("3A"), .1, 'CONSTANT'), (F("4J", 74), .1, 'BEZIER'), (F("4K"), .15, 'BEZIER')])

# 4K  through the beam
LW, LJ = V((1.6, 6.2, 0)), C + V((.5, -.866, 0)) * 6.75
LJ.z = 3.5
cam["4K"] = Cam("4K", 24, [(0, (9.5, -17.5, 2.6), (-.3, -5, 6.4)), (50, (13.6, -8.5, 3.0), (0, 0, 6.6)), (100, (14.4, 2.5, 4.0), (.6, 6, 7.4)), (140, (14.0, 7.5, 6.0), (1.6, 14, 9.6)), (166, (13.4, 9.6, 7.2), (2.2, 20.5, 10.2)), (191, (12.9, 10.4, 7.4), (2.2, 21, 10.2))], shake=[(0, 165, .004, 4), (168, 191, .02, 2)])
leo.walk(F("4K"), F("4K", 116), STAND, (LW.x, LW.y), cycle=46, arms=0, bounce=.05, lift=.7, lean=20)
both(leo, F("4K"), 1.0, -2.0, 5.7, (.1, -.4, .9)), both(leo, F("4K", 60), .95, -2.15, 5.9, (.1, -.4, .9)), both(leo, F("4K", 110), 1.0, -1.9, 5.8, (.1, -.4, .9))
leo.turn("Head", F("4K"), x=6), leo.turn("Head", F("4K", 110), x=0), leo.turn("Head", F("4K", 166), x=-22)
HIT = F("4K", 166)
for k in range(116, 167, 5):
    u = max(0, (k - 124) / 42)
    p = LW.lerp(LJ, u) + V((0, 0, 12.5 * u * (1 - u)))
    leo.pos(F("4K", k), p.x, p.y, 173.4 + 36.6 * u, p.z, it='LINEAR')
leo.pos(F("4K", 191), *LJ.xy, 210, LJ.z)
for k, h, x in ((116, -.1, 16), (123, -1.1, 30), (132, .1, -14), (150, 0, -16), (166, -.25, 16), (191, -.3, 20)):
    leo.move("Hips", F("4K", k), (0, 0, h)), leo.turn("Spine", F("4K", k), x=x)
for k, x, y, z, p in ((123, 1.9, .8, 3.8, (.2, .2, -.9)), (140, 1.6, .1, 8.0, (.2, .1, 1)), (152, 1.4, .2, 8.2, (.2, .2, 1)), (166, .85, -2.25, 6.75, (0, -.45, .9)), (191, .85, -2.25, 6.75, (0, -.45, .9))):
    both(leo, F("4K", k), x, y, z, p)
for k, y, z, r_x in ((123, 0, 0, 0), (134, 1.0, .5, 40), (150, .7, 1.1, 40), (165, 0, 0, 0), (191, 0, 0, 0)):
    feet(leo, F("4K", k), .1, y, z, r_x)
vance.enter("4K")
vance.pos(F("4K"), -7.5, 6, 20), vance.pos(F("4K", 90), -10.5, 9, 60), vance.pos(F("4K", 191), -11, 10, 130)
vance.worried = True
both(vance, F("4K"), 1.0, -1.6, 6.6, (.1, -.4, .9)), both(vance, F("4K", 191), 1.0, -1.7, 6.9, (.1, -.4, .9))
for k, x in ((0, -8), (90, -14), (191, -10)):
    vance.turn("Spine", F("4K", k), x=x)

# 4L  the crack
HP = V((LJ.x, LJ.y, 0)) + Rz(210) @ V((0, -2.25, 0)) + V((0, 0, LJ.z + 6.75))


def slam(sh, k1):
    leo.pos(F(sh), LJ.x, LJ.y, 210, LJ.z)
    for k in range(0, k1 + 1, 6):
        j = .05 * (k // 6 % 2)
        both(leo, F(sh, k), .85, -2.25 - j, 6.75, (0, -.45, .9)), leo.move("Hips", F(sh, k), (0, 0, -.3 - j)), leo.turn("Spine", F(sh, k), x=20 + 40 * j)
    leo.turn("Head", F(sh), x=-22), leo.turn("Head", F(sh, k1), x=-18)


cam["4L"] = Cam("4L", 50, [(0, tuple(HP + V((7.0, 2.7, -1.6))), tuple(HP + V((0, 0, .35)))), (59, tuple(HP + V((6.3, 2.9, -1.5))), tuple(HP + V((0, .2, .7))))], shake=[(0, 59, .012, 2)])
slam("4L", 59), slam("4M", 71)

# 4M  the core bursts
POP = F("4M", 20)
cam["4M"] = Cam("4M", 24, [(0, (12.5, 1.5, 4.0), (1.0, 23, 13.0)), (20, (12.2, 0, 4.0), (1.0, 23, 13.4)), (71, (11.0, -10, 4.4), (.5, 23, 14.5))], shake=[(0, 19, .012, 2), (20, 71, .03, 2)])

for a in (leo, ruby, zack, vance):
    r_ = random.Random(a.name + "4")
    for f0, f1 in a.shots:
        f = f0 + r_.randrange(16, 40)
        while f < f1 - 4:
            a.blink(f)
            f += r_.randrange(50, 95)
    a.finish(cam)
    if a.tilt:
        ks = [(f, rad(x), it) for f, x, it in a.tilt]
        for f0, f1 in a.shots:
            own = sorted(k[0] for k in ks if f0 <= k[0] <= f1)
            if not own:
                ks.append((f0, 0, 'CONSTANT'))
            else:
                ks.append((f1 + .5, next(k[1] for k in ks if k[0] == own[-1]), 'CONSTANT'))
        bake(a.rig, 'OBJECT', {("rotation_euler", 0): ks}, a.name)

# ================================================================ the Engine
part3("# ================================================================ the Engine is running", "# purge arm: folded", [('for i, e in enumerate(E["rings"]):', 'for i, e in []:')])
DROP = F("4G", 34)
for i, e in enumerate(E["rings"]):                       # spin, then stall and sink level when the shield goes
    r0 = e.rotation_euler.copy()
    T = {}
    for q, s_ in ((0, (3, -4, 2)[i]), (1, 0), (2, (5, 4, -6)[i])):
        v = r0[q] + s_ * (DROP - BEG) / 1000
        flat = 0 if q < 2 else v + .8
        T[("rotation_euler", q)] = [(BEG, r0[q], 'LINEAR'), (DROP, v, 'BEZIER'), (F("4G", 71), flat, 'BEZIER'), (END, flat, 'LINEAR')]
    bake(e, 'OBJECT', T, e.name)
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Vault"], None, "Shield_", Matrix()
SR = 13.8
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=SR)
g = Geo()
for e in bm.edges:
    a_, b_ = C + e.verts[0].co, C + e.verts[1].co
    if max(a_.z, b_.z) > .2:
        tube(None, [a_, b_], .035, into=g, m=1, seg=4)
bm.free()
NET = mat("Shield_Net", "#59D9FF", .5, emit=.8, alpha=.5)
net = done("Net", g, NET)
g = Geo()
town.lathe(g, [(max(SR * math.sin(pi * i / 40), .01), -SR * math.cos(pi * i / 40)) for i in range(41)], 72, tuple(C))
film = vault.glass().copy()
film.name = "CH_Shield_Film"
b = next(n for n in film.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value = lin("#3FA8FF")
mr = next(n for n in film.node_tree.nodes if n.type == 'MAP_RANGE')
mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .03, .5
fl = done("Film", g, film)
sp = [(BEG, F("4G", 6))]
for a_, b_ in ((9, 10), (13, 17), (20, 20), (23, 27), (30, 30), (32, 33)):
    sp.append((F("4G", a_), F("4G", b_)))
window(net, sp), window(fl, sp)
rnd = random.Random(12)
chips = []
for i in range(5):                                       # the net breaks up and flies apart
    g = Geo()
    for k in range(60):
        d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.2, 1))).normalized()
        t_ = d.orthogonal().normalized() * rnd.uniform(.5, 1.6)
        tube(None, [d * SR - t_, d * SR + t_], .05, into=g, m=1, seg=4)
    e = empty(f"ShieldBits{i}", None, tuple(C))
    G.parent = e
    o = done(f"Bits{i}", g, NET)
    G.parent = None
    s1 = 1.12 + .1 * i
    bake(e, 'OBJECT', {("scale", q): [(DROP, 1, 'BEZIER'), (DROP + 24, s1, 'LINEAR')] for q in range(3)}, e.name)
    window(o, [(DROP, DROP + 8 + i * 4)])

# cable, lever
G.prefix = "Override_"
CG = vault.pulse("CablePulseCyan", "#35F0E0", .5, 1.8, 9)
bake(CG.node_tree, 'NODETREE', {('nodes["Phase"].outputs[0].default_value', 0): [(BEG, 0, 'LINEAR'), (END, T_ * .35, 'LINEAR')]}, CG.name)
g, g2 = Geo(), Geo()
pts = [K0 + V((1.6, -1.8, -.8)), K0] + [K0.lerp(K1, i / 20) for i in range(1, 21)] + [K1 + V((-6, 3, 3.6)), K1 + V((-13.5, 4, 6.5))]
tube(None, pts, .3, into=g, m=3, seg=12)
tube(None, [p + V((0, 0, .16)) for p in pts], .2, into=g2, m=3, seg=8)
done("Cable", g, bpy.data.materials["CH_Vault_CableRubber"]), done("CableGlow", g2, CG)
g = Geo()
box(g, tuple(K0 + V((1.8, -2, -.4))), (2.4, 2.4, 1.6), Matrix.Rotation(.75, 3, 'Z'))
done("Anchor", g, bpy.data.materials["CH_Vault_Steel"], smooth=False)
piv = E["lever"]
bpy.data.materials["CH_Vault_LeverGlow"].node_tree.nodes  # panel light
g = Geo()
for y in (-1.6, 1.6):
    box(g, (-41.55, 16 + y, 23.5), (.2, .16, 4.5))
for z in (21.3, 25.7):
    box(g, (-41.55, 16, z), (.2, 3.36, .16))
done("LeverFrame", g, mat("FX_LeverFrame", "#4DFF86", .5, emit=1.6), smooth=False)
bake(piv, 'OBJECT', {("rotation_euler", 1): [(BEG, 0, 'CONSTANT')] + [(F("4F", k), rad(lever(k) - 20), 'LINEAR') for k in range(KICK - 1, KICK + 8)]}, piv.name)

# ================================================================ purge arm and beam
H1, H2 = V((-6.5, 5, 19.5)), V((-8.5, 17, 23))
up_, lo_, hd_, LENS = E["arm"]
glow(LENS, [(BEG, 3, 'LINEAR'), (END, 3, 'LINEAR')])
CUT = F("4K", 128)                                       # Leo breaks through and the beam bursts
RINGR = 4.2


def beam(f):
    """arm head, end point of the beam"""
    if f < BOOM:
        return H1, CHEST
    h = H1 if f < F("4K") else H2
    p = at(leo.loc, f) + V((0, .3, 5.6))
    return h, p + (h - p).normalized() * RINGR


tr = {o: [] for o in (up_, lo_, hd_)}
bm_e = empty("Beam", None)
bT, mP, iP = {}, {}, {}
rnd = random.Random(44)
frames = [f for sh in ("4A", "4C", "4G", "4I", "4J", "4K") for f in range(F(sh), SHOTS[sh][1] + 1, 2)] + [F("4L")]
for f in frames:
    h, tg = beam(min(f, CUT))
    if f > CUT:                                          # the arm is thrown back
        w = min(1, (f - CUT) / 30)
        h = h + V((-3, 3, 7)) * (w * (2 - w))
    h = h + V([rnd.uniform(-.05, .05) for _ in range(3)])
    el = vault.elbow(h)
    for o, a_, b_ in ((up_, vault.BASE, el), (lo_, el, h), (hd_, h, tg)):
        tr[o].append((f, V(a_), vault.aim(a_, b_)))
    mz = h + (tg - h).normalized() * 7.0
    for i in range(3):
        bT.setdefault(("location", i), []).append((f, mz[i], 'LINEAR'))
        mP.setdefault(("location", i), []).append((f, mz[i], 'LINEAR'))
        iP.setdefault(("location", i), []).append((f, tg[i] + (h - tg).normalized()[i] * .8, 'LINEAR'))
    q = (tg - mz).to_track_quat('Y', 'Z').to_euler()
    for i in range(3):
        bT.setdefault(("rotation_euler", i), []).append((f, q[i], 'CONSTANT'))
    bT.setdefault(("scale", 1), []).append((f, (tg - mz).length / 10, 'LINEAR'))
for o, ks in tr.items():
    o.rotation_mode = 'QUATERNION'
    T, prev = {}, None
    for f, p, q in ks:
        if prev and prev.dot(q) < 0:
            q.negate()
        prev = q
        for i in range(3):
            T.setdefault(("location", i), []).append((f, p[i], 'CONSTANT'))
        for i in range(4):
            T.setdefault(("rotation_quaternion", i), []).append((f, q[i], 'CONSTANT'))
    bake(o, 'OBJECT', T, o.name)
bake(bm_e, 'OBJECT', bT, "Beam")

G.col, G.parent, G.prefix, G.xf = FX, None, "FX_", Matrix()
LM = [mat("FX_BoltPurple", "#B95BFF", .6, emit=1.0), mat("FX_BoltCyan", "#5CEBFA", .6, emit=1.0), mat("FX_BoltCore", "#FFFFFF", .6, emit=1.0)]
GOLD = mat("FX_RingGold", "#FFC83D", .6, emit=1.0)
RED, REDC, EMB = mat("FX_BeamRed", "#FF1F1F", .6, emit=1.3, alpha=.42), mat("FX_BeamCore", "#FFD2CC", .6, emit=1.6), mat("FX_Ember", "#FF7A1F", .6, emit=1)
BEAM_ON = [(a_, b_) for a_, b_ in (SHOTS["4A"], SHOTS["4C"], (SHOTS["4I"][0], CUT))]


def cyc(i, n, spans, hold=2):
    """Frames when variant i of n is showing."""
    return [(f, min(f + hold - 1, b_)) for a_, b_ in spans for f in range(a_ + i * hold, b_ + 1, n * hold)]


for i in range(3):
    for n, m, r0 in (("Red", RED, .95), ("Core", REDC, .42)):
        g = Geo()
        tube(None, [(rnd.uniform(-.05, .05), 10 * k / 14, rnd.uniform(-.05, .05)) for k in range(15)], [r0 * rnd.uniform(.8, 1.15) for _ in range(15)], into=g, m=1, seg=18)
        for t in range(2 if n == "Red" else 0):
            ph = rnd.uniform(0, 6)
            tube(None, [((1.25 + .3 * math.sin(k)) * math.cos(k * .9 + ph), 10 * k / 26, (1.25 + .3 * math.cos(k * 1.7)) * math.sin(k * .9 + ph)) for k in range(27)], .05, into=g, m=1, seg=5)
        G.parent = bm_e
        o = done(f"Beam{n}{i}", g, m)
        G.parent = None
        window(o, cyc(i, 3, BEAM_ON))
imp, muzE = empty("Impact", None), empty("Muzzle", None)
bake(imp, 'OBJECT', iP, "Impact"), bake(muzE, 'OBJECT', mP, "Muzzle")
for i in range(4):
    for e, r0, nm in ((muzE, .9, "Muz"), (imp, 1.25, "Hit")):
        g = Geo()
        for k in range(16):
            d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            tube(None, [d * .3, d * r0 * rnd.uniform(1.0, 2.6)], [.12, .01], into=g, m=1, seg=5)
        town.blob(g, (0, 0, 0), r0 * .5, i, 1, .4)
        G.parent = e
        o = done(f"{nm}{i}", g, REDC)
        G.parent = None
        window(o, cyc(i, 4, BEAM_ON))


def sparks(name, n, spans, origin, vel, life=16, size=(.05, .12), mats=(REDC, EMB), grav=.016, seed=1):
    """Loose particles; origin(f) gives the place, vel(rnd) the speed per frame."""
    r = random.Random(seed)
    for i in range(n):
        g = Geo()
        s_ = r.uniform(*size)
        box(g, (0, 0, 0), (s_, s_, s_ * 2.4))
        o = done(f"{name}{i:02d}", g, mats[i % len(mats)], smooth=False)
        T, vis = {}, []
        for a_, b_ in spans:
            f = a_ + r.randrange(max(1, min(life, b_ - a_ + 1)))
            while f <= b_:
                p, v = V(origin(f)), V(vel(r))
                for k in range(0, life + 1, 2):
                    for q in range(3):
                        val = p[q] + v[q] * k - (grav * k * k if q == 2 else 0)
                        T.setdefault(("location", q), []).append((f + k, max(val, .08) if q == 2 else val, 'CONSTANT' if k == life else 'LINEAR'))
                vis.append((f, f + life - 1))
                f += life + r.randrange(1, 4)
        bake(o, 'OBJECT', T, o.name)
        window(o, vis)


ball = lambda s_, up=0: (lambda r: (r.uniform(-s_, s_), r.uniform(-s_, s_), r.uniform(-s_, s_) + up))
sparks("HitSpark", 44, BEAM_ON, lambda f: beam(f)[1], ball(.28, .1), mats=(REDC, EMB, LM[0], LM[1]), seed=3)
wheel = lambda f: path(f - F("4E")) + V((0, 0, .35))
kd = KD.normalized()
sparks("Grind", 80, [(F("4E"), F("4E", 119))], wheel, lambda r: tuple(-kd * r.uniform(.05, .35) + V((r.uniform(-.16, .16), r.uniform(-.16, .16), r.uniform(.02, .3)))), life=14, size=(.07, .16), mats=(EMB, GOLD, REDC), seed=5)
sparks("Clang", 40, [(F("4F", KICK), F("4F", KICK))], lambda f: tip(60), ball(.34, .16), life=26, size=(.08, .18), mats=(GOLD, EMB, REDC), seed=6)
sparks("CrateDust", 26, [(F("4H", 14), F("4H", 14))], lambda f: ZC, ball(.2, .1), life=30, size=(.08, .2), mats=(mat("FX_Dust", "#8F7A60", .9),), grav=.008, seed=7)

# speed trail behind Zack
te = empty("Trail", None)
te.rotation_euler = KD.to_track_quat('Y', 'Z').to_euler()
bake(te, 'OBJECT', {("location", q): [(F("4E", k), (path(k) + V((0, 0, .5)))[q], 'LINEAR') for k in range(0, 120, 3)] for q in range(3)}, "Trail")
g = Geo()
for i in range(7):
    x, z, L = rnd.uniform(-1.0, 1.0), rnd.uniform(.1, 6.2), rnd.uniform(7, 15)
    tube(None, [(x, -1.2, z), (x, -L * .5, z), (x, -L, z)], [.06, .04, .004], into=g, m=1, seg=6)
G.parent = te
window(done("TrailLines", g, mat("FX_SpeedTrail", "#2BEA4C", .6, emit=.9, alpha=.6)), [(F("4E", 6), F("4E", 119))])
G.parent = None

# ---- the ring
holo = empty("Holo", None)
holo.parent = leo.rig
holo.location = (0, 0, 5.4)
hs = [(BEG, .01, 'CONSTANT'), (BOOM, .05, 'BEZIER'), (BOOM + 8, 1.2, 'BEZIER'), (BOOM + 16, 1, 'BEZIER'), (F("4K", 150), 1, 'BEZIER'), (F("4K", 166), .75, 'BEZIER'), (F("4K", 178), 1.7, 'BEZIER')]
bake(holo, 'OBJECT', {("scale", q): hs for q in range(3)}, "Holo")
hv = [(BOOM, SHOTS["4I"][1]), SHOTS["4J"], (F("4K"), F("4K", 178))]
HM = [mat("FX_HoloCyan", "#38E6FF", .5, emit=1.0, alpha=.42), mat("FX_HoloPurple", "#A846FF", .5, emit=1.0, alpha=.42), mat("FX_HoloGold", "#FFC02E", .5, emit=1.0, alpha=.42)]
for i, (r0, w_, tx, ty, sp_, m) in enumerate(((5.6, .3, 14, 6, .062, 0), (6.7, .44, -12, 10, -.045, 1), (8.0, .34, 8, -16, .035, 2), (4.9, .22, 82, 0, .05, 0), (9.0, .14, -20, -6, -.06, 1))):
    e = empty(f"HoloRing{i}", None, (0, 0, 0), (rad(tx), rad(ty), 0))
    e.parent = holo
    s_ = empty(f"HoloSpin{i}", None)
    s_.parent = e
    bake(s_, 'OBJECT', {("rotation_euler", 2): [(BOOM, 0, 'LINEAR'), (END, sp_ * (END - BOOM), 'LINEAR')]}, s_.name)
    g, N = Geo(), 96
    for k in range(N):
        if (k * (i + 3)) % 16 in (0, 1):
            continue
        a_ = 2 * pi * k / N
        box(g, (r0 * math.cos(a_), r0 * math.sin(a_), 0), (.05, 2 * pi * r0 / N * .97, w_), Matrix.Rotation(a_, 3, 'Z'))
        if k % 4 == 0:
            box(g, (r0 * math.cos(a_), r0 * math.sin(a_), w_ * .5 + .22), (.05, .07, .28), Matrix.Rotation(a_, 3, 'Z'))
    G.parent = s_
    window(done(f"Holo{i}", g, HM[m], smooth=False), hv)
    if i < 3:
        for k in range(8):
            a_ = 2 * pi * (k + .5) / 8
            t_ = text(f"HoloGlyph{i}_{k}", "?%0?9#?1"[k], w_ * 2.4, (0, 0, 0), LM[2], extrude=.02, font='bahnschrift.ttf')
            t_.matrix_basis = Matrix.Translation((r0 * 1.02 * math.cos(a_), r0 * 1.02 * math.sin(a_), 0)) @ Matrix.Rotation(a_ + pi / 2, 4, 'Z') @ t_.matrix_basis
            window(t_, hv)
    G.parent = None
sparks("Pop", 70, [(BOOM, BOOM + 1)], lambda f: (0, -7.8, 9.5), ball(.42), life=34, size=(.08, .24), mats=(LM[0], LM[1], GOLD), grav=.004, seed=9)

# static round Leo while the bar is still whole
G.parent = leo.rig
for i in range(10):
    gs = [Geo(), Geo()]
    for b in range(4):
        a_ = rnd.uniform(0, 6.28)
        p = V((2.3 * math.cos(a_), rnd.uniform(-.35, .1), 9.5 + .6 * math.sin(a_)))
        d = V((math.cos(a_ + rnd.uniform(-1.2, 1.2)), rnd.uniform(-.3, .3), math.sin(a_ + rnd.uniform(-1.2, 1.2)))).normalized()
        pts = [p]
        for k in range(6):
            pts.append(pts[-1] + d * rnd.uniform(.14, .36) + V([rnd.uniform(-.17, .17) for _ in range(3)]))
        tube(None, pts, [.05, .05, .045, .04, .03, .02, .008], into=gs[b % 2], m=1, seg=6)
    for k in range(2):
        window(done(f"Static{i}_{k}", gs[k], LM[k]), cyc(i, 10, [SHOTS["4A"], SHOTS["4C"], (F("4I"), BOOM - 1)]))
G.parent = None

# ---- cracks, shards, flash
CR_ = mat("FX_Crack", "#FFFFFF", .5, emit=1.6)
c0 = (HP - C).normalized()
for i in range(5):
    g = Geo()
    for b in range(7 + 3 * i):
        d = c0.copy()
        ax = d.orthogonal().normalized()
        ax.rotate(Quaternion(d, rnd.uniform(0, 2 * pi)))
        L = (.5, 1.1, 2.2, 5, 9)[i] * rnd.uniform(.6, 1.2)
        side = rnd.choice((-1, 1)) * .1
        d = (d + d.cross(V((0, 0, 1))).normalized() * side).normalized()
        n = max(4, int(L / .3))
        pts = [C + d * 9.04]
        for k in range(n):
            ax = (ax - d * ax.dot(d)).normalized()
            ax.rotate(Quaternion(d, rnd.gauss(0, .42)))
            d = (d + ax * L / n / 9).normalized()
            pts.append(C + d * 9.04)
        w0 = .035 + .012 * i
        tube(None, pts, [w0 * (1 - k / (n + 1)) + .008 for k in range(n + 1)], into=g, m=1, seg=5)
    window(done(f"Crack{i}", g, CR_), [(F("4L", (6, 14, 24, 34, 44)[i]), POP - 1)])
window(bpy.data.objects["Vault_Glass"], [(BEG, POP - 1)])
SM = [mat("FX_ShardWhite", "#EAF8FF", .2, emit=.9, alpha=.8), LM[1], GOLD, mat("FX_ShardGreen", "#4DF07A", .4, emit=1)]
for i in range(150):
    g = Geo()
    s_ = rnd.uniform(.25, .95)
    prism(g, [(-s_, -s_ * .4), (s_ * .7, -s_ * .6), (s_ * .1, s_)], -.03, .03, (0, 0, 0))
    o = done(f"Shard{i:03d}", g, SM[i % 4], smooth=False)
    d = V((rnd.gauss(0, 1), rnd.gauss(-.4, 1), rnd.gauss(.35, 1))).normalized()
    v_ = rnd.uniform(.25, 1.0)
    T = {("location", q): [(POP + k, (C + d * (8.8 + v_ * 9 * (1 - math.exp(-k / 9)) + v_ * k * .25))[q], 'LINEAR') for k in range(0, 53, 4)] for q in range(3)}
    for q in range(3):
        a_ = rnd.uniform(0, 6)
        T[("rotation_euler", q)] = [(POP, a_, 'LINEAR'), (END, a_ + rnd.uniform(-7, 7), 'LINEAR')]
    bake(o, 'OBJECT', T, o.name)
    window(o, [(POP, END)])
fe = empty("FlashBall", None, tuple(C))
G.parent = fe
g = Geo()
town.lathe(g, [(max(math.sin(pi * i / 24), .001), -math.cos(pi * i / 24)) for i in range(25)], 48)
window(done("Flash", g, mat("FX_Flash", "#FFFFFF", .6, emit=1.6, alpha=.55)), [(POP, END)])
g = Geo()
for k in range(40):
    d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
    tube(None, [d * .5, d * rnd.uniform(1.4, 3.2)], [.03, .002], into=g, m=1, seg=5)
window(done("FlashRays", g, CR_), [(POP, END)])
G.parent = None
bake(fe, 'OBJECT', {("scale", q): [(POP, 4.5, 'BEZIER'), (POP + 8, 9.5, 'LINEAR'), (END, 26, 'LINEAR')] for q in range(3)}, "FlashBall")

# ================================================================ dust, fog, light
part3("# dust in the air", 'light("Muzzle"')
light("ArmLight", 'POINT', (1, -4, 32), None, 9000, "#C9D8FF", 2, shadow=False)
seg = lambda sh, v: [(F(sh) - 1, 0, 'CONSTANT'), (F(sh), v, 'CONSTANT'), (SHOTS[sh][1] + 1, 0, 'CONSTANT')]
on = [k for a_, b_ in BEAM_ON for k in [(a_ - 1, 0, 'CONSTANT')] + flick(9000, .3, a_, b_, 2) + [(b_ + 1, 0, 'CONSTANT')]]
o = light("Muzzle", 'POINT', (0, 0, 0), None, 0, "#FF2A22", .8, on, shadow=False)
o.parent = muzE
o = light("Impact", 'POINT', (0, 0, 0), None, 0, "#FF3A30", .8, [(f, v * .24, i) for f, v, i in on], shadow=False)
o.parent = imp
o = light("Holo", 'POINT', (0, -2.5, 3), None, 0, "#9C6BFF", 1.5, [(BOOM - 1, 0, 'LINEAR'), (BOOM + 4, 5200, 'LINEAR'), (BOOM + 20, 1500, 'LINEAR'), (END, 1500, 'LINEAR')], [(BOOM + 24 * k, ("#4FE6FF", "#A65CFF", "#FFC860")[k % 3]) for k in range(22)], shadow=False)
o.parent = leo.rig
o = light("LeoKey", 'POINT', (0, 0, 0), None, 0, "#D9E6FF", 1.2, seg("4K", 2200), shadow=False)
bake(o, 'OBJECT', {("location", q): [(f, (at(leo.loc, f) + V((8.5, -2.5, 7)))[q], 'LINEAR') for f in range(F("4K"), F("4K", 191), 8)] for q in range(3)}, "LeoKey")
light("West", 'POINT', (-24, 4, 30), None, 0, "#BFD4FF", 2, seg("4C", 12000) + seg("4E", 3500) + seg("4F", 12000) + seg("4H", 7000), shadow=False)
light("ZackKey", 'SPOT', (13, -31, 11), (4.4, -18.5, 5.5), 0, "#DCE8FF", 1.2, seg("4D", 14000))
light("RubyKey", 'SPOT', (8, -22, 11), (-2, -10.5, 1), 0, "#FFE3DA", 1.2, seg("4A", 5000) + seg("4B", 6500))
light("CrateKey", 'POINT', (-24.5, 6, 18), None, 0, "#D6F0FF", 1, seg("4H", 13000), shadow=False)
light("Lever", 'POINT', (-38, 19, 26.5), None, 0, "#5CFF8A", .8, [(BEG, 260, 'CONSTANT'), (F("4F", KICK), 2600, 'LINEAR'), (F("4F", KICK + 10), 500, 'LINEAR')], [(BEG, "#5CFF8A"), (F("4F", KICK - 1), "#5CFF8A"), (F("4F", KICK + 2), "#FFB060")], shadow=False)
o = light("Rider", 'POINT', (0, -2, 3), None, 0, "#58FF78", .8, seg("4E", 170), shadow=False)
o.parent = zack.rig
light("Hands", 'POINT', tuple(HP + V((2.2, -2.2, .6))), None, 0, "#FFFFFF", .5, [(HIT - 1, 0, 'LINEAR'), (HIT + 2, 900, 'LINEAR'), (F("4L"), 160, 'LINEAR'), (F("4L", 59), 900, 'LINEAR'), (POP, 3000, 'LINEAR')], shadow=False)
light("Burst", 'POINT', tuple(C), None, 0, "#FFFFFF", 4, [(POP - 1, 0, 'LINEAR'), (POP + 3, 90000, 'LINEAR'), (END, 600000, 'LINEAR')], shadow=False)

part3('w = bpy.data.worlds.new("Vault_World")', None, [('"Scene3_StatVault"', '"Scene4_Climax"'), ('cam["3A"]', 'cam["4A"]')])
for m in [m for m in scene.timeline_markers if m.frame < BEG]:
    scene.timeline_markers.remove(m)
