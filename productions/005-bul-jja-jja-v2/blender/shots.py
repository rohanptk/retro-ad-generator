"""blender -b -P shots.py -- --shot s1 [--frames 0-74 | --still 20] [--scale 100] [--samples 48]     Shared renderer: kit/b3d.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props as P, b3d as B, bpy
from props import *
from b3d import ph, back, ring, stage, show, run

DIST, AIM = 14.2, 2.75
def setting(burner=True, **k):
    cam = stage('F6D36B', dist=DIST, elev=13, aim=(0, 0, AIM), shift=.10, floor=False, rim='FFC27A', **k); bu = Burner() if burner else None; pot = Pot(); pot.root.location.z = .62; c = Creature(pot.root); c.root.location.z = .72; return cam, bu, pot, c
def push(cam, k, z=0): cam.location = Vector((0, -DIST * cos(rad(13)) * (1 - k), AIM + DIST * sin(rad(13)) * (1 - k) + z))
snore = lambda f: .5 + .5 * sin(2 * pi * f / 50 - 1.2)

def s1():
    cam, bu, pot, c = setting()
    def pose(f): b = snore(f); push(cam, .10 + .06 * f / 75); bu.flame(f, 0); c.pose(f, bubble=.25 + .75 * b, squash=-.035 * b, lean=2.5 * sin(f * .06), mouth=.22 + .1 * b)
    return pose, 30
def s2():
    cam, bu, pot, c = setting(); W = WaterWord()
    def pose(f):
        b = snore(f + 75); push(cam, 0); bu.flame(f, 0); c.pose(f, bubble=.25 + .75 * b, squash=-.035 * b, lean=2.5 * sin((f + 75) * .06), mouth=.22 + .1 * b)
        d = back(ph(f, 0, 13), 1.3); W.root.location = (.10 * sin(f * .16), 0, 5.75 + 4.5 * (1 - d)); W.root.rotation_euler = (0, rad(5 * sin(f * .16) + ring(f, 10, 6, 12, 9)), rad(9 * sin(f * .11))); W.pose()
    return pose, 45
def s3():
    cam, bu, pot, c = setting(); W = WaterWord(); D = drop(r=.32); S = [drop(r=.09 + .05 * (k % 3)) for k in range(11)]; hit = 22
    def pose(f):
        k = smooth(ph(f, 14, 40)); push(cam, .20 * k, .1 * k); bu.flame(f, 0); W.root.location = (0, 0, 5.75); W.root.rotation_euler = (0, rad(5 * sin((f + 75) * .16) * (1 - ph(f, 0, 14))), 0); W.pose()
        g = smooth(ph(f, 0, 11)); t = ph(f, 11, hit); D.location = (0, -.35, lerp(4.62 - .12 * g, 3.35, t * t)); D.scale = (g, g, g * (1 + .35 * t)); show(D, 0 < f < hit)
        for j, o in enumerate(S):
            a = 2 * pi * j / 11; v = (f - hit) / 30; show(o, 0 <= v < .55); o.location = (1.9 * cos(a) * v * (1 + j % 3 * .3), -.5 - 1.6 * abs(sin(a)) * v, 3.35 + (2.6 + j % 4 * .5) * v - 7 * v * v); o.scale = (max(.05, 1 - v * 1.6),) * 3
        o1, o2 = back(ph(f, 33, 38), 1.5), back(ph(f, 48, 52), 1.5); up = smooth(ph(f, 39, 43)) * (1 - smooth(ph(f, 50, 54)))
        c.pose(f, lids=(.0 + .85 * o1, .85 * o2), look=(.0, up * .9), bubble=.9 * (f < hit), squash=ring(f, hit, .10, 9, 5), mouth=.25 if f < hit else 0, wob=0, lean=0)
        c.root.location.x = .03 * sin(f * 2.6) * ph(f, 52, 60)
    return pose, 45
FIRE = 31                                               # frame of s4 on which the word and the creature both become fire
def s4():
    cam, bu, pot, c = setting(); W = WaterWord()
    def pose(f):
        push(cam, .10 * (1 - smooth(ph(f, 2, 26)))); m = smooth(ph(f, 4, FIRE + 4)); h = back(ph(f, FIRE, FIRE + 7), 2.6); hot = ph(f, FIRE - 2, FIRE + 5); bu.flame(f, hot); sh = ph(f, 4, FIRE) * (1 - ph(f, FIRE, FIRE + 10)); pot.root.location = (.05 * sh * sin(f * 2.7), 0, .62 + .06 * sh * abs(sin(f * 1.9)))
        W.root.location = (.06 * sh * sin(f * 3.1), 0, 5.75 + .15 * hot); s = 1 + ring(f, FIRE, .22, 9, 6); W.root.scale = (s,) * 3; W.root.rotation_euler = (0, rad(4 * sh * sin(f * 2.3)), 0); W.pose(hot, h, True)
        up = back(ph(f, FIRE, FIRE + 9), 1.8); L = lambda d: (d * lerp(1.7, 1.75, up), lerp(-.8, -.5, up), lerp(.8, 1.95, up) + .10 * sin(f * .5 + d) * up)
        c.pose(f, m=m, lids=(lerp(.85, 1, m),) * 2, look=(0, .5 * (1 - hot)), horns=h, heat=hot * (.8 + .2 * sin(f * .7)), mouth=1.05 * back(ph(f, FIRE - 1, FIRE + 6)) if f >= FIRE - 1 else .0, hands=[L(-1), L(1)], squash=-.10 * sh + ring(f, FIRE, -.16, 10, 6), wob=1)
    return pose, 55
HITS = (45, 57, 72)
def s5():
    cam, bu, pot, c = setting(False); fl = flames(pot.root); red = mat('name', 'D61E0A', .12, coat=1); T = [word(red, '불', 2.2), word(red, '짜', 2.05), word(red, '짜', 2.05)]; home = [(0, 0, 5.85), (-1.28, -.1, 3.5), (1.28, -.1, 3.5)]
    pack = Pack('불짜짜', '매운 짜장라면'); loop = Strands('loop', 1, 160, .10, mat('noodle', '35150C', .2, coat=1)); way = B.spline([(-3.9, .9, 2.0), (-3.0, .9, 3.2), (-2.2, .9, 4.5), (-.2, .9, 4.8), (1.5, .5, 5.2), (1.7, -.8, 6.0), (.5, -1.0, 6.75), (-.9, .4, 6.9), (-1.9, .9, 6.0), (-1.5, .9, 5.1), (.6, .9, 4.7), (2.4, .9, 4.4), (3.0, .9, 3.2), (3.9, .9, 2.2)], 20)
    def pose(f):
        fly = f < 45; push(cam, 0); show(pot.root, fly or f >= 82)
        if fly:
            a = back(ph(f, 0, 15), 1.2); z = ph(f, 25, 44) ** 2.2; pot.root.location = (.25 * sin(f * .35) * (1 - z) + 1.2 * z, lerp(1.5, -8.2, z), lerp(-6.5, 2.3, a) + 2.6 * z + .06 * sin(f * 2.4)); pot.root.scale = (1,) * 3; pot.root.rotation_euler = (rad(12 * z), rad(9 * sin(f * .3) + 16 * z), rad(8 * sin(f * .22))); fl(f, 1.0)
            w = sin(f * .9) * .18; c.pose(f, m=1, lids=(1, 1), look=(0, .3), mouth=1.15, horns=1, heat=1, hands=[(-1.75, -.4, 2.1 + w), (1.75, -.4, 2.1 - w)], squash=-.08 + .03 * sin(f * 1.4), lean=6 * sin(f * .5), wob=1.5)
        else:
            t = back(ph(f, 82, 92), 1.4); pot.root.scale = (.50,) * 3; pot.root.location = (-1.2, -1.2, lerp(-5.5, -.05, t)); pot.root.rotation_euler = (0, 0, rad(10)); fl(f, 0)
            c.pose(f, m=1, lids=(1, 1), look=(.6, .2), mouth=1, horns=1, heat=.8, hands=[(-1.7, -.5, 2.2 + .15 * sin(f * .8)), (1.9, -.6, 1.7)], squash=ring(f, 90, .10, 8, 5), wob=1)
        for k, (o, h, q) in enumerate(zip(T, HITS, home)):
            u = f - h; show(o, u >= 0); s = [1.5, 1.24, 1.06, .96, .98][u] if 0 <= u < 5 else 1 + .012 * sin(f * .3 + k); o.scale = (s,) * 3; o.location = (q[0], q[1], q[2] + .0); o.rotation_euler = (0, rad((0, -5, 5)[k] + 2 * sin(f * .25 + k)), rad(6 * sin(f * .16 + k)))
        n = ph(f, 60, 96); loop.o.hide_render = n <= 0; e = max(2, int(n * (len(way) - 1))); loop.set([[way[min(len(way) - 1, round(e * j / 159))] for j in range(160)]])
        t = back(ph(f, 80, 90), 1.6); show(pack.root, f >= 80); pack.root.location = (1.2, -1.3, lerp(-5, 1.12, t)); pack.root.scale = (.68,) * 3; pack.root.rotation_euler = (rad(-4), rad(6 + ring(f, 88, 6, 9, 6)), rad(-8 + 3 * sin(f * .2)))
    return pose, 100
def s6():
    cam, bu, pot, c = setting()
    def pose(f):
        push(cam, .12 + .10 * smooth(ph(f, 10, 50))); bu.flame(f, 1 - ph(f, 3, 16)); m = 1 - smooth(ph(f, 6, 30)); pot.root.location.z = .62 + 1.6 * (1 - ph(f, 0, 5)) ** 2; dz = .75 * (1 - smooth(ph(f, 26, 50))) + .22 * sin(pi * ph(f, 36, 46)) * (f > 36)
        c.pose(f, m=m, lids=(dz, dz), look=(0, -.4 * ph(f, 20, 40)), mouth=lerp(.2, .7, m) + .25 * abs(sin(f * .4)) * (30 < f < 46), horns=1 - smooth(ph(f, 8, 26)), heat=m, squash=ring(f, 5, .18, 9, 5), lean=5 * smooth(ph(f, 34, 58)), bubble=.6 * smooth(ph(f, 50, 60)), wob=m)
    return pose, 44
DROP, LIFT = 14, 24                                     # frames of s7 on which "water" lands and "put on" shoves up
def s7():
    cam, bu, pot, c = setting(); W = WaterWord(2.1); up = letters('올려!', 1.55, mat('lift', 'D61E0A', .12, coat=1)); S = [drop(r=.10 + .05 * (k % 3)) for k in range(12)]; D = drop()
    def pose(f):
        push(cam, .0); W.pose(0, .30 * max(0, sin((f - 66) * .55)) * (66 < f < 84) + 0, False); t = ph(f, DROP - 7, DROP); W.root.location = (0, 0, lerp(10.5, 6.3, t * t)); k = ring(f, DROP, .20, 9, 5); W.root.scale = (1 + k * .5, 1, 1 - k); show(W.root, f >= DROP - 7)
        if not 66 < f < 84: [show(h, False) for h in W.horns]
        for o in W.ropes: o.hide_render = True
        for j, o in enumerate(S): a = pi * j / 11; v = (f - DROP) / 30; show(o, 0 <= v < .8); o.location = ((1.2 + 2.6 * v) * cos(a), -.5, 5.3 + (2.5 + j % 3) * sin(a) * v - 6 * v * v); o.scale = (max(.05, 1 - v),) * 3
        u = back(ph(f, LIFT - 6, LIFT + 4), 1.8); show(up, f >= LIFT - 6); up.location = (0, -.2, lerp(.9, 4.35, u)); up.scale = (1, 1, lerp(1.6, 1, clamp(u))); bu.flame(f, ph(f, LIFT, LIFT + 8))
        o1, o2 = back(ph(f, 0, 4), 1.6), back(ph(f, 6, 10), 1.6); a = back(ph(f, LIFT - 6, LIFT + 5), 1.6); h = back(ph(f, 5, 12), 2.4); talk = .75 + .45 * abs(sin(f * .42)); m = talk if 7 < f < LIFT + 18 else .55
        c.pose(f, lids=(o1, o2), look=(0, 0), mouth=m if f > 6 else 0, horns=h, arms=a, hands=[(-1.75, -.55, 1.55 + .1 * sin(f * .4)), (1.75, -.55, 1.55 - .1 * sin(f * .4))], squash=ring(f, 3, -.14, 9, 6) + ring(f, LIFT, .10, 9, 6) + .012 * sin(f * .35), lean=0)
    return pose, 50
run(__file__, dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7))
