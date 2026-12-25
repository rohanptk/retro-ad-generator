"""blender -b -P shots.py -- --shot s1 [--frames 0-47 | --still 20] [--scale 100] [--samples 64] [--out DIR]
Poses are computed per frame in Python (no keyframes), so any frame renders on its own."""
import bpy, sys, os, argparse, math, time
from math import sin, cos, pi, exp, radians as rad
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import props as P

LEN = dict(s1=48, s2=36, s3=48, s4=48, s5=60, s6=48, s7=48, s8=114)
ap = argparse.ArgumentParser(); ap.add_argument('--shot', required=True, choices=LEN); ap.add_argument('--frames'); ap.add_argument('--still', type=int)
ap.add_argument('--scale', type=int, default=100); ap.add_argument('--samples', type=int, default=64); ap.add_argument('--out')
ap.add_argument('--engine', default='CYCLES')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

# ---------- easing ----------
clamp = lambda t: max(0, min(1, t))
def ph(f, a, b): return clamp((f - a) / (b - a))
def smooth(t): return t * t * (3 - 2 * t)
def back(t, s=1.9): t -= 1; return t * t * ((s + 1) * t + s) + 1 if t > -1 else 0      # overshoot
def ring(f, f0, amp, period=8, decay=5): return amp * exp(-(f - f0) / decay) * cos(2 * pi * (f - f0) / period) if f >= f0 else 0
def lerp(a, b, t): return a + (b - a) * t
def squash(o, k, base=1): o.scale = (base * (1 + .55 * k), base * (1 + .55 * k), base * (1 - k))      # k>0 squashes, k<0 stretches

# ---------- stage ----------
def light(name, loc, aim, size, power, col, shape='RECTANGLE'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = P.srgb(col)[:3]; l.size, l.size_y = size; l.shape = shape
    o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
def stage(bounce, lens=70, dist=11, elev=16, aim=(0, 0, 1.4), shift=.09, floor=True, rim='FFA94D'):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); S.collection.objects.link(o); S.camera = o
    c.sensor_fit = 'HORIZONTAL'; c.lens = lens; c.shift_y = shift
    o.location = Vector(aim) + Vector((0, -dist * cos(rad(elev)), dist * sin(rad(elev)))); o.rotation_euler = (rad(90 - elev), 0, 0)
    light('key', (-4.5, -6, 7), (0, 0, 1.2), (4, 3), 1050, 'FFF4E2')
    light('rimR', (5, 4, 4.5), (0, 0, 1.5), (2, 5), 1500, rim)
    light('rimL', (-5.5, 3.5, 3), (0, 0, 1.4), (1.5, 5), 800, 'FFE2B8')
    light('fill', (5, -7, 2), (0, 0, 1.2), (5, 5), 90, 'FFE9D6')
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = P.srgb('FFF1DE'); bg.inputs[1].default_value = .32
    if floor:                                                           # unseen podium: gives contact shade and coloured bounce
        bm = P.boxes([((0, 0, -.25), (14, 14, .1))]); f = P.obj('podium', bm, P.mat('podium', bounce, .5)); f.visible_camera = False
    return o

def hatted():
    L = P.laptop(); H = P.fedora(); H.parent = L.top; H.scale = (.98,) * 3; H.rotation_euler = HAT; H.location = HATP; return L, H
HAT, HATP = (rad(4), rad(-6), rad(-12)), Vector((-.10, .10, .04))
YAW = rad(-20)

# ---------- shots ----------
def s1():
    stage('D8281C', dist=9.6, shift=.07); L = P.laptop(); L.picture('warn')
    def pose(f):
        p = back(ph(f, -2, 6)); L.root.scale = (max(.02, p),) * 3
        k = ring(f, 5, .16, 8, 4) + ring(f, 14, .13, 7, 4); squash(L.root, k, max(.02, p))
        L.root.rotation_euler = (0, rad(ring(f, 14, 5, 5, 6)), YAW + rad(40) * (1 - back(ph(f, 0, 9))) + rad(.25) * (f - 10))
        L.tilt(lerp(-60, 12, back(ph(f, 3, 11), 2.6))); L.bend(ring(f, 11, -.22, 9, 5))
        w = back(ph(f, 11, 17), 3.2) * (1 + .07 * max(0, sin((f - 17) * 2 * pi / 12)) * (f > 17)); L.G['warn'].scale = (max(.001, w),) * 3
        L.G['warn'].rotation_euler.y = rad(ring(f, 14, 9, 5, 6))
    return pose, 26

def s2():
    stage('2F7DE0', aim=(0, 0, 1.25), dist=9.6); L = P.laptop(); L.picture('low', .45); D = [P.drop() for _ in range(5)]
    def pose(f):
        d = back(ph(f, 3, 15), 1.5); br = .05 * sin(f * 2 * pi / 18) * (f > 15)
        L.bend(-.18 * smooth(ph(f, 0, 3)) * (1 - ph(f, 3, 6)) + 1.3 * d + br, lean=-.22 * d, twist=.05 * d); L.tilt(12 + 4 * d)
        squash(L.root, .10 * d + br * .5 + ring(f, 12, .06, 8, 4)); L.root.rotation_euler = (0, 0, rad(-26))
        for k, o in enumerate(D):                                        # drops fling off in arcs, repeating
            T = 15; t = ((f - 8 - k * 5) % T) / T; on = f >= 8 + k * 5
            P.show(o, on); s = (-1, 1, -1, 1, 1)[k]; x0 = (-1.15, 1.2, -.7, .75, .2)[k]; vx = (.75, .7, .5, .5, .1)[k] * s
            o.location = (x0 + vx * t, -.3, (2.45, 2.4, 2.75, 2.75, 2.9)[k] + 1.9 * t - 2.6 * t * t)
            o.rotation_euler = (0, math.atan2(vx, 1.9 - 5.2 * t) if t < .37 else math.atan2(vx, 1.9 - 5.2 * t), 0)
            o.scale = (1.05 * min(1, t * 6 + .2) * min(1, (1 - t) * 5),) * 3
    return pose, 24

def s3():
    stage('F58A1F', aim=(0, 0, 1.6), dist=11.6); L, H = hatted(); H.parent = None
    def pose(f):
        up = back(ph(f, 1, 9), 2.2); hit = ring(f, 14, .22, 9, 5); pre = -.07 * smooth(ph(f, 6, 13)) * (f < 14)
        L.bend(1.3 * (1 - up) + ring(f, 14, .28, 9, 5), lean=-.22 * (1 - up)); L.tilt(12); squash(L.root, .1 * (1 - up) + hit + pre)
        L.root.rotation_euler = (0, rad(ring(f, 14, 3, 11, 6)), rad(lerp(-26, -20, up)))
        L.picture('star' if f >= 16 else 'low', .85 if f >= 16 else lerp(.45, .6, up))
        g = max(.001, back(ph(f, 16, 23), 3)); L.G['star'].scale = (g,) * 3; L.G['needle'].rotation_euler.y = rad(35) + 7 * (1 - back(ph(f, 17, 34), 1.6))
        bpy.context.view_layer.update(); T = L.top.matrix_world
        rest = T @ HATP; t = ph(f, 0, 14); z = 3.4 * (1 - t * t)
        bounce = .42 * sin(pi * ph(f, 14, 22)) + .12 * sin(pi * ph(f, 22, 27))
        H.location = rest + Vector((.5 * (1 - t), 0, z + bounce))
        H.rotation_euler = (HAT[0] + rad(-25) * (1 - t), HAT[1] + rad(28) * (1 - t) + rad(9) * sin(pi * ph(f, 14, 22)), HAT[2] + YAW + 2 * pi * (1 - t) * 1.0)
        squash(H, -.16 * t * (f < 14) + ring(f, 14, .26, 8, 4), .98)
    return pose, 34

def s4():
    stage('7C8F4E', aim=(0, 0, 1.95), dist=12, elev=12, shift=.08, floor=False); ped, top = P.pedestal(); L, H = hatted(); I = P.idol(); base = .74
    def pose(f):
        r = back(ph(f, 0, 8), 1.7); shake = (f > 34) * .018 * sin(f * 2.6); sink = .16 * back(ph(f, 34, 39), 2)
        ped.location = (shake, 0, -4.5 * (1 - r) - sink); z0 = top + ped.location.z
        hop = ph(f, 13, 24); crouch = .24 * sin(pi * ph(f, 9, 14))
        L.root.location = (-4.6 * hop ** 1.2, -.5 * hop, z0 + 2.6 * hop - 2.4 * hop * hop); squash(L.root, crouch + ring(f, 7, .1, 7, 3) * (f < 13) - .15 * sin(pi * hop), base)
        L.root.rotation_euler = (0, rad(-65) * hop, YAW - rad(200) * hop); P.show(L.root, hop < 1); L.picture('star') if hop < 1 else None
        t = ph(f, 14, 25); P.show(I, f >= 14); I.location = (.0 + 1.0 * (1 - t), 0, z0 + 5.2 * (1 - t * t) + .22 * sin(pi * ph(f, 26, 32)))
        I.rotation_euler = (0, rad(18) * (1 - t) + rad(ring(f, 25, 4, 8, 5)), rad(-12) + 2 * pi * (1 - t) + rad(.5) * (f - 25)); squash(I, -.14 * t * (f < 25) + ring(f, 25, .24, 8, 4), 1.06)
    return pose, 34

def s5():
    stage('9A8468', lens=24, dist=6.2, elev=5, aim=(0, 0, 1.5), shift=.10, rim='FFD9A8', floor=False); L, H = hatted(); B = P.boulder(6.5); peb = [P.pebble(k) for k in range(12)]
    def pose(f):
        t = f / 59; y = lerp(25, 3.3, t ** .7) ; hopB = abs(sin(f * pi / 13)) * .28 * (1 - .4 * t)
        B.location = (.25 * sin(f * .16), y, 6.2 + hopB); B.rotation_euler = ((25 - y) / 6.5 + .4, .25 * sin(f * .1), .1)
        u = (f % 10) / 10; hop = 4 * u * (1 - u); s = 1 if (f // 10) % 2 else -1; sw = s * cos(pi * u)
        L.root.location = (-.36 * sw, lerp(-2.0, -3.3, t), .62 * hop); land = max(0, 1 - min(u, 1 - u) * 6)
        squash(L.root, .24 * land - .10 * hop, .72); L.root.rotation_euler = (rad(-2 + 8 * u), rad(13) * sw, YAW * .6 + rad(9) * sw)
        L.tilt(12 + 10 * hop); L.bend(.25 * land - .16 * hop); lag = max(0, sin(pi * clamp((u - .12) / .8))) ** 1.2
        H.location = HATP + Vector((0, .05, .13 * lag)); H.rotation_euler = (HAT[0] + rad(20) + rad(5) * lag, HAT[1] + rad(8) * sw, HAT[2])
        L.G['needle'].rotation_euler.y = f * .9
        for k, o in enumerate(peb):
            v = ((f + k * 7) % 20) / 20; sd = -1 if k % 2 else 1; o.scale = (.13 + .2 * (k * .37 % 1),) * 3
            o.location = (sd * (1.3 + 1.7 * (k * .618 % 1) + 1.2 * v) * (y + 7) / 8, max(-3.4, y - 3.4 - 1.5 * (k % 4) - 1.4 * v), .15 + 7 * v * (1 - v) * (.3 + .09 * k)); o.rotation_euler = (v * 9, k, v * 5)
    return pose, 46

def s6():
    stage('E23A1E', aim=(0, 0, 1.55), dist=14.2, shift=.17); L, H = hatted()
    def pose(f):
        p = back(ph(f, -2, 6)); e = .35 + .65 * smooth(ph(f, 4, 30)); e *= 1 - .75 * ph(f, 38, 46); q = f * pi       # rattle grows with the counter, then settles
        land = ring(f, 34, .2, 9, 5); jump = .75 * sin(pi * ph(f, 26, 34)); pre = .16 * sin(pi * ph(f, 21, 27))
        L.root.location = (.05 * e * sin(q * .8), 0, jump + .06 * e * abs(sin(q * .5))); squash(L.root, land + pre - .1 * sin(pi * ph(f, 26, 34)) + .025 * e * sin(q * .67), max(.02, p))
        L.root.rotation_euler = (0, rad(3.2) * e * sin(q * .62), YAW + rad(2.5) * e * sin(q * .41)); L.tilt(12 + 5 * e * sin(q * .55)); L.bend(.09 * e * sin(q * .5) + .8 * land)
        H.location = HATP + Vector((0, 0, .14 * e * abs(sin(q * .36)) + .5 * sin(pi * ph(f, 27, 38)))); H.rotation_euler = (HAT[0], HAT[1] + rad(5) * e * sin(q * .52), HAT[2] + rad(10) * e * sin(q * .3))
        L.G['star'].scale = (1 + .09 * e * sin(q * .5),) * 3; L.G['needle'].rotation_euler.y = .02 * f * f
    return pose, 40

def s7():
    stage('58B7EE', aim=(0, 0, 0), dist=12.5, elev=0, shift=.1, floor=False); M = P.treasure_map(); L, H = hatted(); L.root.parent = M.root; tiltb = rad(60)
    def pose(f):
        p = back(ph(f, -2, 5)); M.root.scale = (max(.02, p),) * 3; M.root.rotation_euler = (tiltb, 0, rad(-5) + rad(3) * smooth(f / 47)) ; M.root.rotation_mode = 'ZXY'
        M.root.location = (0, 0, -.1 + .04 * sin(f * .2)); M.unroll(lerp(.12, 1.98, back(ph(f, 2, 12), 1.3)))
        t = smooth(ph(f, 10, 37)); P.show(M.start, f > 8); M.grow(max(.001, t)); M.cross.scale = (max(.001, back(ph(f, 35, 40), 3.5)),) * 3
        u = ph(f, 10, 37) * 5 % 1; hop = .30 * 4 * u * (1 - u) if 10 < f < 37 else 0; q = M.at(t)
        on = back(ph(f, 6, 11)); L.root.location = q + Vector((0, .1 + .62 * smooth(ph(f, 32, 37)), .04 + hop + 1.6 * (1 - on))); squash(L.root, .16 * (max(0, 1 - min(u, 1 - u) * 6) if 10 < f < 37 else 0) + ring(f, 37, .22, 8, 4), .33 * max(.03, on))
        L.root.rotation_euler = (rad(-34), 0, YAW); P.show(L.root, f > 5); L.picture('star') if f > 5 else None
        for k in ('cross',): P.show(M.cross, f >= 35)
    return pose, 40

def s8():
    stage('F0541E', aim=(0, 0, 1.6), dist=13.8, shift=.16); L, H = hatted(); B, strap, thread = P.satchel(); G = P.empty('hero'); L.root.parent = G; B.parent = G
    B.location = (2.34, -.3, 0); B.rotation_euler = (rad(-4), 0, rad(6)); B.scale = (.92,) * 3; G.location.x = -.52
    P.ribbon('strap', [(1.66, -.36, .80), (1.62, -.1, 1.15), (1.47, 1.0, 2.35), (1.44, 1.38, 2.84), (1.5, 1.8, 2.84), (1.9, 1.45, 2.2), (2.75, .2, 1.2), (3.0, -.25, .80)], strap, G, .105, .045, thread)
    def pose(f):
        p = back(ph(f, -2, 8)); w = 2 * pi * (f - 12) / 36 if f >= 12 else 0                                              # sways in 36-frame cycles from 12 to the end
        G.scale = (max(.02, p),) * 3; squash(G, ring(f, 7, .14, 8, 3.5) * (f < 20) + .012 * sin(w) * smooth(ph(f, 12, 20)), max(.02, p))
        G.rotation_euler = (0, rad(1.2) * sin(w), rad(-16) + rad(3) * sin(w) + rad(50) * (1 - back(ph(f, 0, 11)))); L.bend(.03 * sin(w + 1))
        H.location = HATP + Vector((0, 0, .5 * sin(pi * ph(f, 5, 13)) + .02 * (1 + sin(w + 2)) * (f >= 12))); H.rotation_euler = (HAT[0], HAT[1] + rad(1.5) * sin(w + .8), HAT[2])
        L.G['needle'].rotation_euler.y = rad(38) + rad(16) * sin(w)
    return pose, 40

# ---------- render ----------
pose, best = globals()[a.shot]()
r = S.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, a.scale, 30
r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'; r.use_persistent_data = True
r.engine = a.engine; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.look = 'None'; S.view_settings.exposure = 0
if a.engine == 'CYCLES':
    cp = bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type = 'OPTIX'; cp.get_devices()
    for d in cp.devices: d.use = d.type == 'OPTIX'
    assert any(d.use for d in cp.devices), 'no OptiX GPU found'
    c = S.cycles; c.device = 'GPU'; c.samples = a.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 6; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
if a.frames: lo, hi = map(int, a.frames.split('-')); frames = range(lo, hi + 1); out = a.out or os.path.join(HERE, 'out', a.shot)
else: frames = [best if a.still is None else a.still]; out = a.out or os.path.join(HERE, 'out', 'stills')
assert 0 <= frames[0] and frames[-1] < LEN[a.shot], f'{a.shot} has frames 0-{LEN[a.shot] - 1}'
for f in frames:
    pose(f); r.filepath = os.path.join(out, f'{f:04d}.png' if a.frames else f'{a.shot}.png'); t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'FRAME {a.shot} {f} {time.time() - t:.2f}s', flush=True)
