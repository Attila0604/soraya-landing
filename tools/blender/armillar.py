"""Goldene Armillarsphaere, transparent: armillar.py <ziel.png> <kante> <samples> [phase 0..1]
Aeusserer Meridianring + Horizont fest, innen Aequator, Wendekreise und breites Tierkreisband (23,4 Grad geneigt),
die sich um die Himmelsachse drehen (eine halbe Drehung je Schleife, nahtlos), in der Mitte eine leuchtende goldene Sonne."""
import bpy, math, sys
from mathutils import Vector, Matrix

Z, B, SA = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
PH = float(sys.argv[4]) if len(sys.argv) > 4 else 0.
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
O = bpy.ops.mesh


def mat(farbe, metall=0, rau=.5, glut=None, st=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


gold = mat((.95, .62, .24), 1, .2)
gold_matt = mat((.9, .58, .26), 1, .38)
NEIG = math.radians(23.4)     # Schiefe der Ekliptik
ACHSE = math.radians(-28)     # Himmelsachse zur Seite geneigt (wie bei alten Instrumenten)


def ring(r, d, m, flach=1.0):
    O.primitive_torus_add(major_radius=r, minor_radius=d, major_segments=192, minor_segments=24)
    o = bpy.context.object; o.scale.z = flach; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    return o


def band(r, breite, dicke, m):
    """breites Ringband (Tierkreis) mit 12 Kerben"""
    O.primitive_cylinder_add(vertices=192, radius=r, depth=breite)
    o = bpy.context.object; bm_ = o.modifiers.new('s', 'SOLIDIFY'); bm_.thickness = dicke; bm_.offset = 0
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[f for f in b.faces if abs(f.normal.z) > .9], context='FACES'); b.to_mesh(o.data); b.free()
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    teile = [o]
    for k in range(12):                                     # Kerben / Zeichen-Teilung
        w = k * math.pi / 6
        O.primitive_cube_add(size=1, location=(r * math.cos(w), r * math.sin(w), 0))
        c = bpy.context.object; c.scale = (.025, .025, breite * 1.25); c.rotation_euler.z = w; c.data.materials.append(gold)
        teile.append(c)
    return teile


def drehe(objs, matrix):
    bpy.context.view_layer.update()          # sonst gelten frisch gesetzte Lage/Groesse noch nicht
    for o in objs:
        o.matrix_world = matrix @ o.matrix_world


innen = []
# Aequator + Wendekreise (senkrecht zur Achse)
innen.append(ring(.78, .022, gold))
for z in (.31, -.31):
    o = ring(math.sqrt(.78 ** 2 - z * z), .014, gold_matt); o.location.z = z; innen.append(o)
# Tierkreisband, gegen den Aequator geneigt
tk = band(.8, .13, .02, gold)
drehe(tk, Matrix.Rotation(NEIG, 4, 'X')); innen += tk
# zwei Kolure (Laengenringe) durch die Pole
for w in (0, math.pi / 2):
    o = ring(.74, .012, gold_matt); o.rotation_euler = (math.pi / 2, 0, w); innen.append(o)
# Kern: leuchtende Kugel
O.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.17); kern = bpy.context.object
k = bpy.data.materials.new('k'); k.use_nodes = True; nt = k.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, .42, .08, 1); em.inputs['Strength'].default_value = 2.2
out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0]); kern.data.materials.append(k)
# Achse (Stab durch die Pole)
O.primitive_cylinder_add(vertices=32, radius=.018, depth=2.08); stab = bpy.context.object; stab.data.materials.append(gold)
for z in (1.04, -1.04):
    O.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.04, location=(0, 0, z)); innen.append(bpy.context.object)
    bpy.context.object.data.materials.append(gold)
# Drehung der inneren Ringe um die Achse (halbe Drehung je Schleife: das Gestell ist punktsymmetrisch)
drehe(innen, Matrix.Rotation(PH * math.pi, 4, 'Z'))
# Aeussere feste Ringe: Meridian (in der Bildebene) + Horizont
meridian = ring(.98, .03, gold); meridian.rotation_euler = (math.pi / 2, 0, 0)
# alles (ausser Fuss/Horizont) zur Seite neigen
drehe(innen + [kern, stab, meridian], Matrix.Rotation(ACHSE, 4, 'Y'))
drehe(innen + [kern, stab, meridian], Matrix.Rotation(math.radians(-16), 4, 'X'))   # leicht von oben gesehen
horizont = ring(1.02, .028, gold_matt); horizont.rotation_euler = (math.radians(-16), 0, 0)
# Fuss
O.primitive_cylinder_add(vertices=64, radius=.05, depth=.3, location=(0, 0, -1.12)); bpy.context.object.data.materials.append(gold)
O.primitive_cone_add(vertices=96, radius1=.34, radius2=.08, depth=.12, location=(0, 0, -1.3)); bpy.context.object.data.materials.append(gold)
bpy.ops.object.shade_smooth()

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.08, .05, .12, 1); bg.inputs[1].default_value = .9
for ort, st, gr, fa in (((-4, -5, 3), 900, 1.6, (1, .9, .78)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.9
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, -.08)
o.rotation_euler = (Vector((0, 0, -.08)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
