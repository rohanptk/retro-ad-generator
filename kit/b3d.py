"""Shared 3D helpers for Blender: materials, mesh building, easing, camera and lights, and the frame renderer.
An ad's blender/shots.py defines one function per shot that builds the scene and returns (pose(f), best still frame), then calls run():

  import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../kit'))
  import b3d as B
  def s1(): B.stage('D8281C'); ...; return pose, 26
  B.run(__file__, dict(s1=s1))

  blender -b -P shots.py -- --shot s1 [--frames 0-47 | --still 20] [--scale 100] [--samples 64] [--out DIR]
Poses are computed per frame in Python (no keyframes), so any frame renders on its own. Shot lengths come from lines.json.
Front of every prop faces -Y, base sits on z=0, units ~ 10 cm."""
import bpy, bmesh, argparse, json, math, os, sys, time
from math import sin, cos, pi, exp, radians as rad
from mathutils import Vector
from power import gate
sys.dont_write_bytecode = True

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
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = srgb(col)[:3]; l.size, l.size_y = size; l.shape = shape
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
def stage(bounce, lens=70, dist=11, elev=16, aim=(0, 0, 1.4), shift=.09, floor=True, rim='FFA94D'):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    c.sensor_fit = 'HORIZONTAL'; c.lens = lens; c.shift_y = shift
    o.location = Vector(aim) + Vector((0, -dist * cos(rad(elev)), dist * sin(rad(elev)))); o.rotation_euler = (rad(90 - elev), 0, 0)
    light('key', (-4.5, -6, 7), (0, 0, 1.2), (4, 3), 1050, 'FFF4E2')
    light('rimR', (5, 4, 4.5), (0, 0, 1.5), (2, 5), 1500, rim)
    light('rimL', (-5.5, 3.5, 3), (0, 0, 1.4), (1.5, 5), 800, 'FFE2B8')
    light('fill', (5, -7, 2), (0, 0, 1.2), (5, 5), 90, 'FFE9D6')
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = srgb('FFF1DE'); bg.inputs[1].default_value = .32
    if floor:                                                           # unseen podium: gives contact shade and coloured bounce
        bm = boxes([((0, 0, -.25), (14, 14, .1))]); f = obj('podium', bm, mat('podium', bounce, .5)); f.visible_camera = False
    return o

# ---------- render ----------
def run(file, shots):
    gate()
    here = os.path.dirname(os.path.abspath(file))
    ap = argparse.ArgumentParser(); ap.add_argument('--shot', required=True, choices=shots); ap.add_argument('--frames'); ap.add_argument('--still', type=int)
    ap.add_argument('--scale', type=int, default=100); ap.add_argument('--samples', type=int, default=64); ap.add_argument('--out'); ap.add_argument('--engine', default='CYCLES')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    with open(os.path.join(here, '../lines.json'), encoding='utf8') as fh: doc = json.load(fh)
    start = {}
    for l in doc['lines']: start[l['shot']] = min(l['start'], start.get(l['shot'], 10 ** 9))
    length = min([s for s in start.values() if s > start[a.shot]], default=doc['frames']) - start[a.shot]
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    pose, best = shots[a.shot]()
    r = S.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, a.scale, 30
    r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'; r.use_persistent_data = True
    r.engine = a.engine; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.look = 'None'; S.view_settings.exposure = 0
    if a.engine == 'CYCLES':
        cp = bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type = 'OPTIX'; cp.get_devices()
        for d in cp.devices: d.use = d.type == 'OPTIX'
        assert any(d.use for d in cp.devices), 'no OptiX GPU found'
        c = S.cycles; c.device = 'GPU'; c.samples = a.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True
        c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 6; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
    if a.frames: lo, hi = map(int, a.frames.split('-')); frames = range(lo, hi + 1); out = a.out or os.path.join(here, 'out', a.shot)
    else: frames = [best if a.still is None else a.still]; out = a.out or os.path.join(here, 'out', 'stills')
    assert 0 <= frames[0] and frames[-1] < length, f'{a.shot} has frames 0-{length - 1}'
    for f in frames:
        pose(f); r.filepath = os.path.join(out, f'{f:04d}.png' if a.frames else f'{a.shot}.png'); t = time.time(); bpy.ops.render.render(write_still=True)
        print(f'FRAME {a.shot} {f} {time.time() - t:.2f}s', flush=True)
