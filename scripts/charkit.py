"""Small modelling toolkit: lofts, tubes, projected details, materials. Characters face -Y, Z is up."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

V = Vector
pi = math.pi


class G:            # current build context
    col = None      # collection
    parent = None   # parent empty
    xf = Matrix()   # transform baked into new meshes
    prefix = ""


# ---------------------------------------------------------------- materials
def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def mat(name, color, rough=.5, color2=None, nscale=2.0, bump=0, bscale=60, sss=0,
        metal=0, emit=0, ramp=None, alpha=1, coat=0):
    name = "CH_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    L = nt.links.new
    b.inputs['Base Color'].default_value = lin(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.12, .05, .03)
        b.inputs['Subsurface Scale'].default_value = .5
    m.diffuse_color = lin(color)
    if emit:
        b.inputs['Emission Color'].default_value = lin(color)
        b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if color2:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = nscale
        n.inputs['Detail'].default_value = 5
        L(tc.outputs['Object'], n.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = .35
        r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = lin(color)
        r.color_ramp.elements[1].color = lin(color2)
        L(n.outputs[0], r.inputs[0])
        L(r.outputs[0], b.inputs['Base Color'])
    if ramp:        # gradient along the loft parameter "t", softly distorted
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = 't'
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = .9
        L(tc.outputs['Object'], n.inputs['Vector'])
        ma = nt.nodes.new('ShaderNodeMath')
        ma.operation = 'MULTIPLY_ADD'
        ma.inputs[1].default_value = .35
        ma.inputs[2].default_value = -.175
        L(n.outputs[0], ma.inputs[0])
        ad = nt.nodes.new('ShaderNodeMath')
        L(a.outputs['Fac'], ad.inputs[0])
        L(ma.outputs[0], ad.inputs[1])
        r = nt.nodes.new('ShaderNodeValToRGB')
        els = r.color_ramp.elements
        els[0].position, els[0].color = ramp[0][0], lin(ramp[0][1])
        els[1].position, els[1].color = ramp[-1][0], lin(ramp[-1][1])
        for p, c in ramp[1:-1]:
            els.new(p).color = lin(c)
        L(ad.outputs[0], r.inputs[0])
        L(r.outputs[0], b.inputs['Base Color'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = bscale
        L(tc.outputs['Object'], n.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = .02
        L(n.outputs[0], bp.inputs['Height'])
        L(bp.outputs[0], b.inputs['Normal'])
    return m


# ---------------------------------------------------------------- mesh creation
class Geo:
    """Accumulates pieces so many small parts become one object."""
    def __init__(s):
        s.v, s.f, s.t = [], [], []

    def add(s, v, f, t=None):
        o = len(s.v)
        s.v += v
        s.f += [tuple(i + o for i in q) for q in f]
        s.t += t or [0] * len(v)


def bvh(v, f):
    return BVHTree.FromPolygons(v, f)


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = .4
    e.location, e.rotation_euler = loc, rot
    e.parent = parent
    G.col.objects.link(e)
    return e


def mk(name, v, f, material, t=None, smooth=True, solid=0, bevel=0):
    vs = [G.xf @ V(p) for p in v]
    lo = V([min(p[i] for p in vs) for i in range(3)])
    hi = V([max(p[i] for p in vs) for i in range(3)])
    c = (lo + hi) / 2
    me = bpy.data.meshes.new(G.prefix + name)
    me.from_pydata([p - c for p in vs], [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if t:
        a = me.attributes.new('t', 'FLOAT', 'POINT')
        a.data.foreach_set('value', t)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    me.materials.append(material)
    o = bpy.data.objects.new(G.prefix + name, me)
    o.location = c
    o.parent = G.parent
    G.col.objects.link(o)
    if solid:
        md = o.modifiers.new('Thickness', 'SOLIDIFY')
        md.thickness = solid
        md.offset = 0
    if bevel:
        md = o.modifiers.new('Bevel', 'BEVEL')
        md.width = bevel
        md.segments = 3
    return o


def done(name, g, material, **k):
    return mk(name, g.v, g.f, material, g.t, **k)


# ---------------------------------------------------------------- lofting
def catmull(a, m):
    if m <= 1 or len(a) < 3:
        if len(a) == 2 and m > 1:
            return [[x + (y - x) * i / m for x, y in zip(*a)] for i in range(m + 1)]
        return [list(x) for x in a]
    out = []
    n = len(a)
    for i in range(n - 1):
        p0, p1, p2, p3 = a[max(i - 1, 0)], a[i], a[i + 1], a[min(i + 2, n - 1)]
        for j in range(m):
            u = j / m
            out.append([.5 * (2 * q1 + (q2 - q0) * u + (2 * q0 - 5 * q1 + 4 * q2 - q3) * u * u
                              + (3 * q1 - q0 - 3 * q2 + q3) * u ** 3)
                        for q0, q1, q2, q3 in zip(p0, p1, p2, p3)])
    out.append(list(a[-1]))
    return out


def spow(x, p):
    return math.copysign(abs(x) ** p, x)


def loft_geo(secs, seg=48, m=6, cap=.1, flat=False, front=None, arc=False,
             ribs=0, nr=0, fold=0, ffreq=(1.2, 2.6), seed=0):
    """secs: (x, y, z, rx, ry, n[, gap]). flat -> horizontal sections. arc -> open at the front by gap."""
    S = catmull(secs, m)
    N = len(S)
    P = [V(s[:3]) for s in S]
    rings = []
    F0 = None
    for i, s in enumerate(S):
        T = V((0, 0, 1)) if flat else (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
        if flat:
            F = V((0, -1, 0))
        elif front is None:
            if F0 is None:
                F0 = V((0, -1, 0)) if abs(T.y) < .8 else V((0, 0, 1))
            F = F0
        else:
            F = front(P[i]) if callable(front) else V(front)
        W = T.cross(F).normalized()
        D = W.cross(T).normalized()
        F0 = D
        rings.append((P[i], T, W, D, max(s[3], .002), max(s[4], .002), s[5],
                      i / (N - 1), s[6] if arc else 0))
    if flat and P[-1].z < P[0].z:
        dirn = -1
    else:
        dirn = 1
    c0, c1 = cap if isinstance(cap, tuple) else (cap, cap)
    if not arc:
        def capr(r, sign, c):
            p, T, W, D, rx, ry, n, t, _ = r
            c = min(c, .96 * min(rx, ry))
            res = []
            for a in (22, 45, 67, 88):
                a = math.radians(a)
                res.append((p + T * sign * dirn * c * math.sin(a), T, W, D, rx - c * (1 - math.cos(a)),
                            ry - c * (1 - math.cos(a)), n, t, 0))
            return res
        rings = capr(rings[0], -1, c0)[::-1] + rings + capr(rings[-1], 1, c1)
    v, f, tt = [], [], []
    for p, T, W, D, rx, ry, n, t, gap in rings:
        amp = fold(t) if callable(fold) else fold
        a0 = math.asin(min(max(gap, 0) / rx, .98) ** (n / 2)) if arc else 0
        for j in range(seg):
            u = a0 + (2 * pi - 2 * a0) * j / (seg - 1) if arc else 2 * pi * j / seg
            k = 1 + (ribs * math.cos(nr * u) if ribs else 0)
            d = W * (rx * k * spow(math.sin(u), 2 / n)) + D * (ry * k * spow(math.cos(u), 2 / n))
            q = p + d
            if amp:
                q = q + d.normalized() * amp * noise.noise(
                    V((q.x * ffreq[0] + seed, q.y * ffreq[0], q.z * ffreq[1])))
            v.append(q)
            tt.append(t)
    R = len(rings)
    js = seg - 1 if arc else seg
    for i in range(R - 1):
        for j in range(js):
            k = (j + 1) % seg
            f.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j))
    if not arc:
        for r, base in ((rings[0], 0), (rings[-1], (R - 1) * seg)):
            v.append(r[0])
            tt.append(r[7])
            for j in range(seg):
                f.append((base + j, base + (j + 1) % seg, len(v) - 1))
    return v, f, tt


def loft(name, secs, material, solid=0, into=None, **k):
    """Returns a BVH of the part (for projecting details onto it)."""
    v, f, t = loft_geo(secs, **k)
    if into is not None:
        into.add(v, f, t)
    else:
        mk(name, v, f, material, t, solid=solid)
    return bvh(v, f)


def tube(name, pts, r, material=None, into=None, m=6, seg=10, **k):
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    return loft(name, [(*p, q, q, 2) for p, q in zip(pts, rs)], material, into=into, m=m, seg=seg, cap=1, **k)


def ring(name, c, rx, ry, r, material, n=2.4, tilt=0, into=None, seg=40):
    pts = []
    for i in range(seg + 1):
        a = 2 * pi * i / seg
        y = ry * spow(math.cos(a), 2 / n)
        pts.append((c[0] + rx * spow(math.sin(a), 2 / n), c[1] + y, c[2] + y * tilt))
    return tube(name, pts, r, material, into, m=1)


# ---------------------------------------------------------------- details projected onto a surface
def hit(tg, a, b, axis):
    o, d = {'front': (V((a, -9, b)), V((0, 1, 0))), 'back': (V((a, 9, b)), V((0, -1, 0))),
            'top': (V((a, b, 19)), V((0, 0, -1))),
            '+x': (V((9, a, b)), V((-1, 0, 0))), '-x': (V((-9, a, b)), V((1, 0, 0)))}[axis]
    p, n, _, _ = tg.ray_cast(o, d)
    if p is None:
        p, n, _, _ = tg.find_nearest(o + d * 8.3)
    if n.dot(d) > 0:
        n = -n
    return p, n


def proj(name, tg, fn, material=None, nu=16, nv=6, off=.012, axis='front', into=None, puff=0):
    """Grid patch: fn(u, v) -> 2D coords, thrown onto the target, with a skirt so it reads as solid."""
    v, f = [], []
    for i in range(nu + 1):
        for j in range(nv + 1):
            a, b = fn(i / nu, j / nv)
            p, n = hit(tg, a, b, axis)
            e = math.sin(pi * i / nu) * math.sin(pi * j / nv)
            v.append(p + n * (off + puff * e ** .4 if e > 0 else off))
    I = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            f.append((I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)))
    edge = [I(i, 0) for i in range(nu)] + [I(nu, j) for j in range(nv)] + \
           [I(i, nv) for i in range(nu, 0, -1)] + [I(0, j) for j in range(nv, 0, -1)]
    b0 = len(v)
    for e in edge:
        a, b = fn((e // (nv + 1)) / nu, (e % (nv + 1)) / nv)
        p, n = hit(tg, a, b, axis)
        v.append(p - n * .015)
    for i in range(len(edge)):
        k = (i + 1) % len(edge)
        f.append((edge[i], edge[k], b0 + k, b0 + i))
    if into is not None:
        into.add(v, f)
        return bvh(v, f)
    mk(name, v, f, material)
    return bvh(v, f)


def ellipse(name, tg, cx, cz, rx, rz, material=None, rot=0, **k):
    ca, sa = math.cos(rot), math.sin(rot)

    def fn(u, w):
        a = pi * (1 - u)
        x, z = rx * math.cos(a), rz * math.sin(a) * (2 * w - 1)
        return cx + x * ca - z * sa, cz + x * sa + z * ca
    return proj(name, tg, fn, material, nu=k.pop('nu', 20), nv=6, **k)


def stroke(name, tg, pts, w, material=None, m=6, **k):
    """Ribbon following 2D points. w: list of half-widths per point, or one number."""
    ws = w if isinstance(w, (list, tuple)) else [w] * len(pts)
    P = catmull([(*p, q) for p, q in zip(pts, ws)], m)
    n = len(P) - 1

    def fn(u, s):
        i = round(u * n)
        a, b = P[max(i - 1, 0)], P[min(i + 1, n)]
        d = V((b[0] - a[0], b[1] - a[1])).normalized()
        o = (2 * s - 1) * P[i][2]
        return P[i][0] - d.y * o, P[i][1] + d.x * o
    return proj(name, tg, fn, material, nu=n, nv=2, **k)


def band(name, tg, x0, x1, top, bot, material=None, **k):
    def fn(u, w):
        x = x0 + (x1 - x0) * (.5 - .5 * math.cos(pi * u))
        return x, bot(x) + (top(x) - bot(x)) * w
    return proj(name, tg, fn, material, nu=k.pop('nu', 20), nv=k.pop('nv', 6), **k)


def ptube(name, tg, pts, r, material=None, off=0, axis='front', into=None, m=5):
    P = [hit(tg, *p, axis) for p in catmull([list(p) for p in pts], m)]
    return tube(name, [tuple(p + n * off) for p, n in P], r, material, into, m=1, seg=8)


# ---------------------------------------------------------------- head space (origin = chin centre)
HR = (.9, .84, .92)      # head radii
HZ = 1.0                 # equator height


def HS(az, s, out=0):
    """Point on the head: az degrees (0 = face, + = viewer right), s 0 crown .. .5 equator .. 1 chin."""
    a = math.radians(az)
    x, y = math.sin(a), -math.cos(a)
    q = (abs(x) ** 3 + abs(y) ** 3) ** (1 / 3)
    x, y = x / q, y / q
    if s <= .5:
        h, z = math.sin(s * pi) ** .72, max(math.cos(s * pi), 0) ** .72 * (HR[2] + out)
    else:
        h, z = 1, -(s - .5) * 2 * HZ
    return V((x * h * (HR[0] + out), y * h * (HR[1] + out), HZ + z))


def head_out(p):
    d = V((p.x, p.y, max(p.z - HZ, 0) * 1.1))
    return d.normalized() if d.length > .01 else V((0, 0, 1))


def lock(g, pts, w, th=None, front=head_out, prof=(.55, .95, 1, .72, .03), m=5):
    """Chunky tapered hair clump, sculpted with a few grooves."""
    th = th or w * .55
    pts = [V(p) for p in pts]
    k = len(pts) - 1
    secs = []
    for i, p in enumerate(pts):
        u = i / k * (len(prof) - 1)
        a = int(min(u, len(prof) - 2))
        q = prof[a] + (prof[a + 1] - prof[a]) * (u - a)
        secs.append((*p, w * q, th * q, 2.2))
    loft(None, secs, None, into=g, m=m, seg=28, cap=(.05, .01), front=front, ribs=.05, nr=7)


def shell(g, s_edge, out, na=72, ns=14, P=None):
    """Cap over the skull down to s_edge(az)."""
    P = P or HS
    v, f = [P(0, .001, out)], []
    for i in range(1, ns + 1):
        for j in range(na):
            az = 360 * j / na - 180
            v.append(P(az, s_edge(az) * i / ns, out))
    for j in range(na):
        k = (j + 1) % na
        f.append((0, 1 + j, 1 + k))
        for i in range(ns - 1):
            a = 1 + i * na
            f.append((a + j, a + k, a + na + k, a + na + j))
    # turn the edge inward
    b = len(v)
    for j in range(na):
        az = 360 * j / na - 180
        v.append(P(az, s_edge(az), -.04))
        k = (j + 1) % na
        a = 1 + (ns - 1) * na
        f.append((a + j, a + k, b + k, b + j))
    g.add(v, f)
    return bvh(v, f)


# ---------------------------------------------------------------- simple solids
def box(g, c, s, rot=None):
    M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix())
    v = [M @ V((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    g.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


def prism(g, poly, y0, y1, c=(0, 0, 0)):
    n = len(poly)
    v = [V((c[0] + x, c[1] + y, c[2] + z)) for y in (y0, y1) for x, z in poly]
    g.add(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] +
          [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def rrect(w, h, r, k=8):
    p = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k)
            p.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return p


def frame(name, w, h, r, c, th, material):
    p = [(c[0] + x, c[1], c[2] + z) for x, z in rrect(w, h, r)]
    return tube(name, p + [p[0]], th, material, m=1)


def star(r, k=.16):
    return [((r if i % 2 == 0 else r * k) * math.sin(i * pi / 4), (r if i % 2 == 0 else r * k) * math.cos(i * pi / 4))
            for i in range(8)]


def text(name, body, size, c, material, extrude=.03, offset=0, bevel=0, font='arialbd.ttf'):
    cu = bpy.data.curves.new(name, 'FONT')
    try:
        cu.font = bpy.data.fonts.load('C:/Windows/Fonts/' + font, check_existing=True)
    except RuntimeError:
        pass
    cu.body, cu.size, cu.extrude, cu.offset, cu.bevel_depth = body, size, extrude, offset, bevel
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    tmp = bpy.data.objects.new(name, cu)
    G.col.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.materials.append(material)
    me.name = G.prefix + name
    me.transform(Matrix.Rotation(pi / 2, 4, 'X'))
    o = bpy.data.objects.new(G.prefix + name, me)
    o.location = c
    o.parent = G.parent
    G.col.objects.link(o)
    return o


# ---------------------------------------------------------------- shared body parts
def hand(name, loc, rot, material, s=1.0):
    """Block-character C grip. Opens toward local -Z, wrist at local +Z."""
    old = G.xf
    G.xf = Matrix.Translation(loc) @ rot.to_4x4() @ Matrix.Scale(s, 4)
    secs = []
    for i in range(9):
        a = math.radians(-128 + 256 * i / 8)
        k = math.cos(a / 2)
        secs.append((.29 * math.sin(a), 0, .29 * math.cos(a), .155 + .06 * k, .27 + .06 * k, 3))
    loft(name, secs, material, front=(0, -1, 0), cap=.12, m=4, seg=36)
    G.xf = old


def shoe(name, loc, rot, upper, sole, toe, lace, stripe=None, lining=None):
    """Low sneaker; local origin on the ground under the ankle, toe toward -Y."""
    old, op = G.xf, G.prefix
    G.xf = Matrix.Translation(loc) @ rot.to_4x4()
    G.prefix += name + "_"
    loft("Sole", [(0, -.27, .04, .47, .8, 2.7), (0, -.27, .14, .5, .83, 2.7), (0, -.27, .23, .49, .82, 2.7)],
         sole, flat=True, cap=.04, seg=64, m=3)
    ptop = [(0, -.27, .24, .465, .785, 2.6), (0, -.25, .36, .465, .76, 2.6), (0, -.14, .5, .44, .64, 2.5),
            (0, .06, .64, .41, .46, 2.4), (0, .14, .78, .4, .4, 2.3)]
    up = loft("Upper", ptop, upper, flat=True, cap=.05, seg=64, m=5)
    g = Geo()
    ring(None, (0, -.27, .25), .485, .805, .022, None, n=2.65, into=g, seg=64)
    done("Foxing", g, sole)
    # toe cap follows the upper
    proj("ToeCap", up, lambda u, w: ((u - .5) * .9 * math.sqrt(max(1 - (w * .62) ** 2, .05)),
                                     -.62 - .37 * w * math.sqrt(max(1 - ((u - .5) * 1.7) ** 2, .02))),
         toe, nu=20, nv=10, off=.022, axis='top')
    stroke("Tongue", up, [(0, -.52), (0, -.3), (0, -.12)], [.17, .19, .2], lining or upper, axis='top', off=.03)
    g = Geo()
    for i in range(4):
        y = -.53 + i * .12
        w = .2 + i * .01
        ptube(None, up, [(-w, y), (0, y + .035), (w, y + .07)], .027, off=.05, axis='top', into=g, m=4)
        ptube(None, up, [(w, y), (0, y + .035), (-w, y + .07)], .027, off=.045, axis='top', into=g, m=4)
    for s in (-1, 1):
        q = V((0, -.2, .69))
        tube(None, [q, q + V((s * .14, -.06, .06)), q + V((s * .27, -.1, -.03)), q + V((s * .16, -.1, -.05)), q],
             .024, into=g)
        tube(None, [q, q + V((s * .1, -.12, .0)), q + V((s * .17, -.22, -.09))], .022, into=g)
    done("Laces", g, lace)
    if stripe:
        g = Geo()
        for ax in ('+x', '-x'):
            stroke(None, up, [(-.45, .36), (-.2, .42), (.05, .52), (.25, .42), (.42, .4)], [.02, .04, .045, .04, .03],
                   axis=ax, into=g, off=.012)
        done("Stripe", g, stripe)
    G.xf, G.prefix = old, op


def rips(tg, spots, material, seed=1):
    rnd = random.Random(seed)
    g = Geo()
    for x, z, w in spots:
        for i in range(6):
            a = w * rnd.uniform(.5, 1)
            dx = rnd.uniform(-.05, .05)
            zz = z + (i - 2.5) * .045
            stroke(None, tg, [(x + dx - a, zz + .02), (x + dx, zz - .01), (x + dx + a, zz + .02)], [.003, .011, .003],
                   into=g, off=.006, m=3)
    done("DenimWear", g, material)
