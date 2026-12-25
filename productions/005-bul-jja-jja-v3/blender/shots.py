"""blender -b -P shots.py -- --shot s1 [--frames 0-59 | --still 20] [--scale 100] [--samples 48]     Shared renderer: kit/b3d.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast as A, props as P, b3d as B, bpy
from cast import *
from b3d import ph, back, ring, stage, show, run

ELEV = 7
class Cam:
    """dist 14 shows about 7.2 units across, 8 about 4.1. aim is the height in the middle of the frame."""
    def __init__(s, night=False): s.o = stage('5A6CB8' if night else 'F6D36B', elev=ELEV, shift=0, floor=False, rim='8FB4FF' if night else 'FFC27A')
    def to(s, dist, aim, x=0, roll=0): s.o.location = Vector((x, -dist * cos(rad(ELEV)), aim + dist * sin(rad(ELEV)))); s.o.rotation_euler = (rad(90 - ELEV), rad(roll), 0)
sob = lambda f, k=1: k * abs(sin(f * .75))
noodle = lambda: mat('noodledark', '35150C', .18, coat=1)

def s1():                                               # rain: one tear rolls down
    cam = Cam(True); e, m, o = Egg(), Milk(), Moon()
    def pose(f):
        cam.to(lerp(11.5, 10.2, smooth(ph(f, 0, 60))), 2.95); e.root.location = (-.85, -.6, 0); m.root.location = (1.55, .9, 0); o.root.location = (1.75, 3, 6.55); o.root.scale = (.95,) * 3
        o.pose(tilt=-24, lids=0, smile=-.4); e.pose(f, turn=-34, lean=-4, lids=.72 + .06 * sin(f * .4), look=(-.3, -.45), brow=1, smile=-1, bead=(ph(f, 8, 40), ph(f, 30, 58)), wind=.55, hands=((-.45, -1.15, .85), (.50, -1.15, .85)), squash=.012 * sin(f * .5))
        a = smooth(ph(f, 6, 22)); m.pose(f, turn=-20, lean=-7 * a, lids=.95, look=(-.8, -.1), brow=.9, lift=.1, mouth=.28 * abs(sin(f * .5)) * (12 < f < 46), sad=True, hands=((-1.55 - .25 * a, -.8, lerp(.8, 1.45, a)), (1.3, -.5, .7)))
    return pose, 34
ZOOM = (0, 8, 16)                                      # frames of s2 on which the three crash zooms land, with the stretched voice
def s2():                                               # whips round; three crash zooms
    cam = Cam(True); e = Egg()
    def pose(f):
        n = 2 if f >= ZOOM[2] else 1 if f >= ZOOM[1] else 0; t = f - ZOOM[n]; d0, d1 = ((11, 9.2), (9.2, 7.4), (7.4, 5.3))[n]; k = back(ph(t, 0, 4), 1.3); cam.to(lerp(d0, d1, k), lerp((3.4, 3.0, 2.55)[n - 1] if n else 3.4, (3.0, 2.55, 2.12)[n] if n else 3.0, clamp(k)) + .03 * sin(f * 3), roll=(-4, 5, -7)[n] * clamp(k))
        w = back(ph(f, 0, 6), 1.2); e.pose(f, turn=lerp(-150, 0, w), lids=1, eye=1 + .10 * n + ring(t, 0, .12, 6, 4), look=(0, .1), brow=1, lift=.12 * n, mouth=(.55, .8, 1.15)[n] * (.8 + .2 * abs(sin(f * .9))), sad=True, w=1 + .12 * n, squash=ring(t, 0, -.10, 7, 4), wind=1, bead=((f * .05) % 1, (f * .05 + .5) % 1), hands=((-1.25, -.7, 1.0 + .5 * w), (1.25, -.7, 1.0 + .5 * w)))
    return pose, 36
def s3():                                               # jealous friend; the moon opens one eye
    cam = Cam(True); m, o = Milk(), Moon()
    def pose(f):
        cam.to(lerp(9.6, 8.3, back(ph(f, 0, 9), 1.2)), 3.45, roll=5 * ph(f, 0, 9)); m.root.location = (0, 0, 0); q = back(ph(f, 3, 11), 1.8); j = .02 * sin(f * 3.3)
        m.pose(f, turn=18, lean=-6 + 60 * j, lids=.62, look=(.2, .1), brow=-1.1, lift=-.32, mouth=.35 + .55 * abs(sin(f * .62)) * (f < 34), sad=True, squash=ring(f, 2, .10, 8, 5), hands=((-1.45, -.7, .75), (lerp(1.3, 1.55, q), lerp(-.5, -1.4, q), lerp(.7, 2.0, q))))
        o.root.location = (1.45, 3, 6.2); o.root.scale = (.85,) * 3; k = back(ph(f, 22, 27), 1.6); o.pose(tilt=-24, lids=(0, k), look=(-.6, -.7), smile=-.2, brow=.4 * k, lift=.3 * k)
    return pose, 32
WINK = 40
def s4():                                               # the bad boy, slow motion
    cam = Cam(True); B.light('neon', (-3.5, -4, 3), (0, 0, .4), (3, 3), 520, 'FF3048'); B.light('edge', (3.5, 2, 1), (0, 0, -.6), (1.5, 4), 900, 'FF8FA0'); c = Creature(); j = Jacket(c); red = mat('rose', 'E0142F', .4, coat=.5); tube('stem', [(-.55 + .13 * k, -1.74 - .012 * k, .88 + .014 * k) for k in range(10)], .035, mat('stem', '2F9A40', .5), c.body); ros = empty('rose', c.body, (.72, -1.90, 1.03)); [ball('petal', red, ros, (.10 * cos(k * 1.26), -.02, .10 * sin(k * 1.26)), (.14, .11, .14)) for k in range(5)]; ball('petal', red, ros, (0, -.10, 0), (.11,) * 3)
    def pose(f):
        u = smooth(ph(f, 0, 60)); cam.to(lerp(11.2, 9.4, u), lerp(1.55, 1.80, u), roll=lerp(-6, 3, u)); a = smooth(ph(f, 6, 30)); w = ph(f, WINK, WINK + 4) * (1 - ph(f, WINK + 10, WINK + 14)); t = lerp(-42, 6, u)
        c.pose(f * .45, m=1, lids=(.74, lerp(.74, 0, w)), look=(-.15, .05), horns=1, heat=.35, lean=lerp(-8, 5, u), turn=t * .4, wob=.5, mouth=0); c.root.rotation_euler = (0, rad(lerp(3, -2, u)), rad(t * .8)); j.pose([(-1.75, -.55, -1.25), (lerp(1.75, 1.10, a), lerp(-.5, -1.35, a), lerp(-1.2, .25, a))], 1.1)
    return pose, 48
def s5():                                               # the confession
    cam = Cam(True); e = Egg()
    def pose(f):
        k = back(ph(f, 0, 7), 1.4); s = sob(f); cam.to(8.6 - .5 * ph(f, 0, 45), 2.55 + .03 * sin(f * 2.7)); e.root.location = (0, 0, .06 * s)
        e.pose(f, lids=.10 + .12 * s, brow=1.25, lift=.1, mouth=.85 + .25 * s, sad=True, w=1.15, cry=.95 * k, squash=.05 * s, lean=5 * sin(f * .38), wind=.6, hands=((-1.2, -.75, 1.75 + .15 * s), (1.2, -.75, 1.75 - .15 * s)))
    return pose, 24
def table(): obj('table', B.boxes([((0, 0, -4), (9, 4.2, 8))]), mat('wood', 'A2512B', .35, coat=.5), None, bevel=.06)
def cushion(x, h, y=.3): obj('cushion', B.boxes([((0, 0, h / 2), (2.3, 1.9, h - .04))]), mat('cushion', '2F9155', .6, sheen=.4), None, (x, y, 0), bevel=.16, seg=6)
def s6():                                               # silence: it is only lunch
    cam = Cam(True); e, m, b = Egg(), Milk(), Bowl(); table(); cushion(1.75, .45, .5); cushion(-1.05, .85); n = Strands('slurp', 4, 40, .062, noodle()); S = [tube('stick', [(0, 0, 0), (0, 0, 2.3)], .045, mat('stick', 'C4222A', .25, coat=1), None) for _ in range(2)]
    def pose(f):
        k = smooth(ph(f, 1, 17)); cam.to(lerp(7.0, 12.2, k), lerp(2.75, 2.75, k)); e.root.location = (-1.05, .3, .80); b.root.location = (-1.0, -1.6, 0); b.root.scale = (.9,) * 3; m.root.location = (1.75, .5, .45); ch = sob(f, 1) * (f < 36); gulp = ring(f, 37, .09, 8, 4)
        e.pose(f, lids=1 if f > 38 else .92, look=(.75 * smooth(ph(f, 39, 42)), -.35 * (1 - ph(f, 39, 42))), brow=.7, mouth=0, smile=0, w=.5, bead=((f * .04) % 1, (f * .04 + .5) % 1), wind=.1, squash=.03 * ch + gulp, hands=((-.75, -1.25, .72), (.62, -1.35, 1.0)))
        t = ph(f, 18, 38); P = []
        for j in range(4):
            top = Vector((-1.05 + .05 * (j - 1.5), -.86, 1.83)); low = Vector((-1.0 + .16 * (j - 1.5), -1.55, .85)); low = low.lerp(top, t ** 2 * (j != 1) + (t ** 5) * (j == 1)); P.append([tuple(top.lerp(low, u) + Vector((.05 * sin(u * 9 + f * 1.4 + j), -.45 * sin(pi * u), .04 * sin(u * 7 + f)))) for u in [q / 39 for q in range(40)]])
        n.set(P); n.o.hide_render = t >= 1
        for j, o in enumerate(S): o.location = (-.52 + .10 * j, -1.75, .85); o.rotation_euler = (rad(-24), rad(28 + 3 * j), 0)
        m.pose(f, turn=-24, lids=0 if 30 <= f < 33 else .8, look=(-.75, -.35), brow=0, lift=.05, mouth=0, smile=0, w=.7)
    return pose, 28
HITS = (30, 42, 57)                                     # frames of s7 on which the sung syllables land
def s7():                                               # night rips open; name, jacket, pack
    cam = Cam(); c = Creature(); j = Jacket(c); T = [word(mat('name' + k, k, .14, coat=1), ch, 2.05) for ch, k in zip('불짜짜', ('FFFFFF', 'FFD21A', 'FF8A12'))]; pack = Pack('불짜짜', '매운 짜장라면')
    def pose(f):
        cam.to(14.2, 3.0); k = back(ph(f, 0, 9), 1.6); g = smooth(ph(f, 24, 32)); w = .16 * sin(f * .8); H = [(-1.0 - 1.25 * k, -.7, lerp(-1.2, 1.35, k) + w), (1.0 + 1.25 * k, -.7, lerp(-1.2, 1.35, k) - w)]
        c.root.location = (lerp(0, -1.45, g), lerp(-1.5, -.6, g), lerp(2.1, .78, g) + .16 * abs(sin(f * .42))); c.root.scale = (lerp(1.22, .62, g),) * 3; c.root.rotation_euler = (0, 0, rad(lerp(-200, 0, back(ph(f, 0, 11), .6))))
        c.pose(f, m=1, lids=(1, 1), mouth=1.1, horns=1, heat=1, squash=ring(f, 1, -.18, 9, 6) + ring(f, 32, .10, 8, 5), lean=7 * sin(f * .42), wob=1.3); j.pose(H)
        for n, (o, h) in enumerate(zip(T, HITS)):
            u = f - h; show(o, u >= 0); s = [1.6, 1.28, 1.06, .95, .98][u] if 0 <= u < 5 else 1 + .012 * sin(f * .3 + n); o.scale = (s,) * 3; o.location = ((n - 1) * 2.17, -.4, 3.75); o.rotation_euler = (0, rad((-4, 0, 4)[n] + 2 * sin(f * .25 + n)), rad(6 * sin(f * .16 + n)))
        t = back(ph(f, 62, 71), 1.6); show(pack.root, f >= 62); pack.root.location = (1.55, -1.3, lerp(-6, .95, t)); pack.root.scale = (.78,) * 3; pack.root.rotation_euler = (rad(-4), rad(6 + ring(f, 69, 7, 9, 6)), rad(-8 + 3 * sin(f * .2)))
    return pose, 80
def s8():                                               # nobody is looking
    cam = Cam(); m, b = Milk(), Bowl(); table(); cushion(0, .95, .1)
    def pose(f):
        k = smooth(ph(f, 27, 40)); cam.to(lerp(9.8, 8.2, k), lerp(3.0, 2.65, k)); b.root.location = (.1, -2.0, 0); b.root.scale = (.82,) * 3; m.root.location = (0, .3 - .3 * k, .95); L = -1 if f < 11 else 1 if f < 22 else 0; q = smooth(ph(f, 0, 3)) if f < 11 else smooth(ph(f, 11, 14)) if f < 22 else 1; prev = 0 if f < 11 else -1 if f < 22 else 1; g = lerp(prev, L, q if f < 22 else smooth(ph(f, 22, 25)))
        m.pose(f, turn=26 * g, look=(.9 * g, -.9 * ph(f, 23, 26)), lids=.62 + .3 * ph(f, 24, 28), brow=.5, lift=.12, mouth=.5 * k, w=.7 + .3 * k, smile=.4, squash=.05 * k + ring(f, 11, .04, 6, 4) + ring(f, 22, .04, 6, 4), lean=0, hands=((-.95, -1.1, lerp(.9, 1.0, k)), (.95, -1.1, lerp(.9, 1.0, k)))); m.body.rotation_euler.x = rad(16 * k)
    return pose, 36
def s9():                                               # strawberry milk
    cam = Cam(); e, m = Egg(), Milk(); b = [Bowl(), Bowl()]; table(); cushion(1.2, .62, .2); cushion(-1.35, .76, .2); n = Strands('slurp', 6, 30, .062, noodle())
    def pose(f):
        cam.to(lerp(10.4, 12.0, back(ph(f, 9, 17), 1.1)), 2.9 + .03 * sin(f * 2.9)); p = smooth(ph(f, 3, 13)); k = back(ph(f, 10, 17), 1.3); s, r = sob(f), sob(f + 2); m.root.location = (1.2 + .05 * sin(f * 3.1) * (1 - ph(f, 12, 16)), .2, .62 + .08 * s * k); e.root.location = (-1.35, .2, .72 + .08 * r)
        m.pose(f, pink=p, lids=lerp(1, .12 + .1 * s, clamp(k)), eye=1 + .45 * (1 - ph(f, 8, 12)) * ph(f, 0, 3), brow=1.2, lift=.15, mouth=lerp(.12, .8 + .25 * s, clamp(k)), sad=True, w=1.1, cry=.8 * clamp(k), squash=.05 * s * k, lean=4 * sin(f * .4), hands=((-1.15, -.8, 1.7), (1.25, -.8, 1.9 + .1 * s)))
        e.pose(f, lids=.12 + .1 * r, brow=1.2, mouth=.85 + .2 * r, sad=True, w=1.1, cry=.8, squash=.05 * r, lean=-4 * sin(f * .4 + 1), hands=((-1.2, -.75, 1.9 - .1 * r), (1.1, -.75, 1.7)))
        for q, X in zip(b, (-1.3, 1.15)): q.root.location = (X, -1.8, 0); q.root.scale = (.78,) * 3
        n.set([[(X + .07 * (j - 1) + .05 * sin(u * 8 + f * 1.3 + j), -.95 - .85 * u - .2 * sin(pi * u), Z + (.80 - Z) * u) for u in [q / 29 for q in range(30)]] for X, Z in ((-1.35, 1.52), (1.2, 1.42)) for j in range(3)])
    return pose, 28
DROP, LIFT = 11, 23                                     # frames of s10 on which "water" lands and "put on" shoves up
def s10():                                              # the moon has been watching the whole time
    cam = Cam(True); o = Moon(); W = WaterWord(2.8); up = letters('올려!', 2.05, mat('lift', 'D61E0A', .12, coat=1)); S = [drop(r=.10 + .05 * (k % 3)) for k in range(12)]
    def pose(f):
        cam.to(14.2, 3.0); d = back(ph(f, 0, 9), 1.1); o.root.location = (0, 1.2, lerp(9, -1.75, d)); z = 3.35 + ring(f, 8, .10, 9, 6); o.root.scale = (z, z, z); talk = .55 + .45 * abs(sin(f * .5))
        o.pose(tilt=2 * sin(f * .12), lids=(1, 1) if not 38 <= f < 41 else 0, look=(0, .75 * (1 - ph(f, 30, 34))), brow=.8, lift=.2, mouth=.36 * talk if 9 < f < 32 else 0, smile=-.3, bead=ph(f, 30, 54), eye=1 + ring(f, 8, .14, 8, 6))
        t = ph(f, DROP - 7, DROP); W.pose(0, 0, False); W.root.location = (0, 0, lerp(11, 6.05, t * t)); k = ring(f, DROP, .20, 9, 5); W.root.scale = (1 + k * .5, 1, 1 - k); show(W.root, f >= DROP - 7); [show(h, False) for h in W.horns]
        for r in W.ropes: r.hide_render = True
        for j, q in enumerate(S): a = pi * j / 11; v = (f - DROP) / 30; show(q, 0 <= v < .8); q.location = ((1.2 + 2.6 * v) * cos(a), -.5, 4.7 + (2.5 + j % 3) * sin(a) * v - 6 * v * v); q.scale = (max(.05, 1 - v),) * 3
        u = back(ph(f, LIFT - 6, LIFT + 4), 1.8); show(up, f >= LIFT - 6); up.location = (0, -.3, lerp(.6, 3.45, u)); up.scale = (1, 1, lerp(1.6, 1, clamp(u)))
    return pose, 46
run(__file__, dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7, s8=s8, s9=s9, s10=s10))
