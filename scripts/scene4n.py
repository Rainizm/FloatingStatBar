"""Shot 4N, frames 5437-5580: the blast comes up through the opened fountain. Run on top of Scene2_FountainOpens.blend."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
S1 = open(os.path.join(HERE, "scene1.py"), encoding="utf8").read()
t = S1[:S1.index("# ================================================================ build")]
exec(compile(t.replace('scene = bpy.data.scenes["Characters"]', 'scene = bpy.context.scene'), "scene1.py", "exec"))
SHOTS["4N"] = (5437, 5580)
BEG, END = SHOTS["4N"]
scene.timeline_markers.clear()
CAMS, FX, LIGHTS = bpy.data.collections.new("Cameras4N"), bpy.data.collections.new("Effects4N"), bpy.data.collections.new("Lights4N")
for c in (CAMS, FX, LIGHTS):
    scene.collection.children.link(c)
i = S1.index("def light(")
exec(compile(S1[i:S1.index("s0, s1 =", i)], "scene1.py", "exec"))


def window(o, a, b):
    ks = [(0, 1, 'CONSTANT'), (a, 0, 'CONSTANT'), (b + 1, 1, 'CONSTANT')]
    bake(o, 'OBJECT', {("hide_render", 0): ks, ("hide_viewport", 0): ks}, o.name + "_vis")


cam = Cam("4N", 24, [(0, (8, -31, 5.2), (0, 0, 3.5)), (10, (8, -31.2, 5.2), (0, 0, 5)), (46, (7.4, -34, 4.4), (0, 2, 23)), (143, (6.2, -38, 4.0), (0, 4, 26))], shake=[(0, 40, .022, 2), (41, 143, .005, 3)])
G.col, G.parent, G.prefix, G.xf = FX, None, "N_", Matrix()
COL = [mat("N_White", "#F4FBFF", .4, emit=1.3), mat("N_Gold", "#FFC83D", .4, emit=1.2), mat("N_Green", "#4DF07A", .4, emit=1.1), mat("N_Blue", "#4F9BFF", .4, emit=1.2), mat("N_Purple", "#B45CFF", .4, emit=1.2), mat("N_Cyan", "#5CEBFA", .4, emit=1.1)]
rnd = random.Random(21)
B0 = V((0, .5, -3))
# column of light
for n, r0, m in (("Core", 1.0, mat("N_ColCore", "#FFFFFF", .5, emit=1.5, alpha=.6)), ("Mid", 1.9, mat("N_ColMid", "#8FE8FF", .5, emit=1.0, alpha=.28)), ("Out", 2.9, mat("N_ColOut", "#B98CFF", .5, emit=.8, alpha=.14))):
    g = Geo()
    tube(None, [(rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), k * 10) for k in range(16)], [r0 * (1 + .05 * k) for k in range(16)], into=g, m=1, seg=28)
    o = done("Column" + n, g, m)
    o.location = B0
    T = {("scale", 2): [(BEG, .05, 'BEZIER'), (BEG + 12, 1.3, 'LINEAR'), (BEG + 100, 1.4, 'LINEAR')]}
    for q in (0, 1):
        T[("scale", q)] = [(BEG + k, (1.2 - .9 * max(0, (k - 50) / 50)) * rnd.uniform(.9, 1.1), 'LINEAR') for k in range(0, 101, 3)] + [(BEG + 112, .01, 'BEZIER')]
    bake(o, 'OBJECT', T, o.name)
    window(o, BEG, BEG + 112)
# shards and sparks riding up the column, then falling
for i in range(260):
    g = Geo()
    if i % 2:
        s_ = rnd.uniform(.18, .6)
        prism(g, [(-s_, -s_ * .4), (s_ * .7, -s_ * .6), (s_ * .1, s_)], -.03, .03)
    else:
        s_ = rnd.uniform(.08, .2)
        box(g, (0, 0, 0), (s_, s_, s_ * 3))
    o = done(f"Bit{i:03d}", g, COL[i % 6], smooth=False)
    f0 = BEG + int(rnd.random() ** 1.6 * 80)
    a, out, top, g_ = rnd.uniform(0, 2 * pi), rnd.uniform(.03, .22), rnd.uniform(16, 44), .021
    v = math.sqrt(2 * g_ * top)
    T = {}
    k = 0
    while f0 + k <= END:
        h = -2 + v * k - .5 * g_ * k * k if k < v / g_ else -2 + top - .07 * (k - v / g_)
        p = (math.cos(a) * (.6 + out * k), .5 + math.sin(a) * (.6 + out * k), max(h, .3))
        for q in range(3):
            T.setdefault(("location", q), []).append((f0 + k, p[q], 'LINEAR'))
        k += 4
    for q in range(3):
        a0 = rnd.uniform(0, 6)
        T[("rotation_euler", q)] = [(BEG, a0, 'LINEAR'), (END, a0 + rnd.uniform(-14, 14), 'LINEAR')]
    bake(o, 'OBJECT', T, o.name)
    window(o, f0, END)
# fireworks
SPOT = [(26, (-9, 6, 27), 1), (36, (8, 9, 31), 4), (48, (-1, 4, 36), 5), (62, (-15, 12, 33), 2), (72, (14, 6, 26), 1), (84, (3, 12, 30), 3), (96, (-7, 3, 25), 4), (106, (10, 10, 34), 5)]
for n, (k0, c, m) in enumerate(SPOT):
    f0 = BEG + k0
    for lay in range(3):
        g = Geo()
        for i in range(46):
            d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            r1 = rnd.uniform(.8, 1) * (1 - .25 * lay)
            tube(None, [d * r1 * .62, d * r1 * .85, d * r1], [.004, .012, .017], into=g, m=1, seg=5)
            town.blob(g, tuple(d * r1), .024, i)
        o = done(f"Fire{n}_{lay}", g, COL[(m, 0, 1)[lay]])
        life = 40 + 6 * lay
        T = {}
        for k in range(0, life + 1, 2):
            s_ = 9.5 * (1 - math.exp(-k / 7)) + .03 * k
            for q in range(3):
                T.setdefault(("scale", q), []).append((f0 + k, max(s_, .05), 'LINEAR'))
                T.setdefault(("location", q), []).append((f0 + k, c[q] - (.0026 * k * k if q == 2 else 0), 'LINEAR'))
        bake(o, 'OBJECT', T, o.name)
        spans = [(0, 1, 'CONSTANT'), (f0, 0, 'CONSTANT')]
        for k in range(24 + lay * 4, life, 4):               # twinkles out
            spans += [(f0 + k, 1, 'CONSTANT'), (f0 + k + 1 + (k % 3 == 0), 0, 'CONSTANT')]
        spans.append((f0 + life, 1, 'CONSTANT'))
        bake(o, 'OBJECT', {("hide_render", 0): spans, ("hide_viewport", 0): spans}, o.name + "_vis")
    hexes = {1: "#FFC83D", 2: "#4DF07A", 3: "#4F9BFF", 4: "#B45CFF", 5: "#5CEBFA"}
    light(f"Fire{n}", 'POINT', c, None, 0, hexes[m], 2, [(f0 - 1, 0, 'LINEAR'), (f0 + 2, 26000, 'LINEAR'), (f0 + 34, 0, 'LINEAR')], shadow=False)
light("Column", 'POINT', (0, .5, 6), None, 0, "#CFEFFF", 2, [(BEG, 9000, 'LINEAR'), (BEG + 12, 6000, 'LINEAR'), (BEG + 60, 3500, 'LINEAR'), (BEG + 112, 0, 'LINEAR')], shadow=False)
light("Shaft", 'POINT', (0, 1, -3), None, 0, "#FFFFFF", 1, [(BEG, 3000, 'LINEAR'), (BEG + 112, 0, 'LINEAR')], shadow=False)
scene.name = "Shot4N_Fireworks"
scene.frame_start, scene.frame_end = BEG, END
scene.camera = cam.ob
scene.frame_set(BEG)
