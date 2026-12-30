"""Underground Stat Vault: concrete hall, server racks, red cables, the Stat Engine and the purge arm.
The trio enters from the south (-Y); the Engine floats at C. Used by scene3.py (and ready for scene 4: catwalk, lever, crates)."""
import bpy, math, random
from charkit import *
from town import Parts, lathe, blob

C, R = V((0, 26, 18)), 9.0


def T(name, *a, **k):
    return mat("Vault_" + name, *a, **k)


def pulse(name, color, base=.12, peak=1.6, waves=5):
    """Glow that travels along a tube (uses the 't' attribute). The node 'Phase' is animated."""
    m = T(name, color, .5, emit=1)
    nt = m.node_tree
    if nt.nodes.get("Phase"):
        return m
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    N, L = nt.nodes.new, nt.links.new
    a, ph, mu, su, si, mr = N('ShaderNodeAttribute'), N('ShaderNodeValue'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMapRange')
    a.attribute_name, ph.name = 't', "Phase"
    mu.operation, su.operation, si.operation = 'MULTIPLY', 'SUBTRACT', 'SINE'
    mu.inputs[1].default_value = waves * 2 * pi
    mr.inputs['From Min'].default_value, mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = -.2, base, peak
    L(a.outputs['Fac'], mu.inputs[0]), L(mu.outputs[0], su.inputs[0]), L(ph.outputs[0], su.inputs[1]), L(su.outputs[0], si.inputs[0]), L(si.outputs[0], mr.inputs['Value']), L(mr.outputs[0], b.inputs['Emission Strength'])
    return m


def glass():
    m = T("Glass", "#BFEFFF", .05, emit=.25, alpha=.3)
    nt = m.node_tree
    if nt.nodes.get("Edge"):
        return m
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    w, mr = nt.nodes.new('ShaderNodeLayerWeight'), nt.nodes.new('ShaderNodeMapRange')
    w.name = "Edge"
    w.inputs[0].default_value = .35
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .05, .75
    nt.links.new(w.outputs['Facing'], mr.inputs['Value'])
    nt.links.new(mr.outputs[0], b.inputs['Alpha'])
    return m


def plasma():
    m = T("Plasma", "#FFC94A", .6, emit=1)
    nt = m.node_tree
    if nt.nodes.get("Swirl"):
        return m
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tc, n, r = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeValToRGB')
    n.name, n.noise_dimensions = "Swirl", '4D'
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = .32, 4, 1.6
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .3, lin("#1B63F0"), .72, lin("#FFD35A")
    for p, c in ((.42, "#2AC6E8"), (.52, "#35E06A"), (.62, "#F2B62E")):
        e.new(p).color = lin(c)
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    nt.links.new(n.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs['Emission Color'])
    nt.links.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Emission Strength'].default_value = .95
    return m


def hall():
    CO, C2, DK = T("Concrete", "#4B4D52", .8, "#5C5E63", .35, bump=.35, bscale=3), T("ConcreteDark", "#33353A", .85, "#3F4146", .4, bump=.3, bscale=3), T("Steel", "#2A2D33", .45, metal=.6)
    HZ = T("Hazard", "#D9A32B", .6)
    RS = T("RedStrip", "#FF2A22", .5, emit=1)
    p = Parts("Hall")
    for i in range(-5, 5):
        for j in range(-4, 7):
            box(p[CO if (i + j) % 2 else C2], (i * 10 + 5, j * 10, -.5), (9.86, 9.86, 1))
    box(p[DK], (0, 12, -1.1), (110, 112, .8))
    H = 48
    for s in (-1, 1):
        box(p[C2], (s * 50, 12, H / 2), (2, 112, H))
        for j in range(6):
            y = -30 + j * 18
            box(p[CO], (s * 46, y, H / 2), (6, 5, H))
            box(p[C2], (s * 45, y, 2), (8.5, 7, 4))
            box(p[RS], (s * 42.92, y, 14), (.12, .4, 16))
            box(p[DK], (s * 46, y, 26), (6.6, 5.6, 1))
    box(p[C2], (0, 68, H / 2), (102, 2, H))
    # south wall with the doorway
    for s in (-1, 1):
        box(p[C2], (s * 28, -35, H / 2), (46, 2, H))
        box(p[CO], (s * 6.2, -34.4, 7.5), (2.4, 3.4, 15))
    box(p[C2], (0, -35, 14 + (H - 14) / 2), (11, 2, H - 14))
    box(p[CO], (0, -34.4, 15), (15, 3.4, 2.4))
    for i in range(9):
        box(p[HZ if i % 2 else DK], (-4 + i, -32.66, 15), (1, .1, .9))
    for i in range(14):
        box(p[C2], (0, -36.4 - i * 1.05, .28 + i * .62 - 2), (10, 1.05, 4.6))
    for s in (-1, 1):
        box(p[C2], (s * 5.6, -43, 9), (1.2, 16, 22))
    # ceiling beams and pipes
    box(p[C2], (0, 12, H + .5), (102, 112, 1))
    for j in range(8):
        box(p[DK], (0, -30 + j * 13, H - 1.6), (100, 1.6, 3))
    for x, r in ((-30, .8), (-27.6, .5), (24, .9), (27, .6), (30, .6)):
        tube(None, [(x, -34, H - 4), (x, 20, H - 4), (x, 67, H - 4)], r, into=p[DK], m=1, seg=12)
    # catwalk on the west wall, with the override lever
    box(p[DK], (-40, 16, 20), (6, 44, .5))
    for y in range(-6, 40, 4):
        box(p[DK], (-37.1, y, 21.8), (.18, .18, 3.2))
        box(p[DK], (-40, y, 18.9), (6, .3, 1.8))
    for z in (22.3, 23.4):
        box(p[DK], (-37.1, 16, z), (.2, 44, .2))
    box(p[T("LeverBox", "#3B3F47", .5)], (-42.2, 16, 23.5), (1, 3, 4.4))
    box(p[T("LeverGlow", "#3CF06A", .5, emit=1)], (-41.6, 16, 25.1), (.2, 2.2, .35))
    CR = T("Crate", "#7A5A38", .8, "#8E6B45", 1)
    for x, y, z, r in ((-33, 12, 2, .1), (-33.5, 17, 2, -.2), (-28.8, 14.5, 2, .3), (-32, 14.4, 6, .5)):
        M = Matrix.Rotation(r, 3, 'Z')
        box(p[CR], (x, y, z), (4, 4, 4), M)
        for q in (-1, 1):
            for h in (-1.7, 1.7):
                box(p[DK], V((x, y, z + h)) + M @ V((0, q * 2, 0)), (4.15, .14, .4), M)
    p.write(.05)


def racks():
    p = Parts("Racks")
    BD, FR = T("RackBody", "#1D2026", .5, metal=.3), T("RackFace", "#101216", .35)
    LED = [T("LedCyan", "#43D8F2", .5, emit=1), T("LedGreen", "#4DF07A", .5, emit=.9), T("LedRed", "#FF3B30", .5, emit=1), T("LedGold", "#FFC24A", .5, emit=.9)]
    rnd = random.Random(3)
    for s in (-1, 1):
        for row, x in enumerate((20, 31)):
            for j in range(12):
                y = -24 + j * 6.4
                if row == 1 and s < 0 and 6 < y < 24:
                    continue                             # room for the crates under the catwalk
                h = 13 if row == 0 else 16
                box(p[BD], (s * x, y, h / 2), (4.4, 5.6, h))
                fx = s * (x - 2.24)
                box(p[FR], (fx, y, h / 2), (.1, 5.0, h - 1))
                for k in range(int(h * 1.15)):
                    z = 1 + k * .84
                    if z > h - .8:
                        break
                    box(p[BD], (fx - s * .06, y, z + .36), (.1, 4.8, .08))
                    for i in range(rnd.randrange(2, 7)):
                        box(p[rnd.choice(LED[:2] + LED[:1] + LED)], (fx - s * .08, y - 2.1 + rnd.randrange(14) * .32, z), (.08, .16, .12))
    p.write(0)


def engine():
    """Returns the things scene3 animates."""
    DK, ST = T("Steel", "#2A2D33", .45, metal=.6), T("EngineSteel", "#6A7079", .35, metal=.7)
    RS = T("RedStrip", "#FF2A22", .5, emit=1)
    p = Parts("Engine")
    cx, cy = C.x, C.y
    lathe(p[DK], [(11, 0), (11, 1.2), (10.2, 1.6), (9, 1.6), (9, 3), (8.2, 3.4), (5.5, 3.6), (4.2, 5.4), (3.6, 7), (2.2, 7.4), (0.02, 7.4)], 64, (cx, cy, 0))
    lathe(p[RS], [(9.06, 2.0), (9.06, 2.35)], 64, (cx, cy, 0))
    lathe(p[RS], [(4.5, 5.1), (4.32, 5.35)], 64, (cx, cy, 0))
    lathe(p[DK], [(9, 48), (8, 42), (5.4, 40), (4, 34), (3.4, 30.2), (1.8, 28.9), (.02, 28.6)], 48, (cx, cy, 0))
    lathe(p[RS], [(5.55, 40.2), (4.6, 36.7)], 48, (cx, cy, 0))
    for i in range(6):                                   # claws around the glass
        a = 2 * pi * (i + .5) / 6
        d = V((math.cos(a), math.sin(a), 0))
        for up in (1, -1):
            pts = [C + d * r + V((0, 0, up * z)) for r, z in ((3.4, 11.6), (6.4, 10.6), (8.6, 7.6), (9.7, 4.2))]
            tube(None, pts, [.9, .75, .55, .2], into=p[ST], m=4, seg=10)
    p.write(0)
    out = {"rings": [], "swirl": []}
    old = G.parent
    for i, (r, t, tilt) in enumerate(((10.6, .32, (.35, .2, 0)), (11.6, .26, (-.5, .55, 0)), (12.5, .22, (1.1, -.3, 0)))):
        e = empty(f"EngineRing{i}", None, C, tilt)
        G.parent = e
        g = Geo()
        tube(None, [(r * math.cos(2 * pi * k / 90), r * math.sin(2 * pi * k / 90), 0) for k in range(91)], t, into=g, m=1, seg=10)
        for k in range(12):
            a = 2 * pi * k / 12
            box(g, (r * math.cos(a), r * math.sin(a), 0), (1.3, .7, .8), Matrix.Rotation(a, 3, 'Z'))
        done(f"Ring{i}", g, ST)
        out["rings"].append(e)
    G.parent = old
    g = Geo()
    blob(g, (0, 0, 0), R, 0, 1, 0)
    n, m = 64, 32
    g = Geo()
    lathe(g, [(max(R * math.sin(pi * i / m), .01), -R * math.cos(pi * i / m)) for i in range(m + 1)], n)
    e = empty("EngineCore", None, C)
    G.parent = e
    done("Glass", g, glass())
    g = Geo()
    lathe(g, [(max(4.6 * math.sin(pi * i / m), .01), -4.6 * math.cos(pi * i / m)) for i in range(m + 1)], n)
    out["plasma"] = done("Plasma", g, plasma())
    G.parent = old
    rnd = random.Random(5)
    cols = [T("StreamGold", "#FFC83D", .5, emit=1), T("StreamGreen", "#3CF06A", .5, emit=1), T("StreamBlue", "#3E8BFF", .5, emit=1)]
    for i in range(12):
        e = empty(f"Stream{i}", None, C, (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), 0))
        G.parent = e
        g = Geo()
        r0, turns = rnd.uniform(5.2, 7.9), rnd.uniform(.5, .95)
        pts = []
        for k in range(40):
            a = 2 * pi * turns * k / 39
            rr = r0 + .5 * math.sin(3 * a + i)
            pts.append((rr * math.cos(a), rr * math.sin(a), .9 * math.sin(2 * a + i)))
        tube(None, pts, [.02] + [.09 + .07 * math.sin(pi * k / 39) for k in range(38)] + [.01], into=g, m=1, seg=8)
        for k in range(16):
            a = rnd.uniform(0, 2 * pi * turns)
            blob(g, (r0 * math.cos(a), r0 * math.sin(a), rnd.uniform(-1, 1)), rnd.uniform(.05, .13), k)
        done(f"Stream{i}", g, cols[i % 3])
        out["swirl"].append((e, rnd.choice((-1, 1)) * rnd.uniform(1.0, 2.2)))
    G.parent = old
    # arcs crackling inside the glass
    out["arcs"] = []
    for i in range(10):
        g = Geo()
        for b in range(3):
            d1 = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            d2 = (d1 + V((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rnd.uniform(-.7, .7)))).normalized()
            pts = [C + (d1 * 4.6).lerp(d2 * 8.8, k / 8) + V([rnd.uniform(-.5, .5) if 0 < k < 8 else 0 for _ in range(3)]) for k in range(9)]
            tube(None, pts, [.09] * 8 + [.03], into=g, m=1, seg=6)
        out["arcs"].append(done(f"CoreArc{i}", g, [T("ArcGold", "#FFE9A8", .5, emit=1), T("ArcGreen", "#B8FFC9", .5, emit=1), T("ArcBlue", "#BBD9FF", .5, emit=1)][i % 3]))
    return out


def cables():
    """Fat cables across the floor and up the walls, with red light running to the Engine."""
    RUB = T("CableRubber", "#17181B", .55)
    PU = [pulse(f"CablePulse{i}", "#FF241C", waves=w) for i, w in enumerate((4, 6, 5))]
    gs, gr = [Geo(), Geo(), Geo()], Geo()
    rnd = random.Random(11)
    starts = [(s * 17.4, -22 + j * 6.4 + 1.6, .3) for s in (-1, 1) for j in range(10)] + [(s * x, -33.6, 9) for s in (-1, 1) for x in (9, 12.5, 16)] + [(s * 24, 66.5, 20) for s in (-1, 1)]
    for i, q in enumerate(starts):
        a = math.atan2(q[1] - C.y, q[0]) + rnd.uniform(-.12, .12)
        end = V((C.x + 10.6 * math.cos(a), C.y + 10.6 * math.sin(a), .8))
        q = V(q)
        pts = [q]
        if q.z > 1:
            pts += [V((q.x, q.y + (1 if q.y < 0 else -1), .9)), V((q.x, q.y + (3 if q.y < 0 else -3), .34))]
        s0 = pts[-1]
        for k in range(1, 6):
            u = k / 6
            w = s0.lerp(end, u)
            sx = 1 if q.x > 0 else -1
            keep = max(0, 1 - abs(w.y + 9) / 14)         # leave the aisle where people stand clear
            w.x += sx * (keep * 4.5) + rnd.uniform(-1, 1)
            w.z = .34
            pts.append(w)
        pts += [end, end + V((-1.4 * math.cos(a), -1.4 * math.sin(a), 1.3))]
        r = rnd.uniform(.26, .42)
        tube(None, pts, r, into=gr, m=5, seg=10)
        up = [p + V((0, 0, r * .72)) for p in pts]
        tube(None, up, r * .55, into=gs[i % 3], m=5, seg=8)
    done("Cables", gr, RUB)
    for i, g in enumerate(gs):
        done(f"CableGlow{i}", g, PU[i])
    return PU


# ---------------------------------------------------------------- purge arm
L1, L2 = 18.0, 16.0
BASE = V((-10, 14, 45))


def arm():
    DK, ST, HZ, RS = T("Steel", "#2A2D33", .45, metal=.6), T("ArmSteel", "#4C525C", .38, metal=.7), T("Hazard", "#D9A32B", .6), T("RedStrip", "#FF2A22", .5, emit=1)
    old = G.parent
    g = Geo()
    lathe(g, [(3.6, 48), (3.4, 46.6), (2.2, 46), (2.0, 44)], 32, (BASE.x, BASE.y, 0))
    done("ArmBase", g, DK)
    parts = []
    for n, L, w in (("Upper", L1, 3.6), ("Lower", L2, 2.8)):
        e = empty("Arm" + n, None)
        G.parent = e
        p = Parts("Arm" + n)
        for s in (-1, 1):
            box(p[ST], (s * w * .42, L / 2, 0), (w * .28, L - 1.4, w * .9))
        k = int(L / 2.2)
        for i in range(k):
            box(p[DK], (0, 1.6 + i * (L - 3) / (k - 1), 0), (w * .8, .4, w * .6), Matrix.Rotation(.6 if i % 2 else -.6, 3, 'X'))
        for i in range(6):
            box(p[HZ if i % 2 else DK], (0, L * .5 - 1.5 + i * .55, w * .47), (w * 1.05, .55, .12))
            box(p[HZ if i % 2 else DK], (0, L * .5 - 1.5 + i * .55, -w * .47), (w * 1.05, .55, .12))
        for s in (-1, 1):
            box(p[RS], (s * w * .57, L / 2, 0), (.08, L - 4, .16))
        p.write(.05)
        g = Geo()                                        # joint drum and piston
        tube(None, [(-w * .75, 0, 0), (w * .75, 0, 0)], w * .72, into=g, m=1, seg=28)
        done(n + "Joint", g, DK)
        g = Geo()
        tube(None, [(0, 1.2, w * .75), (0, L * .55, w * .6)], .26, into=g, m=1, seg=12)
        done(n + "Piston", g, T("Chrome", "#C9CED6", .15, metal=1))
        parts.append(e)
    h = empty("ArmHead", None)
    h.scale = (1.6, 1.6, 1.6)
    G.parent = h
    p = Parts("ArmHead")                                 # nozzle points along +Y
    def lat(m, prof):
        q = Geo()
        lathe(q, prof, 32)
        M = Matrix.Rotation(-pi / 2, 3, 'X')
        p[m].add([M @ v for v in q.v], q.f)
        p[m].smooth = True
    lat(DK, [(.02, -1.4), (1.5, -1.2), (1.7, .4), (1.3, 1.2), (1.35, 2.6), (1.0, 2.8), (.9, 2.0)])
    lat(HZ, [(1.38, 1.5), (1.38, 1.9)])
    lat(RS, [(1.73, -.5), (1.76, -.2)])
    p.write(0)
    g = Geo()
    for i in range(4):
        a = pi / 4 + i * pi / 2
        d = V((math.cos(a), 0, math.sin(a)))
        tube(None, [d * 1.5 + V((0, .6, 0)), d * 2.2 + V((0, 2.2, 0)), d * 1.7 + V((0, 4.2, 0)), d * .8 + V((0, 5.0, 0))], [.34, .3, .22, .06], into=g, m=4, seg=8)
    done("ArmClaws", g, ST)
    LENS = T("Lens", "#FF2A1E", .4, emit=.6)
    g = Geo()
    blob(g, (0, 2.3, 0), .85, 0, 1, 0)
    done("ArmLens", g, LENS)
    G.parent = old
    return parts[0], parts[1], h, LENS


def elbow(h):
    """Where the elbow has to be so both arm sections keep their length."""
    d = h - BASE
    D = min(d.length, L1 + L2 - .01)
    a = (L1 ** 2 - L2 ** 2 + D * D) / (2 * D)
    k = math.sqrt(max(L1 ** 2 - a * a, 0))
    side = V((-.75, 1, .25))
    side = (side - d.normalized() * side.dot(d.normalized())).normalized()
    return BASE + d.normalized() * a + side * k


def aim(a, b):
    """Rotation that points +Y from a to b."""
    return (V(b) - V(a)).to_track_quat('Y', 'Z')


def lever():
    """Override lever on the catwalk, hinged so it can be kicked down (turn the empty about Y)."""
    old = G.parent
    e = empty("OverrideLever", None, (-41.6, 16, 23.6))
    G.parent = e
    g = Geo()
    box(g, (.48, 0, 1.3), (.42, .42, 2.8), Matrix.Rotation(.35, 3, 'Y'))
    done("LeverStick", g, T("Steel", "#2A2D33"))
    g = Geo()
    lathe(g, [(.02, 2.2), (.55, 2.45), (.55, 3.0), (.02, 3.3)], 16, (.99, 0, 0))
    done("LeverKnob", g, T("LeverKnob", "#FF3A2E", .4, emit=.5))
    G.parent = old
    return e


def build_vault(scene):
    G.col = bpy.data.collections.new("Vault")
    scene.collection.children.link(G.col)
    G.prefix, G.xf, G.parent = "Vault_", Matrix(), None
    hall()
    racks()
    e = engine()
    e["pulse"] = cables()
    e["arm"] = arm()
    e["lever"] = lever()
    return e
