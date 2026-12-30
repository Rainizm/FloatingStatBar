"""Builds Leo, Ruby and Zack in their own scene ("Characters"). Other scenes are left alone."""
import bpy, math, random, sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import charkit
importlib.reload(charkit)
from charkit import *

E = Matrix.Rotation


def R(x=0, y=0, z=0):
    return (E(math.radians(z), 3, 'Z') @ E(math.radians(y), 3, 'Y') @ E(math.radians(x), 3, 'X'))


# ---------------------------------------------------------------- scene
SC = "Characters"
old = bpy.data.scenes.get(SC)
if old:
    for o in list(old.collection.all_objects):
        bpy.data.objects.remove(o)
    for c in list(old.collection.children_recursive):
        bpy.data.collections.remove(c)
    for m in [m for m in bpy.data.materials if m.name.startswith("CH_")]:
        bpy.data.materials.remove(m)
    for me in [m for m in bpy.data.meshes if m.users == 0]:
        bpy.data.meshes.remove(me)
    scene = old
else:
    scene = bpy.data.scenes.new(SC)
bpy.context.window.scene = scene

SKIN = mat("Skin", "#F2BE93", .45, sss=.12)
BLACK = mat("FaceBlack", "#0B0908", .25)
WHITE = mat("White", "#F6F5F2", .5)
DENIM = mat("DenimDark", "#1B2A3C", .85, "#3E5871", 1.1, bump=.35, bscale=70)
DENIMZ = mat("DenimBlue", "#1D2B42", .85, "#435A78", 1.1, bump=.35, bscale=70)
DENIML = mat("DenimLight", "#6E97BD", .85, "#A3C1DA", 1.4, bump=.35, bscale=70)
WEAR = mat("DenimWear", "#A9BBCB", .9)
STITCH = mat("Stitch", "#8A6B45", .8)
HAIR = mat("HairBrown", "#5B2F1B", .42, "#7A4326", 1.5)
HAIRR = mat("HairDark", "#38211A", .38, "#4E2F24", 1.5)
HAIRZ = mat("HairEspresso", "#33211A", .42, "#4C3225", 1.5)
METAL = mat("Metal", "#B9BCC2", .3, metal=1)


def begin(name, x, yaw, scale=1, chin=6.25, head_rot=(0, 0, 0)):
    G.col = bpy.data.collections.new(name)
    scene.collection.children.link(G.col)
    G.prefix, G.xf, G.parent = name + "_", Matrix(), None
    root = empty(name, None, (x, 0, 0))
    root.scale = (scale,) * 3
    body = empty(name + "_Body", root, (0, 0, 0), (0, 0, math.radians(yaw)))
    head = empty(name + "_Head", body, (0, 0, chin), [math.radians(a) for a in head_rot])
    sign = empty(name + "_Sign", root)
    return root, body, head, sign


def head_mesh():
    return loft("HeadMesh", [(0, 0, .3, .87, .8, 3), (0, 0, .75, .9, .84, 3), (0, 0, 1.2, .9, .84, 3), (0, 0, 1.6, .87, .81, 3)],
                SKIN, flat=True, cap=.3, seg=96, m=5)


def eyes(h, x, z, rx, rz):
    g, w = Geo(), Geo()
    for s in (-1, 1):
        ellipse(None, h, s * x, z, rx, rz, into=g, off=.012)
        ellipse(None, h, s * x + rx * .25, z + rz * .42, rx * .38, rz * .26, into=w, off=.02)
        ellipse(None, h, s * x - rx * .2, z - rz * .5, rx * .2, rz * .12, into=w, off=.02)
    done("Eyes", g, BLACK)
    done("EyeShine", w, mat("EyeShine", "#FFFFFF", .3, emit=.6))


def neck(chin):
    loft("Neck", [(0, .03, chin - .5, .42, .42, 2.2), (0, .03, chin + .12, .42, .42, 2.2)], SKIN, flat=True, cap=.03)


def talk_mouth(h, x, z):
    """Open mouth for dialogue, hidden until a shot needs it."""
    ellipse("MouthO", h, x, z, .2, .14, BLACK, off=.012)
    ellipse("MouthOIn", h, x, z - .01, .17, .115, mat("MouthRed", "#7A1F22", .5), off=.02)
    ellipse("MouthOTongue", h, x, z - .065, .1, .045, mat("Tongue", "#E8747A", .4), off=.026)
    for n in ("MouthO", "MouthOIn", "MouthOTongue"):
        o = G.col.objects[G.prefix + n]
        o.hide_viewport = o.hide_render = True


# ================================================================ LEO
def leo():
    root, body, head, sign = begin("Leo", -5.2, -17, chin=6.25, head_rot=(0, 0, -5))
    G.parent = body
    HOOD = mat("LeoHoodie", "#1C1B1D", .85, "#262527", 1.5, bump=.5, bscale=55)
    RIB = mat("LeoRib", "#171618", .9)
    TEE = mat("LeoTee", "#F1F0ED", .8, bump=.25, bscale=60)
    neck(6.25)
    loft("Tee", [(0, 0, 3.0, 1.02, .66, 3), (0, 0, 4.5, 1.02, .68, 3), (0, 0, 5.5, 1.02, .64, 3), (0, 0, 6.0, .6, .5, 2.4)],
         TEE, flat=True, cap=.04, seg=80, m=10, fold=.07)
    ring("TeeCollar", (0, .02, 6.03), .5, .5, .05, TEE, tilt=.12)
    sec = [(0, 0, 3.12, 1.2, .8, 3, .4), (0, 0, 3.45, 1.27, .87, 3, .42), (0, 0, 4.5, 1.22, .84, 3, .45),
           (0, 0, 5.4, 1.2, .8, 3, .5), (0, 0, 5.85, 1.0, .68, 2.7, .52), (0, 0, 6.12, .68, .56, 2.4, .46)]
    jk = loft("Jacket", sec, HOOD, solid=.07, flat=True, arc=True, seg=140, m=12, fold=.09, ffreq=(1.1, 2.2), seed=3)
    loft("JacketHem", [(0, 0, 2.95, 1.22, .82, 3, .4), (0, 0, 3.1, 1.24, .84, 3, .4), (0, 0, 3.25, 1.23, .83, 3, .4)],
         RIB, solid=.09, flat=True, arc=True, seg=400, m=4, ribs=.008, nr=80)
    # zip: tape, teeth, puller
    S = catmull(sec, 12)
    g, tape = Geo(), Geo()
    for s in (-1, 1):
        edge = []
        for q in [(0, 0, 2.95, 1.22, .82, 3, .4)] + S:
            y = -q[4] * (1 - min(q[6] / q[3], 1) ** q[5]) ** (1 / q[5])
            edge.append(V((s * (q[6] - .02), y - .05, q[2])))
        tube(None, edge, .035, into=tape, m=1)
        for a, b in zip(edge, edge[1:]):
            n = max(int((b - a).length / .06), 1)
            for i in range(n):
                p = a.lerp(b, i / n)
                box(g, p + V((-s * .035, -.015, 0)), (.06, .05, .032))
        if s > 0:
            p = edge[0] + V((-.04, -.05, .05))
            box(g, p, (.11, .06, .13))
            box(g, p + V((0, -.03, -.17)), (.07, .025, .2))
    done("Zip", g, METAL)
    done("ZipTape", tape, RIB)
    # pockets with the slanted hand opening
    for s in (-1, 1):
        nm = "L" if s > 0 else "R"

        def top(x):
            a = abs(x)
            return 4.42 if a < .66 else 4.42 - (a - .66) * 1.75
        band("Pocket_" + nm, jk, s * .5, s * 1.1, top, lambda x: 3.32, HOOD, off=.09, nu=24, nv=12)
        ptube("PocketSeam_" + nm, jk, [(s * a, top(a) - .06) for a in (.55, .66, .8, .95, 1.07)], .012, STITCH if 0 else RIB, off=.095)
        # arm
        loft("Sleeve_" + nm, [(s * .95, .02, 5.62, .4, .42, 2.3), (s * 1.27, .06, 5.3, .46, .47, 2.3), (s * 1.5, .12, 4.75, .45, .46, 2.3),
                              (s * 1.56, .02, 4.3, .44, .44, 2.3), (s * 1.42, -.32, 4.0, .4, .4, 2.3), (s * 1.24, -.6, 3.9, .32, .32, 2.2)],
             HOOD, seg=72, m=10, cap=(.25, .1), fold=lambda t: .07 + .1 * t, ffreq=(1.6, 3.2), seed=s * 5)
        loft("Cuff_" + nm, [(s * 1.27, -.52, 3.93, .28, .28, 2), (s * 1.12, -.68, 3.86, .26, .26, 2)], RIB, seg=96, cap=.05, ribs=.03, nr=24)
        loft("Wrist_" + nm, [(s * 1.14, -.66, 3.86, .21, .2, 2.4), (s * .88, -.62, 3.66, .2, .16, 2.4)], SKIN, cap=.08)
    for s in (-1, 1):
        d = V((-s * .36, -.62, -.4)).normalized()
        hand("Hand_" + ("L" if s > 0 else "R"), V((s * 1.12, -.68, 3.86)) + d * .5, (-d).to_track_quat('Z', 'Y').to_matrix(), SKIN, .95)
        o = G.col.objects["Leo_Hand_" + ("L" if s > 0 else "R")]
        o.hide_viewport = o.hide_render = True
    # hood resting on the shoulders
    loft("Hood", [(-.5, -.66, 5.62, .1, .1, 2), (-.66, -.5, 5.95, .19, .2, 2), (-.74, -.02, 6.17, .25, .27, 2), (-.55, .5, 6.2, .33, .34, 2),
                  (0, .72, 6.15, .4, .42, 2), (.55, .5, 6.2, .33, .34, 2), (.74, -.02, 6.17, .25, .27, 2), (.66, -.5, 5.95, .19, .2, 2), (.5, -.66, 5.62, .1, .1, 2)],
         HOOD, seg=48, m=8, cap=.08, fold=.12, ffreq=(2, 2))
    loft("HoodBag", [(0, .72, 6.2, .62, .3, 2.2), (0, .86, 5.8, .72, .34, 2.2), (0, .84, 5.35, .5, .26, 2.2), (0, .78, 5.1, .15, .1, 2)], HOOD, flat=True, m=6, cap=.08, fold=.08)
    g, tips = Geo(), Geo()
    for s in (-1, 1):
        ptube(None, jk, [(s * .62, 5.72), (s * .68, 5.35), (s * .66, 4.95)], .03, off=.09, into=g)
        ptube(None, jk, [(s * .66, 4.95), (s * .655, 4.78)], .038, off=.09, into=tips)
    done("Drawstrings", g, RIB)
    done("StringTips", tips, METAL)
    # jeans
    loft("Hips", [(0, 0, 2.72, 1.06, .62, 3), (0, 0, 3.2, 1.06, .66, 3)], DENIM, flat=True, cap=.12, seg=64)
    seams = Geo()
    for s in (-1, 1):
        nm = "L" if s > 0 else "R"
        lg = loft("Jeans_" + nm, [(s * .53, 0, 3.1, .54, .62, 3), (s * .56, 0, 2.4, .55, .62, 3), (s * .62, -.02, 1.5, .55, .6, 3),
                                  (s * .67, .02, .85, .57, .62, 3), (s * .69, .02, .52, .6, .66, 3)],
                  DENIM, flat=True, cap=(.1, .04), seg=80, m=12, fold=lambda t: .06 + .2 * max(t - .6, 0), ffreq=(1.5, 3.5), seed=s * 9)
        ring("JeansHem_" + nm, (s * .69, .02, .53), .6, .66, .035, DENIM, n=3)
        ptube(None, lg, [(s * .95, 2.95), (s * .98, 2.0), (s * 1.08, 1.0), (s * 1.13, .6)], .012, off=.004, into=seams)
        ptube(None, lg, [(s * .35, 2.88), (s * .55, 2.72), (s * .85, 2.72), (s * 1.0, 2.86)], .012, off=.004, into=seams)
        spots = [(-.62, 1.75, .17), (-.5, 1.55, .1)] if s < 0 else [(.6, 1.6, .2), (.78, 2.3, .1)]
        G.prefix = "Leo_" + nm + "_"
        rips(lg, spots, WEAR, seed=4 + s)
        G.prefix = "Leo_"
        shoe("Shoe_" + nm, (s * .73, -.15, 0), R(z=s * 14), mat("ShoeBlack", "#1A1A1C", .7), mat("SoleWhite", "#ECE9E3", .55), mat("ToeWhite", "#F2F0EB", .4), WHITE, WHITE)
    done("JeansSeams", seams, STITCH)

    # head
    G.parent = head
    h = head_mesh()
    talk_mouth(h, 0, 0.45)
    eyes(h, .27, .98, .075, .155)
    g = Geo()
    stroke(None, h, [(-.42, 1.19), (-.29, 1.25), (-.14, 1.22)], [.008, .025, .018], into=g)
    stroke(None, h, [(.12, 1.24), (.28, 1.3), (.44, 1.23)], [.018, .025, .008], into=g)
    done("Brows", g, mat("BrowBrown", "#2E1810", .6))
    stroke("Mouth", h, [(-.24, .46), (-.05, .41), (.14, .44), (.27, .55), (.29, .59)], [.008, .02, .02, .014, .006], BLACK)
    # hair under the cap
    hg = Geo()
    shell(hg, lambda a: .4 if abs(a) < 50 else min(.4 + (abs(a) - 50) / 60, .92), .05)
    rnd = random.Random(2)
    for a0, a1, s1, w in [(-4, -22, .425, .15), (-14, -40, .46, .16), (-30, -54, .53, .17), (-46, -68, .6, .17), (6, -6, .405, .13), (4, 22, .415, .14), (16, 42, .45, .16),
                          (32, 56, .52, .17), (48, 70, .6, .17), (-60, -82, .66, .17), (62, 84, .66, .17)]:
        d = 1 if a1 > a0 else -1
        lock(hg, [HS(a0, .27, .03), HS(a0 + (a1 - a0) * .3, .27 + (s1 - .27) * .35, .11), HS(a0 + (a1 - a0) * .65, .27 + (s1 - .27) * .7, .14), HS(a1, s1 - .02, .12), HS(a1 + d * 6, s1 + .04, .16)], w)
    for i in range(17):
        a = 82 + i * 196 / 16
        e = .66 + .24 * math.sin(math.radians(a - 82) / 196 * 180) + rnd.uniform(-.05, .05)
        lock(hg, [HS(a, .4, .05), HS(a + 3, .48, .13), HS(a + rnd.uniform(-6, 6), (.5 + e) / 2, .14), HS(a + rnd.uniform(-9, 9), e, .12), HS(a + rnd.uniform(-12, 12), e + .08, .22)], .2)
    # tuft swept out through the strap gap
    def CP(az, s, out=0):               # cap is taller than the skull
        p = HS(az, s, out)
        if p.z > HZ:
            p.z = HZ + (p.z - HZ) * 1.27
        return p
    zt = CP(0, .4, .16).z
    for x0, tip, w in [(-.16, (-.72, -1.08, .16), .17), (-.08, (-.6, -1.1, .42), .19), (.04, (-.28, -1.06, .58), .19), (.2, (.36, -1.08, .36), .15), (.1, (-.2, -1.16, .22), .17)]:
        b, e = V((x0, -.78, zt + .16)), V((tip[0], tip[1], zt + tip[2]))
        lock(hg, [b, b.lerp(e, .35) + V((0, -.12, .05)), b.lerp(e, .7) + V((0, -.08, .07)), e], w, front=lambda p: V((0, -.8, .6)), prof=(.8, 1, .75, .03))
    done("Hair", hg, HAIR)
    # backwards cap
    CAP = mat("LeoCap", "#1B1A1C", .8, "#232224", 2, bump=.35, bscale=60)
    cg = Geo()
    rim = lambda a: .405 + .035 * (1 - math.cos(math.radians(a))) / 2
    dome = shell(cg, rim, .16, P=CP)
    done("Cap", cg, CAP)
    g = Geo()
    for a in (60, 120, 180, 240, 300):
        tube(None, [CP(a, .01 + rim(a) * i / 10, .165) for i in range(11)], .012, into=g, m=2)
    tube(None, [CP(a, rim(a) - .005, .165) for a in range(-180, 181, 6)], .028, into=g, m=1)
    for a in (-60, 0 + 60, 180):
        p = CP(a, .2, .17)
        tube(None, [p, p + head_out(p) * .015], .04, into=g)
    tube(None, [CP(0, .001, .13), CP(0, .001, .17)], .08, into=g, m=2, seg=20)
    done("CapSeams", g, CAP)
    # opening arch
    zc = CP(0, .4, .16).z
    band("CapGap", dome, -.4, .4, lambda x: zc + .06 + .34 * math.sqrt(max(1 - (x / .4) ** 2, 0)), lambda x: zc - .02, mat("CapGapDark", "#2A140B", .7), off=.012)
    ptube("CapGapTrim", dome, [(.4 * math.cos(a * pi / 12), zc + .06 + .34 * math.sin(a * pi / 12)) for a in range(13)], .026, CAP, off=.012, m=2)
    tube("CapStrap", [CP(a, .397, .2) for a in range(-32, 33, 4)], .055, CAP, m=1)
    g = Geo()
    for a in range(-20, 21, 7):
        p = CP(a, .397, .25)
        tube(None, [p, p + V((0, -.008, 0))], .02, into=g)
    done("StrapStuds", g, METAL)
    # brim at the back
    v, f = [], []
    nu, nv = 24, 8
    for i in range(nu + 1):
        a = 160 + (i / nu - .5) * 120
        for j in range(nv + 1):
            w = j / nv
            p = CP(a, rim(a) - .005, .14)
            k = math.cos((i / nu - .5) * pi) ** .55
            v.append(p + V((w * .34 * k, w * .86 * k, -w * .3 * k - .16 * (2 * i / nu - 1) ** 2 * w)))
    for i in range(nu):
        for j in range(nv):
            q = i * (nv + 1) + j
            f.append((q, q + 1, q + nv + 2, q + nv + 1))
    mk("CapBrim", v, f, CAP, solid=.05)

    # hologram "???"
    G.parent = sign
    PU = mat("HoloPurple", "#C04DFF", .6, emit=1)
    CY = mat("HoloCyan", "#35DDF0", .6, emit=.9)
    z = 9.5
    g = Geo()
    prism(g, rrect(3.4, .92, .03), -.02, .02, (0, 0, z))
    done("HoloPanel", g, mat("HoloPanel", "#3A1670", .4, emit=.5, alpha=.85), smooth=False)
    gp, gc = Geo(), Geo()
    for i in range(13):
        box(gp if i % 2 else gc, (0, -.03, z - .4 + i * .066), (3.3, .004, .006))
    for s, q in ((-1, gp), (1, gc)):
        box(q, (s * .86, -.03, z + .46), (1.72, .04, .035))
        box(q, (s * .86, -.03, z - .46), (1.72, .04, .035))
        box(q, (s * 1.78, -.05, z), (.075, .06, 1.2))
        for t in (-1, 1):
            box(q, (s * 1.64, -.05, z + t * .57), (.3, .06, .075))
    rnd = random.Random(8)
    for i in range(46):
        s = rnd.choice((-1, 1))
        w = rnd.uniform(.05, .4)
        box(rnd.choice((gp, gc)) if rnd.random() < .5 else (gp if s < 0 else gc),
            (s * (1.75 + rnd.uniform(0, .5)), -.04, z + rnd.uniform(-.48, .48)), (w, .02, rnd.uniform(.012, .035)))
    done("HoloPurple", gp, PU, smooth=False)
    done("HoloCyan", gc, CY, smooth=False)
    for i, x in enumerate((-.78, 0, .78)):
        text(f"Q{i}", "?", 1.0, (x, -.08, z), mat("HoloWhite", "#F3EEFF", .4, emit=.9), extrude=.03, bevel=.008, offset=.012)
        text(f"Q{i}_Glow", "?", 1.0, (x + .025, -.045, z - .01), PU if i < 2 else CY, extrude=.01, offset=.035)
    for i, (x, dz, s) in enumerate([(-2.3, .35, .4), (-1.15, .8, .38), (1.25, .8, .4), (2.35, -.5, .4), (-1.25, -.85, .4), (1.2, -.78, .4)]):
        text(f"MiniQ{i}", "?", s, (x, 0, z + dz), PU if x < 0 or i == 3 else CY, extrude=.015)


# ================================================================ RUBY
def ruby():
    root, body, head, sign = begin("Ruby", 0, -6, scale=.95, chin=6.0, head_rot=(0, 3, 0))
    G.parent = body
    P = [(0, "#F0A9CB"), (.18, "#D8A6E6"), (.36, "#BFA5EA"), (.52, "#83CFD6"), (.68, "#A5E0C3"), (.82, "#F5E79B"), (.95, "#F4B3C6"), (1, "#E7A0DC")]
    HOOD = mat("RubyHoodie", "#E3A8DE", .75, ramp=P, bump=.35, bscale=55)
    PINK = mat("RubyRib", "#DD9FE0", .8)
    HPINK = mat("RubyHood", "#F0A9CB", .75, "#E3A6DE", 1.2, bump=.35, bscale=55)
    neck(6.0)
    bd = loft("Hoodie", [(0, 0, 6.02, .5, .46, 2.3), (0, 0, 5.75, .82, .58, 2.6), (0, 0, 5.4, 1.02, .68, 2.9), (0, 0, 4.5, 1.05, .73, 3), (0, 0, 3.6, 1.12, .78, 3), (0, 0, 3.35, 1.04, .72, 3)],
              HOOD, flat=True, cap=.05, seg=96, m=10, fold=.08, ffreq=(1.1, 2.2), seed=6)
    loft("HoodieHem", [(0, 0, 3.12, 1.05, .72, 3), (0, 0, 3.4, 1.07, .74, 3)], PINK, flat=True, cap=.05, seg=400, ribs=.008, nr=80, m=3)
    top = lambda x: 4.32 if abs(x) < .45 else 4.32 - (abs(x) - .45) * 2.3
    # pocket shares the body gradient
    pv = Geo()
    band(None, bd, -.75, .75, top, lambda x: 3.48, into=pv, off=.05, nu=30, nv=12)
    pv.t = [(6.02 - p.z) / 2.67 for p in pv.v]
    done("Pocket", pv, HOOD)
    ptube("PocketSeam", bd, [(-.74, 3.62), (-.6, 3.95), (-.47, 4.25), (-.3, 4.28), (.3, 4.28), (.47, 4.25), (.6, 3.95), (.74, 3.62)], .013, HPINK, off=.055)
    # hood
    loft("Hood", [(0, -.6, 5.52, .1, .13, 2), (-.32, -.6, 5.72, .15, .17, 2), (-.62, -.36, 5.94, .2, .22, 2), (-.72, .08, 6.05, .26, .28, 2), (-.5, .55, 6.1, .34, .36, 2),
                  (0, .72, 6.05, .4, .42, 2), (.5, .55, 6.1, .34, .36, 2), (.72, .08, 6.05, .26, .28, 2), (.62, -.36, 5.94, .2, .22, 2), (.32, -.6, 5.72, .15, .17, 2), (0, -.6, 5.52, .1, .13, 2)],
         HPINK, seg=48, m=8, cap=.05, fold=.08, ffreq=(2, 2))
    loft("HoodBag", [(0, .72, 6.1, .6, .3, 2.2), (0, .84, 5.7, .7, .34, 2.2), (0, .8, 5.25, .48, .26, 2.2), (0, .74, 5.0, .15, .1, 2)], HPINK, flat=True, m=6, cap=.08, fold=.08)
    g = Geo()
    for s in (-1, 1):
        ptube(None, bd, [(s * .24, 5.55), (s * .28, 5.2), (s * .27, 4.72)], .033, off=.05, into=g)
        ptube(None, bd, [(s * .27, 4.74), (s * .27, 4.6)], .045, off=.05, into=g)
    done("Drawstrings", g, WHITE)
    # arms
    loft("Sleeve_R", [(-.85, 0, 5.45, .4, .42, 2.3), (-1.2, -.02, 5.15, .42, .43, 2.3), (-1.55, -.08, 4.6, .4, .41, 2.3), (-1.88, -.16, 4.0, .41, .41, 2.3), (-2.0, -.2, 3.72, .34, .34, 2.2)],
         HOOD, seg=72, m=10, cap=(.25, .08), fold=lambda t: .06 + .1 * t, ffreq=(1.5, 3), seed=2)
    loft("Cuff_R", [(-1.98, -.2, 3.76, .31, .31, 2), (-2.1, -.23, 3.5, .3, .3, 2)], PINK, seg=144, cap=.05, ribs=.02, nr=28)
    loft("Wrist_R", [(-2.05, -.22, 3.6, .22, .22, 2.4), (-2.17, -.25, 3.33, .22, .22, 2.4)], SKIN)
    hand("Hand_R", (-2.3, -.28, 3.02), R(y=22, z=12), SKIN, .95)
    loft("Sleeve_L", [(.85, 0, 5.45, .4, .42, 2.3), (1.2, -.05, 5.05, .41, .42, 2.3), (1.62, -.16, 4.72, .42, .42, 2.3), (2.02, -.28, 4.88, .42, .42, 2.3), (2.2, -.38, 5.25, .36, .36, 2.2)],
         HOOD, seg=72, m=10, cap=(.25, .08), fold=lambda t: .06 + .1 * t, ffreq=(1.5, 3), seed=8)
    loft("Cuff_L", [(2.18, -.37, 5.2, .31, .31, 2), (2.27, -.42, 5.46, .3, .3, 2)], PINK, seg=144, cap=.05, ribs=.02, nr=28)
    loft("Wrist_L", [(2.25, -.41, 5.4, .22, .22, 2.4), (2.33, -.45, 5.65, .22, .22, 2.4)], SKIN)
    hand("Hand_L", (2.4, -.48, 5.93), R(y=192, z=0), SKIN, .95)
    # golden ticket
    GOLD = mat("Gold", "#F2B838", .28, "#FFD968", 2, metal=.75)
    GOLDD = mat("GoldDark", "#B97A17", .35, metal=.7)
    pg = G.parent
    G.parent = empty("Ruby_Ticket", body, (2.42, -.5, 6.42), (0, math.radians(17), 0))
    w, hh = .72, 1.15
    poly = []
    def side(a, b, n):
        for i in range(n * 4):
            u = i / (n * 4)
            p = V(a).lerp(V(b), u)
            nrm = V((-(b[1] - a[1]), b[0] - a[0])).normalized()
            poly.append(tuple(p + nrm * .045 * abs(math.sin(u * n * pi))))
    c = [(-w / 2, -hh / 2), (w / 2, -hh / 2), (w / 2, hh / 2), (-w / 2, hh / 2)]
    side(c[0], c[1], 5)
    poly.append(c[1])
    poly.append(c[2])
    side(c[2], c[3], 5)
    poly.append(c[3])
    g = Geo()
    prism(g, poly, -.035, .035)
    done("TicketCard", g, GOLD, smooth=False)
    g = Geo()
    for s in (-1, 1):
        for i in range(9):
            box(g, (-.28 + i * .07, -.04, s * .41), (.04, .012, .014))
        for i in range(11):
            box(g, (s * .3, -.04, -.35 + i * .07), (.012, .012, .04))
    for k in range(4):                           # four leaf clover
        a = pi / 4 + k * pi / 2
        pts = []
        for i in range(24):
            q = 2 * pi * i / 24
            x, y = .1 * math.sin(q) ** 3 * 1.05, .02 + (.085 * math.cos(q) - .034 * math.cos(2 * q) - .013 * math.cos(3 * q))
            y += .1
            pts.append((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
        prism(g, pts, -.052, -.03)
    tube(None, [(0, -.042, 0), (.03, -.042, -.12), (.09, -.042, -.22)], .015, into=g)
    done("TicketPrint", g, GOLDD, smooth=False)
    G.parent = pg
    # shorts
    loft("ShortsHips", [(0, 0, 2.72, 1.03, .66, 3), (0, 0, 3.25, 1.0, .68, 3)], DENIML, flat=True, cap=.12, seg=64)
    WHT = mat("Sock", "#F7F4F1", .85)
    PAST = mat("RubyShoe", "#F3B5CF", .55, "#C9B2EC", 1.6)
    seams = Geo()
    hips = [(-.52, .02, 3.05), (.52, -.02, 3.05)]
    data = {"R": (-1, (-.62, .02, 2.32), (-.7, .0, 1.75), (-.88, .22, .98), (-.93, .32, .1), R(x=13, z=-20)),
            "L": (1, (.6, -.08, 2.32), (.65, -.12, 1.7), (.7, -.12, .9), (.72, -.12, 0), R(z=8))}
    for nm, (s, hem, knee, ank, sh, rot) in data.items():
        hp_ = hips[0 if s < 0 else 1]
        lg = loft("Shorts_" + nm, [(*hp_, .52, .64, 3), (*[(a + b) / 2 for a, b in zip(hp_, hem)], .56, .66, 3), (*hem, .6, .68, 3)],
                  DENIML, flat=True, cap=(.1, .03), seg=72, m=10, fold=.07, ffreq=(1.5, 3), seed=s)
        loft("ShortsCuff_" + nm, [(hem[0], hem[1], hem[2] - .06, .67, .76, 3), (hem[0], hem[1], hem[2] + .17, .665, .755, 3)],
             mat("DenimCuff", "#9DBDD8", .85, "#BCD4E6", 2, bump=.35, bscale=70), flat=True, cap=.05, seg=72, fold=.03)
        ptube(None, lg, [(s * .32, 3.0), (s * .5, 2.85), (s * .78, 2.88), (s * .9, 3.0)], .012, off=.006, into=seams)
        loft("Leg_" + nm, [(hem[0], hem[1], hem[2] + .3, .46, .5, 3), (*knee, .45, .48, 3), (*ank, .42, .44, 3)], SKIN, flat=True, seg=64, m=8, cap=.05)
        q = V(ank).lerp(V(sh), .55)
        loft("Sock_" + nm, [(*V(ank).lerp(V(knee), .37), .49, .52, 2.9), (ank[0], ank[1], ank[2] - .02, .46, .48, 2.8), (q.x, q.y, sh[2] + .8, .35, .35, 2.5), (q.x, q.y, sh[2] + .5, .33, .33, 2.5)],
             WHT, flat=True, seg=288, ribs=.012, nr=48, cap=.05, m=4)
        shoe("Shoe_" + nm, sh, rot, PAST, mat("SoleWhite", "#ECE9E3", .55), mat("ToeWhite", "#F2F0EB", .4), WHITE, None, mat("RubyTongue", "#F6C6DA", .6))
    ptube(None, loft(None, [(0, 0, 2.6, 1.03, .7, 3), (0, 0, 3.25, 1.0, .7, 3)], None, into=Geo(), flat=True), [(0, 3.1), (.02, 2.85), (0, 2.68)], .014, off=0, into=seams)
    done("ShortsSeams", seams, mat("StitchLight", "#D9B98A", .8))

    # head
    G.parent = head
    h = head_mesh()
    talk_mouth(h, 0, 0.43)
    eyes(h, .31, 1.0, .09, .165)
    g = Geo()
    for s in (-1, 1):
        for i, (dx, dz) in enumerate([(.075, .075), (.09, .02), (.05, .12)]):
            a = (s * (.31 + .06), 1.09 - i * .03 + (.05 if i == 2 else 0))
            stroke(None, h, [a, (a[0] + s * dx, a[1] + dz)], [.016, .004], into=g, m=3)
        stroke(None, h, [(s * .42, 1.31), (s * .3, 1.36), (s * .17, 1.33)], [.006, .017, .01], into=g)
    done("LashesBrows", g, BLACK)
    # open smile
    hw = .29
    T = lambda x: .55 + .05 * (x / hw) ** 2
    B = lambda x: .56 - .3 * math.sqrt(max(1 - (x / hw) ** 2, 0)) + .04 * (x / hw) ** 2
    band("MouthEdge", h, -hw - .025, hw + .025, lambda x: T(x) + .025, lambda x: B(x * hw / (hw + .025)) - .025, BLACK, off=.006)
    band("MouthInner", h, -hw, hw, T, lambda x: min(B(x), T(x)), mat("MouthRed", "#7A1F22", .5), off=.014)
    band("Teeth", h, -hw * .9, hw * .9, lambda x: T(x) - .005, lambda x: max(T(x) - .085, B(x) + .01), WHITE, off=.022)
    ellipse("Tongue", h, 0, .335, .14, .055, mat("Tongue", "#E8747A", .4), off=.02)
    g = Geo()
    for s in (-1, 1):
        for i in range(3):
            x = s * .55 + (i - 1) * .07
            stroke(None, h, [(x - .035, .7), (x + .03, .79)], .009, into=g, m=3)
    done("Blush", g, mat("Blush", "#F08A83", .6))
    # hair
    hg = Geo()
    shell(hg, lambda a: .36 if abs(a) < 45 else min(.36 + (abs(a) - 45) / 70, .8), .07)
    L = lambda a0, s0, a1, s1, w, o=.15, k=5: lock(hg, [HS(a0, s0, .04), HS(a0 + (a1 - a0) * .3, s0 + (s1 - s0) * .3, o), HS(a0 + (a1 - a0) * .65, s0 + (s1 - s0) * .65, o + .02),
                                                      HS(a1, s1 - .04, o - .02), HS(a1 + k, s1 + .05, o + .01)], w)
    # combed crown running to the pigtails
    for s in (-1, 1):
        for a in (20, 45, 70, 95, 120, 145, 168):
            st = HS(s * a, .02 + .25 * abs(math.sin(math.radians(a))) * 0, .05) + V((0, (a - 90) / 90 * .55, 0))
            en = V((s * .86, .12, 1.62))
            mid = HS(s * (a * .55 + 40), .23, .11)
            lock(hg, [V((s * .02, (a - 95) / 75 * .62, 1.93 - .16 * abs((a - 95) / 75) ** 2)), mid.lerp(V((s * .5, (a - 95) / 75 * .5, 1.9)), .45), en], .17, .1, prof=(.8, 1, 1, .6))
    # fringe swept from a parting
    for q in [(10, .1, -8, .47, .2, .13, -3), (4, .1, -24, .5, .2, .15, -5), (0, .1, -40, .55, .2, .15, -6), (14, .1, 10, .45, .17, .13, 3), (18, .1, 30, .49, .2, .15, 5), (24, .1, 46, .56, .2, .15, 6)]:
        L(*q)
    # long face framing strands
    for s in (-1, 1):
        L(s * 30, .15, s * 57, .92, .17, .12, s * 6)
        L(s * 38, .15, s * 68, 1.08, .19, .14, s * 5)
        L(s * 55, .2, s * 80, .98, .17, .13, -s * 5)
    for i in range(13):
        a = 95 + i * 170 / 12
        L(a, .15, a, .88, .24, .1, 0)
    # pigtails
    rnd = random.Random(5)
    ties = Geo()
    for s in (-1, 1):
        base = V((s * .9, .12, 1.68))
        core = [base, base + V((s * .28, 0, .22)), base + V((s * .6, 0, .0)), base + V((s * .8, 0, -.5)), base + V((s * .62, 0, -1.05)), base + V((s * .82, 0, -1.6)), base + V((s * .72, 0, -2.05))]
        for i in range(13):
            a = 2 * pi * i / 12
            rr = 0 if i == 12 else 1
            cut = rnd.uniform(.0, .3)
            pts = []
            for j, p in enumerate(core):
                sp = (0, .1, .17, .2, .2, .17, .12)[j] * rr
                ph = a + j * .12
                q = p + V((math.cos(ph) * sp, math.sin(ph) * sp * 1.1, abs(math.cos(ph)) * sp * (.6 if j < 3 else 0)))
                if j > 3:
                    q.z += cut * (j - 3) / 3
                pts.append(q)
            pts[-1] += V((math.cos(a) * .2 + s * .12, math.sin(a) * .1, 0))
            lock(hg, pts, .22, .17, front=lambda p, c=core[3]: V((p.x - c.x + s * .001, p.y - .12 - .3, 0)) if 0 else V((0, -1, 0)), prof=(.4, .8, 1, 1.05, 1, .75, .04), m=6)
        # hair tie
        d = V((s * .28, 0, .2)).normalized()
        c0 = base + d * .1
        u1, u2 = V((0, 1, 0)), d.cross(V((0, 1, 0)))
        tube(None, [c0 + u1 * .19 * math.cos(2 * pi * i / 24) + u2 * .19 * math.sin(2 * pi * i / 24) for i in range(25)], .085, into=ties, m=1, seg=14)
    done("Hair", hg, HAIRR)
    done("HairTies", ties, mat("HairTie", "#F48FBE", .6))

    # luck plaque
    G.parent = sign
    z = 9.35
    GLOW = mat("GoldGlow", "#FFBE2E", .3, emit=.5)
    EDGE = mat("GoldEdge", "#D98E12", .3, emit=.3, metal=.3)
    g = Geo()
    prism(g, rrect(4.4, 1.08, .2), -.03, .06, (0, 0, z))
    done("Plaque", g, mat("GoldPlate", "#F2A91C", .35, "#FFD04D", .7, metal=.2), smooth=False)
    frame("PlaqueRim", 4.4, 1.08, .2, (0, -.03, z), .05, GLOW)
    frame("PlaqueInner", 4.12, .82, .13, (0, -.035, z), .022, EDGE)
    text("LuckOutline", "LUCK: 98%", .72, (0, -.045, z), mat("GoldBrown", "#8A5410", .5), extrude=.015, offset=.04)
    text("LuckText", "LUCK: 98%", .72, (0, -.09, z), mat("Cream", "#FFF1BE", .4, emit=.5), extrude=.03, offset=.006, bevel=.006)
    g = Geo()
    for x, dz, r in [(-2.35, .68, .2), (-2.1, -.8, .14), (2.35, -.7, .22), (-.95, .85, .09), (1.7, .78, .1), (1.75, -.75, .08), (-.9, -.78, .07), (.55, -.8, .06), (2.55, -.4, .09), (-1.8, .2, .1), (-1.82, -.2, .09), (1.75, .15, .16), (1.1, .68, .06), (-1.5, -.7, .06), (2.6, .5, .07)]:
        prism(g, star(r), -.14, -.12, (x, 0, z + dz))
    done("Sparkles", g, mat("Sparkle", "#FFE98A", .3, emit=.9), smooth=False)


# ================================================================ ZACK
def zack():
    root, body, head, sign = begin("Zack", 5.2, -10, chin=6.4, head_rot=(0, 2, -2))
    G.parent = body
    TEE = mat("ZackTee", "#161617", .85, "#212122", 1.5, bump=.35, bscale=60)
    neck(6.4)
    bd = loft("Tee", [(0, 0, 3.6, 1.04, .66, 3), (0, 0, 4.3, 1.0, .64, 3), (0, 0, 5.3, 1.02, .66, 3), (0, 0, 5.85, 1.04, .62, 2.9), (0, 0, 6.12, .8, .55, 2.6), (0, 0, 6.25, .55, .48, 2.3)],
              TEE, flat=True, cap=.04, seg=96, m=10, fold=.09, ffreq=(1.2, 2.2), seed=11)
    ring("TeeHem", (0, 0, 3.6), 1.04, .66, .03, TEE, n=3)
    ring("TeeCollar", (0, .02, 6.25), .5, .5, .055, TEE, tilt=.1)
    # skater print
    g = Geo()
    ellipse(None, bd, -.08, 5.42, .1, .1, into=g, off=.008)
    for pts, w in [([(-.02, 5.28), (.02, 5.05), (-.02, 4.85)], [.1, .13, .11]),
                   ([(-.05, 5.2), (-.25, 5.08), (-.42, 5.0)], [.05, .045, .03]),
                   ([(.05, 5.22), (.28, 5.36), (.48, 5.52)], [.05, .045, .03]),
                   ([(-.05, 4.88), (-.17, 4.7), (-.1, 4.52)], [.075, .065, .05]),
                   ([(.03, 4.88), (.2, 4.76), (.21, 4.6)], [.075, .065, .05]),
                   ([(-.14, 4.5), (-.03, 4.49)], .03), ([(.18, 4.6), (.29, 4.62)], .03),
                   ([(-.33, 4.45), (-.22, 4.42), (.1, 4.5), (.36, 4.6), (.45, 4.68)], [.014, .022, .022, .022, .014])]:
        stroke(None, bd, pts, w, into=g, off=.008, m=4)
    ellipse(None, bd, -.17, 4.36, .035, .035, into=g, off=.008)
    ellipse(None, bd, .27, 4.5, .035, .035, into=g, off=.008)
    done("SkaterPrint", g, mat("PrintGreen", "#5C7D5E", .85, "#3E5A42", 6))
    # arms with visible elbow hinge
    JOINT = mat("SkinJoint", "#D79F75", .5, sss=.1)
    for s in (-1, 1):
        nm = "L" if s > 0 else "R"
        loft("Sleeve_" + nm, [(s * .88, 0, 5.82, .4, .44, 2.6), (s * 1.17, 0, 5.55, .43, .46, 2.6), (s * 1.36, 0, 5.12, .44, .46, 2.6), (s * 1.42, 0, 4.88, .45, .47, 2.6)],
             TEE, seg=72, m=10, cap=(.28, .03), fold=.06, ffreq=(1.4, 2.4), seed=s * 3)
        loft("UpperArm_" + nm, [(s * 1.38, 0, 5.0, .35, .37, 3), (s * 1.48, 0, 4.68, .35, .37, 3)], SKIN, cap=.06)
        tube("Elbow_" + nm, [(s * 1.51, -.23, 4.58), (s * 1.51, .23, 4.58)], .15, JOINT, m=4, seg=24)
        loft("ElbowCore_" + nm, [(s * 1.48, 0, 4.7, .27, .28, 2), (s * 1.53, 0, 4.42, .27, .28, 2)], JOINT, cap=.1)
        loft("ForeArm_" + nm, [(s * 1.525, 0, 4.46, .36, .38, 3), (s * 1.6, -.03, 4.05, .37, .39, 3), (s * 1.66, -.06, 3.62, .35, .37, 3)], SKIN, cap=.07, m=6)
        loft("Wrist_" + nm, [(s * 1.67, -.06, 3.6, .24, .24, 2.2), (s * 1.71, -.08, 3.4, .24, .24, 2.2)], JOINT, cap=.05)
        hand("Hand_" + nm, (s * 1.76, -.12, 3.0), R(y=-s * 14 + (18 if s < 0 else -18), z=-s * 14), SKIN, 1.06)
    # jeans
    loft("Hips", [(0, 0, 3.15, 1.0, .6, 3), (0, 0, 3.75, .98, .6, 3)], DENIMZ, flat=True, cap=.12, seg=64)
    legs = {"R": (-1, [(-.5, 0, 3.55, .52, .6, 3), (-.7, -.2, 2.9, .53, .6, 3), (-.92, -.38, 2.2, .52, .57, 3), (-.95, -.12, 1.6, .52, .56, 3), (-.95, .1, 1.12, .55, .6, 3)]),
            "L": (1, [(.5, 0, 3.55, .52, .6, 3), (.62, -.05, 2.8, .53, .6, 3), (.76, -.16, 1.9, .52, .57, 3), (.88, -.3, 1.0, .55, .59, 3), (.95, -.36, .5, .59, .64, 3)])}
    seams = Geo()
    for nm, (s, secs) in legs.items():
        lg = loft("Jeans_" + nm, secs, DENIMZ, flat=True, cap=(.1, .04), seg=80, m=12, fold=lambda t: .06 + .2 * max(t - .6, 0), ffreq=(1.5, 3.5), seed=s * 7)
        e = secs[-1]
        ring("JeansHem_" + nm, e[:3], e[3], e[4], .035, DENIMZ, n=3)
        ptube(None, lg, [(s * .3, 3.42), (s * .52, 3.24), (s * .8, 3.26), (s * .94, 3.4)], .012, off=.005, into=seams)
        ptube(None, lg, [(q[0] + s * .43, q[2]) for q in secs[1:]], .012, off=.005, into=seams)
        G.prefix = "Zack_" + nm + "_"
        rips(lg, [(-.95, 2.35, .2)] if s < 0 else [(.78, 1.8, .2)], WEAR, seed=9 + s)
        G.prefix = "Zack_"
    done("JeansSeams", seams, STITCH)
    SB, SO = mat("ZackShoe", "#2B2C28", .8, "#3A3B35", 3), mat("SoleWhite", "#ECE9E3", .55)
    LC = mat("LaceGrey", "#CFCDC6", .7)
    shoe("Shoe_R", (-.98, -.04, .62), R(z=-14), SB, SO, SB, LC, mat("StripeOlive", "#5A5E50", .7))
    shoe("Shoe_L", (.99, -.52, 0), R(z=8), SB, SO, SB, LC, mat("StripeOlive", "#5A5E50", .7))
    # skateboard
    G.xf = Matrix.Translation((-.72, .16, 0)) @ E(math.radians(17), 4, 'Z')
    G.prefix = "Zack_Board_"
    def deck(z0, z1, k):
        v, f = [], []
        nx, ny = 48, 12
        for zz in (z0, z1):
            for i in range(nx + 1):
                x = -1.75 + 3.5 * i / nx
                e = max(abs(x) - 1.3, 0) / .45
                w = .43 * k * math.sqrt(max(1 - e ** 2.4, .02))
                kick = .24 * (max(abs(x) - 1.05, 0) / .7) ** 1.6
                for j in range(ny + 1):
                    y = -w + 2 * w * j / ny
                    v.append(V((x * (.5 + .5 * k), y, zz + kick + .05 * (y / .43) ** 2)))
        q = (nx + 1) * (ny + 1)
        I = lambda i, j: i * (ny + 1) + j
        for i in range(nx):
            for j in range(ny):
                a = (I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1))
                f += [a, tuple(q + b for b in a[::-1])]
        ed = [I(i, 0) for i in range(nx)] + [I(nx, j) for j in range(ny)] + [I(i, ny) for i in range(nx, 0, -1)] + [I(0, j) for j in range(ny, 0, -1)]
        for i in range(len(ed)):
            a, b = ed[i], ed[(i + 1) % len(ed)]
            f.append((a, b, q + b, q + a))
        return v, f
    mk("DeckGreen", *deck(.47, .53, 1), mat("DeckGreen", "#3E8A46", .4, "#2C6B38", 2), bevel=.012)
    mk("DeckWood", *deck(.525, .57, 1), mat("DeckWood", "#C79A66", .5), bevel=.012)
    mk("Grip", *deck(.565, .592, .97), mat("Grip", "#1D1E1D", .95, "#2A2C2A", 8, bump=.8, bscale=90))
    tr, wh, hub, bolts = Geo(), Geo(), Geo(), Geo()
    for sx in (-1, 1):
        x = sx * 1.0
        box(tr, (x, 0, .45), (.42, .3, .05))
        loft(None, [(x, 0, .43, .11, .13, 2.5), (x + sx * -.04, 0, .27, .08, .1, 2.5)], None, into=tr, flat=True, cap=.03, seg=20)
        tube(None, [(x, -.45, .22), (x, .45, .22)], .045, into=tr)
        tube(None, [(x, -.25, .24), (x, 0, .28), (x, .25, .24)], [.06, .1, .06], into=tr, seg=14)
        for sy in (-1, 1):
            loft(None, [(x, sy * .37, .2, .2, .2, 2), (x, sy * .55, .2, .2, .2, 2)], None, into=wh, seg=36, cap=.05, front=(0, 0, 1), m=2)
            loft(None, [(x, sy * .55, .2, .09, .09, 2), (x, sy * .612, .2, .08, .08, 2)], None, into=hub, seg=20, cap=.01, front=(0, 0, 1), m=2)
        for bx in (-.13, .13):
            for by in (-.1, .1):
                tube(None, [(x + bx, by, .58), (x + bx, by, .6)], .022, into=bolts)
    done("Trucks", tr, METAL)
    done("Wheels", wh, mat("Wheel", "#CFC596", .5, "#A9B06C", 3))
    done("Hubs", hub, METAL)
    done("Bolts", bolts, METAL)
    G.xf, G.prefix = Matrix(), "Zack_"

    # head
    G.parent = head
    h = head_mesh()
    talk_mouth(h, 0, 0.46)
    eyes(h, .27, .92, .08, .15)
    g = Geo()
    stroke(None, h, [(-.5, 1.25), (-.38, 1.29), (-.12, 1.14)], [.012, .045, .035], into=g, off=.02)
    stroke(None, h, [(.12, 1.14), (.38, 1.31), (.5, 1.28)], [.035, .045, .012], into=g, off=.02)
    done("Brows", g, mat("BrowEspresso", "#1E120C", .6))
    hw = .34
    T = lambda x: .5 + .16 * (x / hw) ** 2 + .03 * x / hw
    B = lambda x: .37 + .29 * (x / hw) ** 2 + .03 * x / hw
    band("MouthEdge", h, -hw - .03, hw + .03, lambda x: T(x) + .02, lambda x: min(B(x) - .025, T(x)), BLACK, off=.006)
    band("Grin", h, -hw * .96, hw * .96, lambda x: T(x) - .004, lambda x: min(B(x) + .005, T(x) - .004), WHITE, off=.016)
    g = Geo()
    for i in range(-3, 4):
        x = i * .085
        if B(x) < T(x) - .02:
            stroke(None, h, [(x, B(x) + .01), (x, T(x) - .01)], .0035, into=g, off=.019, m=2)
    done("ToothLines", g, mat("ToothLine", "#B9B9BC", .6))
    for s in (-1, 1):
        loft("Ear_" + ("L" if s > 0 else "R"), [(s * .9, .05, .75, .07, .1, 2), (s * .96, .05, .95, .09, .15, 2), (s * .95, .05, 1.12, .07, .12, 2)], SKIN, flat=True, cap=.05, seg=24)
    # spiky hair
    hg = Geo()
    shell(hg, lambda a: .33 if abs(a) < 45 else min(.33 + (abs(a) - 45) / 110, .8), .07)
    def spike(a0, s0, a1, s1, w, out, flick=(0, 0, 0)):
        lock(hg, [HS(a0, s0, .02), HS(a0 + (a1 - a0) * .3, s0 + (s1 - s0) * .3, .12), HS(a0 + (a1 - a0) * .7, s0 + (s1 - s0) * .7, .12 + out * .35), HS(a1, s1, .1 + out) + V(flick)], w, w * .6, prof=(.75, 1, .72, .03))
    # fringe
    for q in [(5, .08, -18, .425, .21, .1), (12, .08, 2, .42, .19, .12), (18, .08, 20, .44, .2, .1), (24, .1, 40, .47, .2, .12), (-4, .1, -36, .47, .21, .12), (-20, .12, -52, .58, .2, .14),
              (36, .12, 58, .6, .2, .14), (-40, .15, -66, .56, .19, .16), (50, .15, 72, .57, .19, .16), (-58, .18, -82, .63, .18, .14), (66, .18, 86, .64, .18, .14)]:
        spike(*q)
    rnd = random.Random(14)
    for i in range(17):                             # back and sides, longer at the nape
        a = 86 + i * 188 / 16
        k = math.sin(pi * i / 16)
        spike(a, .15, a + rnd.uniform(-10, 10), .6 + .28 * k + rnd.uniform(-.04, .06), .24, .2, (0, 0, -.05))
        if i % 2:
            spike(a, .4, a + rnd.uniform(-8, 8), .74 + .3 * k, .18, .1)
    # layered spikes over a raised crown; every lock hugs the dome, then its tip flicks off it
    def ZP(az, s, out=0):
        q = HS(az, s, out)
        if q.z > HZ:
            r2 = (q.x ** 2 + q.y ** 2) / .81
            q.z = HZ + (q.z - HZ) * (1 + .24 * max(1 - r2, 0) + .03)
        return q
    st = Geo()

    def layer(g, a, sweep, s1, out, up, w, s0=.04):
        P = [ZP(a, s0, .02), ZP(a + sweep * .3, s0 + (s1 - s0) * .35, .13), ZP(a + sweep * .7, s0 + (s1 - s0) * .75, .16 + out * .2),
             ZP(a + sweep, s1, .1 + out) + V((0, 0, up))]
        lock(g, P, w, w * .5, prof=(.7, 1, .8, .03), front=lambda q: V((q.x, q.y, max(q.z - HZ, 0) * 1.6)))
    for n, s1, out, up, w in [(15, .43, .24, .03, .26), (12, .33, .27, .09, .27), (9, .23, .24, .14, .25)]:
        for i in range(n):
            a = -180 + 360 * (i + .5 * (n % 2)) / n + rnd.uniform(-6, 6)
            f = abs(a) < 48                         # keep the forehead clear
            layer(hg, a, rnd.uniform(-26, 4), (min(s1, .37) if f else s1) + rnd.uniform(-.03, .03), out + rnd.uniform(-.06, .1), up + rnd.uniform(-.03, .06), w)
    for a, sw, s1, out, up, w in [(-60, -10, .14, .3, .2, .19), (-20, -20, .13, .26, .16, .18), (60, -20, .13, .28, .16, .18), (150, -10, .13, .28, .14, .19), (-130, 0, .13, .28, .14, .19)]:
        layer(hg, a, sw, s1, out, up, w, .01)
    done("Hair", hg, HAIRZ)

    # speed bar
    G.parent = sign
    z = 9.45
    GR = mat("NeonGreen", "#2BEA4C", .6, emit=.85)
    GL = mat("NeonLight", "#7DFF85", .6, emit=.7)
    text("SpeedText", "SPEED: 85%", .44, (-.35, 0, z + .52), GL, extrude=.02, font='bahnschrift.ttf', offset=.008)
    def sk(poly):
        return [(x + y * .18, y) for x, y in poly]
    g = Geo()
    prism(g, sk(rrect(3.0, .5, .1)), .0, .03, (0, 0, z))
    done("BarBack", g, mat("BarBack", "#0B2B12", .5, alpha=.75), smooth=False)
    p = [(x, 0, z + y) for x, y in sk(rrect(3.0, .5, .1))]
    tube("BarFrame", p + [p[0]], .028, GR, m=1)
    g = Geo()
    fw = 2.8 * .85
    prism(g, sk([(x - 1.4 + fw / 2, y) for x, y in rrect(fw, .34, .04)]), -.05, -.01, (0, 0, z))
    done("BarFill", g, mat("BarFill", "#45E45A", .6, emit=.6), smooth=False)
    g = Geo()
    rnd = random.Random(3)
    for i in range(12):
        w = rnd.uniform(.15, .7)
        box(g, (-1.65 - w / 2 - rnd.uniform(0, .15), 0, z - .27 + i * .05), (w, .015, rnd.uniform(.012, .035)))
    for x, dz, w in [(1.1, .37, .22), (1.4, .37, .25), (1.72, .37, .1), (.9, -.36, .2), (1.2, -.36, .3), (1.5, -.36, .1), (-1.2, -.36, .4), (-.9, .33, 0.01)]:
        box(g, (x, 0, z + dz), (w, .015, .022))
    for i, dz in enumerate((-.24, -.1, .06, .22)):
        box(g, (1.68 + dz * .18, 0, z + dz), (.022, .015, .11), R(y=10))
    done("SpeedLines", g, GR, smooth=False)


# ================================================================ MAYOR VANCE
def vance():
    root, body, head, sign = begin("Vance", 10.4, -4, chin=5.98, head_rot=(0, 0, -4))
    G.parent = body
    SUIT = mat("Suit", "#1D1C1E", .62, "#262527", 1.5, bump=.25, bscale=90)
    LAPEL = mat("SuitLapel", "#232224", .55, bump=.2, bscale=90)
    EDGE = mat("SuitSeam", "#101011", .7)
    SHIRT = mat("Shirt", "#F4F3F1", .7)
    TIE = mat("Tie", "#121214", .38)
    GOLD = mat("Gold", "#F2B838", .28, "#FFD968", 2, metal=.75)
    neck(5.98)
    sh = loft("Shirt", [(0, 0, 3.6, 1.08, .7, 3), (0, 0, 5.2, 1.1, .74, 3), (0, 0, 5.6, .85, .62, 2.7), (0, 0, 5.86, .56, .5, 2.4)], SHIRT, flat=True, cap=.04, seg=80, m=8)
    loft("JacketLining", [(0, 0, 2.98, 1.14, .72, 3), (0, 0, 4.15, 1.12, .76, 3)], EDGE, flat=True, cap=.04, seg=64)
    sec = [(0, 0, 2.86, 1.3, .86, 3, .34), (0, 0, 3.05, 1.3, .87, 3, .14), (0, 0, 3.4, 1.27, .87, 3, .03), (0, 0, 4.05, 1.21, .85, 3, .004), (0, 0, 4.6, 1.24, .86, 3, .2),
           (0, 0, 5.15, 1.3, .84, 3, .4), (0, 0, 5.5, 1.22, .78, 2.9, .5), (0, 0, 5.75, .92, .66, 2.6, .5), (0, 0, 5.88, .66, .56, 2.4, .44)]
    jk = loft("Jacket", sec, SUIT, solid=.07, flat=True, arc=True, seg=140, m=10, fold=.045, ffreq=(1, 2), seed=4)

    def gap(z):
        for a, b in zip(sec, sec[1:]):
            if z <= b[2]:
                return a[6] + (b[6] - a[6]) * max(z - a[2], 0) / (b[2] - a[2])
        return sec[-1][6]
    seams = Geo()
    for s in (-1, 1):
        nm = "L" if s > 0 else "R"
        # lapel, widening up to the notch, then the collar above it
        def lap(u, v):
            z = 4.1 + 1.2 * u
            return s * (gap(z) - .01 + v * (.03 + .43 * u ** .8)), z + .1 * v * u
        proj("Lapel_" + nm, jk, lap, LAPEL, nu=24, nv=8, off=.075)
        ptube(None, jk, [lap(u / 8, 1) for u in range(9)], .012, off=.078, into=seams, m=2)

        def col(u, v):
            z = 5.33 + .48 * u
            return s * (gap(z) - .01 + v * (.36 - .12 * u)), z + .06 * v
        proj("Collar_" + nm, jk, col, LAPEL, nu=12, nv=8, off=.085)
        # shirt collar points
        A, B, C, D = V((.05, 5.84)), V((.46, 5.92)), V((.48, 5.66)), V((.29, 5.42))
        proj("ShirtCollar_" + nm, sh, lambda u, v: tuple(V((s, 1)) * q for q in ()) or (s * ((A.lerp(B, u)).lerp(D.lerp(C, u), v)).x, ((A.lerp(B, u)).lerp(D.lerp(C, u), v)).y),
             SHIRT, nu=10, nv=8, off=.085)
        # flap pockets
        band("PocketFlap_" + nm, jk, s * .58, s * 1.06, lambda x: 3.72, lambda x: 3.44, LAPEL, off=.075, nu=16)
        ptube(None, jk, [(s * .56, 3.73), (s * .8, 3.73), (s * 1.08, 3.73)], .014, off=.05, into=seams)
        # arms folded behind the back
        loft("Sleeve_" + nm, [(s * 1.16, 0, 5.44, .36, .46, 3), (s * 1.48, .05, 5.16, .43, .49, 3), (s * 1.68, .22, 4.72, .44, .47, 2.8), (s * 1.7, .48, 4.32, .43, .45, 2.5),
                              (s * 1.52, .82, 4.0, .39, .4, 2.4), (s * 1.28, 1.08, 3.78, .34, .34, 2.4)],
             SUIT, seg=72, m=10, cap=(.2, .05), fold=lambda t: .035 + .06 * t, ffreq=(1.5, 3), seed=s * 4)
        loft("Cuff_" + nm, [(s * 1.32, 1.04, 3.82, .29, .29, 2.4), (s * 1.12, 1.2, 3.68, .28, .28, 2.4)], SHIRT, cap=.03)
        loft("Wrist_" + nm, [(s * 1.2, 1.14, 3.74, .21, .21, 2.4), (s * .95, 1.26, 3.6, .21, .21, 2.4)], SKIN)
        hand("Hand_" + nm, (s * .66, 1.32 + (.1 if s > 0 else -.06), 3.5 - s * .14), R(y=s * 62), SKIN, .95)
        g = Geo()
        for i in range(3):
            q = V((s * 1.83, .74, 4.0)).lerp(V((s * 1.62, .98, 3.8)), i / 2)
            tube(None, [q, q + V((s * .03, 0, -.02))], .035, into=g)
        done("CuffButtons_" + nm, g, EDGE)
    proj("CollarBack", jk, lambda u, v: (-.7 + 1.4 * u, 5.62 + .24 * v), LAPEL, nu=20, nv=6, off=.07, axis='back')
    loft("CollarRoll", [(-.52, -.42, 5.84, .12, .05, 2.4), (-.62, 0, 5.94, .14, .05, 2.4), (-.42, .45, 5.97, .15, .05, 2.4), (0, .6, 5.98, .15, .05, 2.4),
                        (.42, .45, 5.97, .15, .05, 2.4), (.62, 0, 5.94, .14, .05, 2.4), (.52, -.42, 5.84, .12, .05, 2.4)], LAPEL, front=lambda p: V((p.x, p.y, 0)), cap=.03)
    ring("ShirtBand", (0, .02, 5.93), .47, .46, .06, SHIRT, tilt=.1)
    ptube(None, jk, [(.02, 4.05), (.02, 3.7), (.03, 3.35), (.1, 3.08)], .014, off=.045, into=seams)
    ptube(None, jk, [(0, 5.4), (0, 4.2), (0, 2.9)], .012, off=.04, axis='back', into=seams)
    stroke(None, jk, [(.2, 3.62), (.36, 3.62)], .012, into=seams, off=.045)
    done("SuitSeams", seams, EDGE)
    # tie
    tw = lambda z: .11 + .13 * min(max((5.5 - z) / .9, 0), 1)
    proj("TieBlade", sh, lambda u, v: ((2 * v - 1) * tw(5.52 - 1.5 * u), 5.52 - 1.5 * u), TIE, nu=20, nv=8, off=.05, puff=.05)
    proj("TieKnot", sh, lambda u, v: ((2 * v - 1) * (.185 - .075 * u), 5.8 - .3 * u), TIE, nu=10, nv=8, off=.09, puff=.07)
    # breast pocket, buttons, badge
    stroke("BreastPocket", jk, [(.66, 4.86), (.88, 4.89), (1.1, 4.93)], .05, LAPEL, off=.06)
    g, d = Geo(), Geo()
    for x, z in ((.08, 4.02), (-.1, 3.5)):
        ellipse(None, jk, x, z, .075, .075, into=g, off=.075, puff=.015)
        for a in (-1, 1):
            ellipse(None, jk, x + a * .02, z, .011, .011, into=d, off=.095, nu=8)
    done("Buttons", g, mat("ButtonHorn", "#38332F", .35))
    done("ButtonHoles", d, EDGE)
    def shield(k):
        def fn(u, v):
            w = (.13 + .02 * math.cos(u * 9)) * (1 if u < .5 else math.sqrt(max(1 - ((u - .5) / .5) ** 2, .001)))
            return .74 + (2 * v - 1) * w * k, 5.2 + (.15 - .32 * u) * k + (.025 * abs(2 * v - 1) if u < .1 else 0)
        return fn
    proj("Badge", jk, shield(1), GOLD, nu=20, nv=8, off=.12)
    proj("BadgeInset", jk, shield(.68), mat("GoldDark", "#B97A17", .35, metal=.7), nu=20, nv=8, off=.13)
    ellipse("BadgeCrest", jk, .74, 5.2, .045, .045, GOLD, off=.15)
    # trousers and dress shoes
    loft("Hips", [(0, 0, 2.7, 1.1, .64, 3), (0, 0, 3.2, 1.1, .68, 3)], SUIT, flat=True, cap=.12, seg=64)
    SH, SOLE = mat("DressShoe", "#0F0F10", .22, coat=.5), mat("DressSole", "#0A0A0A", .5)
    for s in (-1, 1):
        nm = "L" if s > 0 else "R"
        lg = loft("Trousers_" + nm, [(s * .56, 0, 3.05, .55, .64, 3), (s * .6, 0, 2.3, .57, .64, 3), (s * .68, -.02, 1.4, .58, .63, 3), (s * .74, .0, .55, .62, .68, 3)],
                  SUIT, flat=True, cap=(.1, .04), seg=80, m=12, fold=lambda t: .035 + .08 * max(t - .7, 0), ffreq=(1.5, 3), seed=s * 6)
        ptube("Crease_" + nm, lg, [(s * .6, 2.75), (s * .66, 1.8), (s * .74, .6)], .016, SUIT, off=.004)
        shoe("Shoe_" + nm, (s * .77, -.12, 0), R(z=s * 12), SH, SOLE, SH, EDGE)

    # head
    G.parent = head
    h = head_mesh()
    talk_mouth(h, 0, 0.45)
    g = Geo()
    for s in (-1, 1):
        ellipse(None, h, s * .27, .96, .085, .125, into=g, off=.012)
    done("Eyes", g, BLACK)
    g = Geo()
    stroke(None, h, [(-.52, 1.16), (-.38, 1.24), (-.1, 1.08)], [.014, .055, .045], into=g, off=.03)
    stroke(None, h, [(.1, 1.08), (.38, 1.26), (.52, 1.2)], [.045, .055, .014], into=g, off=.03)
    done("Brows", g, mat("BrowBlack", "#17100E", .6))
    stroke("Mouth", h, [(-.26, .42), (-.05, .4), (.18, .44), (.33, .53), (.37, .58)], [.008, .02, .02, .014, .006], BLACK)
    g = Geo()
    for pts in ([(-.62, .8), (-.57, .66), (-.6, .52)], [(.56, .78), (.52, .64), (.55, .48)], [(-.09, .27), (.03, .25), (.15, .28)],
                [(-.03, 1.22), (-.01, 1.32)], [(.05, 1.22), (.04, 1.3)], [(-.38, .79), (-.27, .77), (-.17, .8)], [(.17, .8), (.27, .77), (.38, .79)], [(.42, .62), (.44, .54), (.41, .47)]):
        stroke(None, h, pts, [.003] + [.011] * (len(pts) - 2) + [.003], into=g, off=.006)
    done("FaceLines", g, mat("SkinLine", "#C98F66", .6))
    HB = mat("HairBlack", "#1B1413", .3, "#2A1F1C", 1.5)
    hg = Geo()
    shell(hg, lambda a: .345 if abs(a) < 44 else min(.345 + (abs(a) - 44) / 60, .82), .06)
    # sides and back combed backwards, kept close to the skull
    for s in (-1, 1):
        for a0, s0, a1, s1, w in [(52, .32, 108, .4, .2), (56, .4, 114, .5, .2), (60, .48, 120, .6, .19), (64, .56, 124, .7, .18), (98, .36, 160, .5, .22), (102, .48, 164, .64, .22), (108, .6, 166, .78, .2)]:
            lock(hg, [HS(s * a0, s0, .0), HS(s * (a0 + (a1 - a0) * .3), s0 + (s1 - s0) * .2, .07), HS(s * (a0 + (a1 - a0) * .7), s0 + (s1 - s0) * .6, .09), HS(s * a1, s1, .05)], w, .07, prof=(.5, 1, .9, .1))
        lock(hg, [HS(s * 68, .5, .04), HS(s * 68, .58, .06), HS(s * 67, .65, .05), HS(s * 66, .7, .02)], .13, .05, prof=(1, 1, .8, .2))
    for i in range(9):
        a = 130 + i * 100 / 8
        lock(hg, [HS(a, .12, .05), HS(a, .3, .1), HS(a, .55, .1), HS(a, .84, .05)], .23, .09, prof=(.7, 1, 1, .2))
    # quiff: roots flush on the hairline, sweeping up and across to the back
    for i, a in enumerate((-62, -50, -38, -26, -14, -2, 10, 22)):
        k = 1 - abs(i - 3) * .09
        lock(hg, [HS(a, .35, -.03), HS(a + 5, .3, .13 * k), HS(a + 18, .22, .33 * k), HS(a + 48, .14, .36 * k), HS(a + 100, .15, .24), HS(a + 125, .32, .07)],
             .24, .12, prof=(.55, .9, 1.1, 1.05, .8, .15), front=lambda p: V((p.x * .8, p.y, max(p.z - HZ, 0) * 1.2)))
    for a, w in ((36, .19), (46, .19), (56, .19)):  # lower side of the parting
        lock(hg, [HS(a, .35, -.03), HS(a + 12, .29, .1), HS(a + 34, .26, .12), HS(a + 66, .3, .1), HS(a + 95, .4, .06)], w, .08, prof=(.5, 1, 1, .8, .2))
    done("Hair", hg, HB)

    # POWER sign
    G.parent = sign
    z = 9.3
    RED = mat("PowerRed", "#FF3B45", .6, emit=.95)
    RSOFT = mat("PowerSoft", "#FF8C8C", .6, emit=.85)
    g = Geo()
    c = .16
    P = lambda w, h, c: [(w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c), (-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c)]
    prism(g, P(4.5, .94, .12), -.02, .02, (0, 0, z))
    done("Panel", g, mat("PowerPanel", "#5A0710", .7, emit=.5), smooth=False)
    g = Geo()
    for i in range(14):
        box(g, (0, -.025, z - .4 + i * .062), (4.4, .004, .008))
    done("Scanlines", g, mat("PowerScan", "#A3121F", .5, emit=.7), smooth=False)
    q = [(x, -.03, z + y) for x, y in P(4.5, .94, .12)]
    tube("Frame", q + [q[0]], .028, RED, m=1)
    g = Geo()
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k, r in ((0, .04), (.11, .018)):
                pts = [(1.72, .64 + k), (2.12 + k * .5, .64 + k), (2.42 + k, .34 + k * .5), (2.42 + k, .1)]
                tube(None, [(sx * x, -.05, z + sz * y) for x, y in pts], r, into=g, m=1)
    done("Brackets", g, RSOFT)
    text("PowerGlow", "POWER: Level 99", .64, (0, -.045, z), RED, extrude=.01, offset=.03, font='bahnschrift.ttf')
    text("PowerText", "POWER: Level 99", .64, (0, -.085, z), mat("PowerWhite", "#FFF3F0", .4, emit=.9), extrude=.025, offset=.012, font='bahnschrift.ttf')
    g = Geo()
    rnd = random.Random(12)
    for i in range(18):                             # little electric sparks
        sx = rnd.choice((-1, 1))
        p = V((sx * rnd.uniform(1.5, 2.55), 0, z + rnd.choice((-1, 1)) * rnd.uniform(.62, .8)))
        pts = [p]
        for j in range(3):
            pts.append(pts[-1] + V((rnd.uniform(-.09, .09), 0, math.copysign(rnd.uniform(.03, .1), p.z - z))))
        tube(None, pts, [.011, .01, .007, .003], into=g, m=1)
    done("Sparks", g, RED)


# ================================================================ set, lights, cameras
def stage():
    G.col = bpy.data.collections.new("Stage")
    scene.collection.children.link(G.col)
    G.prefix, G.xf, G.parent = "Stage_", Matrix(), None
    rnd = random.Random(1)
    stones = [mat(f"Stone{i}", a, .85, b, 3, bump=.6, bscale=14) for i, (a, b) in enumerate(
        [("#8C8177", "#A89C8F"), ("#978A7C", "#B3A492"), ("#7E7873", "#9A938B"), ("#A08C7B", "#B9A691")])]
    gs = [Geo() for _ in stones]
    y, row = -7.0, 0
    while y < 9:
        d = .62
        x = -13 + (row % 2) * .5 + rnd.uniform(-.1, .1)
        while x < 19:
            w = rnd.uniform(.85, 1.2)
            h = rnd.uniform(-.015, .012)
            p = rrect(w - .07, d - .07, .11, 3)
            n = len(p)
            v = []
            for k, dz in ((1, -.16), (1, -.05), (.965, -.012), (.88, 0)):
                v += [V((x + w / 2 + a * k, y + b * (k if k == 1 else k - .02), h + dz)) for a, b in p]
            f = [(i + n * q, (i + 1) % n + n * q, (i + 1) % n + n * (q + 1), i + n * (q + 1)) for q in range(3) for i in range(n)]
            f.append(tuple(range(3 * n, 4 * n)))
            rnd.choice(gs).add(v, f)
            x += w
        y += d
        row += 1
    for i, g in enumerate(gs):
        done(f"Cobbles{i}", g, stones[i])
    mk("Mortar", [(-60, -30, -.07), (60, -30, -.07), (60, 60, -.07), (-60, 60, -.07)], [(0, 1, 2, 3)], mat("Mortar", "#6A6055", .95))
    # curved backdrop
    v, f = [], []
    prof = [(9, -.08)] + [(9 + 5 * math.sin(a * pi / 20), 5 - 5.0 * math.cos(a * pi / 20)) for a in range(11)] + [(14, 30)]
    for x in (-60, 60):
        v += [(x, a, b) for a, b in prof]
    n = len(prof)
    f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    mk("Backdrop", v, f, mat("Backdrop", "#C9B7A6", .95))

    def light(name, kind, loc, target, energy, color, size=None):
        l = bpy.data.lights.new("CH_" + name, kind)
        l.energy, l.color = energy, lin(color)[:3]
        if kind == 'SUN':
            l.angle = math.radians(3)
        elif kind == 'AREA':
            l.size = size
        else:
            l.shadow_soft_size = size
        o = bpy.data.objects.new("CH_" + name, l)
        o.location = loc
        o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
        G.col.objects.link(o)
        return o
    light("Sun", 'SUN', (-9, -13, 15), (0, 0, 4), 2.1, "#FFE3BF")
    light("Fill", 'AREA', (13, -17, 9), (2.6, 0, 4), 520, "#D6E4FF", 10)
    light("RimL", 'AREA', (-11, 8, 11), (0, 0, 5), 650, "#FFD9B0", 5)
    light("RimR", 'AREA', (16, 8, 11), (5, 0, 5), 650, "#FFE6CC", 5)
    light("GlowPurple", 'POINT', (-6.3, -.8, 9.2), (0, 0, 0), 60, "#B04DFF", .5)
    light("GlowCyan", 'POINT', (-4.0, -.3, 9.0), (0, 0, 0), 50, "#3FE0F5", .5)
    light("GlowGold", 'POINT', (0, -1.0, 8.6), (0, 0, 0), 40, "#FFC54A", .5)
    light("GlowRed", 'POINT', (10.4, -.5, 8.75), (0, 0, 0), 45, "#FF2A3A", .5)
    light("GlowGreen", 'POINT', (5.2, -.4, 9.1), (0, 0, 0), 28, "#35F255", .4)

    def cam(name, x, z, dist, h, lens, rx, ry):
        c = bpy.data.cameras.new(name)
        c.lens = lens
        o = bpy.data.objects.new(name, c)
        o.location = (x, -dist, h)
        o.rotation_euler = (V((x, 0, z)) - V(o.location)).to_track_quat('-Z', 'Y').to_euler()
        G.col.objects.link(o)
        return o
    for n, x in (("Leo", -5.2), ("Ruby", 0.05), ("Zack", 5.2), ("Vance", 10.4)):
        cam("Cam_" + n, x, 4.95, 28, 7.2, 85, 864, 1152)
    scene.camera = cam("Cam_Group", 2.6, 4.75, 36, 8, 53, 2560, 1200)

    w = bpy.data.worlds.get("CH_World") or bpy.data.worlds.new("CH_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = lin("#DCE6F2")
    bg.inputs[1].default_value = .42
    scene.world = w
    r = scene.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y, r.resolution_percentage = 2560, 1200, 100
    r.image_settings.file_format = 'PNG'
    scene.eevee.taa_render_samples = 64
    scene.eevee.use_raytracing = True
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = .3
    # soft halo around the glowing signs
    t = bpy.data.node_groups.get("CH_Glow")
    if t is None:
        t = bpy.data.node_groups.new("CH_Glow", 'CompositorNodeTree')
        t.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        rl, gl, out = t.nodes.new('CompositorNodeRLayers'), t.nodes.new('CompositorNodeGlare'), t.nodes.new('NodeGroupOutput')
        rl.scene = scene
        gl.inputs['Type'].default_value = 'Bloom'
        gl.inputs['Threshold'].default_value = .95
        gl.inputs['Strength'].default_value = .45
        gl.inputs['Size'].default_value = .45
        t.links.new(rl.outputs['Image'], gl.inputs['Image'])
        t.links.new(gl.outputs['Image'], out.inputs[0])
    scene.compositing_node_group = t
    try:
        scene.view_settings.look = 'None'
    except TypeError:
        pass


leo()
ruby()
zack()
vance()
stage()
bpy.context.view_layer.update()

# skeletons, weights and controls
import rig
importlib.reload(rig)
rig.rig_all(scene)
