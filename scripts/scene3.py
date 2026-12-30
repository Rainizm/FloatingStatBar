"""Scene 3, shots 3A-3H, 24 fps, frames 2833-4152. Run on top of Leo_Ruby_Zack.blend.
Set in vault.py; animation tools come from scene1.py, so keep the files together."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
S1 = open(os.path.join(HERE, "scene1.py"), encoding="utf8").read()
BAR = "# ================================================================ "


def part(a, b=None):
    i = S1.index(a)
    return compile(S1[i:S1.index(b, i)] if b else S1[i:], "scene1.py", "exec")


exec(compile(S1[:S1.index(BAR + "build")], "scene1.py", "exec"))        # tools only
import vault
importlib.reload(vault)
SHOTS.update({"3A": (2833, 3000), "3B": (3001, 3120), "3C": (3121, 3288), "3D": (3289, 3528), "3E": (3529, 3648), "3F": (3649, 3888), "3G": (3889, 4008), "3H": (4009, 4152)})
F = lambda s, k=0: SHOTS[s][0] + k
BEG, END = 2833, 4152
cam = {}

scene.timeline_markers.clear()
for c in [c for c in bpy.data.collections if c.name == "Stage"]:
    for o in list(c.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
E = vault.build_vault(scene)
CAMS, FX, LIGHTS = (bpy.data.collections.new(n) for n in ("Cameras", "Effects", "Lights"))
for c in (CAMS, FX, LIGHTS):
    scene.collection.children.link(c)
A = {n: Actor(n, n, YAW0[n]) for n in ("Leo", "Ruby", "Zack", "Vance")}
leo, ruby, zack, vance = (A[n] for n in ("Leo", "Ruby", "Zack", "Vance"))
exec(part(BAR + "extra bars for the drop", BAR + "SHOTS"))               # Ruby's red bar
G.col, G.parent, G.prefix, G.xf = bpy.data.collections["Ruby"], rr, "Ruby_Drop", Matrix()
numbers[22] = drop(text("N22", "LUCK: 22%", .72, (0, -.09, 9.35), bpy.data.materials["CH_DropText"], extrude=.03, offset=.006, bevel=.004))


def window(o, spans):
    d = {0: (0, 1, 'CONSTANT')}
    for a, b in sorted(spans):
        d[a] = (a, 0, 'CONSTANT')
        if b + 1 not in d or d[b + 1][1] == 1:
            d[b + 1] = (b + 1, 1, 'CONSTANT')
    bake(o, 'OBJECT', {("hide_render", 0): list(d.values()), ("hide_viewport", 0): list(d.values())}, o.name + "_vis")


def glow(m, keys):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    i = b.inputs.find('Emission Strength')
    bake(m.node_tree, 'NODETREE', {(f'nodes["{b.name}"].inputs[{i}].default_value', 0): keys}, m.name)


def luck(f):
    for o in old_sign:
        ruby.show(o.name[5:], f, False)
    for o in newbar:
        n = o.name[5:]
        ruby.show(n, f, n in ("DropPlate", "DropRim", "DropN22"))


# ---- Zack's bar, nearly empty
G.col, G.parent, G.prefix = bpy.data.collections["Zack"], zack.rig, "Zack_Spd"
src = bpy.data.objects["Zack_SpeedText"]
o = text("N20", "SPEED: 20%", .44, (0, 0, 0), bpy.data.materials["CH_NeonLight"], extrude=.02, font='bahnschrift.ttf', offset=.008)
o.matrix_basis = src.matrix_basis
pin(o, zack.rig, "Sign")
zack.meshes.append(o)
zack.special[o.name], zack.special["Zack_SpeedText"] = True, False
fill = bpy.data.objects["Zack_BarFill"]
fill.data = fill.data.copy()
x0 = min(v.co.x for v in fill.data.vertices)
for v in fill.data.vertices:
    v.co.x = x0 + (v.co.x - x0) * 20 / 85
rnd = random.Random(2)
for n in ("NeonGreen", "NeonLight", "BarFill"):
    m = bpy.data.materials["CH_" + n]
    e = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value
    ks = [(BEG, e * .4, 'CONSTANT')]
    r_ = random.Random(3)
    f = F("3E")
    while f < SHOTS["3E"][1]:
        ks.append((f, e * r_.choice((.02, .1, .3, .45, .5)), 'CONSTANT'))
        f += r_.choice((2, 3, 5, 9))
    ks.append((F("3F"), e * .35, 'CONSTANT'))
    glow(m, ks)
for o in zack.meshes:
    if "_Board_" in o.name:
        zack.special[o.name] = False
zack.neutral["IK_Foot.R"] = (zack.neutral["IK_Foot.R"][0], Quaternion())

# ================================================================ SHOTS
for a in (leo, ruby, zack):
    a.worried = True
LS, RS_, ZS, VS = (0, -9), (-5.2, -11), (5.2, -11), (0, 4)


def fists(a, f, y=3.75, x=1.75, fwd=-.7):
    for side, q in (("L", 1), ("R", -1)):
        a.reach(side, f, (q * x, fwd, y), (-q * .15, -.55, -.75))


def hands(a, f):
    a.show("Hand_R", f, True), a.show("Hand_L", f, True)


def sway(a, shot, amp=1.2, step=24, seed=0):
    r_ = random.Random(a.name + shot + str(seed))
    f0, f1 = SHOTS[shot]
    for f in range(f0, f1 + 1, step):
        a.turn("Spine", f, x=r_.uniform(-amp, amp), y=r_.uniform(-amp, amp))


# 3A  crane up to reveal the hall
cam["3A"] = Cam("3A", 24, [(0, (1.2, -37.5, 7.4), (.6, -14, 6.4)), (34, (1.4, -34, 7.8), (.4, -8, 7.6)), (128, (4.0, -31.8, 14.6), (0, 20, 10.6)), (167, (4.6, -31.8, 15.8), (0, 22, 10.6))], shake=.002)
for a in (leo, ruby, zack):
    a.enter("3A")
    a.show_open(F("3A"), True)
luck(F("3A"))
leo.walk(F("3A"), F("3A", 104), (0, -30), (0, -5), cycle=22, arms=0)
ruby.walk(F("3A"), F("3A", 96), (-2.9, -33.5), (-5.2, -8), cycle=22, arms=0)
zack.walk(F("3A"), F("3A", 116), (3.1, -34.5), (5.2, -8.5), cycle=26, arms=12, lean=6)
for a, t, s_ in ((leo, 70, 0), (ruby, 62, 8), (zack, 82, -6)):
    a.turn("Head", F("3A"), x=8), a.turn("Head", F("3A", 26), x=2, z=-22 if a is leo else 22), a.turn("Head", F("3A", t), x=-10, z=s_), a.turn("Head", F("3A", t + 40), x=-24, z=0), a.turn("Head", F("3A", 167), x=-25, z=s_ / 2)

# 3B  a voice behind the Engine
cam["3B"] = Cam("3B", 35, [(0, (.4, 5.5, 6.4), (0, -10, 6.9)), (119, (.2, 9.8, 6.6), (0, -10, 6.9))], shake=.003, focus=leo.rig, fstop=1.4)
for a in (leo, ruby, zack):
    a.enter("3B")
    a.show_open(F("3B"), True)
luck(F("3B"))
for a, P, y0, y1, t in ((leo, LS, 236, 180, 58), (ruby, RS_, 112, 174, 62), (zack, ZS, 262, 186, 60)):
    a.pos(F("3B"), *P, y0), a.pos(F("3B", t), *P, y0 + (10 if a is ruby else -10)), a.pos(F("3B", t + 11), *P, y1)
    a.turn("Head", F("3B"), x=-14, z=18), a.turn("Head", F("3B", 26), x=-4, z=-26), a.turn("Head", F("3B", 48), x=-10, z=12)
    d = 34 if y0 > 180 else -34
    a.turn("Head", F("3B", t), x=0, z=-d), a.turn("Head", F("3B", t + 10), x=-6, z=0), a.turn("Head", F("3B", 119), x=-3, z=0)
    a.move("Hips", F("3B", t), (0, 0, 0)), a.move("Hips", F("3B", t + 5), (0, 0, -.28)), a.move("Hips", F("3B", t + 14), (0, 0, 0))
    a.turn("Spine", F("3B", t + 6)), a.turn("Spine", F("3B", t + 16), x=-6), a.turn("Spine", F("3B", 119), x=-3)

# 3C  the Mayor
cam["3C"] = Cam("3C", 35, [(0, (.9, -3.2, .95), (.2, 9, .9)), (64, (.9, -3.0, .95), (.1, 5, .9)), (124, (1.6, -6.6, 1.5), (0, 4, 7.7)), (167, (1.6, -6.3, 1.5), (0, 4, 7.9))], focus=vance.rig, fstop=1.0)
vance.enter("3C")
vance.walk(F("3C"), F("3C", 92), (.7, 13.4), VS, cycle=28, arms=0, bounce=.06, lift=.5)
vance.turn("Head", F("3C"), x=4), vance.turn("Head", F("3C", 110), x=6), vance.turn("Head", F("3C", 140), x=10, z=8), vance.turn("Head", F("3C", 167), x=9, z=4)

# 3D  Progress
orb = []
for k in range(0, 240, 20):
    u = k / 239
    u = u * u * (3 - 2 * u) * .5 + u * .5
    th = rad(-44 + 84 * u)
    orb.append((k, (12.2 * math.sin(th), 4 - 12.2 * math.cos(th), 5.4), (.5 * math.sin(th), 6, 8.3), 'BEZIER'))
th = rad(40)
orb.append((239, (12.2 * math.sin(th), 4 - 12.2 * math.cos(th), 5.4), (.5 * math.sin(th), 6, 8.3)))
cam["3D"] = Cam("3D", 28, orb)
vance.enter("3D")
vance.pos(F("3D"), *VS, -22), vance.pos(F("3D", 60), *VS, -14), vance.pos(F("3D", 140), *VS, 8), vance.pos(F("3D", 239), *VS, 26)
vance.look = 0
vance.turn("Head", F("3D"), x=6)
vance.talk(F("3D", 6), F("3D", 30))
vance.talk(F("3D", 44), F("3D", 108), 1)
vance.talk(F("3D", 116), F("3D", 172), 2)
vance.talk(F("3D", 182), F("3D", 230), 3)
B_ = (-.35, -.35, -.5)
vance.rest_hand("L", F("3D", 2)), vance.reach("L", F("3D", 18), (2.2, -1.1, 4.8), (.55, -.6, .3)), vance.reach("L", F("3D", 40), (2.25, -1.0, 4.9), (.55, -.6, .3))
vance.reach("L", F("3D", 62), (2.7, .7, 6.5), (.75, .45, .5)), vance.reach("L", F("3D", 104), (2.75, .5, 6.7), (.75, .4, .55)), vance.reach("L", F("3D", 124), (1.7, -1.5, 5.0), (.0, -.7, .7))
vance.reach("L", F("3D", 166), (1.6, -1.6, 5.2), (-.1, -.6, .8)), vance.reach("L", F("3D", 184), (2.3, -.9, 4.6), (.6, -.6, .2)), vance.reach("L", F("3D", 239), (2.2, -1.0, 4.7), (.6, -.6, .3))
vance.rest_hand("R", F("3D", 86)), vance.reach("R", F("3D", 104), (-2.4, -.9, 4.9), (-.6, -.6, .3)), vance.reach("R", F("3D", 170), (-2.3, -1.0, 4.8), (-.6, -.6, .3))
vance.reach("R", F("3D", 196), (-1.15, -1.45, 5.0), (.75, .15, .2)), vance.reach("R", F("3D", 239), (-1.15, -1.45, 5.05), (.75, .15, .2))
vance.turn("Head", F("3D", 234), x=-8, z=0), vance.turn("Head", F("3D", 239), x=-10)

# 3E  Zack
cam["3E"] = Cam("3E", 50, [(0, (3.4, 3.4, 6.8), (-9, -9, 8.4)), (9, (3.5, 3.0, 6.8), (5.5, -11, 7.75)), (13, (3.6, 2.8, 6.8), (5.15, -11, 7.7)), (119, (3.7, 2.2, 6.8), (5.2, -11, 7.7))], shake=[(9, 119, .008, 4)], focus=zack.rig, fstop=.9)
zack.enter("3E"), ruby.enter("3E"), leo.enter("3E")
for a, P in ((leo, LS), (ruby, RS_)):
    a.pos(F("3E"), *P, 180), a.show_open(F("3E"), True), a.turn("Head", F("3E"), z=20 if a is leo else 12)
luck(F("3E"))
zack.pos(F("3E"), *ZS, 188)
zack.show_open(F("3E"), True)
zack.look = 4
zack.turn("Head", F("3E"), x=-4, z=4)
zack.talk(F("3E", 12), F("3E", 98))
zack.turn("Head", F("3E", 106), x=-26, z=0), zack.turn("Head", F("3E", 119), x=-28)
zack.rest_hand("R", F("3E", 6)), zack.reach("R", F("3E", 18), (-1.8, -1.9, 5.3), (-.1, -.9, .1)), zack.reach("R", F("3E", 40), (-1.7, -2.0, 5.4), (-.1, -.9, .1)), zack.reach("R", F("3E", 58), (-.75, -1.35, 4.9), (.6, .2, .2)), zack.reach("R", F("3E", 119), (-.75, -1.35, 4.8), (.6, .2, .2))
zack.turn("Spine", F("3E")), zack.turn("Spine", F("3E", 18), x=10), zack.turn("Spine", F("3E", 58), x=2), zack.turn("Spine", F("3E", 119), x=8)

# 3F  past the Mayor's shoulder
cam["3F"] = Cam("3F", 50, [(0, (3.5, 14.2, 5.9), (.7, -8.5, 7.3)), (239, (2.75, 8.6, 5.7), (.2, -8.5, 7.7))], focus=leo.rig, fstop=.7)
for a in (vance, leo, ruby, zack):
    a.enter("3F")
vance.pos(F("3F"), *VS, 0)
vance.look = 0
vance.talk(F("3F", 6), F("3F", 40)), vance.talk(F("3F", 54), F("3F", 78), 1), vance.talk(F("3F", 84), F("3F", 140), 2), vance.talk(F("3F", 148), F("3F", 176), 3), vance.talk(F("3F", 184), F("3F", 228), 4)
leo.pos(F("3F"), 0, -8.5, 180)
leo.show_open(F("3F"), True)
leo.turn("Head", F("3F"), x=4), leo.turn("Head", F("3F", 50), x=2, z=4), leo.turn("Head", F("3F", 96), x=0), leo.turn("Head", F("3F", 116), x=-22, z=4), leo.turn("Head", F("3F", 142), x=-20, z=-4), leo.turn("Head", F("3F", 160), x=4), leo.turn("Head", F("3F", 206), x=9, z=0), leo.turn("Head", F("3F", 239), x=11)
sway(leo, "3F", 1)
for a, P, q in ((ruby, RS_, -1), (zack, ZS, 1)):
    a.pos(F("3F"), *P, 180), a.show_open(F("3F"), True), sway(a, "3F", 1.4)
    a.turn("Head", F("3F"), z=0), a.turn("Head", F("3F", 60), z=q * 38), a.turn("Head", F("3F", 130), x=-6, z=q * 30), a.turn("Head", F("3F", 200), z=q * 40)
luck(F("3F"))

# 3G  pull the plug
cam["3G"] = Cam("3G", 35, [(0, (1.9, 6.4, 3.0), (0, -8.5, 5.9)), (24, (1.9, 6.2, 3.0), (0, -8.4, 6.0)), (62, (1.15, 1.9, 3.0), (0, -6.8, 7.55)), (119, (1.0, 1.2, 3.0), (0, -6.8, 7.75))], shake=[(60, 119, .004, 3)], focus=leo.rig, fstop=1.0)
for a in (leo, ruby, zack):
    a.enter("3G")
leo.walk(F("3G", 28), F("3G", 56), (0, -8.5), (0, -6.8), cycle=28, arms=0)
leo.pos(F("3G"), 0, -8.5, 180)
hands(leo, F("3G")), leo.show_open(F("3G"), True)
fists(leo, F("3G"), 3.5), fists(leo, F("3G", 10), 3.5), fists(leo, F("3G", 20), 3.95, 1.8, -.85), fists(leo, F("3G", 56), 4.3, 1.75, -1.0), fists(leo, F("3G", 119), 4.4, 1.7, -1.05)
leo.turn("Head", F("3G"), x=14), leo.turn("Head", F("3G", 26), x=10), leo.turn("Head", F("3G", 54), x=4)
leo.look = -4
leo.worried = False                                      # mouth set in a firm line
leo.talk(F("3G", 58), F("3G", 94))
leo.show_open(F("3G", 95), True)
for n in ("MouthO", "MouthOIn", "MouthOTongue"):
    leo.keysh.setdefault(n, []).extend([(F("3A"), .3, 'CONSTANT'), (F("3F"), .93, 'CONSTANT'), (F("3G", 57), .93, 'BEZIER'), (F("3H", 50), .93, 'BEZIER'), (F("3H", 62), .1, 'BEZIER'), (F("3H", 143), .1, 'BEZIER')])
leo.shake = [(F("3G", 20), F("3G", 119), .07)]
for a, P in ((ruby, RS_), (zack, ZS)):
    a.pos(F("3G"), *P, 180), a.show_open(F("3G"), True), a.turn("Head", F("3G"), z=30 if a is zack else -30)
luck(F("3G"))

# 3H  purge
H0, H1 = V((-6, 26, 40)), V((-6.5, 5, 19.5))
TG = V((0, -7.2, 5.2))
cam["3H"] = Cam("3H", 24, [(0, (12.5, -27.5, 4.6), (-.5, 2, 7.5)), (52, (12.4, -27.2, 4.6), (-.5, 2, 7.8)), (62, (12.4, -27.1, 4.6), (-6, 14, 39)), (82, (12.4, -27.0, 4.6), (-7, 11, 34)), (92, (12.4, -26.9, 4.6), (-2.5, 0, 11)), (143, (12.0, -26.0, 4.5), (-2.4, -1, 10.6))], shake=[(76, 100, .008, 2), (108, 143, .016, 2)])
for a in (vance, leo, ruby, zack):
    a.enter("3H")
vance.pos(F("3H"), 0, 6, 0)
vance.look = 0
vance.talk(F("3H", 4), F("3H", 50))
vance.rest_hand("R", F("3H", 14)), vance.reach("R", F("3H", 24), (-2.0, -1.4, 5.6), (-.3, -.8, .3)), vance.reach("R", F("3H", 36), (-1.7, -.3, 7.6), (-.15, 0, 1)), vance.reach("R", F("3H", 96), (-1.7, -.3, 7.6), (-.15, 0, 1)), vance.reach("R", F("3H", 104), (-1.5, -2.0, 5.8), (.1, -.95, 0)), vance.reach("R", F("3H", 143), (-1.5, -2.0, 5.8), (.1, -.95, 0))
vance.turn("Head", F("3H", 54), x=-14), vance.turn("Head", F("3H", 90), x=-10), vance.turn("Head", F("3H", 104), x=8), vance.turn("Head", F("3H", 143), x=8)
leo.pos(F("3H"), 0, -6.8, 180), leo.pos(F("3H", 108), 0, -6.8, 180), leo.pos(F("3H", 118), 0, -7.8, 180)
hands(leo, F("3H")), leo.show_open(F("3H"), True)
fists(leo, F("3H"), 4.4, 1.7, -1.05), fists(leo, F("3H", 88), 4.4, 1.7, -1.05)
for side, q in (("L", 1), ("R", -1)):
    leo.reach(side, F("3H", 104), (q * .75, -1.55, 6.3), (q * .1, -.35, .9)), leo.reach(side, F("3H", 143), (q * .75, -1.45, 6.3), (q * .1, -.35, .9))
leo.turn("Head", F("3H")), leo.turn("Head", F("3H", 60), x=-22), leo.turn("Head", F("3H", 98), x=-16), leo.turn("Head", F("3H", 110), x=16), leo.turn("Head", F("3H", 143), x=18)
for k, h, l in ((0, 0, 0), (96, 0, 0), (106, -.5, 10), (116, -.75, -8), (143, -.7, 8)):
    leo.move("Hips", F("3H", k), (0, 0, h)), leo.turn("Spine", F("3H", k), x=l)
leo.shake = leo.shake + [(F("3H", 104), F("3H", 143), .14)]
for a, P, q in ((ruby, RS_, -1), (zack, (8.8, -8.5), 1)):
    a.pos(F("3H"), *P, 180), a.pos(F("3H", 96), *P, 180), a.pos(F("3H", 112), P[0] * 1.3, P[1] - 1.5, 180 + q * 10)
    a.show_open(F("3H"), True)
    a.turn("Head", F("3H"), z=0), a.turn("Head", F("3H", 58), x=-24), a.turn("Head", F("3H", 96), x=-12), a.turn("Head", F("3H", 112), x=0, z=q * 44), a.turn("Head", F("3H", 143), z=q * 46)
    a.turn("Spine", F("3H", 98)), a.turn("Spine", F("3H", 112), x=-12), a.turn("Spine", F("3H", 143), x=-8)
luck(F("3H"))

for a in A.values():
    r_ = random.Random(a.name + "3")
    for f0, f1 in a.shots:
        f = f0 + r_.randrange(12, 40)
        while f < f1 - 4:
            a.blink(f)
            f += r_.randrange(50, 95)
    a.finish(cam)

# ================================================================ the Engine is running
T_ = END - BEG
for i, e in enumerate(E["rings"]):
    r0 = e.rotation_euler.copy()
    bake(e, 'OBJECT', {("rotation_euler", q): [(BEG, r0[q], 'LINEAR'), (END, r0[q] + s_ * T_ / 1000, 'LINEAR')] for q, s_ in ((0, (3, -4, 2)[i]), (2, (5, 4, -6)[i]))}, e.name)
for e, sp in E["swirl"]:
    bake(e, 'OBJECT', {("rotation_euler", 2): [(BEG, 0, 'LINEAR'), (END, sp * T_ / 24, 'LINEAR')]}, e.name)
nt = bpy.data.materials["CH_Vault_Plasma"].node_tree
i = nt.nodes["Swirl"].inputs.find('W')
bake(nt, 'NODETREE', {(f'nodes["Swirl"].inputs[{i}].default_value', 0): [(BEG, 0, 'LINEAR'), (END, T_ / 34, 'LINEAR')]}, "Plasma")
for i, m in enumerate(E["pulse"]):
    bake(m.node_tree, 'NODETREE', {('nodes["Phase"].outputs[0].default_value', 0): [(BEG, i * 2, 'LINEAR'), (END, i * 2 + T_ * (.2 + .03 * i), 'LINEAR')]}, m.name)
rnd = random.Random(8)
sp_ = {i: [] for i in range(len(E["arcs"]))}
for lane in range(2):
    f, last = BEG + lane * 3, -1
    while f < END:
        i = rnd.choice([k for k in sp_ if k != last and k % 2 == lane])
        n = rnd.choice((2, 2, 3))
        sp_[i].append((f, f + n - 1))
        last, f = i, f + n + rnd.choice((0, 0, 1, 4))
for i, s_ in sp_.items():
    window(E["arcs"][i], s_)

# purge arm: folded against the ceiling, then swings down with a little overshoot
up_, lo_, hd_, LENS = E["arm"]


def arm_at(k):
    if k <= 56:
        return H0.copy()
    if k >= 104:
        return H1.copy()
    u = (k - 56) / 48
    s = 1 - math.exp(-5.2 * u) * math.cos(5.2 * u)
    p = H0.lerp(H1, s)
    p.z -= 4.5 * math.sin(pi * min(u * 1.4, 1)) * (1 - u)
    p.y -= 3 * math.sin(pi * min(u * 1.4, 1)) * (1 - u)
    return p


tr = {o: [] for o in (up_, lo_, hd_)}
for k in [0] + list(range(56, 144, 2)):
    f = F("3H", k) if k else BEG
    h = arm_at(k)
    if k >= 108:                                         # recoil while firing
        h += V((rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), rnd.uniform(-.05, .05)))
    el = vault.elbow(h)
    look = TG if k >= 92 else h + ((h - el).normalized().lerp((TG - h).normalized(), min(max((k - 70) / 22, 0), 1)))
    tr[up_].append((f, vault.BASE, vault.aim(vault.BASE, el)))
    tr[lo_].append((f, el, vault.aim(el, h)))
    tr[hd_].append((f, h, vault.aim(h, look)))
for o, ks in tr.items():
    o.rotation_mode = 'QUATERNION'
    T, prev = {}, None
    for f, p, q in ks:
        if prev and prev.dot(q) < 0:
            q.negate()
        prev = q
        for i in range(3):
            T.setdefault(("location", i), []).append((f, p[i], 'LINEAR'))
        for i in range(4):
            T.setdefault(("rotation_quaternion", i), []).append((f, q[i], 'LINEAR'))
    bake(o, 'OBJECT', T, o.name)
glow(LENS, [(BEG, .25, 'LINEAR'), (F("3H", 70), .3, 'LINEAR'), (F("3H", 104), 3, 'LINEAR'), (END, 3, 'LINEAR')])

# ================================================================ effects
G.col, G.parent, G.prefix, G.xf = FX, None, "FX_", Matrix()
LM = [mat("FX_BoltPurple", "#B95BFF", .6, emit=1.0), mat("FX_BoltCyan", "#5CEBFA", .6, emit=1.0), mat("FX_BoltCore", "#FFFFFF", .6, emit=1.0)]
RED, REDC = mat("FX_BeamRed", "#FF1F1F", .6, emit=1.3, alpha=.42), mat("FX_BeamCore", "#FFD2CC", .6, emit=1.6)

# static round Leo's bar: a little in every shot, much more in 3G and 3H
G.parent = leo.rig
rnd = random.Random(17)
stat = []
for i in range(14):
    gs = [Geo(), Geo(), Geo()]
    for b in range(4):
        a_ = rnd.uniform(0, 6.28)
        p = V((2.3 * math.cos(a_), rnd.uniform(-.35, .1), 9.5 + .6 * math.sin(a_)))
        d = V((math.cos(a_ + rnd.uniform(-1.2, 1.2)), rnd.uniform(-.3, .3), math.sin(a_ + rnd.uniform(-1.2, 1.2)))).normalized()
        pts = [p]
        for k in range(6):
            pts.append(pts[-1] + d * rnd.uniform(.12, .32) + V([rnd.uniform(-.17, .17) for _ in range(3)]))
        tube(None, pts, [.05, .05, .045, .04, .03, .02, .008], into=gs[b % 2], m=1, seg=6)
        tube(None, pts, [.02] * 6 + [.005], into=gs[2], m=1, seg=5)
    stat.append([done(f"Static{i}_{k}", g, m) for k, (g, m) in enumerate(zip(gs, LM))])
sp_ = {i: [] for i in range(14)}
for sh, gap, lanes in (("3A", 26, 1), ("3B", 20, 1), ("3F", 22, 1), ("3G", 0, 2), ("3H", 1, 2)):
    for lane in range(lanes):
        f, last = F(sh) + lane + 2, -1
        while f < SHOTS[sh][1] - 3:
            if sh == "3G":
                gap = 8 if f < F("3G", 18) else 0
            i = rnd.choice([k for k in sp_ if k != last and k % lanes == lane])
            sp_[i].append((f, f + 1))
            last, f = i, f + 2 + (rnd.randrange(gap // 2, gap + 1) if gap else 0)
for i, s_ in sp_.items():
    for o in stat[i]:
        window(o, s_)
G.parent = None

# the beam
fire = F("3H", 108)
muz = H1 + (TG - H1).normalized() * 7.0
D = TG - muz
q_ = D.to_track_quat('Y', 'Z')
beams = []
for i in range(3):
    L = D.length
    for n, m, r0 in (("Red", RED, .95), ("Core", REDC, .42)):
        g = Geo()
        tube(None, [(rnd.uniform(-.05, .05), L * k / 14, rnd.uniform(-.05, .05)) for k in range(15)], [r0 * rnd.uniform(.8, 1.15) for _ in range(15)], into=g, m=1, seg=18)
        for t in range(2 if n == "Red" else 0):          # thin arcs winding round it
            ph = rnd.uniform(0, 6)
            tube(None, [((1.25 + .3 * math.sin(k)) * math.cos(k * .9 + ph), L * k / 26, (1.25 + .3 * math.cos(k * 1.7)) * math.sin(k * .9 + ph)) for k in range(27)], .05, into=g, m=1, seg=5)
        o = done(f"Beam{n}{i}", g, m)
        o.matrix_basis = Matrix.Translation(muz) @ q_.to_matrix().to_4x4() @ Matrix.Translation(o.location)
        window(o, [(f, f + 1) for f in range(fire + i * 2, END + 1, 6)])
for i in range(8):                                       # muzzle and impact bursts
    c, r0 = ((muz, 1.0), (TG, 1.5))[i % 2]
    g = Geo()
    for k in range(16):
        d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        if i % 2 and d.dot(D.normalized()) > .1:
            d = -d
        tube(None, [c + d * .3, c + d * r0 * rnd.uniform(1.0, 2.4)], [.13, .01], into=g, m=1, seg=5)
    town.blob(g, c, r0 * .62, i, 1, .4)
    window(done(f"Burst{i}", g, REDC), [(f, f + 1) for f in range(fire + (i // 2) * 2, END + 1, 8)])
for i in range(60):                                      # sparks off the impact
    g = Geo()
    s_ = rnd.uniform(.05, .12)
    box(g, (0, 0, 0), (s_, s_, s_ * 2.4))
    o = done(f"BeamSpark{i:02d}", g, (REDC, mat("FX_Ember", "#FF7A1F", .6, emit=1), LM[0], LM[1])[i % 4], smooth=False)
    T, f = {}, fire + rnd.randrange(10)
    while f < END:
        a_, v_, u_ = rnd.uniform(0, 6.28), rnd.uniform(.08, .32), rnd.uniform(.02, .3)
        for k in range(0, 17, 2):
            for q, val in enumerate((TG.x + math.cos(a_) * v_ * k, TG.y - .4 + math.sin(a_) * v_ * k, max(TG.z + u_ * k - .016 * k * k, .1))):
                T.setdefault(("location", q), []).append((f + k, val, 'LINEAR'))
        f += 18
    bake(o, 'OBJECT', T, o.name)
    window(o, [(fire, END)])
G_ = Geo()                                               # charge gathering at the nozzle
for i in range(24):
    g = Geo()
    town.blob(g, (0, 0, 0), rnd.uniform(.08, .18), i)
    o = done(f"Charge{i:02d}", g, REDC)
    T, f = {}, F("3H", 88) + rnd.randrange(8)
    while f < fire:
        d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(3, 6)
        for q in range(3):
            T.setdefault(("location", q), []).extend([(f, (muz + d)[q], 'LINEAR'), (f + 7, muz[q], 'CONSTANT')])
        f += 8
    bake(o, 'OBJECT', T, o.name)
    window(o, [(F("3H", 88), fire)])

# dust in the air
DU = mat("FX_Mote", "#C9D3E8", .8, emit=.35)
for j in range(4):
    g = Geo()
    for i in range(110):
        c = (rnd.uniform(-18, 18), rnd.uniform(-34, 14), rnd.uniform(.5, 22))
        s_ = rnd.uniform(.015, .04)
        box(g, c, (s_, s_, s_))
    o = done(f"Motes{j}", g, DU, smooth=False)
    bake(o, 'OBJECT', {("location", i): [(BEG, o.location[i], 'LINEAR'), (END, o.location[i] + rnd.uniform(-4, 4), 'LINEAR')] for i in range(3)}, o.name)

# fog: thin everywhere, thick along the floor
def fog(name, density, c, s, noise_=0):
    m = bpy.data.materials.new("FX_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v, u = nt.nodes.new('ShaderNodeVolumeScatter'), nt.nodes.new('ShaderNodeOutputMaterial')
    v.inputs['Color'].default_value = lin("#C7D0E6")
    v.inputs['Density'].default_value = density
    if noise_:
        tc, n, mr, sp, h, mu = (nt.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'MapRange', 'SeparateXYZ', 'MapRange', 'Math'))
        n.name, n.noise_dimensions = "Drift", '4D'
        n.inputs['Scale'].default_value = .16
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Max'].default_value = .35, .7, density
        h.inputs['From Min'].default_value, h.inputs['From Max'].default_value, h.inputs['To Min'].default_value, h.inputs['To Max'].default_value = -s[2] / 2, s[2] / 2, 1, 0
        mu.operation = 'MULTIPLY'
        for a, b in ((tc.outputs['Object'], n.inputs['Vector']), (n.outputs[0], mr.inputs['Value']), (tc.outputs['Object'], sp.inputs[0]), (sp.outputs['Z'], h.inputs['Value']), (mr.outputs[0], mu.inputs[0]), (h.outputs[0], mu.inputs[1]), (mu.outputs[0], v.inputs['Density'])):
            nt.links.new(a, b)
        k = n.inputs.find('W')
        bake(nt, 'NODETREE', {(f'nodes["Drift"].inputs[{k}].default_value', 0): [(BEG, 0, 'LINEAR'), (END, 9, 'LINEAR')]}, name)
    nt.links.new(v.outputs[0], u.inputs['Volume'])
    g = Geo()
    box(g, c, s)
    done(name, g, m, smooth=False).display_type = 'BOUNDS'


fog("Fog", .0033, (0, 10, 25), (98, 115, 44))
fog("GroundFog", .085, (0, 10, 1.45), (98, 115, 2.8), 1)

# ================================================================ light
i = S1.index("def light(")
exec(compile(S1[i:S1.index("s0, s1 =", i)], "scene1.py", "exec"))
lp = lambda ks: [(f, v, 'LINEAR') for f, v in ks]
rnd = random.Random(6)
flick = lambda base, amp, a, b, st: lp([(f, base * rnd.uniform(1 - amp, 1 + amp)) for f in range(a, b + 1, st)])
light("FillSouth", 'SUN', (-8, -30, 24), (0, 0, 4), .34, "#A9B8E6", 20, shadow=False)
light("FillNorth", 'SUN', (10, 30, 22), (0, -10, 5), .55, "#BFD0F0", 20, shadow=False)
light("Core", 'POINT', tuple(vault.C), None, 30000, "#FFE0A0", 5, flick(30000, .18, BEG, END, 5), [(BEG + k * 60, ("#FFD890", "#B9F5C0", "#A9C8FF")[k % 3]) for k in range(T_ // 60 + 1)])
light("CoreLow", 'POINT', (0, 13, 9), None, 5200, "#8FD0FF", 3, shadow=False)
for n, x, y in (("A", -11, -16), ("B", 11, -16), ("C", -10, 2), ("D", 10, 2), ("E", -14, 36), ("F", 14, 36)):
    ph = rnd.uniform(0, 6)
    light("Cable" + n, 'POINT', (x, y, 1.6), None, 1500, "#FF2A1E", 1.5, lp([(f, 1500 * (.55 + .45 * math.sin(f * .2 + ph))) for f in range(BEG, END + 1, 6)]), shadow=False)
light("Stairs", 'SPOT', (0, -45, 17), (0, -24, 0), 16000, "#8FB0FF", 1.5)
bpy.data.lights["S1_Stairs"].spot_size = rad(50)
bpy.data.lights["S1_Stairs"].spot_blend = .6
light("VanceKey", 'SPOT', (-7, -9, 12), (0, 4, 6.5), 5200, "#FFE9D8", 1.2, lp([(BEG, 0), (F("3C", 60), 0), (F("3C", 112), 5200), (F("3D"), 5200), (F("3D", 239), 5200), (F("3E"), 0), (F("3H") - 1, 0), (F("3H"), 4000), (END, 4000)]))
bpy.data.lights["S1_VanceKey"].spot_size = rad(46)
light("TrioKey", 'SPOT', (7, 7, 15), (0, -10, 5.5), 6000, "#D7E4FF", 1.5, lp([(BEG, 0), (F("3B") - 1, 0), (F("3B"), 6000), (F("3C") - 1, 6000), (F("3C"), 0), (F("3E") - 1, 0), (F("3E"), 6000), (END, 6000)]))
bpy.data.lights["S1_TrioKey"].spot_size = rad(70)
for a, c, e in ((leo, "#A65CFF", 45), (ruby, "#FF4A3A", 26), (zack, "#35F255", 12), (vance, "#FF2A2A", 46)):
    ks = None
    if a is leo:
        ks = lp([(BEG, 45), (F("3G", 14), 45)]) + flick(130, .6, F("3G", 17), END, 3)
    light("Glow_" + a.name, 'POINT', (0, -.9, 8.7), None, e, c, .5, ks, None, a.rig, False)
light("Muzzle", 'POINT', tuple(muz), None, 0, "#FF2A22", .8, lp([(F("3H", 86), 0), (fire - 1, 3500)]) + flick(12000, .3, fire, END, 2), shadow=False)
light("ArmLight", 'POINT', (1, -4, 32), None, 0, "#C9D8FF", 2, lp([(F("3H", 48), 0), (F("3H", 60), 9000), (END, 9000)]), shadow=False)
light("Impact", 'POINT', tuple(TG + V((.5, .9, .8))), None, 0, "#FF3A30", .8, lp([(fire - 1, 0)]) + flick(2600, .35, fire, END, 2), shadow=False)

w = bpy.data.worlds.new("Vault_World")
w.use_nodes = True
b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
b.inputs[0].default_value, b.inputs[1].default_value = lin("#26304A"), .22
scene.world = w

# ================================================================ output settings
scene.name = "Scene3_StatVault"
r = scene.render
r.fps, scene.frame_start, scene.frame_end = 24, BEG, END
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
scene.view_settings.exposure = 0
scene.eevee.taa_render_samples = 48
scene.eevee.volumetric_end = 130
scene.camera = cam["3A"].ob
for a in WIN.screen.areas:
    if a.type == 'VIEW_3D':
        a.spaces.active.region_3d.view_perspective = 'CAMERA'
        a.spaces.active.overlay.show_extras = False
scene.frame_set(BEG)
