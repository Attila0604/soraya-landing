"""Aspekt-Symbole, transparent: aspekte.py <ziel.png> <kante> <samples> <harmonisch|spannung|neutral> [phase 0..1]
harmonisch = goldenes Trigon (Dreieck, drei Planeten-Perlen), spannung = Quadrat in Rosegold (vier Perlen),
neutral = Konjunktion (zwei verschmelzende Perlen in einem goldenen Kreis). Mit Phase wiegt sich das Symbol (nahtlos)."""
import bpy, math, sys
from mathutils import Vector, Matrix

Z, B, SA, ART = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
PH = float(sys.argv[5]) if len(sys.argv) > 5 else 0.
WI = 2 * math.pi * PH
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5, glut=None, st=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


gold = mat((1, .76, .36), 1, .14)
rose = mat((1, .6, .5), 1, .16)
perle_gold = mat((1, .7, .3), 1, .1, (1, .55, .18), .5)
perle_rose = mat((1, .5, .42), 1, .1, (1, .38, .3), .5)
teile = []


def rahmen(punkte, dicke, m, zu=True):
    cu = bpy.data.curves.new('r', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = dicke; cu.bevel_resolution = 8
    sp = cu.splines.new('POLY'); sp.points.add(len(punkte) - 1); sp.use_cyclic_u = zu
    for q, (x, z) in zip(sp.points, punkte):
        q.co = (x, 0, z, 1)
    o = bpy.data.objects.new('r', cu); sc.collection.objects.link(o); o.data.materials.append(m); teile.append(o)


def perle(x, z, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(x, 0, z))
    o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); teile.append(o)


if ART == 'harmonisch':
    R = .95
    ecken = [(R * math.cos(math.pi / 2 + k * 2 * math.pi / 3), R * math.sin(math.pi / 2 + k * 2 * math.pi / 3) - .12) for k in range(3)]
    rahmen(ecken, .075, gold)
    for x, z in ecken:
        perle(x, z, .16, perle_gold)
elif ART == 'spannung':
    a = .72
    ecken = [(-a, -a), (a, -a), (a, a), (-a, a)]
    rahmen(ecken, .075, rose)
    for x, z in ecken:
        perle(x, z, .15, perle_rose)
elif ART == 'neutral':
    rahmen([(.92 * math.cos(k * math.pi / 48), .92 * math.sin(k * math.pi / 48)) for k in range(96)], .065, gold)
    perle(-.17, 0, .3, perle_gold)
    perle(.2, .02, .26, perle_gold)
else:
    raise SystemExit('unbekannt: ' + ART)

bpy.context.view_layer.update()
dreh = Matrix.Rotation(math.radians(14) + math.radians(22) * math.sin(WI), 4, 'Z') @ Matrix.Rotation(math.radians(-10) + math.radians(6) * math.cos(WI), 4, 'X')
for o in teile:
    o.matrix_world = dreh @ o.matrix_world

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.7, .5, .3, 1); bg.inputs[1].default_value = .4
for ort, st, gr, fa in (((-3, -6, 2), 2600, 6, (1, .9, .76)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.6
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
