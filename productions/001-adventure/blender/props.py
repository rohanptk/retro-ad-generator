"""Procedural props for 001-adventure. Front of every prop faces -Y, base sits on z=0, units ~ 10 cm."""
import bpy, bmesh, math, random
import numpy as np
from math import sin, cos, pi, radians as rad
from mathutils import Vector, noise

# ---------- helpers ----------
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]

_mats = {}
def mat(name, col, rough=.4, metal=0, coat=0, sheen=0, col2=None, scale=6, bump=0, bscale=60,
        dirt=None, wear=None, patch=None, bdist=.02, sss=0, emit=0, scan=False, trans=0):
    """Principled material: col/col2 noise mottling, noise bump, AO dirt in crevices, pointiness wear on edges."""
    if name in _mats: return _mats[name]
    m = _mats[name] = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    i = p.inputs
    i['Base Color'].default_value = srgb(col); i['Roughness'].default_value = rough
    i['Metallic'].default_value = metal; i['Coat Weight'].default_value = coat; i['Coat Roughness'].default_value = .12
    i['Sheen Weight'].default_value = sheen; i['Subsurface Weight'].default_value = sss
    i['Subsurface Radius'].default_value = (.1, .06, .03); i['Transmission Weight'].default_value = trans
    tc = N.new('ShaderNodeTexCoord')
    def tex(s, detail=6):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = detail
        L.new(tc.outputs['Object'], n.inputs['Vector']); return n.outputs['Fac']
    def ramp(src, a, b, ca=(0, 0, 0, 1), cb=(1, 1, 1, 1)):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        e[0].position, e[1].position, e[0].color, e[1].color = a, b, ca, cb
        L.new(src, r.inputs[0]); return r.outputs[0]
    def mix(f, a, b):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'
        s = {(k.identifier): k for k in n.inputs}
        L.new(f, s['Factor_Float'])
        for key, v in (('A_Color', a), ('B_Color', b)):
            if isinstance(v, list): s[key].default_value = v
            else: L.new(v, s[key])
        return next(o for o in n.outputs if o.identifier == 'Result_Color')
    c = None
    if col2: c = ramp(tex(scale), .35, .68, srgb(col), srgb(col2))
    if patch: c = mix(ramp(tex(scale * .8, 10), .57, .60), c or srgb(col), srgb(patch))
    if wear:
        g = N.new('ShaderNodeNewGeometry')
        c = mix(ramp(g.outputs['Pointiness'], .5, .56), c or srgb(col), srgb(wear))
    if dirt:
        ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 4; ao.inputs['Distance'].default_value = .12
        c = mix(ramp(ao.outputs['AO'], .25, .85), srgb(dirt), c or srgb(col))
    if c: L.new(c, i['Base Color'])
    if bump:
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = bdist
        L.new(tex(bscale, 8), b.inputs['Height']); L.new(b.outputs[0], i['Normal'])
        L.new(ramp(tex(scale * 2.3), .2, .8, (rough * .8,) * 3 + (1,), (min(1, rough * 1.25),) * 3 + (1,)), i['Roughness'])
    if emit:
        i['Emission Color'].default_value = srgb(col); i['Emission Strength'].default_value = emit
        i['Base Color'].default_value = (0, 0, 0, 1)
        if scan:
            w = N.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 9
            L.new(tc.outputs['Object'], w.inputs['Vector'])
            a = srgb(col); L.new(ramp(w.outputs['Fac'], 0, .6, [x * .82 for x in a[:3]] + [1], a), i['Emission Color'])
    return m

def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.parent = parent; o.location = loc; return o

def obj(name, bm_or_data, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, seg=4, sub=0, simple=0, smooth=True):
    if isinstance(bm_or_data, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm_or_data, faces=bm_or_data.faces)
        bm_or_data.to_mesh(me); bm_or_data.free()
        if smooth: me.shade_smooth()
    else: me = bm_or_data
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
        b.angle_limit = rad(35); b.harden_normals = True
    if sub or simple:
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub or simple
        s.subdivision_type = 'SIMPLE' if simple else 'CATMULL_CLARK'
    return o

def boxes(items, taper=1):
    """One bmesh from many (centre, size) boxes; taper scales the top face."""
    bm = bmesh.new()
    for c, s in items:
        for v in bmesh.ops.create_cube(bm, size=1)['verts']:
            t = taper if v.co.z > 0 else 1
            v.co = Vector((c[0] + v.co.x * s[0] * t, c[1] + v.co.y * s[1] * t, c[2] + v.co.z * s[2]))
    return bm

def rr(w, h, r, nc=8, ns=16):
    """Rounded-rectangle outline points."""
    out = []
    for k, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        cx, cy = sx * (w / 2 - r), sy * (h / 2 - r)
        arc = [(cx + r * cos(a), cy + r * sin(a)) for a in (pi / 2 * (k + j / nc) for j in range(nc + 1))]
        if out:
            a, b = out[-1], arc[0]
            out += [(a[0] + (b[0] - a[0]) * j / ns, a[1] + (b[1] - a[1]) * j / ns) for j in range(1, ns)]
        out += arc
    a, b = out[-1], out[0]
    return out + [(a[0] + (b[0] - a[0]) * j / ns, a[1] + (b[1] - a[1]) * j / ns) for j in range(1, ns)]

def loft(loops, cap=False, close=True):
    """Quad strips between equal-length point loops."""
    bm = bmesh.new(); L = [[bm.verts.new(p) for p in l] for l in loops]; n = len(L[0])
    for a, b in zip(L, L[1:]):
        for j in range(n if close else n - 1): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if cap: bm.faces.new(L[0])
    if cap is True: bm.faces.new(L[-1])
    return bm

def prism(pts, depth, y=0):
    """Extrude x/z outline towards -Y."""
    return loft([[(x, y, z) for x, z in pts], [(x, y - depth, z) for x, z in pts]], cap=True)

def spline(P, n=24):
    """Catmull-Rom samples through the points."""
    P = [P[0], *P, P[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        out += [tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)) for t in (k / n for k in range(n))]
    return out + [tuple(P[-1])]

def ribbon(name, pts, m, parent, w=.07, t=.03, stitch=None):
    """Flat strap whose width always runs along X, so its face stays towards the camera."""
    C = [Vector(p) for p in spline(pts)]; loops = []; dots = []
    for k, p in enumerate(C):
        d = C[min(k + 1, len(C) - 1)] - C[max(k - 1, 0)]; n = Vector((0, d.z, -d.y)).normalized() * t / 2; x = Vector((w, 0, 0))
        loops.append([p + x + n, p - x + n, p - x - n, p + x - n])
        if stitch and k % 2: dots += [(p + s * x * .78 + q * n * 1.15, (.014, .02, .035)) for s in (-1, 1) for q in (-1, 1)]
    if stitch: obj('stitch', boxes(dots), stitch, parent)
    return obj(name, loft(loops, cap=True), m, parent, bevel=t * .3, seg=2)

def show(root, on):
    for o in [root, *root.children_recursive]: o.hide_render = not on

# ---------- laptop ----------
LID_H, HINGE = 2.3, (0, 1.12, .5)

def laptop():
    root = empty('laptop')
    cream = mat('cream', 'EBDDB8', .36, coat=.35, col2='E2D0A4', scale=1.3, bump=.12, bscale=140, dirt='8A7148', sss=.05)
    tan = mat('tan', 'C9B384', .42, coat=.2, col2='BDA473', scale=2, bump=.12, bscale=140, dirt='6E5836')
    dark = mat('dark', '2B2723', .5, bump=.1, bscale=140)
    key = mat('key', 'F4EAD0', .4, coat=.2, dirt='8C7B58'); key2 = mat('key2', 'B9AC8E', .4, coat=.2, dirt='6E5F42')
    red = mat('redkey', 'E8421F', .32, coat=.5); teal = mat('teal', '159A94', .32, coat=.5); yel = mat('yel', 'F6B021', .32, coat=.5)
    chrome = mat('chrome', 'D8D4CC', .2, 1)
    # base: tan belly, cream deck
    obj('belly', boxes([((0, 0, .17), (3.2, 2.4, .26))]), tan, root, bevel=.09)
    obj('deck', boxes([((0, 0, .38), (3.24, 2.44, .22))]), cream, root, bevel=.085, seg=6)
    obj('feet', boxes([((x, y, .03), (.34, .3, .08)) for x in (-1.25, 1.25) for y in (-.9, .9)]), dark, root, bevel=.02)
    obj('well', boxes([((0, .27, .487), (2.86, 1.16, .02))]), dark, root, bevel=.008)
    keys, mods = [], []
    for r in range(5):
        y = .73 - r * .225
        if r == 4: row = [(.3, 1), (.2, 1), (.2, 1), (1.08, 0), (.2, 1), (.2, 1), (.3, 1)]
        else: row = [(.2 + .07 * r * .7, 1)] + [(.178, 0)] * 11 + [(.2 + .07 * (3 - r) * .7, 1)]
        gap = .024; tot = sum(w for w, _ in row) + gap * (len(row) - 1); x = -tot / 2; f = 2.74 / tot
        for w, kind in row:
            (mods if kind else keys).append(((x + w / 2) * f, y, w * f)); x += w + gap
    esc, ent = mods.pop(0), mods.pop(6)
    kb = lambda L: boxes([((x, y, .55), (w - .012, .195, .12)) for x, y, w in L], .86)
    obj('keys', kb(keys), key, root, bevel=.018, seg=3); obj('mods', kb(mods), key2, root, bevel=.018, seg=3)
    obj('esc', kb([esc]), red, root, bevel=.018); obj('ent', kb([ent]), teal, root, bevel=.018)
    # trackball and buttons
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=.2)
    obj('ball', bm, red, root, (0, -.76, .47))
    ring = [[((r) * cos(a), r * sin(a), z) for a in np.linspace(0, 2 * pi, 64, False)] for r, z in ((.33, 0), (.31, .03), (.24, .03), (.215, -.02))]
    obj('ring', loft(ring), tan, root, (0, -.76, .487))
    obj('btn', boxes([((s * .56, -.76, .5), (.4, .3, .06)) for s in (-1, 1)]), key2, root, bevel=.025)
    # front edge: floppy slot, LEDs, side vents
    obj('slot', boxes([((.85, -1.222, .37), (.95, .02, .075)), ((-.62 - .14 * 0, -1.222, .37), (.36, .02, .05))]), dark, root, bevel=.008)
    obj('eject', boxes([((1.2, -1.235, .3), (.16, .03, .035))]), key2, root, bevel=.008)
    for k, c in enumerate(('38E06A', 'FFB020')):
        obj('led', boxes([((-.7 + .16 * k, -1.236, .37), (.09, .02, .03))]), mat('led' + c, c, emit=2.5), root, bevel=.006)
    obj('vents', boxes([((s * 1.622, -.6 + .13 * k, .37), (.02, .055, .12)) for s in (-1, 1) for k in range(8)]), dark, root)
    # lid: everything hangs off the hinge so it can tilt, and a lattice so it can wilt
    hinge = empty('hinge', root, HINGE); body = []
    A = lambda *a, **k: body.append(obj(*a, **k)) or body[-1]
    loop = lambda w, h, r, y: [(x, y, z + 1.22) for x, z in rr(w, h, r)]
    A('shell', loft([loop(2.9, 1.9, .2, .235), loop(3.12, 2.16, .2, .22), loop(3.22, 2.28, .2, .16), loop(3.24, 2.3, .2, .08), loop(3.24, 2.3, .2, -.02)], cap='back'), tan, hinge)
    A('front', loft([loop(3.24, 2.3, .2, -.03), loop(3.24, 2.3, .2, -.12), loop(3.215, 2.275, .19, -.155), loop(3.16, 2.22, .17, -.175),
                     loop(2.68, 1.76, .13, -.175), loop(2.64, 1.72, .12, -.165), loop(2.54, 1.62, .1, -.08), loop(2.53, 1.61, .1, -.03)]), cream, hinge)
    # bulging CRT-ish picture and a thin glare layer in front
    def crt(y, d):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=32, y_segments=24, size=1)
        for v in bm.verts: v.co = (v.co.x * 1.29, y - d * (1 - v.co.x ** 4) * (1 - v.co.y ** 4), v.co.y * .83 + 1.22)
        return bm
    screen = mat('screen', 'CFEFE2', .3, emit=.85, scan=True)
    A('picture', crt(-.045, .03), screen, hinge)
    g = bpy.data.materials.new('glare'); g.use_nodes = True; N, L = g.node_tree.nodes, g.node_tree.links; N.clear()
    mx, tr, gl, fr, out = (N.new('ShaderNode' + n) for n in ('MixShader', 'BsdfTransparent', 'BsdfGlossy', 'LayerWeight', 'OutputMaterial'))
    fr.inputs[0].default_value = .13; gl.inputs['Roughness'].default_value = .06
    L.new(fr.outputs['Fresnel'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    A('glass', crt(-.115, .03), g, hinge)
    A('stripes1', boxes([((-1.05, -.18, .2), (.5, .014, .03))]), red, hinge); A('stripes2', boxes([((-1.05, -.18, .163), (.5, .014, .03))]), yel, hinge)
    A('stripes3', boxes([((-1.05, -.18, .126), (.5, .014, .03))]), teal, hinge)
    A('grille', boxes([((.85 + .055 * k, -.177, .163), (.026, .01, .1)) for k in range(12)]), dark, hinge)
    A('latch', boxes([((0, -.18, 2.3), (.34, .04, .06))]), key2, hinge, bevel=.012)
    for x in (-1, 1):
        cyl = [[(x + dx, .1 * r * cos(a), .1 * r * sin(a)) for a in np.linspace(0, 2 * pi, 32, False)] for dx, r in ((-.3, .85), (-.28, 1), (.28, 1), (.3, .85))]
        obj('barrel', loft(cyl, cap=True), tan, hinge)
    # screen graphics, picture centre at z=1.22
    G = {k: empty(k, hinge, (0, -.08, 1.22)) for k in ('warn', 'low', 'star')}
    P = lambda grp, pts, m, y=0, dy=.008, b=.0: body.append(obj(grp, prism(pts, dy, y), m, G[grp], bevel=b, smooth=False))
    er, ew, eo, et = mat('er', 'E8160C', emit=1.1), mat('ew', 'FFF8E8', emit=1.1), mat('eo', 'F4631E', emit=1.1), mat('et', '0E7F86', emit=1)
    def tri(s, r, cz):
        pts = []
        for a0 in (90, 210, 330):
            c = (s * cos(rad(a0)), s * sin(rad(a0)) + cz)
            pts += [(c[0] + r * cos(rad(a)), c[1] + r * sin(rad(a))) for a in range(a0 - 60, a0 + 61, 12)]
        return pts
    circ = lambda r, n=64, cx=0, cz=0: [(cx + r * cos(2 * pi * k / n), cz + r * sin(2 * pi * k / n)) for k in range(n)]
    P('warn', tri(.42, .1, .06), er); P('warn', [(-.055, .36), (.055, .36), (.035, .02), (-.035, .02)], ew, -.01); P('warn', circ(.05, 32, 0, -.075), ew, -.01)
    for grp, fill in (('warn', 1), ('low', .06)):
        shift = lambda pts, dx, dz: [(x + dx, z + dz) for x, z in pts]
        dz = -.5 if grp == 'warn' else 0
        P(grp, shift(rr(1.9, .27, .09), 0, dz), er); P(grp, shift(rr(1.82, .19, .06), 0, dz), ew, -.01)
        for k in range(10 if fill == 1 else 1): P(grp, shift(rr(.145, .13, .02, 3, 1), -.8 + .1778 * k, dz), er, -.02)
    P('star', circ(.7), et); P('star', circ(.61), ew, -.01)
    for k in range(4):
        a = k * pi / 2; P('star', [(cos(a + q) * r, sin(a + q) * r) for q, r in ((.06, .5), (.06, .58), (-.06, .58), (-.06, .5))], et, -.02)
    ndl = empty('needle', G['star'], (0, 0, 0)); G['needle'] = ndl
    for s, m in ((1, eo), (-1, et)):
        o = obj('ndl', prism([(-.13, 0), (.13, 0), (0, .5 * s)], .008, -.03), m, ndl, smooth=False); body.append(o)
    o = obj('hub', prism(circ(.05, 24), .008, -.045), ew, ndl, smooth=False); body.append(o)
    # shared lattice
    la = bpy.data.lattices.new('lat'); la.points_u, la.points_v, la.points_w = 2, 2, 9
    lat = bpy.data.objects.new('lat', la); bpy.context.collection.objects.link(lat); lat.parent = hinge
    S = (3.6, .8, 2.8); lat.location = (0, 0, 1.3); lat.scale = S
    for o in body: o.modifiers.new('l', 'LATTICE').object = lat
    top = empty('top', hinge)
    rest = [Vector(p.co) for p in la.points]
    def bend(k, lean=0, twist=0):
        """Wilt: k = forward angle at the lid's top edge (radians), lean/twist sideways."""
        def frame(h):
            y = z = 0; n = 24; ang = lambda s: k * max(0, s / LID_H) ** 3
            if h <= 0: return 0, h, 0
            for j in range(n): s = h * (j + .5) / n; y -= sin(ang(s)) * h / n; z += cos(ang(s)) * h / n
            return y, z, ang(h)
        for p, c in zip(la.points, rest):
            x, yy, h = c.x * S[0], c.y * S[1], c.z * S[2] + 1.3; t = max(0, h / LID_H)
            y, z, a = frame(h)
            y += yy * cos(a); z += yy * sin(a); y -= x * twist * t * t; z += x * lean * t * t * .35; x += lean * t * t * .8
            p.co_deform = (x / S[0], y / S[1], (z - 1.3) / S[2])
        y, z, a = frame(LID_H + .07); top.location = (lean * .8, y, z); top.rotation_euler = (a, -lean * .6, 0)
        la.update_tag(); lat.update_tag()
    def tilt(deg): hinge.rotation_euler.x = -rad(deg)
    def picture(kind, level=.85, col='CFEFE2'):
        for k in ('warn', 'low', 'star'): show(G[k], k == kind)
        p = next(n for n in screen.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Emission Strength'].default_value = level
    bend(0); tilt(12); picture('star')
    root['api'] = 1
    return type('Laptop', (), dict(root=root, hinge=hinge, top=top, bend=staticmethod(bend), tilt=staticmethod(tilt), picture=staticmethod(picture), G=G))

# ---------- fedora ----------
def fedora():
    root = empty('hat')
    felt = mat('felt', '7A4521', .85, sheen=.5, col2='643515', scale=2.5, bump=.45, bscale=70, dirt='2C1508')
    ribbon_m = mat('band', '1F120C', .45, sheen=.4, bump=.3, bscale=90)
    n = 128
    def crown(a, t):
        """t 0..1 goes up the wall, 1..2 goes over the top to the middle."""
        w = min(t, 1); r = 1 - .17 * w ** 1.3; z = 1.02 * w
        if t > 1:
            q = t - 1; r = .83 * cos(q * pi / 2) ** .75 if q < 1 else 0; z = 1.02 + .13 * sin(q * pi / 2)
        x, y = .76 * r * cos(a), .92 * r * sin(a)
        front = max(0, -y / .92)
        z += .10 * front * min(1, w) - .05 * (1 - front) * w            # higher at the front
        top = max(0, min(1, (t - .62) / .5)); top = top * top * (3 - 2 * top)
        z -= .36 * top * math.exp(-(x / .2) ** 2) * math.exp(-((y - .05) / .62) ** 4)   # centre crease
        for s in (-1, 1):                                               # front pinches
            d = math.exp(-((x - s * .42) / .2) ** 2 - ((y + .62) / .3) ** 2) * max(0, min(1, (t - .15) / .6))
            x -= s * .17 * d; y += .10 * d
        return x, y, z
    def brim(a, s):
        x, y = cos(a) * (.76 + .66 * s), sin(a) * (.92 + .62 * s)
        side, front = abs(cos(a)) ** 2.5, max(0, -sin(a)) ** 2
        return x * (1 - .05 * side * s), y, s ** 1.7 * (.20 * side - .24 * front + .05 * max(0, sin(a))) + .015 * sin(3 * a + 1) * s
    A = [2 * pi * k / n for k in range(n)]
    loops = [[brim(a, s) for a in A] for s in np.linspace(1, 0, 14)] + [[crown(a, t) for a in A] for t in np.linspace(.03, 1.985, 60)]
    o = obj('felt', loft(loops, cap=False), felt, root)
    s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .05; s.offset = -1; s.use_even_offset = False
    b = o.modifiers.new('b', 'BEVEL'); b.width = .018; b.segments = 3; b.angle_limit = rad(50)
    def out(p, d): v = Vector((p[0], p[1], 0)).normalized() * d; return p[0] + v.x, p[1] + v.y, p[2]
    band = [[out(crown(a, t), d) for a in A] for t, d in ((.02, 0), (.025, .03), (.05, .036), (.27, .036), (.295, .03), (.3, 0))]
    obj('band', loft(band), ribbon_m, root)
    obj('bow', boxes([((0, 0, 0), (.10, .3, .22)), ((0, .17, 0), (.07, .16, .27)), ((0, -.17, 0), (.07, .16, .27))]), ribbon_m, root, (.77, -.14, .17), (0, rad(-7), rad(-8)), bevel=.03)
    # stitched brim edge
    e = [brim(a, .93) for a in A]
    obj('stitch', boxes([((p[0], p[1], p[2] + .012), (.035, .018, .012)) for p in e]), mat('thread', 'B77B45', .7), root)
    return root

# ---------- satchel ----------
def satchel():
    root = empty('satchel')
    hide = mat('hide', '8E4F22', .48, coat=.15, col2='6E3814', scale=3, bump=.5, bscale=38, dirt='2A1206')
    dk = mat('hide2', '54290F', .45, coat=.2, col2='43200B', scale=4, bump=.4, bscale=50, dirt='1C0B04')
    brass = mat('brass', 'E0A83A', .25, 1, bump=.1, bscale=30); th = mat('thread2', 'E8C48A', .7)
    loop = lambda y, w, h, r: [(x, y, z + .5) for x, z in rr(w, h, r, 8, 6)]
    obj('bag', loft([loop(.24, 1.2, .82, .2), loop(.2, 1.36, .97, .22), loop(0, 1.44, 1.03, .24), loop(-.2, 1.36, .97, .22), loop(-.26, 1.2, .82, .2)], cap=True), hide, root)
    # flap: wraps over the top, hangs down the front with rounded corners
    prof = [(.22, .80), (.2, .95), (.1, 1.045), (-.05, 1.06), (-.2, 1.0), (-.29, .88), (-.315, .7), (-.32, .5), (-.315, .38), (-.31, .30)]
    hw = [.70, .71, .73, .74, .74, .74, .74, .73, .66, .5]
    bm = loft([[(w * u, y, z) for u in np.linspace(-1, 1, 24)] for (y, z), w in zip(prof, hw)], close=False)
    f = obj('flap', bm, hide, root); f.modifiers.new('sb', 'SUBSURF').render_levels = 2
    s = f.modifiers.new('t', 'SOLIDIFY'); s.thickness = .045; s.offset = 0
    obj('stitches', boxes([((x, -.352, .345), (.03, .012, .012)) for x in np.linspace(-.44, .44, 17)] +
                          [((sx * .69, -.347, z), (.012, .012, .03)) for sx in (-1, 1) for z in np.linspace(.46, .84, 8)]), th, root)
    for x in (-.4, .4):
        ribbon('tab', [(x, -.27, .95), (x, -.36, .8), (x, -.372, .5), (x, -.36, .2)], dk, root, .085, .03)
        fr = [[(px + x, y, pz + .36) for px, pz in rr(w, h, .03, 5, 2)] for y, w, h in ((-.38, .25, .2), (-.42, .25, .2), (-.42, .17, .12), (-.38, .17, .12), (-.38, .25, .2))]
        obj('buckle', loft(fr), brass, root, bevel=.008)
        obj('pin', boxes([((x, -.425, .36), (.022, .02, .19))]), brass, root, bevel=.006)
    for x in (-.72, .72):
        t = [[((.09 + .02 * cos(b)) * cos(a) * .4 + x * 1.02, .02 * sin(b), .86 + (.09 + .02 * cos(b)) * sin(a)) for a in np.linspace(0, 2 * pi, 32, False)] for b in np.linspace(0, 2 * pi, 12)]
        obj('dring', loft(t), brass, root)
    return root, dk, th

# ---------- temple ----------
def rock_mesh(sub, scale, amp, seed, freq=1.1, squash=(1, 1, 1), chips=()):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    off = Vector((seed * 7.1, seed * 3.3, seed * 5.7)); rnd = random.Random(seed); n = 38
    planes = []
    for k in range(n):                                                  # Fibonacci directions, jittered; a unit sphere caps the corners
        z = 1 - 2 * (k + .5) / n; q = math.sqrt(1 - z * z); j = lambda: rnd.uniform(-.22, .22)
        planes.append((Vector((q * cos(k * 2.4) + j(), q * sin(k * 2.4) + j(), z + j())).normalized(), rnd.uniform(.90, 1.0)))
    for v in bm.verts:
        d = v.co.normalized()
        crack = abs(noise.fractal(d * freq * 1.1 - off, .9, 2, 5)) + .6 * max(0, noise.noise(d * 1.7 + off) + .08)      # meandering, fading in and out
        cut = -math.log(math.exp(-80 * 1.03) + sum(math.exp(-80 * c / max(.05, d.dot(n))) for n, c in planes if d.dot(n) > 0)) / 80      # soft-min of chisel planes
        h = cut + amp * (.16 * noise.fractal(d * freq * 2 + off, 1, 2, 4) - .32 * max(0, 1 - crack / .02) + .035 * noise.fractal(d * 9 + off, .7, 2, 5))
        for f, a in chips:                                              # each Voronoi cell gets its own random tilt: broken faces with ledges
            p = noise.voronoi(d * f + off)[1][0]; h += a * (d * f + off - p).dot(noise.noise_vector(p * 9.7))
        v.co = Vector(d[i] * h * scale * squash[i] for i in range(3))
    return bm

def boulder(r=1.0):
    m = mat('rock', '91867A', .9, col2='5F554A', scale=.9, bump=.9, bscale=3.5, bdist=.16, wear='CFC4B0', dirt='1E1813', patch='5E6B34')
    return obj('boulder', rock_mesh(7, r, .13, 3, 1.5, chips=((2.3, .12), (6, .045))), m)

def pedestal():
    root = empty('pedestal')
    st = mat('stone', 'A89F88', .85, col2='827A63', scale=2.4, bump=.9, bscale=11, dirt='38402A')
    moss = mat('moss', '4F7A2A', .95, sheen=.4, col2='35591C', scale=9, bump=1, bscale=40)
    slab = lambda w, z, h, b: obj('slab', boxes([((0, 0, z + h / 2), (w, w * .86, h))]), st, root, bevel=b, seg=3)
    slab(2.7, 0, .28, .05); slab(2.4, .28, .16, .05); slab(1.95, .44, .95, .04); slab(2.3, 1.39, .14, .04); slab(2.62, 1.53, .26, .06)
    # carved sun-and-step frieze, own design
    y = -1.95 * .43
    step = [(-.3, -.3), (.3, -.3), (.3, -.1), (.18, -.1), (.18, .06), (.07, .06), (.07, .2), (-.07, .2), (-.07, .06), (-.18, .06), (-.18, -.1), (-.3, -.1)]
    for x in (-.62, .62): obj('step', prism(step, .07), st, root, (x, y + .02, .9), bevel=.02, seg=2)
    disc = lambda r: [(r * cos(a), r * sin(a)) for a in np.linspace(0, 2 * pi, 40, False)]
    obj('sun', prism(disc(.2), .09), st, root, (0, y + .02, .9), bevel=.03)
    for k in range(10): obj('ray', prism([(-.035, .25), (.035, .25), (0, .36)], .06), st, root, (0, y + .02, .9), (0, k * pi / 5, 0), bevel=.01, seg=2)
    obj('dents', boxes([((x, -2.62 * .43 - .005, 1.66), (.12, .05, .12)) for x in np.linspace(-1.1, 1.1, 9)]), st, root, bevel=.02, seg=2)
    random.seed(4)
    for k in range(26):
        z, w = random.choice(((.28, 2.68), (1.79, 2.6), (.44, 2.35))); a = random.uniform(-1, 1)
        if z == 1.79 and abs(a) < .55: continue
        bm = rock_mesh(3, random.uniform(.05, .13), .5, k + 9, 2, (1.5, 1, .4))
        obj('moss', bm, moss, root, (a * w / 2, -w * .43 + random.uniform(0, .05), z))
    return root, 1.79

def idol():
    """Original grinning moon-cat totem with a sun-ray crest."""
    root = empty('idol')
    gold = mat('gold', 'F7B52B', .24, 1, col2='E89A1C', scale=5, bump=.10, bscale=18, dirt='6B2E05')
    pit = mat('pit', '2A0E03', .6); gem = mat('gem', '08A69C', .08, coat=1, emit=0); ruby = mat('ruby', 'D3122A', .08, coat=1)
    bm = bmesh.new()
    def ball(c, s, tip=0):
        for v in bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1)['verts']: v.co = Vector(c[i] + v.co[i] * s[i] for i in range(3))
    def cyl(z0, z1, r0, r1):
        for v in bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=r0, radius2=r1, depth=z1 - z0)['verts']: v.co.z += (z0 + z1) / 2
    cyl(0, .16, .86, .86); cyl(.16, .28, .74, .7)
    ball((0, 0, .85), (.66, .56, .72)); H = ((0, -.02, 1.78), (.88, .6, .6)); ball(*H)
    for s in (-1, 1):
        ball((s * .36, -.42, .34), (.27, .3, .17)); ball((s * .62, -.12, 1.0), (.2, .26, .36)); ball((s * .47, -.42, .82), (.2, .2, .17)); 
        for v in bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=.3, radius2=.05, depth=.55)['verts']:
            v.co = Vector((v.co.x * .95, v.co.y * .55, v.co.z)); c, q = cos(s * .42), sin(s * .42); v.co.x, v.co.z = v.co.x * c + v.co.z * q, -v.co.x * q + v.co.z * c
            v.co += Vector((s * .6, .02, 2.32))
        for j in range(3): ball((s * .36 + (j - 1) * .14, -.68, .3), (.07, .08, .1))
    o = obj('idol', bm, gold, root)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .022; r.use_smooth_shade = True
    s = o.modifiers.new('sm', 'SMOOTH'); s.iterations = 6; s.factor = .5
    def face(x, z, lift=0, e=H):
        (cx, cy, cz), (a, b, c) = e; t = 1 - ((x - cx) / a) ** 2 - ((z - cz) / c) ** 2
        return (x, cy - b * math.sqrt(max(.02, t)) - lift, z)
    def tube(pts, r, m=gold):
        cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts): p.co = (*q, 1)
        sp.use_smooth = True; return obj('tube', cu, m, root)
    X = np.linspace(-.54, .54, 40); up = lambda x: 1.60 + .16 * (x / .6) ** 2; lo = lambda x: 1.36 + .40 * (x / .6) ** 2
    obj('mouth', loft([[face(x, up(x), .012) for x in X], [face(x, (up(x) + lo(x)) / 2, .012) for x in X], [face(x, lo(x), .012) for x in X]], close=False), pit, root)
    tube([face(x, up(x), .02) for x in X] , .035); tube([face(x, lo(x), .02) for x in X], .035)
    for x in np.linspace(-.42, .42, 7):
        z0, z1 = lo(x) + .03, up(x) - .02; p = face(x, (z0 + z1) / 2, .0)
        obj('tooth', boxes([((0, 0, 0), (.108, .1, max(.05, z1 - z0)))]), gold, root, p, (0, 0, x * .75), bevel=.028)
    for s in (-1, 1):
        c = Vector(face(s * .36, 1.93)); ez = [(cos(a), sin(a)) for a in np.linspace(0, 2 * pi, 40)]
        for rr_, th in ((.215, .034), (.145, .02)): tube([face(c.x + rr_ * a, c.z + rr_ * b, .02) for a, b in ez], th)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.12); obj('eye', bm, gem, root, c + Vector((0, .03, 0)))
        for j in range(2): tube([face(s * (.62 + .03 * j) + s * .16 * t, 1.70 - .09 * j - .03 * t, .01) for t in np.linspace(0, 1, 8)], .014)   # whiskers
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=.07); obj('nose', bm, gold, root, face(0, 1.74, 0))
    e = ((0, 0, .85), (.66, .56, .72)); c = face(0, .86, 0, e)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.15); obj('gem', bm, ruby, root, c, smooth=False)
    tube([(.2 * cos(a), c[1] - .01, .86 + .2 * sin(a)) for a in np.linspace(0, 2 * pi, 40)], .035)
    for k in range(-3, 4):                                             # sun-ray crest
        L = .5 - .05 * abs(k); obj('crest', prism([(-.085, 0), (.085, 0), (.06, L * .7), (0, L), (-.06, L * .7)], .12), gold, root, (0, .1, 2.16), (0, k * .3, 0), bevel=.025).delta_location = (.33 * sin(k * .3), 0, .22 * cos(k * .3) - .1)
    return root

# ---------- small things ----------
def drop():
    a = np.linspace(0, 2 * pi, 40, False)
    prof = [(max(.003, .15 * sin(q)), .15 - .15 * cos(q)) for q in np.linspace(0, 1.95, 16)] + [(.139 * (1 - t) ** 1.25 + .003, .205 + .27 * t) for t in np.linspace(.08, 1, 14)]
    return obj('drop', loft([[(r * cos(q), r * sin(q), z) for q in a] for r, z in prof], cap=True),
               mat('sweat', '2FA8F5', .05, coat=1, emit=0, sss=.0, trans=.25))

def pebble(k):
    """Sharp stone chip: hull of a few random points."""
    rnd = random.Random(k); bm = bmesh.new()
    for _ in range(12): v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); bm.verts.new((v.x * 1.25, v.y, v.z * .7))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    return obj('pebble', bm, mat('chip', 'A0947F', .9, col2='5A5046', scale=2, bump=.8, bscale=6), bevel=.05, seg=1, smooth=False)

# ---------- map ----------
MAP_W, MAP_H = 5.2, 3.3
ROUTE = [(-1.72, -.95), (-1.2, -.35), (-.55, -.62), (-.1, .1), (.45, .55), (.85, .0), (1.3, .5)]

def map_image():
    """Paint an antique chart: coast hatching, graticule, hills, burnt edges."""
    W, H = 1800, 1240; rng = np.random.default_rng(11)
    def fbm(cells, octs):
        out = np.zeros((H, W)); amp = 1
        for o in range(octs):
            n = cells * 2 ** o; g = rng.random((n + 2, n + 2)); y, x = np.mgrid[0:H, 0:W] / W * n; yi, xi = y.astype(int), x.astype(int)
            fy, fx = y - yi, x - xi; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
            out += amp * ((g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx) * (1 - fy) + (g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx) * fy); amp *= .5
        return out / (2 - .5 ** (octs - 1))
    land, stain, fine = fbm(4, 7), fbm(6, 6), fbm(120, 3)
    Y, X = np.mgrid[0:H, 0:W]
    paper = np.array([.93, .80, .54]) * (1 - .30 * np.clip(stain - .42, 0, 1)[..., None] * 2) * (.95 + .1 * fine[..., None])
    sea = land < .5; d = .5 - land
    img = np.where(sea[..., None], paper * np.array([.80, .97, 1.28]), paper * np.array([1.02, .86, .62]))
    ink = np.zeros((H, W)); gy, gx = np.gradient(land); g = np.hypot(gx, gy) + 1e-6
    ink = np.maximum(ink, np.clip(3.0 - np.abs(land - .5) / g, 0, 1))
    for off, s in ((.022, .5), (.05, .3)): ink = np.maximum(ink, s * np.clip(1.8 - np.abs(d - off) / g, 0, 1))
    for p in range(150, W, 250): ink = np.maximum(ink, .28 * (np.abs(X - p) < 1.5))
    for p in range(120, H, 250): ink = np.maximum(ink, .28 * (np.abs(Y - p) < 1.5))
    b = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y))
    ink = np.maximum(ink, .8 * (np.abs(b - 58) < 5) + .8 * (np.abs(b - 78) < 1.8))
    def line(x0, y0, x1, y1, w=3):
        t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        return np.clip(w - np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)), 0, 1)
    placed = []
    for _ in range(900):                                                # hills
        x, y = int(rng.integers(150, W - 150)), int(rng.integers(150, H - 150))
        if land[y, x] > .54 and all(math.hypot(x - a, y - c) > 85 for a, c in placed) and len(placed) < 26:
            placed.append((x, y)); sl = np.s_[y - 60:y + 60, x - 60:x + 60]
            sx, sy = X, Y
            X, Y = sx[sl], sy[sl]; m = np.maximum(line(x - 32, y - 18, x, y + 26), line(x, y + 26, x + 32, y - 18))
            m = np.maximum(m, .7 * line(x + 6, y + 10, x + 17, y - 16, 2.5)); X, Y = sx, sy
            ink[sl] = np.maximum(ink[sl], m)
    cx, cy = 1480, 270; r, th = np.hypot(X - cx, Y - cy), np.arctan2(Y - cy, X - cx)         # compass rose
    star = r < 150 * (.22 + .78 * np.maximum(np.abs(np.cos(th)), np.abs(np.sin(th))) ** 14); half = np.sin(4 * th) > 0
    img[star] = np.array([.93, .84, .62]); ink = np.where(star, np.where(half, .92, .05), ink)
    ink = np.maximum(ink, .8 * (np.abs(r - 112) < 2.5) * ~star)
    img = img * (1 - ink[..., None] * .85) + np.array([.25, .11, .04]) * ink[..., None] * .85
    burn = np.clip(1 - (b - 30 * (fbm(14, 5) - .3)) / 46, 0, 1)[..., None]; img = img * (1 - .72 * burn)
    im = bpy.data.images.new('map', W, H); buf = np.ones((H, W, 4), np.float32); buf[..., :3] = np.clip(img, 0, 1)
    im.pixels.foreach_set(buf.ravel()); im.update(); im.pack(); return im

def treasure_map():
    root = empty('map'); NX, NY = 200, 48
    m = mat('paper', 'E9CB8A', .75, bump=.35, bscale=24, sheen=.1)
    N, L = m.node_tree.nodes, m.node_tree.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    t = N.new('ShaderNodeTexImage'); t.image = map_image(); L.new(t.outputs[0], p.inputs['Base Color'])
    uv = [(i / NX, j / NY) for j in range(NY + 1) for i in range(NX + 1)]
    rnd = [.035 * noise.noise(Vector((u * 14, v * 11, 2))) for u, v in uv]
    faces = [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)]
    me = bpy.data.meshes.new('map'); me.from_pydata([(u, v, 0) for u, v in uv], [], faces); me.shade_smooth()
    l = me.uv_layers.new(); l.data.foreach_set('uv', [c for f in faces for k in f for c in uv[k]])
    o = obj('sheet', me, m, root); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .018
    def height(x, y): return .05 * sin(x * 1.7 + .5) + .025 * sin(y * 2.3 + x)
    def unroll(w):
        """w = half-width lying flat; the rest is rolled up at both ends."""
        out = []
        for (u, v), e in zip(uv, rnd):
            x, y = (u - .5) * MAP_W, (v - .5) * MAP_H; s = abs(x) - w; edge = min(1, max(0, (abs(v - .5) - .44) / .06)); y += e * edge * 2
            if s <= 0: q = (x, y, height(x, y))
            else:
                R0 = .17; a = s / R0; R = R0 * (1 - .012 * a)
                q = (math.copysign(w + R * sin(a), x), y, height(math.copysign(w, x), y) + R0 - R * cos(a))
            out += q
        me.vertices.foreach_set('co', out); me.update()
    red = mat('ink', 'D8160E', .35, coat=.4)
    cu = bpy.data.curves.new('route', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .04; cu.bevel_resolution = 5; cu.use_fill_caps = True
    pts = spline(ROUTE, 30)
    seg = [0]
    for a, b in zip(pts, pts[1:]): seg.append(seg[-1] + math.dist(a, b))
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); obj('route', cu, red, root)
    def at(t):
        s = t * seg[-1]; k = next((i for i in range(1, len(seg)) if seg[i] >= s), len(seg) - 1); q = (s - seg[k - 1]) / (seg[k] - seg[k - 1])
        x, y = (pts[k - 1][i] + (pts[k][i] - pts[k - 1][i]) * q for i in (0, 1)); return Vector((x, y, height(x, y)))
    def grow(t):
        for k, p in enumerate(sp.points): v = at(min(t, k / (len(pts) - 1))); p.co = (v.x, v.y, v.z + .02, 1);
        cu.update_tag()
    cross = empty('cross', root, at(1) + Vector((0, 0, .035)))
    for s in (-1, 1): obj('x', boxes([((0, 0, 0), (.62, .13, .05))]), red, cross, rot=(0, 0, s * pi / 4), bevel=.022)
    start = obj('start', loft([[(r * cos(a), r * sin(a), z) for a in np.linspace(0, 2 * pi, 32, False)] for r, z in ((.13, 0), (.13, .04), (.1, .06))], cap=True), red, root, at(0))
    return type('Map', (), dict(root=root, unroll=staticmethod(unroll), grow=staticmethod(grow), at=staticmethod(at), cross=cross, start=start))
