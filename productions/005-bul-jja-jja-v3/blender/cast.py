"""The fake K-drama's cast: Egg, Milk, the radish moon, and a leather jacket for v2's noodle creature. Noodles, pot, pack and 3D words come from v2's props."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../005-bul-jja-jja-v2/blender'))
from props import *
from props import B
import bpy
PINK = 'FF86AE'

class Face:
    """Toy face looking towards -Y. y is where the eyes sit; mouth: 0 closed line, up to 1.2 wide open; sad flips it into a wail."""
    def __init__(s, parent, skin, x, y, z, r, my, mz, lashes=False, iris='6B3A1E', line='3A1712'):
        s.root = empty('face', parent); s.x, s.r = x, r; white, black, s.line = mat('eyewhite', 'FFFDF4', .08, coat=1), mat('pupil', '0B0706', .06, coat=1), mat('line' + line, line, .4); s.eyes, s.brows = [], []
        for d in (-1, 1):
            e = empty('eye', s.root, (d * x, y, z)); e.scale = (r, r * .6, r * 1.1); ball('white', white, e); p = empty('look', e)
            ball('iris', mat('iris' + iris, iris, .1, coat=1), p, (0, -.78, 0), (.60, .27, .60)); ball('pupil', black, p, (0, -.88, 0), (.42, .18, .42)); g = mat('glint', 'FFFFFF', .1, emit=1.5); ball('g1', g, p, (-.20, -1.02, .24), (.17, .05, .17)); ball('g2', g, p, (.18, -1.04, -.16), (.09, .04, .09))
            if lashes: [tube('lash', [(d * (.72 + .16 * j + .34 * u), -.45, .62 - .24 * j + .30 * u) for u in (0, .33, .66, 1)], .075, black, e, [1, .8, .5, .1]) for j in range(3)]
            s.eyes.append((e, p, ball('lid', skin, e, s=(1.08,) * 3, cut=0)))
            s.brows.append(tube('brow', [(q * r * .85, -.02 * abs(q), .05 * (1 - q * q)) for q in [-1 + k / 6 for k in range(13)]], .055 * r / .42, s.line, s.root, [.4 + .6 * (1 - (k / 6 - 1) ** 2) for k in range(13)]))
        s.y, s.z = y, z; s.mouth = empty('mouth', s.root, (0, my, mz)); arc = [(cos(a) * .5, sin(a) * .62) for a in [pi + pi * k / 24 for k in range(25)]]
        obj('gape', prism(arc, .10), mat('gape', '5C0B08', .3), s.mouth, bevel=.03); s.tongue = ball('tongue', mat('tongue', 'FF5A48', .25, coat=.6), s.mouth, (0, -.12, -.40), (.26, .04, .13)); s.shut = Strands('shut', 1, 13, .035, s.line, s.root); s.my, s.mz = my, mz
    def pose(s, lids=1, look=(0, 0), brow=0, lift=0, mouth=0, sad=False, smile=0, w=1, eye=1):
        """brow: +1 worried (inner ends up), -1 angry. lids: one number or a pair."""
        lids = lids if isinstance(lids, tuple) else (lids, lids)
        for n, d in enumerate((-1, 1)):
            e, p, lid = s.eyes[n]; e.scale = (s.r * eye, s.r * .6 * eye, s.r * 1.1 * eye); p.rotation_euler = (rad(-look[1] * 30), 0, rad(look[0] * 34)); lid.rotation_euler = (rad(lerp(96, -40, lids[n])), 0, 0)
            b = s.brows[n]; b.location = (d * s.x, s.y - s.r * .52, s.z + s.r * (1.36 + lift)); b.rotation_euler = (0, rad(d * 24 * brow), 0)
        on = mouth > .04; show(s.mouth, on); k = max(.05, mouth) * .9; s.mouth.scale = (w * .95 * (.7 + .3 * min(1, mouth)), 1, -k if sad else k); s.mouth.location = (0, s.my, s.mz - (.30 * k if sad else -.22 * k)); s.tongue.location.z = -.16 if sad else -.40
        s.shut.o.hide_render = on; s.shut.set([[(q * .24 * w, s.my - .03, s.mz + smile * .12 * q * q) for q in [-1 + j / 6 for j in range(13)]]])

class Arms:
    def __init__(s, parent, m, x, y, z, r=.10):
        s.sh = [(d * x, y, z) for d in (-1, 1)]; s.t = Strands('arm', 2, 16, r, m, parent); s.h = [ball('hand', m, parent, s=(r * 1.75,) * 3) for _ in range(2)]
    def pose(s, L, R):
        P = []
        for d, a, h, o in zip((-1, 1), s.sh, (L, R), s.h): a, h = Vector(a), Vector(h); e = (a + h) / 2 + Vector((d * .30, -.05, -.22)); P.append([tuple(a * (1 - u) ** 2 + e * 2 * u * (1 - u) + h * u * u) for u in [k / 15 for k in range(16)]]); o.location = h
        s.t.set(P)

class Tears:
    """Cartoon crying. pose(f, k): two water jets arching out of the eyes, k 0-1 their strength."""
    def __init__(s, parent, x, y, z, n=3):
        s.n, s.x, s.y, s.z = n, x, y, z; m = mat('tear', '4FB4FF', .05, coat=1); s.t = Strands('jet', 2 * n, 26, .085, m, parent); s.d = [drop(parent, .11, m) for _ in range(14)]
    def pose(s, f, k):
        P, R = [], []
        for d in (-1, 1):
            for j in range(s.n):
                reach, up = k * (.9 + .42 * j), k * (1.5 + .25 * j + .15 * sin(f * .9 + j)); P.append([(d * (s.x + reach * u * 1.35), s.y - .15 - .35 * u, s.z + up * 1.9 * u - 3.6 * u * u * (.4 + .6 * k)) for u in [q / 25 for q in range(26)]]); R.append([(.55 + .5 * abs(sin(u * 9 - f * 1.3 + j))) * (1 - .55 * u) for u in [q / 25 for q in range(26)]])
        s.t.set(P, R); s.t.o.hide_render = k < .05
        for j, o in enumerate(s.d): u = (f * .055 + j * .37) % 1; d = 1 if j % 2 else -1; o.location = (d * (s.x + k * (1.0 + .11 * j) * u * 1.5), s.y - .4, s.z + k * (2.6 + j % 4 * .3) * u - 4.4 * u * u); show(o, k > .3)

class Egg:
    """The heartbroken heroine: glossy shell, huge wet eyes, red scarf."""
    def __init__(s, parent=None):
        s.root = empty('egg', parent); s.body = empty('eggbody', s.root); sh = mat('shell', 'FFEBD2', .16, coat=1, sss=.12); T = [pi * k / 40 for k in range(41)]; s.R = lambda z: 1
        turned('shell', [(max(.004, 1.06 * sin(t) * (1 + .13 * cos(t))), 1.38 - 1.38 * cos(t)) for t in T], sh, s.body); s.face = Face(s.body, sh, .40, -.80, 1.62, .40, -1.05, 1.06, lashes=True, iris='7A3FB0')
        for d in (-1, 1): ball('cheek', mat('cheek', 'FF9C92', .4), s.body, (d * .72, -.76, 1.17), (.19, .07, .11))
        red = mat('scarf', 'D3203A', .7, sheen=.5); r = lambda a: (.93 * cos(a), .93 * sin(a), .34 + .04 * sin(a * 3)); tube('scarf', [r(2 * pi * k / 60) for k in range(61)], .17, red, s.body); s.tail = Strands('tail', 2, 14, .15, red, s.body); s.arms = Arms(s.body, sh, .98, -.25, .98); s.tears = Tears(s.body, .40, -.98, 1.62); s.bead = [drop(s.body, .13, mat('tear', '4FB4FF', .05, coat=1)) for _ in range(2)]
    def pose(s, f, hands=((-.95, -.75, .55), (.95, -.75, .55)), cry=0, squash=0, lean=0, turn=0, bead=(-1, -1), wind=.3, **k):
        s.face.pose(**k); s.arms.pose(*hands); s.tears.pose(f, cry); s.tail.set([[(.50 + .10 * j + u * (.45 + .9 * wind), -.90 - .1 * u, .34 - .50 * u * (1 - .8 * wind) + .10 * wind * sin(u * 6 - f * .55 + j)) for u in [q / 13 for q in range(14)]] for j in (0, 1)])
        for d, o, u in zip((-1, 1), s.bead, bead): show(o, 0 <= u < 1); z = lerp(1.30, .75, max(0, u)); o.location = (d * lerp(.46, .60, max(0, u)), -1.10 + .05 * u, z); o.scale = (min(1, .3 + 3 * max(0, u)),) * 3
        B.squash(s.body, squash); s.body.rotation_euler = (0, rad(lean), rad(turn))

class Milk:
    """The loyal friend: a milk carton. pink 0-1 turns it into strawberry milk."""
    def __init__(s, parent=None):
        s.root = empty('milk', parent); s.body = empty('milkbody', s.root); s.m = mat('carton', 'FBFBF6', .28, coat=.8); s.b = mat('milkband', '2C79D8', .28, coat=.8); w, d = .98, .80
        obj('box', B.boxes([((0, 0, 1.12), (2 * w, 2 * d, 2.2))]), s.m, s.body, bevel=.07); g = [[(-w, -d, 2.2), (w, -d, 2.2), (w, d, 2.2), (-w, d, 2.2)], [(-w, -.05, 2.92), (w, -.05, 2.92), (w, .05, 2.92), (-w, .05, 2.92)]]; obj('gable', loft(g, cap=True), s.b, s.body, bevel=.05); obj('crimp', B.boxes([((0, 0, 3.06), (2 * w, .13, .32))]), s.m, s.body, bevel=.04)
        n = 40; P = [(-w - .012 + (2 * w + .024) * k / n, .62 + .10 * sin(k / n * 4 * pi)) for k in range(n + 1)]; obj('wave', prism([(-w - .012, .02), (w + .012, .02), *P[::-1]], 2 * d + .03, d + .015), s.b, s.body, bevel=.01)
        s.face = Face(s.body, s.m, .40, -.70, 1.62, .34, -.84, 1.06, iris='2B6CB8'); s.arms = Arms(s.body, s.m, .98, -.2, 1.15); s.tears = Tears(s.body, .40, -.92, 1.62)
        for q in (-1, 1): ball('cheek', mat('cheek', 'FF9C92', .4), s.body, (q * .74, -.80, 1.22), (.15, .04, .09))
    def pose(s, f, hands=((-1.35, -.5, .7), (1.35, -.5, .7)), pink=0, cry=0, squash=0, lean=0, turn=0, **k):
        bsdf(s.m)['Base Color'].default_value = mixc('FBFBF6', PINK, pink); bsdf(s.b)['Base Color'].default_value = mixc('2C79D8', 'E3265F', pink)
        s.face.pose(**k); s.arms.pose(*hands); s.tears.pose(f, cry); B.squash(s.body, squash); s.body.rotation_euler = (0, rad(lean), rad(turn))

class Moon:
    """A half-moon slice of yellow pickled radish, ridged like the real thing. Radius 1, flat edge below."""
    def __init__(s, parent=None):
        s.root = empty('moon', parent); s.tilt = empty('tilt', s.root); m = mat('radish', 'FFE436', .10, coat=1, sss=.35); bsdf(m)['Emission Color'].default_value = srgb('FFD51E'); bsdf(m)['Emission Strength'].default_value = .28; n = 180
        obj('slice', prism([((1 + .013 * cos(k / n * pi * 46)) * cos(pi * k / n), (1 + .013 * cos(k / n * pi * 46)) * sin(pi * k / n)) for k in range(n + 1)], .30, .15), m, s.tilt, bevel=.035)
        s.face = Face(s.tilt, m, .27, -.13, .50, .17, -.17, .20, iris='A85A08', line='7A4A08'); s.bead = drop(s.tilt, .07, mat('tear', '4FB4FF', .05, coat=1))
    def pose(s, tilt=0, bead=-1, **k): s.face.pose(w=.72, **k); s.tilt.rotation_euler = (0, rad(tilt), 0); show(s.bead, 0 <= bead < 1); s.bead.location = (.33, -.30, lerp(.34, .10, max(0, bead)))

class Jacket:
    """A torso for v2's noodle creature: black biker jacket over a white T-shirt. Popped collar, lapels, crooked zip, belt, studs, noodle hands."""
    PROF = [(-2.05, .98, .66), (-1.95, 1.04, .70), (-1.5, 1.04, .70), (-.9, 1.20, .76), (-.3, 1.42, .80), (.02, 1.46, .78), (.22, 1.30, .72), (.36, 1.0, .62), (.46, .72, .52)]
    def __init__(s, c):
        s.c = c; lea = mat('leather', '1B1B21', .24, coat=1, bump=.10, bscale=22); sil = mat('silver', 'EEF1F6', .14, metal=1); b = s.root = empty('jacket', c.root); pw = lambda q: abs(q) ** .8 * (1 if q >= 0 else -1)
        P = B.spline([(z, w, d) for z, w, d in s.PROF], 5); obj('torso', loft([[(w * pw(cos(2 * pi * k / 72)), d * pw(sin(2 * pi * k / 72)), z) for k in range(72)] for z, w, d in P], cap=True), lea, b)
        def on(x, z, o=.04): z0, w, d = min(P, key=lambda q: abs(q[0] - z)); c = min(1, abs(x) / w) ** 1.25; return (x, -d * max(0, 1 - c * c) ** .4 - o, z)
        def patch(name, A, Bb, m, o, t=.05):          # a strip lying on the chest between two edges, each a list of (x, z)
            A, Bb = [[q[:2] for q in B.spline([(*v, 0) for v in E], 8)] for E in (A, Bb)]; rows = [[on(lerp(p[0], q[0], u / 6), lerp(p[1], q[1], u / 6), o) for u in range(7)] for p, q in zip(A, Bb)]; q = obj(name, loft(rows, close=False), m, b); y = q.modifiers.new('t', 'SOLIDIFY'); y.thickness = t; y.offset = 0
        patch('tee', [(-.62, .40), (-.40, -.3), (-.02, -1.25)], [(.62, .40), (.45, -.3), (.10, -1.25)], mat('tee', 'FFFFFF', .7), .02)
        for d in (-1, 1): patch('lapel', [(d * .55, .42), (d * .40, -.15), (d * .06 + .04, -1.22)], [(d * 1.02, .22), (d * 1.10, -.30), (d * .10 + .04, -1.24)], lea, .10, .07); tube('lapelzip', [on(d * x + (.04 if z < -1 else 0), z, .16) for x, z in ((1.04, .20), (1.12, -.30), (.86, -.56), (.48, -.92), (.12, -1.22))], .022, sil, b)
        tube('zip', [on(.07 + .02 * k, -1.22 - .08 * k, .05) for k in range(10)], .04, sil, b); ball('pull', sil, b, on(.12, -1.36, .10), (.05, .03, .10))
        for d in (-1, 1): tube('pocket', [on(d * (.42 + .13 * k), -1.22 + .09 * k, .04) for k in range(4)], .03, sil, b); [ball('stud', sil, b, (d * (1.0 + .11 * k), -.42 + .05 * k, .33 - .06 * k), (.05,) * 3, 16) for k in range(4)]; ball('snap', sil, b, on(d * 1.0, -.22, .17), (.055,) * 3, 16)
        tube('belt', [(1.09 * pw(cos(2 * pi * k / 72)), .75 * pw(sin(2 * pi * k / 72)), -1.80) for k in range(73)], .11, lea, b); obj('buckle', B.boxes([((0, 0, 0), (.42, .08, .30))]), sil, b, (.14, -.84, -1.80), bevel=.04)
        n = 40; rows = []
        for u in (0, .3, .6, 1): A = [.75 + (2 * pi - 1.5) * k / n for k in range(n + 1)]; r = 1.0 + .42 * u; o = [(r * sin(q), -r * .86 * cos(q) + .08, .22 + .78 * u * (.45 + .55 * (1 - cos(q)) / 2)) for q in A]; rows.append(o + [(x * .94, y * .94, z) for x, y, z in o[::-1]])
        obj('collar', loft(rows, cap=True), lea, b, bevel=.02, seg=2)
        s.sl = Strands('sleeve', 2, 24, .37, lea, b); s.cuff = Strands('cuff', 2, 3, .33, sil, b); s.fin = Strands('fingers', 8, 12, .085, c.m, b)
    def pose(s, hands, curl=1.0):
        """Two hand points relative to the jacket (shoulders at z 0). Call after the creature's own pose."""
        P, C, F, R = [], [], [], []; s.c.arm.o.hide_render = True
        for d, h in zip((-1, 1), hands):
            a, h = Vector((d * 1.18, .02, -.02)), Vector(h); el = (a + h) / 2 + Vector((d * .62, .05, -.45)); q = lambda u: a * (1 - u) ** 2 + el * 2 * u * (1 - u) + h * u * u; P.append([tuple(q(.90 * k / 23)) for k in range(24)]); R.append([1.05 - .30 * k / 23 for k in range(24)]); C.append([tuple(q(u)) for u in (.87, .885, .90)])
            t = (q(1) - q(.9)).normalized(); side = t.cross(Vector((0, 1, 0))).normalized()
            for j in range(4): o = side * (j - 1.5) * .15; F.append([tuple(q(.88) + o * (1 + .3 * u) + t * (.62 * sin(u * 1.9 * curl) / max(.6, curl)) + Vector((0, -.30 * (1 - cos(u * 2.1 * curl)), 0))) for u in [k / 11 for k in range(12)]])
        s.sl.set(P, R); s.cuff.set(C); s.fin.set(F)

class Bowl:
    def __init__(s, parent=None):
        s.root = empty('bowl', parent); turned('bowl', [(.01, .0), (.5, 0), (.52, .10), (.95, .45), (1.12, .92), (1.16, .95), (1.08, .95), (.9, .5), (.01, .2)], mat('china', 'FFF6E4', .15, coat=1), s.root); turned('bowlred', [(1.055, .70), (1.115, .86)], mat('bowlred', TOMATO, .2, coat=1), s.root); rnd = random.Random(4); P = []
        for i in range(26): r, a, w, z = rnd.uniform(.15, .8), rnd.uniform(0, 6.3), rnd.uniform(.15, .28), rnd.uniform(.80, 1.02); P.append([((r + w * sin(3 * t + i)) * cos(a + t), (r + w * sin(3 * t + i)) * sin(a + t), z + .05 * sin(5 * t + i)) for t in [2.6 * k / 29 for k in range(30)]])
        Strands('soup', 26, 30, .075, mat('noodledark', '35150C', .18, coat=1), s.root).set(P); ball('broth', mat('broth', '1C0A05', .1, coat=1), s.root, (0, 0, .80), (.98, .98, .08))
