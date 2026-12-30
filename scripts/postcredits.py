"""Post-credits, shots PC1-PC2, frames 6949-7236. Run on top of Leo_Ruby_Zack.blend."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
S1 = open(os.path.join(HERE, "scene1.py"), encoding="utf8").read()
BAR = "# ================================================================ "
exec(compile(S1[:S1.index("# ---- townsfolk")], "scene1.py", "exec"))      # tools and town only
SHOTS.update({"PC1": (6949, 7068), "PC2": (7069, 7236)})
F = lambda s, k=0: SHOTS[s][0] + k
BEG, END = 6949, 7236
for n in ("Leo", "Ruby", "Zack", "Vance"):               # nobody is around
    for o in list(bpy.data.collections[n].objects):
        bpy.data.objects.remove(o)


def window(o, spans):
    d = {0: (0, 1, 'CONSTANT')}
    for a, b in sorted(spans):
        d[a] = (a, 0, 'CONSTANT')
        d[b + 1] = (b + 1, 1, 'CONSTANT')
    bake(o, 'OBJECT', {("hide_render", 0): list(d.values()), ("hide_viewport", 0): list(d.values())}, o.name + "_vis")


CZ = V((0, 48.3, 35.8))
cam = {"PC1": Cam("PC1", 50, [(0, (3.5, 8, 24.5), (0, 48, 37.2), 'LINEAR'), (119, (2.6, 14, 27.0), (0, 48, 36.4), 'LINEAR')], lens_keys=[(0, 50), (119, 78)])}
clock[0].rotation_euler[1], clock[1].rotation_euler[1] = rad(352), rad(288)
ZAP = F("PC1", 96)
G.col, G.parent, G.prefix, G.xf = FX, None, "PC_", Matrix()
rnd = random.Random(13)
PU, CY, WH = mat("FX_BoltPurple", "#B95BFF", .6, emit=1.3), mat("FX_BoltCyan", "#5CEBFA", .6, emit=1.1), mat("FX_BoltCore", "#FFFFFF", .6, emit=1.3)


def bolts(name, starts, n, spans_of, L=(.25, .6), w=.06):
    """n variants of little forked arcs; starts(rnd) gives a point and an outward direction."""
    for i in range(n):
        gs = [Geo(), Geo(), Geo()]
        for b in range(5):
            p, d = starts(rnd)
            pts = [p]
            for k in range(7):
                pts.append(pts[-1] + (d + V([rnd.uniform(-.9, .9) for _ in range(3)])).normalized() * rnd.uniform(*L))
            rs = [w * (1 - k / 8) + .006 for k in range(8)]
            tube(None, pts, rs, into=gs[b % 5 == 4], m=1, seg=6)
            tube(None, pts, [q * .4 for q in rs], into=gs[2], m=1, seg=5)
        for g, m, q in zip(gs, (PU, CY, WH), "ABC"):
            window(done(f"{name}{i}{q}", g, m), spans_of(i))


def face_pt(r):
    a = r.uniform(0, 2 * pi)
    return V((3.7 * math.cos(a), 48.0, 35.8 + 3.7 * math.sin(a))), V((math.cos(a), -.2, math.sin(a)))


bolts("Zap", face_pt, 6, lambda i: [(f, f + 1) for f in range(ZAP + i * 2, F("PC1", 119) + 1, 12) if f < ZAP + 10 or f > ZAP + 14], w=.09)

# stars
SK = mat("FX_Star", "#FFFFFF", .5, emit=1.4)
SK2 = mat("FX_Star2", "#BFD2FF", .5, emit=1.0)
gs = [Geo(), Geo()]
for i in range(1100):
    d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
    if d.z < .02:
        d.z = abs(d.z) + .02
    s_ = rnd.choice((.28, .34, .4, .5, .75))
    box(gs[i % 2], tuple(d.normalized() * 480), (s_, s_, s_), Matrix.Rotation(rnd.uniform(0, 1.5), 3, 'Z') @ Matrix.Rotation(rnd.uniform(0, 1.5), 3, 'X'))
done("StarsA", gs[0], SK, smooth=False), done("StarsB", gs[1], SK2, smooth=False)

# ---- the bell chamber, built apart from the town
O = V((0, 0, 230))
WD, ST_, BZ, IR = mat("Set_BellWood", "#4A3323", .8, "#5E432E", 1.5), mat("Set_BellStone", "#8E826C", .85, "#A09378", .5, bump=.3, bscale=4), mat("Set_BellBronze", "#A8783A", .32, "#8A6A3A", 1.5, metal=.85), mat("Set_BellIron", "#23262B", .5, metal=.5)
g, gw = Geo(), Geo()
box(g, (0, 0, -.5), (15, 15, 1)), box(g, (0, 0, 11.6), (15, 15, 1))
for x in (-1, 1):
    for y in (-1, 1):
        box(g, (x * 6.4, y * 6.4, 5.5), (2.2, 2.2, 12))
for s_ in (-1, 1):
    for k, (dz, w_) in enumerate(((9.9, 3.2), (9.2, 2.2), (8.5, 1.3))):       # stepped arches
        for q in (-1, 1):
            box(g, (q * (5.3 - w_ / 2), s_ * 6.6, dz + .35), (w_, 1.4, .75)), box(g, (s_ * 6.6, q * (5.3 - w_ / 2), dz + .35), (1.4, w_, .75))
    box(g, (0, s_ * 6.6, 10.9), (11, 1.4, 1.4)), box(g, (s_ * 6.6, 0, 10.9), (1.4, 11, 1.4))
    box(g, (0, s_ * 6.9, .6), (11, .7, 1.2)), box(g, (s_ * 6.9, 0, .6), (.7, 11, 1.2))
box(gw, (0, 0, 9.4), (14, .9, .9)), box(gw, (-2.2, 0, 10.3), (.6, .6, 2)), box(gw, (2.2, 0, 10.3), (.6, .6, 2))
for gg, m, n in ((g, ST_, "Stone"), (gw, WD, "Beam")):
    o = done("Bell" + n, gg, m, smooth=False, bevel=.05)
    o.location = o.location + O
g = Geo()
BELL = [(.02, 8.55), (.5, 8.5), (.95, 8.2), (1.2, 7.6), (1.32, 6.6), (1.55, 5.7), (2.0, 4.9), (2.3, 4.6), (2.32, 4.4), (2.1, 4.4), (1.8, 4.8), (1.35, 5.7), (1.1, 7.4), (.02, 8.0)]
town.lathe(g, BELL, 64)
for z, r in ((7.7, 1.2), (5.15, 1.9), (4.85, 2.06)):
    tube(None, [(r * math.cos(2 * pi * k / 48), r * math.sin(2 * pi * k / 48), z) for k in range(49)], .06, into=g, m=1, seg=8)
done("Bell", g, BZ).location += O
g = Geo()
tube(None, [(0, 0, 7.9), (0, 0, 4.7)], .1, into=g, m=1, seg=10)
town.blob(g, (0, 0, 4.35), .42, 1, 1, 0)
tube(None, [(-.5, 0, 8.5), (-.5, 0, 9.2)], .14, into=g, m=1, seg=10), tube(None, [(.5, 0, 8.5), (.5, 0, 9.2)], .14, into=g, m=1, seg=10)
done("Clapper", g, IR).location += O


def bell_pt(r):
    a, z = r.uniform(pi, 2 * pi) if r.random() < .8 else r.uniform(0, pi), r.uniform(4.5, 6.4)
    rr = 2.36 - max(0, z - 4.5) * .42
    d = V((math.cos(a), math.sin(a), r.uniform(-.7, .5)))
    return O + V((rr * math.cos(a), rr * math.sin(a), z)), d.normalized()


BUSY = [(4, 20), (28, 34), (46, 62), (70, 74), (88, 100), (112, 116), (126, 140)]
on = lambda k: any(a <= k <= b for a, b in BUSY)
bolts("Arc", bell_pt, 9, lambda i: [(F("PC2", k), F("PC2", k + 1)) for k in range(i * 2, 144, 18) if on(k)], L=(.16, .42), w=.045)
cam["PC2"] = Cam("PC2", 35, [(0, tuple(O + V((3.6, -11.0, 2.2))), tuple(O + V((0, 0, 5.6)))), (167, tuple(O + V((2.4, -9.4, 2.6))), tuple(O + V((0, -.4, 5.2))))])

# hologram
H = empty("Hologram", None, tuple(O + V((.25, -3.1, 3.25))))
H.rotation_euler[2] = rad(13)
H.scale = (.8, .8, .8)
G.parent = H
HP_, HR, HT = mat("PC_HoloPlate", "#3A1470", .5, emit=.35, alpha=.28), mat("PC_HoloRim", "#C27BFF", .5, emit=.6, alpha=.5), mat("PC_HoloText", "#F1DEFF", .5, emit=.85)
g = Geo()
prism(g, rrect(5.6, 1.1, .1), -.01, .03, (0, 0, 0))
plate = done("HoloPlate", g, HP_, smooth=False)
frame("HoloRim", 5.6, 1.1, .1, (0, -.03, 0), .035, HR)
rim = G.col.objects["PC_HoloRim"]
g = Geo()
for k in range(9):
    box(g, (0, -.035, -.45 + k * .11), (5.4, .006, .012))
scan = done("HoloScan", g, HR, smooth=False)
words = []
for n in range(1, 5):
    body = "[SYSTEM REBOOTING" + "..." + "]"
    words.append(text(f"HoloText{n}", body, .43, (0, -.07, -.02), HT, extrude=.012, font='bahnschrift.ttf', offset=.006))
G.parent = None
vis, tv = [], [[], [], [], []]
START = 40
for k in (START, START + 3, START + 7):                  # stutters into life
    vis.append((F("PC2", k), F("PC2", k + 1)))
k = START + 10
n = 0
while k < 144:                                           # then blinks slowly, dots counting up
    e = min(k + 19, 143)
    vis.append((F("PC2", k), F("PC2", e)))
    for q in range(4):
        a_ = k + q * 5
        if a_ <= e:
            tv[q].append((F("PC2", a_), F("PC2", min(a_ + 4, e))))
    k += 26
for o in (plate, rim, scan):
    window(o, vis)
for q, o in enumerate(words):
    window(o, tv[q] + ([v for v in vis[:3]] if q == 0 else []))

# ================================================================ night
i = S1.index("def light(")
exec(compile(S1[i:S1.index("s0, s1 =", i)], "scene1.py", "exec"))
light("Moon", 'SUN', (-16, -22, 24), (0, 0, 0), 1.15, "#9DB4F2", 1)
light("NightFill", 'SUN', (18, -20, 14), (0, 0, 0), .28, "#6C7FD0", 20, shadow=False)
light("ClockFace", 'POINT', (0, 43, 35.8), None, 420, "#FFE2AE", 2, shadow=False)
r_ = random.Random(2)
light("Zap", 'POINT', (0, 45.4, 35.8), None, 0, "#A64BFF", 1, [(ZAP - 1, 0, 'CONSTANT')] + [(f, r_.choice((0, 700, 2600, 4200)) if f < ZAP + 10 else r_.choice((0, 0, 900)), 'CONSTANT') for f in range(ZAP, F("PC1", 119), 2)] + [(F("PC1", 119), 0, 'CONSTANT')], shadow=False)
light("BellSpark", 'POINT', tuple(O + V((.6, -3.0, 5.0))), None, 0, "#A64BFF", .5, [(F("PC2") - 1, 0, 'CONSTANT')] + [(F("PC2", k), r_.uniform(180, 520) if on(k) else 12, 'CONSTANT') for k in range(0, 168, 2)], shadow=False)
light("BellHolo", 'POINT', tuple(O + V((.4, -4.2, 3.6))), None, 0, "#C79BFF", 1, [(F("PC2"), 0, 'CONSTANT')] + [k for a, b in vis for k in ((a, 70, 'CONSTANT'), (b + 1, 0, 'CONSTANT'))], shadow=False)
light("BellMoon", 'SPOT', tuple(O + V((-4, -17, 8))), tuple(O + V((0, 0, 6))), 7000, "#A9BEFF", 1)
w = bpy.data.worlds.new("Night_Sky")
w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
tc, sp, r = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sp.inputs[0]), nt.links.new(sp.outputs['Z'], r.inputs[0]), nt.links.new(r.outputs[0], bg.inputs[0])
e = r.color_ramp.elements
e[0].position, e[0].color, e[1].position, e[1].color = 0, lin("#2C3666"), 1, lin("#0A0E24")
e.new(.3).color = lin("#1A2147")
bg.inputs[1].default_value = .55
scene.world = w
for o in bpy.data.objects:
    if "Cloud" in o.name:
        o.hide_render = o.hide_viewport = True
t = S1[S1.index(BAR + "output settings"):]
exec(compile(t.replace('"Scene1_TownSquare"', '"PostCredits_ClockTower"').replace("scene.frame_end = 24, 1, 1824", "scene.frame_end = 24, BEG, END").replace('cam["1A"]', 'cam["PC1"]').replace("scene.frame_set(1)", "scene.frame_set(BEG)"), "scene1.py", "exec"))
