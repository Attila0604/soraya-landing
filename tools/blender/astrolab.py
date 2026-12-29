"""Goldenes Astrolabium (Gast-Karte der Analyse), transparent:
astrolab.py <ziel.png> <kante> <samples> [phase 0..1]
Schraeg liegende Goldscheibe: Randring mit 12 Teilstrichen (Tierkreis), Gradstriche, Nacht-Emaille innen,
zwei feine Kreise, darueber das drehbare Netz (Rete) mit Zeiger und kleinen Sternperlen; phase dreht das Netz."""
import bpy, bmesh, math, sys
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
Z = a[0]; B = int(a[1]) if len(a) > 1 else 480; SA = int(a[2]) if len(a) > 2 else 64
PH = float(a[3]) if len(a) > 3 else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5, glut=None, st=0, coat=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if coat: i['Coat Weight'].default_value = coat
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


gold = mat((1, .66, .28), 1, .2)
gold_matt = mat((.9, .6, .28), 1, .36)
emaille = mat((.035, .025, .07), .1, .55, coat=.25)
perle = mat((1, .8, .5), 1, .14, (1, .7, .38), .7)
grp = bpy.data.objects.new('astrolab', None); sc.collection.objects.link(grp)


def an(o):
    o.parent = grp; return o


def ring(r_in, r_out, z0, z1, m, n=128):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=n, radius=r_out)
    aussen = list(bm.verts)
    bmesh.ops.create_circle(bm, cap_ends=False, segments=n, radius=r_in)
    innen = [v for v in bm.verts if v not in aussen]
    for k in range(n):
        bm.faces.new([aussen[k], aussen[(k + 1) % n], innen[(k + 1) % n], innen[k]])
    for v in bm.verts: v.co.z = z0
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('r', me); sc.collection.objects.link(o); o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    bev = o.modifiers.new('b', 'BEVEL'); bev.width = .006; bev.segments = 2
    return an(o)


def scheibe(r, z0, z1, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=r, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2))
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    return an(o)


def stab(p, q, d, m, z):
    cu = bpy.data.curves.new('s', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = d; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*p, z, 1); sp.points[1].co = (*q, z, 1)
    o = bpy.data.objects.new('s', cu); sc.collection.objects.link(o); o.data.materials.append(m)
    return an(o)


scheibe(1.0, -.06, 0, gold_matt)                 # Grundplatte
ring(.86, 1.0, 0, .07, gold)                     # Randring
scheibe(.86, 0, .012, emaille)                   # Nacht-Emaille
for k in range(72):                              # Gradstriche, jeder 6. lang (Tierkreis-Grenzen)
    w = 2 * math.pi * k / 72; lang = k % 6 == 0
    r0 = .74 if lang else .8
    stab((r0 * math.cos(w), r0 * math.sin(w)), (.86 * math.cos(w), .86 * math.sin(w)), .009 if lang else .004, gold, .02)
ring(.735, .75, .012, .03, gold)
ring(.46, .47, .012, .028, gold)
ring(.2, .212, .012, .028, gold)

# Rete: drehbares Netz mit Zeiger, exzentrischem Ring und Sternperlen
rete = bpy.data.objects.new('rete', None); sc.collection.objects.link(rete); rete.parent = grp
def am_netz(o): o.parent = rete; return o
er = ring(.5, .53, .05, .07, gold); er.parent = rete; er.location = (.16, 0, 0)
z = stab((-.64, 0), (.7, 0), .016, gold, .075); z.parent = rete
z2 = stab((0, -.6), (0, .6), .01, gold, .074); z2.parent = rete
for (r, w) in ((.62, .6), (.4, 1.9), (.55, 2.7), (.3, 3.6), (.66, 4.4), (.5, 5.4)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.028, location=(r * math.cos(w), r * math.sin(w), .085), segments=20, ring_count=10)
    o = bpy.context.object; o.data.materials.append(perle); bpy.ops.object.shade_smooth(); o.parent = rete
# Zeigerspitze als Rhombus
bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((.7, 0, .075), (.6, .05, .075), (.5, 0, .075), (.6, -.05, .075), (.6, 0, .1))]
for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)): bm.faces.new([vs[i] for i in f])
me = bpy.data.meshes.new('sp'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('sp', me); sc.collection.objects.link(o); o.data.materials.append(gold); o.parent = rete
scheibe(.05, .07, .11, gold).parent = rete      # Achse
rete.rotation_euler = (0, 0, math.radians(25 + 360 * PH))

grp.rotation_euler = (math.radians(58), 0, math.radians(-8))

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.07, .05, .11, 1); bg.inputs[1].default_value = .5
for ort, st, gr, fa in (((-3, -4, 5), 520, 3, (1, .88, .7)), ((4, -2, 1.5), 160, 2, (.62, .46, 1)), ((1.5, 3, 4), 240, 2, (1, .8, .58))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.lens = 74
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -7.6, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = B; sc.render.resolution_y = int(B * .72)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
