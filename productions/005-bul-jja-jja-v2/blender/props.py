"""The noodle creature, its pot and burner, 3D letters and small effects. Front of everything faces -Y, units ~ 10 cm.
Strands are curves whose points are worked out again every frame, so the dry block can unravel into the creature."""
import bpy, bmesh, random, os, sys
from math import sin, cos, pi, radians as rad, hypot
from mathutils import Vector, Matrix
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); sys.path.insert(0, os.path.join(ROOT, 'kit'))
import b3d as B
from b3d import show, mat, obj, empty, loft, prism, lerp, clamp, smooth, srgb
TOMATO, LEMON, GREEN, CREAM, WATER = 'E0301E', 'FFCB1F', '2F9155', 'FFF3D6', '1F86E8'

def mixc(a, b, t): a, b = srgb(a), srgb(b); return [lerp(p, q, t) for p, q in zip(a, b)]
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
def ball(name, m, parent, loc=(0, 0, 0), s=(1, 1, 1), seg=40, cut=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    if cut is not None: bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut], context='VERTS')
    o = obj(name, bm, m, parent, loc); o.scale = s; return o
def turned(name, prof, m, parent=None, n=72): return obj(name, loft([[(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n)] for r, z in prof]), m, parent)

class Strands:
    """One object holding many tubes. set() takes a list of point lists; radii are optional, 0-1 along each tube."""
    def __init__(s, name, n, k, r, m, parent=None):
        c = s.c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
        for _ in range(n): sp = c.splines.new('POLY'); sp.points.add(k - 1); sp.use_smooth = True
        c.materials.append(m); s.o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(s.o); s.o.parent = parent
    def set(s, P, R=None):
        for sp, p in zip(s.c.splines, P): sp.points.foreach_set('co', [v for q in p for v in (*q, 1)])
        if R:
            for sp, r in zip(s.c.splines, R): sp.points.foreach_set('radius', r)
        s.c.update_tag()

def tube(name, pts, r, m, parent, radii=None): t = Strands(name, 1, len(pts), r, m, parent); t.set([pts], [radii] if radii else None); return t.o

def horn(parent, side, name='horn'):
    """A chilli used as a horn: red, tapering, green collar. The same shape grows on the letter and on the creature."""
    root = empty(name, parent); n = 22; P = [(side * (.10 * sin(k / (n - 1) * 2.6)), 0, k / (n - 1)) for k in range(n)]
    R = [max(.02, (1 - (k / (n - 1)) ** 2.2) ** .8) for k in range(n)]
    tube(name + 'red', P, .19, mat('chilli', 'E8200F', .16, coat=1), root, R); ball(name + 'cap', mat('cap', '2E8B3E', .35, coat=.4), root, (0, 0, .02), (.235, .235, .09)); return root

class Creature:
    N, K = 64, 84
    def __init__(s, parent=None):
        rnd = random.Random(11); s.root = empty('creature', parent); s.body = empty('body', s.root)
        s.m = mat('noodle', 'F2B83C', .22, coat=1); s.coreM = mat('core', 'A8741E', .6); s.st = Strands('strands', s.N, s.K, .07, s.m, s.body); s.block, s.wild, s.lag = [], [], []
        for i in range(s.N):
            lay, row = i % 4, i // 4; y = -.45 + .3 * lay; z = .09 + row * .121; edge = 1.16 - .16 * (abs(row - 7.5) / 7.5) ** 4 - .05 * (lay in (0, 3)); a = rnd.uniform(0, 6)
            s.block.append([(lerp(-edge, edge, k / (s.K - 1)), y + .05 * cos(k * .75 + a) - (.05 if lay == 0 else 0) * cos(pi * (k / (s.K - 1) - .5)), z + .062 * sin(k * .75 + a)) for k in range(s.K)])
            n = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1.1))).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); d = rnd.uniform(-.55, .55); q = (1 - d * d) ** .5; h = rnd.uniform(.97, 1.09); w = []
            for k in range(s.K):
                t = 2 * pi * k / (s.K - 1) * 1.02 + rnd.random() * 0; p = n * d + (u * cos(t) + v * sin(t)) * q; f = h + .035 * sin(5 * t + i); w.append(s.pear(p * f))
            s.wild.append(w); s.lag.append(rnd.random())
        s.core = ball('core', s.coreM, s.body); s.top = Strands('top', 9, 26, .075, s.m, s.body); s.arm = Strands('arms', 10, 34, .07, s.m, s.body); s.tops = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()) for _ in range(9)]
        white, black = mat('eyewhite', 'FFFDF4', .08, coat=1), mat('pupil', '0B0706', .06, coat=1); s.eyes = []
        for d in (-1, 1):
            e = empty('eye', s.body); ball('white', white, e); p = empty('look', e); ball('iris', mat('iris', 'F0451B', .12, coat=1), p, (0, -.80, 0), (.50, .25, .50)); ball('pupil', black, p, (0, -.90, 0), (.34, .16, .34)); ball('glint', mat('glint', 'FFFFFF', .1, emit=1.5), p, (-.16, -1.0, .18), (.11, .05, .11))
            s.lash = getattr(s, 'lash', []) + [tube('lash', [(.78 * sin(a), -1.13 * cos(a) ** .5, -.10 - .30 * cos(a * 1.5)) for a in [-1 + j / 12 for j in range(25)]], .075, black, e)]; s.eyes.append((e, p, ball('lid', s.m, e, s=(1.09,) * 3, cut=0)))
        s.mouth = empty('mouth', s.body); arc = [(cos(a) * .5, sin(a) * .62) for a in [pi + pi * k / 24 for k in range(25)]]
        obj('gape', prism(arc, .16), mat('gape', '5C0B08', .3), s.mouth, bevel=.03); ball('tongue', mat('tongue', 'FF5A48', .25, coat=.6), s.mouth, (0, -.17, -.42), (.25, .05, .14))
        for d in (-1, 1): obj('fang', prism([(d * .30 - .09, .0), (d * .30 + .09, .0), (d * .30, -.21)], .08, -.14), mat('fang', 'FFF8E6', .15, coat=1), s.mouth, bevel=.015)
        s.horns = [horn(s.body, d) for d in (-1, 1)]
        s.bubble = ball('bubble', mat('bubble', 'BFE6FF', .05, coat=1), s.body)
        l = bpy.data.lights.new('glow', 'POINT'); l.color = (1, .22, .04); l.shadow_soft_size = .4; s.glow = bpy.data.objects.new('glow', l); bpy.context.collection.objects.link(s.glow); s.glow.parent = s.body
    @staticmethod
    def pear(p): k = 1.24 - .20 * p.z; return Vector((p.x * k, p.y * k * .92, 1.36 + p.z * 1.22))
    def pose(s, f, m=0, lids=(0, 0), look=(0, 0), mouth=0, horns=0, heat=0, hands=None, arms=None, bubble=0, squash=0, lean=0, turn=0, wob=0):
        """m: 0 dry block, 1 creature. lids: 0 shut to 1 open. hands: two points in body space. heat: 0-1 ember glow of the core, seen between the strands."""
        P = []
        for i in range(s.N):
            t = smooth(clamp((m * 1.5 - s.lag[i] * .5))); go = sin(pi * t); row = []
            a = go * (2.4 if i % 2 else -2.4); ca, sa = cos(a), sin(a)
            for k in range(s.K):
                p, q = s.block[i][k], s.wild[i][k]; x, y, z = (lerp(p[j], q[j], t) for j in range(3)); e = 1 + .42 * go
                z += .35 * go * sin(k * .15 + i) + wob * .05 * sin(f * .9 + i + k * .12) * t; row.append(((x * ca - y * sa) * e, (x * sa + y * ca) * e, z))
            P.append(row)
        s.st.set(P); s.st.c.bevel_depth = lerp(.066, .092, m); sm = smooth(clamp(m))
        i = bsdf(s.m); i['Base Color'].default_value = mixc('F2B83C', '35150C', sm); bsdf(s.coreM)['Base Color'].default_value = mixc('A8741E', '120605', sm)
        s.core.location = (0, 0, lerp(.99, 1.36, sm)); s.core.scale = (lerp(1.05, 1.12, sm), lerp(.42, 1.0, sm), lerp(.86, 1.2, sm))
        T = []
        for j, (a, b, c) in enumerate(s.tops):
            h = (.28 + .35 * c) * sm; r = []
            for k in range(26): u = k / 25; sw = .16 * u * u * sin(f * .35 + j); cu = max(0, u - .55) * 9; r.append((a * (.18 + .75 * u) * sm + sw + .16 * sin(cu) * sm, b * .3 * u - .1, 2.35 * sm + (1 - sm) * 1.6 + h * 1.5 * sin(u * 2.2) + .10 * (cos(cu) - 1) * sm))
            T.append(r)
        s.top.set(T); arms = sm if arms is None else arms; hands = hands or [(-1.75, -.7, .95), (1.75, -.7, .95)]; A = []
        for d, h in zip((-1, 1), hands):
            sh = Vector((d * lerp(.95, 1.05, sm), -.25, lerp(1.0, 1.35, sm))); h = sh.lerp(Vector(h), max(.001, arms)); el = (sh + h) / 2 + Vector((d * .45, -.1, -.35)) * arms
            for j in range(5):
                r = []
                for k in range(34):
                    u = min(1, k / 25); c = sh * (1 - u) ** 2 + el * 2 * u * (1 - u) + h * u * u; tw = u * 7 + j * 2 * pi / 5; rr = .095 * (1 + .25 * sin(u * pi)) * max(.05, arms); cu = max(0, k - 25) / 8
                    fin = Vector((d * .20 * sin(cu * 3.6 + j * .5), -.08 * cu * (j - 2), (j - 2) * .11 * cu + .18 * (1 - cos(cu * 3)))) * arms
                    r.append(tuple(c + Vector((cos(tw) * rr, sin(tw) * rr, sin(tw + 1.2) * rr * .7)) + fin))
                A.append(r)
        s.arm.set(A); s.arm.o.hide_render = arms < .03; s.top.o.hide_render = sm < .03
        for n, (d, (e, p, lid)) in enumerate(zip((-1, 1), s.eyes)):
            r = lerp(.31, .47, sm); e.location = (d * lerp(.43, .49, sm), lerp(-.60, -1.02, sm), lerp(1.25, 1.80, sm)); e.scale = (r, r * .62, r * 1.08); p.rotation_euler = (rad(-look[1] * 32), 0, rad(look[0] * 32)); lid.rotation_euler = (rad(lerp(96, -38, lids[n])), 0, 0); s.lash[n].hide_render = lids[n] > .3
        s.mouth.location = (0, lerp(-.60, -1.42, sm), lerp(.78, 1.30, sm)); w = lerp(.55, 1.05, sm); s.mouth.scale = (w * (1 - .15 * (mouth > .8)), 1, max(.05, mouth) * w); s.mouth.hide_render = mouth < .03; B.show(s.mouth, mouth >= .03)
        for d, h in zip((-1, 1), s.horns): h.location = (d * lerp(.62, .66, sm), -.1, lerp(1.86, 2.34, sm)); h.rotation_euler = (0, rad(d * lerp(8, 16, sm)), 0); k = max(.001, horns) * lerp(.72, 1.05, sm); h.scale = (k * 1.15, k * 1.15, k); B.show(h, horns > .01)
        cb = bsdf(s.coreM); cb['Emission Color'].default_value = srgb('FF4A10'); cb['Emission Strength'].default_value = 2.2 * heat * sm; s.glow.location = (0, -1.75, .85); s.glow.data.energy = 90 * heat * sm
        s.bubble.location = (.34 + .30 * bubble, -.80 - .2 * bubble, .80 + .10 * bubble); s.bubble.scale = (max(.001, .40 * bubble),) * 3; s.bubble.hide_render = bubble < .02
        B.squash(s.body, squash); s.body.rotation_euler = (0, rad(lean), rad(turn))

class Pot:
    """Yellow tin pot with a printed band of waves and chillies."""
    def __init__(s, parent=None):
        s.root = empty('pot', parent); tin = mat('tin', 'F5B81C', .24, metal=.35, coat=.7); turned('tinpot', [(.01, 0), (1.42, 0), (1.55, .1), (1.72, 1.42), (1.80, 1.46), (1.80, 1.53), (1.70, 1.54), (1.63, 1.42), (1.45, .16), (.01, .14)], tin, s.root)
        R = lambda z: 1.55 + .17 * (z - .1) / 1.32; turned('band', [(R(.38) + .012, .38), (R(1.12) + .012, 1.12)], mat('band', TOMATO, .3, coat=.8), s.root)
        cream, red = mat('print', CREAM, .3, coat=.5), mat('printlemon', LEMON, .3, coat=.5)
        for z in (.38, 1.12): tube('line', [((R(z) + .02) * cos(a), (R(z) + .02) * sin(a), z) for a in [2 * pi * k / 90 for k in range(91)]], .03, cream, s.root)
        tube('wave', [((R(.52) + .025) * cos(a), (R(.52) + .025) * sin(a), .53 + .05 * sin(a * 26)) for a in [2 * pi * k / 400 for k in range(401)]], .024, cream, s.root)
        for k in range(12):
            a0 = 2 * pi * k / 12 - pi / 2; P = []
            for j in range(14): u = j / 13; z = .80 + .17 * (u - .5) + .07 * sin(u * pi); a = a0 + (u - .5) * .26; P.append(((R(z) + .02) * cos(a), (R(z) + .02) * sin(a), z))
            tube('printchilli', P, .062, red, s.root, [max(.12, (1 - (j / 13) ** 2) ** .6) for j in range(14)])
        for d in (-1, 1): tube('handle', B.spline([(d * 1.66, -.42, 1.12), (d * 2.08, -.34, 1.20), (d * 2.2, 0, 1.22), (d * 2.08, .34, 1.20), (d * 1.66, .42, 1.12)], 10), .085, mat('handle', 'B3201A', .3, coat=.6), s.root)

class Burner:
    """Portable gas burner, the table-top kind."""
    def __init__(s, parent=None):
        s.root = empty('burner', parent); obj('case', B.boxes([((0, 0, .25), (4.3, 3.1, .46))]), mat('case', GREEN, .3, coat=.7), s.root, bevel=.14, seg=6); obj('panel', B.boxes([((0, -1.56, .26), (3.7, .05, .27))]), mat('panel', CREAM, .4), s.root, bevel=.02)
        k = obj('knob', prism([(.20 * cos(a), .20 * sin(a)) for a in [2 * pi * j / 40 for j in range(40)]], .16), mat('knob', TOMATO, .25, coat=.8), s.root, (1.35, -1.58, .26), bevel=.03); s.knob = k; obj('mark', B.boxes([((0, -.17, .09), (.045, .04, .15))]), mat('markc', CREAM, .4), k)
        for j in range(3): obj('stripe', B.boxes([((-1.45 + j * .3, -1.6, .26), (.16, .03, .13))]), mat('stripe', [LEMON, TOMATO, WATER][j] if False else LEMON, .3), s.root, bevel=.01)
        iron = mat('iron', '241C1A', .45)
        for k in range(6): a = k * pi / 3; obj('grate', B.boxes([((1.1, 0, 0), (1.3, .09, .16))]), iron, s.root, (0, 0, .54), (0, 0, a), bevel=.02)
        s.fire = [tube('jet', [(0, 0, z / 6 * .34) for z in range(7)], .10, mat('jet', '2C7DFF', .3, emit=2.2), s.root, [.7, 1, .9, .7, .45, .2, .02]) for _ in range(20)]
    def flame(s, f, k):
        for j, o in enumerate(s.fire): a = 2 * pi * j / 20; o.location = (1.62 * cos(a), 1.35 * sin(a), .5); o.scale = (1, 1, max(.001, k * (1 + .3 * sin(f * 1.7 + j * 2)))); o.hide_render = k < .02

FONT = None
def letters(text, size, m, parent=None, depth=.17):
    """Fat 3D lettering, centred on its own middle, facing the camera."""
    global FONT; FONT = FONT or bpy.data.fonts.load(os.path.join(ROOT, 'kit/fonts/BlackHanSans-Regular.ttf'))
    c = bpy.data.curves.new(text, 'FONT'); c.body = text; c.font = FONT; c.size = size; c.extrude = depth * size / 2; c.bevel_depth = .02 * size; c.offset = -.018 * size; c.bevel_resolution = 4; c.materials.append(m); o = bpy.data.objects.new(text, c); bpy.context.collection.objects.link(o); o.rotation_euler = (rad(90), 0, 0)
    bpy.context.view_layer.update(); x = [v[0] for v in o.bound_box]; y = [v[1] for v in o.bound_box]; root = empty('L' + text, parent); o.parent = root; o.location = (-(min(x) + max(x)) / 2, 0, -(min(y) + max(y)) / 2); root['w'], root['h'] = max(x) - min(x), max(y) - min(y); return root

def word(m, ch, h=1.9, parent=None, deep=1):
    """물 (water), 불 (fire: the same but for two uprights on top) or 짜. Drawn here because the font's gaps are too thin to read in 3D."""
    k = h / 2.0; R = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    top = [(-.72, .22), (.72, .22), (.72, 1.42), (.36, 1.42), (.36, 1.0), (-.36, 1.0), (-.36, 1.42), (-.72, 1.42)] if ch == '불' else R(-.72, .22, .72, 1.0)
    P = [top, R(-.36, .46, .36, .76), [(-1, .10), (1, .10), (1, -.13), (.13, -.13), (.13, -.30), (-.13, -.30), (-.13, -.13), (-1, -.13)],
         [(-.74, -.36), (.74, -.36), (.74, -.80), (-.40, -.80), (-.40, -.90), (.78, -.90), (.78, -1.10), (-.74, -1.10), (-.74, -.63), (.40, -.63), (.40, -.54), (-.74, -.54)]]
    if ch == '짜':
        P = [[(.50, 1.1), (.77, 1.1), (.77, .22), (1.06, .22), (1.06, -.06), (.77, -.06), (.77, -1.1), (.50, -1.1)]]
        for q in (-.75, -.03): P.append([(q - .32, .92), (q + .32, .92), (q + .32, .64), (q + .12, .64), (q + .12, .30), (q + .40, -.80), (q + .15, -.80), (q, -.12), (q - .15, -.80), (q - .40, -.80), (q - .12, .30), (q - .12, .64), (q - .32, .64)])
    c = bpy.data.curves.new('word', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = .17 * h * deep; c.bevel_depth = .02 * h; c.bevel_resolution = 4; c.offset = -.012 * h
    for q in P:
        sp = c.splines.new('POLY'); sp.points.add(len(q) - 1); sp.use_cyclic_u = True
        for v, (x, z) in zip(sp.points, q): v.co = (x * k, z * k, 0, 1)
    c.materials.append(m); o = bpy.data.objects.new('word', c); bpy.context.collection.objects.link(o); o.rotation_euler = (rad(90), 0, 0); root = empty('W', parent); o.parent = root; return root

class WaterWord:
    """The word for water. Two chilli horns on its first letter's sides turn it into the word for fire."""
    def __init__(s, size=1.9, parent=None):
        s.m = mat('waterword', WATER, .1, coat=1); s.root = word(s.m, '물', size, parent); s.k = k = size / 2; s.horns = []
        for d in (-1, 1):
            e = empty('wordhorn', s.root, (d * .54 * k, 0, .93 * k)); n = 20; tube('wh', [(0, 0, j / (n - 1)) for j in range(n)], .2 * k, mat('chilli', 'E8200F', .16, coat=1), e, [max(.02, (1 - (j / (n - 1)) ** 4) ** .7) for j in range(n)]); s.horns.append(e)
        rope = mat('rope', 'E9D3A0', .7); s.ropes = [tube('rope', [(d * .54 * k, .15, .9 * k + j * .5) for j in range(14)], .035, rope, s.root) for d in (-1, 1)]
    def pose(s, fire=0, horns=0, ropes=True):
        bsdf(s.m)['Base Color'].default_value = mixc(WATER, 'D61E0A', fire)
        for o in s.horns: o.scale = (1, 1, max(.001, horns) * .62 * s.k); show(o, horns > .01)
        for o in s.ropes: o.hide_render = not ropes

def drop(parent=None, r=.2, m=None):
    n = 24; P = []
    for k in range(n): t = pi * k / (n - 1); P.append((r * sin(t) * (sin(t / 2) ** 1.4), r * 1.35 * -cos(t) * -1))
    return turned('drop', [(max(.002, a), b) for a, b in P], m or mat('drop', '3BA6FF', .06, coat=1), parent, 32)
def flames(parent, n=1):
    """Rocket flame hanging down from the origin: three nested tongues, the hotter ones nearer the camera."""
    out = []
    for c, r, l, y in (('FF3A12', 1.0, 4.4, 0), ('FF9A12', .72, 3.3, -.38), ('FFE45A', .42, 2.1, -.78)):
        o = Strands('flame', 1, 24, r, mat('flame' + c, c, .5, emit=1.6), parent); o.y, o.l = y, l; out.append(o)
    def pose(f, k):
        for j, o in enumerate(out):
            o.set([[(.16 * u * u * 3 * sin(f * 1.1 + u * 5 + j), o.y, -o.l * k * u * (1 + .10 * sin(f * 2.3 + j))) for u in [q / 23 for q in range(24)]]], [[max(.01, (.75 + .5 * sin(min(1, u * 3) * pi / 2)) * (1 - u) ** .7 * (1 + .08 * sin(f * 1.9 + u * 9))) for u in [q / 23 for q in range(24)]]]); o.o.hide_render = k < .03
    return pose

class Pack:
    """Invented packet: the creature's face, the name, chilli horns."""
    def __init__(s, name, sub, parent=None):
        s.root = empty('pack', parent); bm = bmesh.new(); nx, nz = 24, 32; V = {}
        for side in (-1, 1):
            for i in range(nx + 1):
                for j in range(nz + 1):
                    u, v = i / nx * 2 - 1, j / nz * 2 - 1; b = .30 * ((1 - u ** 4) * (1 - v ** 6)) ** .5; V[side, i, j] = bm.verts.new((u * 1.25, side * b, v * 1.55))
            for i in range(nx):
                for j in range(nz): bm.faces.new([V[side, *q] for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0005); foil = mat('foil', TOMATO, .22, coat=.9); obj('bag', bm, foil, s.root)
        for z in (-1.66, 1.66): obj('crimp', B.boxes([((-1.2 + k * .1, 0, z), (.075, .06, .26)) for k in range(25)] + [((0, .01, z), (2.5, .03, .24))]), foil, s.root)
        ball('sun', mat('sun', LEMON, .3, coat=.6), s.root, (0, -.27, .55), (1.02, .06, .68)); nm = mat('packname', 'D8200F', .2, coat=.8)
        for ch, dx in zip(name, (-.6, .02, .62)): word(nm, ch, .52, s.root, .3).location = (dx, -.38, .55)
        T = letters(sub, .27, mat('packsub', CREAM, .3), s.root, .05); T.location = (0, -.33, -.25)
        ball('face', mat('packface', '2A100A', .3, coat=.8), s.root, (0, -.27, -.92), (.55, .08, .42))
        for d in (-1, 1): ball('e', mat('eyewhite', 'FFFDF4', .08, coat=1), s.root, (d * .2, -.36, -.85), (.16, .04, .18)); ball('p', mat('pupil', '0B0706', .06, coat=1), s.root, (d * .19, -.40, -.85), (.07, .02, .08)); h = horn(s.root, d, 'packhorn'); h.location = (d * .28, -.3, -.62); h.scale = (.42, .42, .34)
