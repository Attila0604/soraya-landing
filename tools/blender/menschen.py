"""Sternbild "Deine Menschen" (Startseite, solange noch niemand angelegt ist), transparent:
menschen.py <ziel.png> <breite> <samples>
In der Mitte ein grosser goldener Stern (du), zwei goldene Sterne (deine Menschen) mit Goldfaden verbunden,
rechts ein dunkler Stern, der noch wartet, mit gepunkteter Linie. Bildformat 2:1."""
import bpy, math, sys
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
Z, B, SA = a[0], int(a[1]), int(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5, glut=None, st=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


gold = mat((1, .72, .32), 1, .2, (1, .58, .2), .28)
hell = mat((1, .66, .26), 1, .18, (1, .56, .18), .32)
dunkel = mat((.06, .045, .07), .5, .5)
linie_m = mat((.95, .64, .26), 1, .25, (1, .6, .25), .3)
punkt_m = mat((.55, .42, .3), .6, .4, (.7, .5, .3), .12)


def stern(x, z, r, m, dreh, zacken=5):
    ps = []
    for k in range(2 * zacken):
        w = math.pi / 2 + k * math.pi / zacken + dreh
        rr = r if k % 2 == 0 else r * .44
        ps.append((rr * math.cos(w), 0, rr * math.sin(w)))
    n = 2 * zacken
    ps += [(0, -r * .42, 0), (0, r * .42, 0)]
    f = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
    me = bpy.data.meshes.new('s'); me.from_pydata(ps, [], f); me.update(); me.materials.append(m)
    o = bpy.data.objects.new('s', me); sc.collection.objects.link(o); o.location = (x, 0, z)
    o.rotation_euler = (0, 0, math.radians(-14))
    return o


def faden(p, q, d=.012, m=linie_m):
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = d; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(1)
    sp.points[0].co = (p[0], .12, p[1], 1); sp.points[1].co = (q[0], .12, q[1], 1)
    o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); o.data.materials.append(m)


DU = (0, .02); A = (-1.02, .3); BB = (-.62, -.42); W = (1.02, .18)
stern(*DU, .33, hell, 0, 8)                     # du: achtzackig, groesser, heller
stern(*A, .2, gold, .3); stern(*BB, .18, gold, .7)
stern(*W, .19, dunkel, .2)                      # wartet noch
faden(DU, A); faden(DU, BB); faden(A, BB, .008)
for k in range(1, 8):                           # gepunktete Linie zum wartenden Stern
    t = k / 8; x = DU[0] + (W[0] - DU[0]) * t; z = DU[1] + (W[1] - DU[1]) * t
    if .2 < t < .85:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.016, location=(x, .12, z), segments=12, ring_count=6)
        bpy.context.object.data.materials.append(punkt_m)

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.08, .05, .12, 1); bg.inputs[1].default_value = .9
for ort, st, gr, fa in (((-4, -5, 3), 900, 1.6, (1, .9, .78)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 3.0
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = B; sc.render.resolution_y = B // 2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
