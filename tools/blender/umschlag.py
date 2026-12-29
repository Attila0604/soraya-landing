"""Goldener Einladungs-Umschlag mit Siegel (Einladungskarte der App), transparent:
umschlag.py <ziel.png> <breite> <samples>
Dunkles Nacht-Papier mit Goldkante, Klappe mit Goldlinie, Siegel als Gold-Muenze mit Stern."""
import bpy, math, sys
from mathutils import Vector, Matrix

Z, B, SA = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    return m


gold = mat((1, .76, .36), 1, .17)
gold_satin = mat((.95, .68, .3), 1, .34)
papier = mat((.012, .01, .032), 0, .72)
emaille = mat((.016, .014, .045), 0, .62)
teile = []
W, H = 1.6, 1.04   # volle Breite/Hoehe


def kurve(pkt, zu=False, d=.022, y=-.06):
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = d; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pkt) - 1); sp.use_cyclic_u = zu
    for q, (x, z) in zip(sp.points, pkt):
        q.co = (x, y, z, 1)
    o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); o.data.materials.append(gold); teile.append(o)


# Umschlag-Koerper
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object
o.scale = (W, .08, H); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(papier)
bv = o.modifiers.new('b', 'BEVEL'); bv.width = .03; bv.segments = 4; teile.append(o)
w2, h2 = W / 2 - .05, H / 2 - .05
kurve([(-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2)], True, .024)          # Goldkante
kurve([(-w2, h2), (0, -.06), (w2, h2)], False, .02)                         # Klappe
kurve([(-w2, -h2), (-.22, .08)], False, .012); kurve([(w2, -h2), (.22, .08)], False, .012)   # Falz unten
# Siegel: Gold-Muenze mit Stern
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.24, depth=.07, location=(0, -.12, -.06), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.data.materials.append(gold_satin); bpy.ops.object.shade_smooth()
bv = o.modifiers.new('b', 'BEVEL'); bv.width = .02; bv.segments = 4; teile.append(o)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.19, depth=.02, location=(0, -.158, -.06), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.data.materials.append(emaille); bpy.ops.object.shade_smooth(); teile.append(o)
bpy.ops.mesh.primitive_torus_add(major_radius=.205, minor_radius=.016, major_segments=96, minor_segments=12, location=(0, -.16, -.06), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.data.materials.append(gold); bpy.ops.object.shade_smooth(); teile.append(o)
stern = []
for k in range(16):
    r = .14 if k % 2 == 0 else .05; a = math.radians(90 + k * 22.5)
    stern.append((r * math.cos(a), -.06 + r * math.sin(a)))
kurve(stern, True, .016, -.172)

dreh = Matrix.Rotation(math.radians(-12), 4, 'Z') @ Matrix.Rotation(math.radians(-9), 4, 'X') @ Matrix.Rotation(math.radians(-4), 4, 'Y')
for o in teile:
    o.matrix_world = dreh @ o.matrix_world

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.06, .04, .1, 1); bg.inputs[1].default_value = 1
for ort, st, gr, fa in (((-3.5, -6, 3.5), 560, 3, (1, .9, .76)), ((4.5, -3, -1), 120, 2, (.66, .5, 1)), ((3, -3, 4), 320, 1.5, (1, .85, .7))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.12
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = B; sc.render.resolution_y = int(B * .72)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
