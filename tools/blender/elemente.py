"""Soraya-Elemente, transparent: elemente.py <ziel.png> <kante> <samples> <fire|earth|air|water>
Feuer = Flamme mit mehreren Zungen in goldener Feuerschale, Erde = Smaragd-Kristalle auf einem Stein,
Luft = Wolke mit goldenen Windwirbeln, Wasser = Glastropfen ueber Wasserringen in goldener Schale.
Gleicher Stil wie planeten.py (Licht, Kamera).
Optional 5. Wert: Phase 0..1 fuer bewegte Fassungen (nahtlose Schleife)."""
import bpy, bmesh, math, random, sys
from mathutils import Vector

Z, B, SA, ART = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
PH = float(sys.argv[5]) if len(sys.argv) > 5 else 0.
WI = 2 * math.pi * PH
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
O = bpy.ops.mesh


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def mat(farbe, metall=0, rau=.5, glut=None, st=0, trans=0, ior=1.45):
    m = bpy.data.materials.new('m'); m.use_nodes = True; i = principled(m).inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    i['Transmission Weight'].default_value = trans; i['IOR'].default_value = ior
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


def flammenglut(unten, oben, st, alpha=1.0, von=-.6, bis=1.1):
    """Leuchten mit Farbverlauf von unten nach oben (Objekt-Z), optional durchscheinend"""
    m = bpy.data.materials.new('f'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    co = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = von; mr.inputs['From Max'].default_value = bis
    ra = nt.nodes.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements
    e[0].position, e[0].color = 0, (*unten, 1); e[1].position, e[1].color = 1, (*oben, 1)
    nt.links.new(co.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs[0], ra.inputs[0]); nt.links.new(ra.outputs[0], em.inputs['Color'])
    em.inputs['Strength'].default_value = st
    if alpha < 1:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader')
        fr = nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = .5
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
        mx.inputs[1].default_value = -(1 - alpha); mx.inputs[2].default_value = 1.0
        nt.links.new(fr.outputs['Facing'], mx.inputs[0])
        nt.links.new(mx.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m


def fertig(m, glatt=True):
    o = bpy.context.object; o.data.materials.append(m)
    if glatt: bpy.ops.object.shade_smooth()
    return o


def tropfen(r, hoehe=1.6, ort=(0, 0, 0), biege=0.):
    """Kugel, deren obere Haelfte zu einer Spitze ausgezogen ist (Tropfen/Flamme); biege = Spitze zur Seite"""
    O.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co
        if z > 0:
            f = math.sqrt(max(0., (1 - z) / (1 + z)))
            v.co = (x * f + biege * z * z, y * f, z * hoehe)
    o.scale = (r, r, r); o.location = ort
    return o


def reif(r, d, rot, m):
    O.primitive_torus_add(major_radius=r, minor_radius=d, major_segments=180, minor_segments=20, rotation=rot)
    return fertig(m)


def linie(punkte, dicke, m):
    """Goldlinie durch Punkte (x, z, radius) in der Bildebene, mit spitz zulaufenden Enden"""
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = dicke; cu.bevel_resolution = 6
    sp = cu.splines.new('POLY'); sp.points.add(len(punkte) - 1)
    for q, (x, y, z, rr) in zip(sp.points, punkte):
        q.co = (x, y, z, 1); q.radius = rr
    o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); o.data.materials.append(m)
    return o



def netz(name, punkte, flaechen, m, ort=(0, 0, 0), rot=(0, 0, 0), glatt=False):
    me = bpy.data.meshes.new(name); me.from_pydata(punkte, [], flaechen); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = ort; o.rotation_euler = rot
    me.materials.append(m)
    if glatt:
        for p in me.polygons: p.use_smooth = True
    return o


def flamme(hoehe, breite, ort, schwung=0., phase=0., m=None):
    """Flammenzunge: runder Fuss, schlanke, leicht geschwungene Spitze"""
    O.primitive_uv_sphere_add(segments=72, ring_count=56, radius=1, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        x, y, z = v.co
        if z <= 0:
            v.co = (x * breite, y * breite * .75, z * breite * .8)
        else:
            t = z; rho = math.sqrt(max(0., 1 - t * t)) or 1e-6
            p = (1 - t) ** 1.25 * (1 + 1.1 * t) / max(rho, 1e-6) * rho
            f = p / max(rho, 1e-6) if rho > 1e-6 else 0
            k = breite * (1 - t) ** 1.25 * (1 + 1.1 * t)
            nx, ny = (x / rho * k if rho > 1e-6 else 0), (y / rho * k * .75 if rho > 1e-6 else 0)
            nx += schwung * t * t * hoehe * .35 + .05 * math.sin(t * 7 + phase) * t * hoehe
            v.co = (nx, ny, t * hoehe)
    o.location = ort; bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    return o


def schale(r, tief, z, rand=.03):
    """goldene Schale: halbe Kugel (offen nach oben) mit Rand"""
    O.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=(0, 0, 0))
    o = bpy.context.object; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > .001], context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.scale = (r, r, tief); o.location = (0, 0, z)
    so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .04; bpy.ops.object.shade_smooth(); o.data.materials.append(gold)
    O.primitive_torus_add(major_radius=r, minor_radius=rand, major_segments=128, minor_segments=24, location=(0, 0, z))
    fertig(gold)
    return o


gold = mat((.95, .62, .24), 1, .2)
random.seed(7)

if ART == 'fire':
    schale(.66, .34, -.62)
    O.primitive_cylinder_add(vertices=64, radius=.1, depth=.3, location=(0, 0, -1.08)); fertig(gold)
    O.primitive_cylinder_add(vertices=64, radius=.3, depth=.05, location=(0, 0, -1.23)); fertig(gold)
    aussen = flammenglut((.85, .03, .0), (1, .22, .0), 1.1, .92, -.4, 1.5)
    mitte = flammenglut((1, .2, .0), (1, .5, .02), 1.7, 1, -.3, 1.2)
    kern = flammenglut((1, .5, .05), (1, .82, .3), 2.6, 1, -.2, .8)
    for x, h, b, sw, ph in ((0, 1.85, .34, .05, 0), (-.3, 1.2, .24, -.55, 1.3), (.31, 1.32, .25, .5, 2.6),
                            (-.5, .72, .15, -.7, .4), (.52, .8, .16, .75, 3.3)):
        flamme(h * (1 + .07 * math.sin(WI + ph * 2)), b, (x, .05, -.62), sw + .12 * math.sin(WI + ph), ph + WI, aussen)
    for x, h, b, sw, ph in ((0, 1.35, .24, -.08, 1.1), (-.2, .82, .16, -.35, 2.2), (.21, .9, .16, .32, .7)):
        flamme(h * (1 + .09 * math.sin(WI * 2 + ph)), b, (x, -.06, -.6), sw + .1 * math.sin(WI + ph + 1), ph + WI * 2, mitte)
    flamme(.8 * (1 + .1 * math.sin(WI * 3)), .14, (0, -.16, -.58), .05, 2.0 + WI * 3, kern)
    for k, (x, z, r) in enumerate(((-.42, .62, .035), (.46, .9, .03), (.18, 1.22, .024), (-.15, 1.08, .02))):   # aufsteigende Funken
        z = .2 + ((z - .2 + PH * 1.1) % 1.1)
        O.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r * (1.25 - (z - .2) / 1.1 * .6), location=(x + .06 * math.sin(WI + k), -.2, z)); fertig(flammenglut((1, .65, .2), (1, .6, .2), 5))
elif ART == 'earth':
    O.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(0, 0, 0)); st = bpy.context.object
    for v in st.data.vertices:
        x, y, z = v.co; n = 1 + .12 * math.sin(5 * x + 2 * y) * math.cos(4 * y - 3 * z) + .06 * math.sin(11 * z + 7 * x)
        v.co = (x * n * .92, y * n * .62, z * n * .34)
    st.location = (0, .1, -.78); fertig(mat((.2, .16, .2), 0, .85), glatt=False)
    smaragd = mat((.02, .5, .24), 0, .06, (.01, .26, .1), .6, .55, 1.57)
    hell = mat((.18, .78, .45), 0, .05, (.05, .45, .22), .8, .45, 1.57)
    def kristall(r, h, ort, rot, m):
        ps = [(r * math.cos(k * math.pi / 3), r * math.sin(k * math.pi / 3), 0) for k in range(6)]
        ps += [(r * math.cos(k * math.pi / 3), r * math.sin(k * math.pi / 3), h) for k in range(6)]
        ps += [(0, 0, h + r * 1.5), (0, 0, -.02)]
        f = [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)]
        f += [(6 + k, 6 + (k + 1) % 6, 12) for k in range(6)] + [((k + 1) % 6, k, 13) for k in range(6)]
        return netz('k', ps, f, m, ort, rot)
    for r, h, x, y, z, rx, ry, m in ((.2, 1.05, 0, 0, -.72, 0, 3, smaragd), (.15, .7, -.32, -.08, -.7, 0, -24, smaragd),
                                     (.14, .62, .33, -.05, -.72, 0, 27, hell), (.1, .4, -.56, -.15, -.72, 6, -46, hell),
                                     (.1, .42, .58, -.12, -.74, -4, 48, smaragd), (.08, .28, .16, -.3, -.72, -12, 14, hell)):
        kristall(r, h, (x, y, z), (math.radians(rx), math.radians(ry), math.radians(random.uniform(0, 60))), m)
    for x, z in ((-.2, -.6), (.42, -.64), (-.66, -.7)):                     # Goldkoerner im Stein
        O.primitive_ico_sphere_add(subdivisions=1, radius=.045, location=(x, -.26, z)); fertig(gold, glatt=False)
elif ART == 'air':
    mb = bpy.data.metaballs.new('w'); mb.resolution = .03; mb.render_resolution = .015; mb.threshold = .6
    for x, z, r in ((-.42, .32, .42), (0, .5, .52), (.42, .34, .44), (.7, .14, .3), (-.72, .12, .3), (-.2, .12, .38), (.22, .12, .38)):
        e = mb.elements.new(); e.co = (x, .25, z); e.radius = r
    wo = bpy.data.objects.new('w', mb); sc.collection.objects.link(wo)
    mb.materials.append(mat((.92, .9, 1), 0, .9, (.8, .78, 1), .35))
    for hoch, x0, xs, R, dreh in ((-.18, -1.15, .28, .26, 1.55), (-.52, -.95, .55, .2, 1.5), (-.84, -1.2, -.05, .16, 1.45)):
        pk = []
        n0 = 30
        for i in range(n0):
            t = i / n0; pk.append((x0 + (xs - x0) * t, -.45, hoch, .35 + .65 * min(1, t * 2.2)))
        n1 = 60
        for i in range(n1 + 1):
            t = i / n1; th = -math.pi / 2 + t * dreh * math.pi; r = R * (1 - .62 * t)
            pk.append((xs + r * math.cos(th), -.45, hoch + R + r * math.sin(th), 1 - .8 * t))
        linie(pk, .062, gold)
elif ART == 'water':
    kipp = (math.radians(24), 0, 0)
    ps, fl = [(0, 0, 0)], []
    RI, SE, R = 44, 128, .8
    for i in range(1, RI + 1):
        r = R * i / RI
        for k in range(SE):
            w = 2 * math.pi * k / SE
            ps.append((r * math.cos(w), r * math.sin(w), .07 * math.cos(r * 20 - WI) * math.exp(-r * 1.1)))
    for k in range(SE):
        fl.append((0, 1 + k, 1 + (k + 1) % SE))
    for i in range(1, RI):
        a, b = 1 + (i - 1) * SE, 1 + i * SE
        for k in range(SE):
            fl.append((a + k, a + (k + 1) % SE, b + (k + 1) % SE, b + k))
    wasser = mat((.06, .32, .9), 0, .04, (.02, .12, .5), .9, .55, 1.33)
    netz('wa', ps, fl, wasser, (0, 0, -.62), kipp, glatt=True)
    O.primitive_torus_add(major_radius=.84, minor_radius=.04, major_segments=128, minor_segments=24, location=(0, 0, -.62), rotation=kipp); fertig(gold)
    O.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=(0, 0, 0)); sch = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(sch.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > .001], context='VERTS'); bm.to_mesh(sch.data); bm.free()
    sch.scale = (.84, .84, .3); sch.location = (0, 0, -.62); sch.rotation_euler = kipp
    so = sch.modifiers.new('s', 'SOLIDIFY'); so.thickness = .04; bpy.ops.object.shade_smooth(); sch.data.materials.append(gold)
    tropfen(.3, 1.8, (0, -.1, .3 + .07 * math.sin(WI))); fertig(mat((.42, .7, 1), 0, .02, (.1, .26, .62), .6, .9, 1.33))
    O.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.05, location=(-.1, -.38, .36 + .07 * math.sin(WI))); fertig(flammenglut((1, 1, 1), (1, 1, 1), 6))
    for x, z, r in ((-.42, -.32, .045), (.44, -.26, .038), (.24, -.12, .028)):     # kleine Spritzer
        O.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=(x, -.3, z)); fertig(mat((.42, .7, 1), 0, .02, (.1, .26, .62), .6, .9, 1.33))
else:
    raise SystemExit('unbekannt: ' + ART)

if ART == 'earth' and PH:
    from mathutils import Matrix
    for ob in list(sc.objects):
        ob.matrix_world = Matrix.Rotation(WI, 4, 'Z') @ ob.matrix_world
elif ART == 'air' and PH:
    for ob in list(sc.objects):
        if ob.type == 'META':
            ob.location.z += .04 * math.sin(WI); ob.location.x += .03 * math.cos(WI)
        else:
            ob.location.x += .06 * math.sin(WI)

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.08, .05, .12, 1); bg.inputs[1].default_value = .9
for ort, st, gr, fa in (((-4, -5, 3), 900, 1.6, (1, .9, .78)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.75
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 12
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
if ART in ('fire', 'water'):          # kraeftige Farben fuer Flamme und Wasser (AgX bleicht Leuchten aus)
    sc.view_settings.look = 'AgX - Punchy'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
