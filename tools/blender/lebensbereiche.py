"""Symbole fuer die Horoskop-Bereiche, transparent:
lebensbereiche.py <ziel.png> <kante> <samples> <fokus|liebe|beruf|ritual>
fokus = goldener Kompass-Stern (acht Spitzen), liebe = Herz in Rosegold, beruf = geschliffener Edelstein mit Goldfassung,
ritual = Elfenbein-Kerze mit Flamme in goldener Schale."""
import bpy, bmesh, math, sys
from mathutils import Vector

Z, B, SA, ART = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(farbe, metall=0, rau=.5, glut=None, st=0, glas=0, ior=1.45):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if glas: i['Transmission Weight'].default_value = glas; i['IOR'].default_value = ior
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


def netz(name, ecken, flaechen, m, glatt=False):
    me = bpy.data.meshes.new(name); me.from_pydata(ecken, [], flaechen); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(m)
    if glatt:
        for p in me.polygons: p.use_smooth = True
    return o


gold = mat((1, .76, .36), 1, .16)
rose = mat((1, .58, .5), 1, .14)

if ART == 'fokus':
    # acht Spitzen, die vier Hauptspitzen laenger; facettiert durch Grat vorn/hinten
    rand, n = [], 16
    for k in range(n):
        w = math.pi / 2 - k * 2 * math.pi / n
        r = (1.0 if k % 4 == 0 else .62) if k % 2 == 0 else .2
        rand.append((r * math.cos(w), 0, r * math.sin(w)))
    ecken = rand + [(0, -.2, 0), (0, .2, 0)]
    fl = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
    o = netz('stern', ecken, fl, gold); o.rotation_euler = (math.radians(-24), math.radians(-8), math.radians(10))
    bpy.ops.mesh.primitive_torus_add(major_radius=.5, minor_radius=.028, location=(0, .02, 0), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object; t.data.materials.append(gold); bpy.ops.object.shade_smooth(); t.rotation_euler = (math.pi / 2 - math.radians(24), 0, math.radians(10))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.09, location=(0, -.2, 0)); bpy.context.object.data.materials.append(mat((1, .8, .45), 1, .1, (1, .6, .25), .6))
elif ART == 'liebe':
    # bauchiges Herz: Umriss in Ringen zur Mitte hin verkleinert, Tiefe waechst wie eine Kuppel (vorn + hinten)
    umriss = []
    for k in range(72):
        t = k / 72 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        umriss.append((x / 17, z / 17 + .12))
    mitte, ringe, n = (0, .02), 14, len(umriss)
    ecken, fl = [], []
    for seite in (-1, 1):
        basis = len(ecken)
        for r in range(ringe):
            u = 1 - r / ringe
            tiefe = .36 * math.sqrt(max(0, 1 - u * u)) + .015
            for x, z in umriss:
                ecken.append((mitte[0] + u * (x - mitte[0]), seite * tiefe, mitte[1] + u * (z - mitte[1])))
        ecken.append((mitte[0], seite * (.36 + .015), mitte[1])); spitze = len(ecken) - 1
        for r in range(ringe - 1):
            for k in range(n):
                a, b2 = basis + r * n + k, basis + r * n + (k + 1) % n
                c2, d = basis + (r + 1) * n + (k + 1) % n, basis + (r + 1) * n + k
                fl.append((a, b2, c2, d) if seite < 0 else (d, c2, b2, a))
        for k in range(n):
            a, b2 = basis + (ringe - 1) * n + k, basis + (ringe - 1) * n + (k + 1) % n
            fl.append((a, b2, spitze) if seite < 0 else (spitze, b2, a))
    vorn = 0; hinten = ringe * n + 1
    for k in range(n):
        fl.append((vorn + (k + 1) % n, vorn + k, hinten + k, hinten + (k + 1) % n))
    o = netz('herz', ecken, fl, rose, glatt=True)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m2 = o.modifiers.new('s', 'SUBSURF'); m2.levels = 1; m2.render_levels = 2
    o.rotation_euler = (math.radians(-10), math.radians(-8), math.radians(14))
elif ART == 'beruf':
    # Brillant: Tafel, Krone, Pavillon
    n, rg, rt = 16, .78, .46
    ecken = [(rt * math.cos(k * 2 * math.pi / 8), rt * math.sin(k * 2 * math.pi / 8), .32) for k in range(8)]
    ecken += [(rg * math.cos((k + .5) * 2 * math.pi / n), rg * math.sin((k + .5) * 2 * math.pi / n), 0) for k in range(n)]
    ecken += [(0, 0, -.82)]
    fl = [tuple(range(8))[::-1]]
    for k in range(8):
        a, b2 = k, (k + 1) % 8
        g1, g2, g3 = 8 + 2 * k, 8 + 2 * k + 1, 8 + (2 * k + 2) % n
        fl += [(a, g1, g2), (a, g2, b2), (b2, g2, g3)]
    fl += [(8 + k, 24, 8 + (k + 1) % n) for k in range(n)]
    o = netz('stein', ecken, fl, mat((.08, .85, .5), 0, 0, None, 0, 1, 2.0))
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o.rotation_euler = (math.radians(-26), 0, math.radians(12)); o.location = (0, 0, .12)
    bpy.ops.mesh.primitive_torus_add(major_radius=.8, minor_radius=.04, location=(0, 0, 0))
    t = bpy.context.object; t.data.materials.append(gold); bpy.ops.object.shade_smooth(); t.rotation_euler = (math.radians(-26), 0, math.radians(12)); t.location = (0, 0, .12)
    bpy.context.view_layer.update()
    for k in range(4):
        w = k * math.pi / 2 + math.pi / 4
        p = t.matrix_world @ Vector((.8 * math.cos(w), .8 * math.sin(w), 0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=p); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
elif ART == 'ritual':
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.27, depth=.72, location=(0, 0, -.18))
    k = bpy.context.object; k.data.materials.append(mat((.98, .9, .78), 0, .45, (1, .7, .4), .06)); bpy.ops.object.shade_smooth()
    m = k.modifiers.new('b', 'BEVEL'); m.width = .04; m.segments = 4
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.018, depth=.12, location=(0, 0, .23)); bpy.context.object.data.materials.append(mat((.12, .08, .06), 0, .7))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.13, location=(0, 0, .45))
    fl = bpy.context.object; fl.scale = (.75, .75, 1.9); bpy.ops.object.shade_smooth()
    fl.data.materials.append(mat((.05, .01, 0), 0, 1, (1, .36, .04), 2.2))
    fl.active_material.blend_method = 'BLEND' if hasattr(fl.active_material, 'blend_method') else None
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.06, location=(0, -.03, .39))
    kern = bpy.context.object; kern.scale = (.7, .7, 1.4); kern.location = (0, -.09, .4); kern.data.materials.append(mat((.05, .03, 0), 0, 1, (1, .8, .35), 3))
    # goldene Schale
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.62, location=(0, 0, -.5))
    s = bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in s.data.vertices: v.select = v.co.z > -.02
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
    s.scale = (1, 1, .42); sm = s.modifiers.new('d', 'SOLIDIFY'); sm.thickness = .04; s.data.materials.append(gold); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=.62, minor_radius=.03, location=(0, 0, -.5)); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
    l = bpy.data.lights.new('f', 'POINT'); l.energy = 30; l.color = (1, .7, .35); lo = bpy.data.objects.new('f', l); sc.collection.objects.link(lo); lo.location = (0, -.3, .45)
else:
    raise SystemExit('unbekannt: ' + ART)

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.7, .5, .3, 1); bg.inputs[1].default_value = .4
for ort, st, gr, fa in (((-3, -6, 2), 2600, 6, (1, .9, .76)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.4
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, .05)
o.rotation_euler = (Vector((0, 0, .05)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
if ART == 'ritual':   # AgX bleicht die Flamme aus; PBR Neutral behaelt das Orange
    sc.view_settings.view_transform = 'Khronos PBR Neutral'
else:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
