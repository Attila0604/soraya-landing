"""Soraya-Elemente, transparent: elemente.py <ziel.png> <kante> <samples> <fire|earth|air|water>
Feuer = goldene Flamme, Erde = Kristall mit Goldkanten, Luft = goldene Windspiralen, Wasser = Glastropfen.
Gleicher Stil wie planeten.py (Licht, Kamera, feine Goldbahn)."""
import bpy, math, sys
from mathutils import Vector

Z, B, SA, ART = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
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


def flammenglut(unten, oben, st, alpha=1.0):
    """Leuchten mit Farbverlauf von unten nach oben (Objekt-Z), optional durchscheinend"""
    m = bpy.data.materials.new('f'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    co = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.6; mr.inputs['From Max'].default_value = 1.1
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


gold = mat((.95, .62, .24), 1, .22)
neigung = (math.radians(14), math.radians(-12), 0)

if ART == 'fire':
    tropfen(.62, 1.95, (0, 0, -.34), .28); fertig(flammenglut((1, .4, .04), (.75, .07, .01), 1.25, .55))
    tropfen(.38, 1.75, (.02, -.14, -.44), -.2); fertig(flammenglut((1, .8, .3), (1, .46, .06), 1.9))
    tropfen(.17, 1.6, (0, -.24, -.56)); fertig(flammenglut((1, .93, .7), (1, .75, .35), 2.4))
    for x, z, r in ((-.5, .55, .045), (.5, .8, .035), (.22, 1.14, .028)):   # aufsteigende Funken
        O.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=(x, -.2, z)); fertig(flammenglut((1, .6, .15), (1, .5, .1), 3))
elif ART == 'earth':
    O.primitive_ico_sphere_add(subdivisions=1, radius=.62); kr = bpy.context.object; kr.scale = (1, 1, 1.32)
    kr.rotation_euler = (math.radians(8), math.radians(18), math.radians(12))
    fertig(mat((.16, .62, .42), 0, .08, (.05, .3, .18), .35, .55, 1.6), glatt=False)
    bpy.ops.object.duplicate(); kante = bpy.context.object; kante.data.materials.clear(); kante.data.materials.append(gold)
    w = kante.modifiers.new('w', 'WIREFRAME'); w.thickness = .028; w.use_replace = True
elif ART == 'air':
    for k, (hoch, gr, dreh) in enumerate(((.42, .78, 0), (0, .95, 2.1), (-.44, .7, 4.0))):
        pk = []
        n = 70
        for i in range(n + 1):
            t = i / n; w = dreh + t * 1.55 * math.pi; r = gr * (.35 + .65 * t)
            dick = math.sin(math.pi * min(1, t * 1.15)) ** .7 + .05
            pk.append((r * math.cos(w), r * math.sin(w) * .3, hoch + .18 * math.sin(w), dick))
        linie(pk, .055, gold)
    O.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.26, location=(0, 0, 0)); fertig(mat((.88, .9, 1), 0, .1, (.75, .8, 1), .8, .6))
elif ART == 'water':
    tropfen(.6, 1.75, (0, 0, -.3)); fertig(mat((.42, .68, 1), 0, .02, (.08, .2, .55), .45, .92, 1.33))
    O.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.07, location=(-.2, -.55, .05)); fertig(flammenglut((1, 1, 1), (1, 1, 1), 6))
    for x, z, r in ((.62, -.62, .09), (-.6, .62, .06)):                     # kleine Tropfen daneben
        tropfen(r, 1.6, (x, 0, z)); fertig(mat((.42, .68, 1), 0, .02, (.08, .2, .55), .45, .92, 1.33))
else:
    raise SystemExit('unbekannt: ' + ART)

if ART != 'air':                  # Luft hat ihre eigenen Spiralen
    reif(1.22, .018, neigung, gold)   # feine Goldbahn wie bei den Planeten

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
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
