"""Town square set for Scene 1. Fountain at the origin, Town Hall to the north (+Y), shops on the other sides."""
import bpy, math, random
from charkit import *


def T(name, *a, **k):
    return mat("Set_" + name, *a, **k)


class Parts:
    """Collects boxes and solids per material, then writes one object per material."""
    def __init__(s, name):
        s.name, s.g = name, {}

    def __getitem__(s, m):
        return s.g.setdefault(m.name, Geo())

    def write(s, bevel=.04):
        for n, g in s.g.items():
            smooth = getattr(g, 'smooth', False)
            mk(f"{s.name}_{n.replace('CH_Set_', '')}", g.v, g.f, bpy.data.materials[n], smooth=smooth, bevel=0 if smooth else bevel)


def lathe(g, prof, seg=48, c=(0, 0, 0)):
    v = [V((c[0] + r * math.cos(2 * pi * j / seg), c[1] + r * math.sin(2 * pi * j / seg), c[2] + z)) for r, z in prof for j in range(seg)]
    g.add(v, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(prof) - 1) for j in range(seg)])
    g.smooth = True


def blob(g, c, r, seed=0, squash=1, rough=.16):
    v, f = [], []
    n, m = 18, 11
    for i in range(m + 1):
        a = pi * i / m
        for j in range(n):
            b = 2 * pi * j / n
            d = V((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a) * squash))
            v.append(V(c) + d * r * (1 + rough * noise.noise(d * 2.2 + V((seed, 0, 0)))))
    for i in range(m):
        for j in range(n):
            f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    g.add(v, f)
    g.smooth = True


def place(x, y, deg):
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z')


def label(name, body, size, c, m, font='georgiab.ttf', extrude=.05):
    o = text(name, body, size, (0, 0, 0), m, extrude=extrude, font=font)
    o.matrix_basis = G.xf @ Matrix.Translation(c)
    return o


def shop(name, x, y, deg, w, h, wall, awn, sign, trim="#EFE6D6", door="#7A4A2B", floors=2, seed=0):
    """Front faces local -Y at y=0."""
    G.xf = place(x, y, deg)
    p = Parts(name)
    W, TR = T("Wall" + wall, wall, .85, bump=.3, bscale=6), T("Trim" + trim, trim, .7)
    GL, STONE = T("Glass", "#24343F", .12), T("Plinth", "#B7ADA0", .85)
    WARM = T("ShopGlow", "#FFD79A", .5, emit=.55)
    A, AW = T("Awn" + awn, awn, .8), T("AwnWhite", "#F7F2E8", .8)
    D = T("Door" + door, door, .5)
    G1, FL = T("Leaf", "#5E9A45", .8, "#7DB658", 1.5), T("Flower", "#EF7F9B", .7)
    box(p[W], (0, 6, h / 2), (w, 12, h))
    box(p[STONE], (0, 5.95, .5), (w + .3, 12.3, 1))
    for z in (h - .3, h - .85):
        box(p[TR], (0, 5.9, z), (w + (1.1 if z > h - .5 else .6), 12.8 if z > h - .5 else 12.4, .5))
    box(p[TR], (0, -.1, 9.6), (w + .3, .5, .45))
    for s in (-1, 1):
        box(p[TR], (s * (w / 2 - .4), -.12, h / 2), (.8, .4, h - 1))
    # shopfront
    dw = 3.2
    ww = w - dw - 4.2
    wx = -w / 2 + 1.6 + ww / 2
    dx = w / 2 - 1.8 - dw / 2
    box(p[WARM], (wx, .02, 3.9), (ww, .1, 4.6))
    box(p[GL], (dx, -.1, 4.4), (dw - 1.0, .12, 3.2))
    box(p[D], (dx, -.04, 3.4), (dw, .2, 6.4))
    for a, b, c, d in ((wx, 1.45, ww + .6, .4), (wx, 6.4, ww + .6, .4), (dx, 6.8, dw + .7, .45)):
        box(p[TR], (a, -.15, b), (c, .4, d))
    n = max(int(ww / 2.6), 2)
    for i in range(n + 1):
        box(p[TR], (wx - ww / 2 + ww * i / n, -.15, 3.9), (.28, .35, 4.9))
    for s in (-1, 1):
        box(p[TR], (dx + s * (dw / 2 + .15), -.15, 3.5), (.35, .4, 6.6))
    box(p[T("Brass", "#D8A640", .3, metal=.8)], (dx - dw / 2 + .5, -.25, 3.4), (.14, .22, .9))
    rnd = random.Random(seed)
    goods = [T("Bread", "#D99A55", .7), T("Cake", "#F4C6CF", .6), T("Teal", "#5FB6AE", .6)]
    for k in range(2):
        box(p[D], (wx, -.02, 2.4 + 1.7 * k), (ww - .3, .1, .14))
        for i in range(int(ww / .9)):
            blob(p[goods[rnd.randrange(3) if "Bakery" not in name else rnd.randrange(2)]], (wx - ww / 2 + .6 + i * .88, -.05, 2.72 + 1.7 * k), .32, i, .75)
    # striped awning
    k = int(w // 1.3)
    for i in range(k):
        a, b = -w / 2 + .3 + (w - .6) * i / k, -w / 2 + .3 + (w - .6) * (i + 1) / k
        g = p[A if i % 2 else AW]
        g.add([V(q) for q in ((a, -.1, 8.3), (b, -.1, 8.3), (b, -2.7, 7.0), (a, -2.7, 7.0), (b, -2.75, 6.35), (a, -2.75, 6.35), (a, -.1, 8.15), (b, -.1, 8.15), (b, -2.6, 6.9), (a, -2.6, 6.9))],
              [(0, 1, 2, 3), (3, 2, 4, 5), (6, 7, 8, 9), (0, 3, 9, 6), (1, 2, 8, 7)])
    # sign, tucked between awning and cornice
    box(p[T("SignBoard", "#FBF3E2", .6)], (0, -.35, 11.0), (min(w - 3, len(sign) * 1.05 + 2.2), .35, 2.1))
    label(name + "_Sign", sign, 1.75, (0, -.58, 11.0), T("SignText", "#5A3A22", .6))
    # upper windows
    cols = max(int(w // 5), 2)
    for f in range(floors - 1):
        z = 15.2 + f * 6
        if z + 2.5 > h:
            break
        for i in range(cols):
            a = -w / 2 + w * (i + .5) / cols
            box(p[GL], (a, -.02, z), (2.2, .12, 3.4))
            for q, r in (((a, -.15, z + 1.85), (3.0, .45, .4)), ((a, -.2, z - 1.85), (3.0, .6, .35)), ((a - 1.2, -.12, z), (.3, .3, 3.6)), ((a + 1.2, -.12, z), (.3, .3, 3.6)), ((a, -.1, z), (.16, .2, 3.4)), ((a, -.1, z), (2.2, .2, .16))):
                box(p[TR], q, r)
            box(p[D], (a, -.65, z - 1.5), (2.6, .7, .55))
            for j in range(6):
                blob(p[G1], (a - 1.05 + j * .42, -.7, z - 1.12), .3, j)
                blob(p[FL], (a - 1.0 + j * .42, -.95, z - .95 + .1 * (j % 2)), .14, j)
    p.write()
    G.xf = Matrix()


def town_hall(y=46):
    G.xf = place(0, y, 0)
    p = Parts("TownHall")
    S1, S2 = T("HallStone", "#D9C49C", .85, "#CDB58A", .35, bump=.3, bscale=5), T("HallTrim", "#EDE6D8", .75)
    GL, D, RF = T("Glass", "#24343F", .12), T("HallDoor", "#6B3A20", .5), T("HallRoof", "#4F7F8A", .6)
    BR = T("Brass", "#D8A640", .3, metal=.8)
    box(p[S1], (0, 8, 11), (52, 14, 22))
    for z, e in ((22.2, 1.6), (21.4, .9), (11.2, .5), (1, .6)):
        box(p[S2], (0, 8, z), (52 + e, 14 + e, .8 if z != 1 else 2))
    for i in range(6):
        box(p[S2], (0, -1 - i * .9, 1.85 - i * .36), (24 + i * 1.4, 9, .36))
    for i in range(6):
        x = -10 + i * 4
        lathe(p[T("HallColumn", "#EFE9DC", .7)], [(1.0, 2), (1.0, 2.5), (.8, 2.8), (.74, 9), (.68, 15), (.95, 15.5), (1.05, 16)], 20, (x, -3.6, 0))
    box(p[S2], (0, -1.6, 16.6), (24, 6, 1.2))
    prism(p[S2], [(-12.6, 17.2), (12.6, 17.2), (0, 22.6)], -4.8, 1.2)
    prism(p[S1], [(-10.2, 17.8), (10.2, 17.8), (0, 21.7)], -4.95, -4.7)
    label("TownHall_Sign", "TOWN HALL", 1.15, (0, -4.72, 16.6), T("SignText", "#5A3A22", .6))
    box(p[D], (0, .9, 6), (5, .4, 8))
    for s in (-1, 1):
        box(p[GL], (s * 1.2, .65, 7.2), (1.7, .1, 4))
        box(p[BR], (s * .3, .5, 5), (.16, .3, 1.2))
    box(p[S2], (0, .8, 10.4), (6.4, .7, .8))
    for x in [s * q for s in (-1, 1) for q in (8, 15, 20, 24)]:
        for z in (6.5, 16):
            if abs(x) < 13 and z > 10:
                continue
            box(p[GL], (x, .95, z), (2.4, .12, 5))
            for q, r in (((x, .8, z + 2.7), (3.3, .5, .5)), ((x, .75, z - 2.7), (3.3, .7, .4)), ((x - 1.3, .85, z), (.35, .35, 5)), ((x + 1.3, .85, z), (.35, .35, 5)), ((x, .87, z), (.18, .2, 5)), ((x, .87, z + .5), (2.4, .2, .18))):
                box(p[S2], q, r)
    # clock tower
    box(p[S1], (0, 8, 32), (11, 11, 22))
    for z, e in ((24, 1.2), (42.6, 1.8), (41.8, .9), (29.6, .6)):
        box(p[S2], (0, 8, z), (11 + e, 11 + e, .8))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(p[S2], (sx * 5.2, 8 + sy * 5.2, 33), (1.2, 1.2, 18))
    v = [V(q) for q in ((-6.3, 1.7, 43), (6.3, 1.7, 43), (6.3, 14.3, 43), (-6.3, 14.3, 43), (0, 8, 55))]
    p[RF].add(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
    lathe(p[BR], [(.02, 54), (.25, 55), (.12, 56), (.45, 57), (.02, 58.4)], 14, (0, 8, 0))
    # clock
    cy, cz = 2.35, 35.8
    disc = lambda r, k=48: [(r * math.cos(2 * pi * i / k), r * math.sin(2 * pi * i / k)) for i in range(k)]
    prism(p[BR], disc(4.3), -.15, .3, (0, cy, cz))
    prism(p[T("ClockFace", "#FFF6DF", .5, emit=.25)], disc(3.85), -.25, 0, (0, cy, cz))
    K = p[T("ClockInk", "#2A211B", .5)]
    for i in range(12):
        a = pi * i / 6
        box(K, (3.3 * math.sin(a), cy - .28, cz + 3.3 * math.cos(a)), (.26 if i % 3 else .4, .08, .7 if i % 3 else .95), Matrix.Rotation(a, 3, 'Y'))
    p.write()
    hands = []
    for n, L, w, d in (("ClockHour", 2.0, .42, .36), ("ClockMinute", 3.0, .28, .46)):
        piv = empty(n, None, (0, y + cy - d, cz))
        g = Geo()
        prism(g, [(-w / 2, -.5), (w / 2, -.5), (w * .6, L * .7), (0, L), (-w * .6, L * .7)], -.05, .05)
        old, G.xf, G.parent = G.xf, Matrix(), piv
        done(n + "_Hand", g, T("ClockInk", "#2A211B", .5), smooth=False)
        G.xf, G.parent = old, None
        hands.append(piv)
    G.xf = Matrix()
    return hands


def fountain():
    p = Parts("Fountain")
    ST = T("FountainStone", "#CFC6B6", .8, "#BDB2A0", .6, bump=.3, bscale=6)
    WA = T("Water", "#4FB7DA", .08, "#8FDDF0", .8, emit=0)
    lathe(p[ST], [(5.7, 0), (5.7, .35), (5.3, .4), (5.2, 1.3), (5.5, 1.45), (5.5, 1.85), (4.7, 1.85), (4.7, .5)], 72)
    lathe(p[WA], [(4.75, 1.35), (.4, 1.4)], 72)
    lathe(p[ST], [(1.3, .4), (1.3, 1.6), (.8, 2.0), (.6, 3.4), (1.0, 3.8), (2.7, 4.3), (2.8, 4.7), (2.4, 4.7), (2.3, 4.45), (.4, 4.4)], 56)
    lathe(p[WA], [(2.4, 4.6), (.3, 4.6)], 56)
    lathe(p[ST], [(.5, 4.4), (.35, 5.6), (.6, 5.9), (1.2, 6.2), (1.2, 6.45), (.3, 6.4), (.3, 6.8), (.02, 7.3)], 40)
    p.write()
    g = Geo()
    for i in range(12):
        a = 2 * pi * i / 12
        c, s = math.cos(a), math.sin(a)
        tube(None, [(c * r, s * r, z) for r, z in ((2.5, 4.65), (3.0, 4.6), (3.4, 3.6), (3.6, 1.4))], [.05, .08, .08, .1], into=g, m=4)
    for i in range(7):
        a = 2 * pi * i / 7
        c, s = math.cos(a), math.sin(a)
        tube(None, [(c * r, s * r, z) for r, z in ((.2, 6.6), (.7, 7.3), (1.4, 7.0), (1.9, 4.6))], [.05, .06, .06, .07], into=g, m=4)
    done("Fountain_Jets", g, T("Jets", "#C9F1FB", .1, emit=.12, alpha=.7))


def street():
    # one seamless cobble tile, instanced
    rnd = random.Random(1)
    stones = [T(f"Stone{i}", a, .85, b, 2, bump=.5, bscale=9) for i, (a, b) in enumerate((("#A3947F", "#BBAA92"), ("#B09B82", "#C9B498"), ("#978B7E", "#B1A596"), ("#B5A08A", "#CDB9A0")))]
    gs = [Geo() for _ in stones]
    size, d = 12.0, .75
    for r in range(16):
        ws = [rnd.uniform(1.0, 1.4) for _ in range(10)]
        k = size / sum(ws)
        x = -size / 2 + (r % 2) * .6
        for w in ws:
            w *= k
            h = rnd.uniform(-.02, .015)
            q = rrect(w - .08, d - .08, .13, 2)
            n = len(q)
            v = [V((x + w / 2 + a * s, -size / 2 + (r + .5) * d + b * s, h + z)) for s, z in ((1, -.12), (.985, -.02), (.9, 0)) for a, b in q]
            f = [(i + n * t, (i + 1) % n + n * t, (i + 1) % n + n * (t + 1), i + n * (t + 1)) for t in range(2) for i in range(n)] + [tuple(range(2 * n, 3 * n))]
            rnd.choice(gs).add(v, f)
            x += w
    tiles = [done(f"Cobble{i}", g, m) for i, (g, m) in enumerate(zip(gs, stones))]
    offs = [o.location.copy() for o in tiles]
    first = True
    for ix in range(-3, 4):
        for iy in range(-4, 5):
            for o, c in zip(tiles, offs):
                q = o if first else o.copy()
                if not first:
                    G.col.objects.link(q)
                q.location = c + V((ix * size, iy * size, 0))
            first = False
    mk("Ground", [(-150, -150, -.09), (150, -150, -.09), (150, 150, -.09), (-150, 150, -.09)], [(0, 1, 2, 3)], T("Mortar", "#7D7264", .95))
    p = Parts("Pavement")
    PV = T("Pavement", "#CFC5B5", .85, "#C0B5A4", .5, bump=.2, bscale=6)
    for s in (-1, 1):
        box(p[PV], (s * 34, 0, .12), (8, 100, .36))
    box(p[PV], (0, -45, .12), (60, 8, .36))
    p.write()


def props():
    IRON, GLOW = T("Iron", "#2C3330", .45), T("LampGlow", "#FFE2A6", .4, emit=.7)
    WOOD, G1, BARK = T("BenchWood", "#A66F40", .6, "#BE8751", 1.2), T("Leaf", "#5E9A45", .8, "#7DB658", 1.5), T("Bark", "#6E4B33", .9)
    p = Parts("Lamps")
    for x, y in ((-26, -24), (26, -24), (-26, 6), (26, 6), (-14, 34), (14, 34)):
        lathe(p[IRON], [(.75, 0), (.75, .5), (.4, .9), (.22, 1.4), (.18, 10.4), (.45, 10.7), (.5, 10.9)], 16, (x, y, 0))
        lathe(p[GLOW], [(.42, 10.9), (.68, 12.3), (.05, 12.5)], 12, (x, y, 0))
        lathe(p[IRON], [(.85, 12.3), (.3, 13), (.12, 13.6), (.02, 13.7)], 12, (x, y, 0))
    p.write()
    p = Parts("Trees")
    rnd = random.Random(4)
    for x, y in ((-19, 24), (19, 24), (-27, 20), (27, 20), (-22, -36), (22, -36)):
        lathe(p[BARK], [(.9, 0), (.6, 1.2), (.5, 6), (.4, 9)], 14, (x, y, 0))
        for i in range(9):
            blob(p[G1], (x + rnd.uniform(-2.6, 2.6), y + rnd.uniform(-2.6, 2.6), 10 + rnd.uniform(-1.6, 3.6)), rnd.uniform(2.0, 3.0), i, .9, .3)
        lathe(p[T("Planter", "#CFC6B6", .8)], [(2.2, 0), (2.2, .9), (1.8, .9), (1.8, .6), (.5, .7)], 24, (x, y, 0))
    p.write()
    for i, (x, y, deg) in enumerate(((-9, -9.2, 0), (-15, 12, 25), (15, 12, -25), (-29, 20, 90))):
        G.xf = place(x, y, deg)
        p = Parts(f"Bench{i}")
        for k in range(4):
            box(p[WOOD], (0, -.55 + k * .42, 2.0), (6, .34, .16))
        for k in range(4):
            box(p[WOOD], (0, 1.02 + k * .07, 2.55 + k * .45), (6, .14, .36))
        for s in (-1, 1):
            for q, r in (((s * 2.6, -.5, 1), (.22, .22, 2)), ((s * 2.6, .9, 1), (.22, .22, 2)), ((s * 2.6, 1.15, 3), (.22, .18, 2.2)), ((s * 2.6, .2, 1.85), (.22, 1.8, .16)), ((s * 2.75, .1, 2.9), (.24, 1.5, .16)), ((s * 2.75, -.55, 2.4), (.2, .2, 1.1))):
                box(p[IRON], q, r)
        p.write(.03)
    G.xf = Matrix()
    p = Parts("Clouds")
    CL = T("Cloud", "#FFFFFF", 1, emit=.25)
    for x, y, z, k in ((-70, 150, 72, 1), (55, 165, 84, 1.3), (5, 190, 100, 1), (120, 120, 70, 1.1), (-130, 110, 80, 1.2)):
        for i in range(7):
            blob(p[CL], (x + (i - 3) * 7 * k, y + rnd.uniform(-4, 4), z + rnd.uniform(-1, 3)), (8 - abs(i - 3) * 1.3) * k, i, .6, .25)
    p.write()


def build_town(scene):
    G.col = bpy.data.collections.new("Town")
    scene.collection.children.link(G.col)
    G.prefix, G.xf, G.parent = "Town_", Matrix(), None
    street()
    fountain()
    hands = town_hall()
    # west side (faces east) and east side (faces west)
    shop("Bakery", -38, -13, 90, 22, 20, "#EFC9A2", "#F0B53F", "Bakery", seed=1)
    shop("Books", -38, 8, 90, 18, 24, "#E7A9A6", "#5DA8A0", "Books", floors=3, seed=2)
    shop("Toys", -38, 28, 90, 18, 20, "#F2DC9A", "#D9646E", "Toys", seed=3)
    shop("Cafe", -38, -34, 90, 18, 24, "#B8D3C0", "#C9705A", "Cafe", floors=3, seed=4)
    shop("Sweets", 38, -13, -90, 22, 20, "#F1B7BE", "#58B3AB", "Sweets", seed=5)
    shop("Market", 38, 8, -90, 18, 24, "#C6D5E8", "#E88D4F", "Market", floors=3, seed=6)
    shop("Florist", 38, 28, -90, 18, 20, "#F5D9A8", "#7CAF5B", "Florist", seed=7)
    shop("Arcade", 38, -34, -90, 18, 24, "#D3BFE3", "#6A78C9", "Arcade", floors=3, seed=8)
    shop("Hats", -20, -49, 180, 20, 22, "#F0CDA0", "#C95B66", "Hats", floors=3, seed=9)
    shop("Music", 0, -49, 180, 20, 20, "#BFD9D6", "#E4A93E", "Music", seed=10)
    shop("Tailor", 20, -49, 180, 20, 24, "#EBB9AC", "#4F8FA5", "Tailor", floors=3, seed=11)
    props()
    return hands
