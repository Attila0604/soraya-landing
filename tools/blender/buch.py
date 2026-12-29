"""Sternenbuch fuer die Deutung (vor der Analyse), transparent:
buch.py <ziel.png> <kante> <samples> [phase 0..1]
Offenes Buch mit Nacht-Einband und Goldschnitt, ueber den Seiten schwebt ein goldener Stern mit Funken."""
import bpy, bmesh, math, sys
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
Z = a[0]; B = int(a[1]) if len(a) > 1 else 480; SA = int(a[2]) if len(a) > 2 else 64
PH = float(a[3]) if len(a) > 3 else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def mat(name, farbe, metall=0, rau=.5, emi=None, st=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*farbe, 1); b.inputs['Metallic'].default_value = metall; b.inputs['Roughness'].default_value = rau
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emi:
        b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = st
    return m


gold = mat('gold', (1, .6, .22), 1, .2)
einband = mat('einband', (.05, .04, .12), .2, .42, coat=.6)
papier = mat('papier', (.42, .3, .17), 0, .66)
stern_m = mat('stern', (1, .58, .2), 1, .16, (1, .55, .18), .55)
funke = mat('funke', (1, .7, .32), 0, .4, (1, .62, .26), 4)


def obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o


def seite(seite_r, hoehe, schicht):
    """gewoelbte Seite: x von 0 (Bund) bis +-1, Hoehe zum Bund hin abfallend"""
    bm = bmesh.new(); nx, ny = 28, 12; W, H = 1.0, .72; vs = []
    for i in range(nx + 1):
        u = i / nx; x = seite_r * u * W
        z = hoehe + .22 * math.sin(math.pi * u * .92) * (1 - .25 * u) - .06 * (1 - u) ** 6 - schicht * .012
        row = []
        for j in range(ny + 1):
            y = (j / ny - .5) * 2 * H
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for i in range(nx):
        for j in range(ny):
            f = [vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]]
            bm.faces.new(f if seite_r > 0 else f[::-1])
    return bm


# Einband (zwei Deckel) mit Goldkante
for s in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x = v.co.x * 1.1 + s * .55; v.co.y *= 1.62; v.co.z = v.co.z * .06 - .04
    o = obj('deckel', bm, einband)
    bev = o.modifiers.new('b', 'BEVEL'); bev.width = .02; bev.segments = 3
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x = v.co.x * 1.12 + s * .56; v.co.y *= 1.64; v.co.z = v.co.z * .012 - .075
    obj('goldkante', bm, gold)

# Seitenstapel: mehrere Blaetter je Seite, oberstes hell, Schnitt in Gold
for s in (-1, 1):
    for k in range(5):
        o = obj('seite', seite(s, .0, k), papier)
        sol = o.modifiers.new('d', 'SOLIDIFY'); sol.thickness = .008
    # Goldschnitt an der Aussenkante und feine Goldlinie als Rahmen auf der obersten Seite
    def kante(x0, y0, z0, x1, y1, z1, d=.012):
        cu = bpy.data.curves.new('k', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = d; cu.bevel_resolution = 4
        sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (x0, y0, z0, 1); sp.points[1].co = (x1, y1, z1, 1)
        o = bpy.data.objects.new('k', cu); sc.collection.objects.link(o); o.data.materials.append(gold)
    zr = .22 * math.sin(math.pi * .92) * .75
    kante(s * 1.0, -.72, zr - .02, s * 1.0, .72, zr - .02, .026)
    # Sternbild auf der Seite: Goldpunkte mit Linien, der Woelbung folgend
    def hz(u): return .22 * math.sin(math.pi * u * .92) * (1 - .25 * u) - .06 * (1 - u) ** 6 + .012
    pk = [(.25, .35), (.42, .12), (.62, .28), (.78, -.05), (.55, -.32), (.33, -.18)] if s > 0 else [(.22, -.3), (.4, -.05), (.6, -.25), (.75, .15), (.5, .38), (.3, .2)]
    pts = [(s * u, y, hz(u)) for u, y in pk]
    for (x, y, z) in pts:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.022, location=(x, y, z), segments=16, ring_count=8); bpy.context.object.data.materials.append(gold)
    for i in range(len(pts) - 1):
        kante(*pts[i], *pts[i + 1], .005)

# Lesebaendchen
bm = bmesh.new(); pts = [(.04, -.2 + .05 * i, .23 - .02 * i * i) for i in range(1)]
bpy.ops.curve.primitive_bezier_curve_add(); band = bpy.context.object
band.data.bevel_depth = .0; band.data.extrude = .018
sp = band.data.splines[0]; p0, p1 = sp.bezier_points
p0.co = (.02, .55, .2); p0.handle_left = (.02, .7, .25); p0.handle_right = (.02, .4, .15)
p1.co = (.06, -.95, -.25); p1.handle_left = (.05, -.7, .1); p1.handle_right = (.07, -1.1, -.4)
band.data.materials.append(mat('band', (.55, .12, .2), 0, .45))

# Goldener Stern ueber dem Buch (vierstrahlig, gewoelbt)
bm = bmesh.new(); mitte = bm.verts.new((0, 0, 0)); rand = []
for k in range(8):
    w = math.pi / 2 + k * math.pi / 4; r = .34 if k % 2 == 0 else .1
    rand.append(bm.verts.new((r * math.cos(w), 0, r * math.sin(w))))
vorne = bm.verts.new((0, -.07, 0)); hinten = bm.verts.new((0, .07, 0))
for k in range(8):
    bm.faces.new([vorne, rand[k], rand[(k + 1) % 8]]); bm.faces.new([hinten, rand[(k + 1) % 8], rand[k]])
bm.verts.remove(mitte)
st = obj('stern', bm, stern_m)
for p in st.data.polygons: p.use_smooth = False
schweb = .06 * math.sin(2 * math.pi * PH)
st.location = (0, 0, .98 + schweb); st.rotation_euler = (math.radians(-12), 0, math.radians(360 * PH))
st.scale = (1, 1, 1)

# Funken, die vom Buch zum Stern steigen
import random
random.seed(7)
for i in range(11):
    t = (random.random() + PH) % 1.0
    x = random.uniform(-.55, .55) * (1 - t * .7); y = random.uniform(-.35, .35) * (1 - t * .6); z = .3 + t * .75
    r = .008 + .012 * math.sin(math.pi * t)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=12, ring_count=6)
    bpy.context.object.data.materials.append(funke)

# Welt, Licht, Kamera
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.06, .04, .1, 1); bg.inputs[1].default_value = .6
for ort, stk, gr, fa in (((-3, -4, 5), 380, 3, (1, .86, .68)), ((4, -2, 1.5), 140, 2, (.62, .46, 1)), ((1.5, 3, 4), 220, 2, (1, .78, .55))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = stk; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (Vector((0, 0, .3)) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
pl = bpy.data.lights.new('glut', 'POINT'); pl.energy = 45; pl.color = (1, .78, .45); pl.shadow_soft_size = .3
o = bpy.data.objects.new('glut', pl); sc.collection.objects.link(o); o.location = (0, 0, .7)
c = bpy.data.cameras.new('c'); c.lens = 70
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -5.0, 3.3)
o.rotation_euler = (Vector((0, 0, .42)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
