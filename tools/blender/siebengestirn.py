"""Siebengestirn fuer die Tage-in-Folge-Anzeige, transparent: siebengestirn.py <ziel.png> <breite> <samples> <n 0..7>
Sieben facettierte 3D-Sterne; die ersten n leuchten golden und sind mit einer feinen Goldlinie verbunden,
die uebrigen warten dunkel. Bildformat 3:1."""
import bpy, math, sys
from mathutils import Vector

Z, B, SA, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5, glut=None, st=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


gold = mat((1, .72, .32), 1, .2, (1, .58, .2), .28)
dunkel = mat((.035, .028, .055), 0, .78)
next(n for n in dunkel.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .12   # kaum Glanz: wartet im Dunkeln
linie_m = mat((.95, .64, .26), 1, .25, (1, .6, .25), .3)


def stern(x, z, r, m, dreh):
    """fuenfzackiger Stern mit vorn und hinten erhobener Mitte (Facetten wie geschliffen)"""
    ps = []
    for k in range(10):
        w = math.pi / 2 + k * math.pi / 5 + dreh
        rr = r if k % 2 == 0 else r * .44
        ps.append((rr * math.cos(w), 0, rr * math.sin(w)))
    ps += [(0, -r * .42, 0), (0, r * .42, 0)]
    f = [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)]
    me = bpy.data.meshes.new('s'); me.from_pydata(ps, [], f); me.update(); me.materials.append(m)
    o = bpy.data.objects.new('s', me); sc.collection.objects.link(o); o.location = (x, 0, z)
    o.rotation_euler = (0, 0, math.radians(-14))     # leicht gedreht: die Facetten fangen das Licht
    return o


ORTE = [(-1.32, -.14, .2), (-.88, .14, .17), (-.44, -.06, .19), (0, .2, .24), (.44, .0, .18), (.88, .22, .17), (1.32, -.04, .21)]
for k, (x, z, r) in enumerate(ORTE):
    stern(x, z, r, gold if k < N else dunkel, k * .23)
if N >= 2:                                           # Sternbild-Linie zwischen den leuchtenden Sternen
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .011; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(N - 1)
    for q, (x, z, r) in zip(sp.points, ORTE[:N]):
        q.co = (x, .12, z, 1)
    o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); o.data.materials.append(linie_m)

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.08, .05, .12, 1); bg.inputs[1].default_value = .9
for ort, st, gr, fa in (((-4, -5, 3), 900, 1.6, (1, .9, .78)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 3.25
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, .04)
o.rotation_euler = (Vector((0, 0, .04)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = B; sc.render.resolution_y = B // 3
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
