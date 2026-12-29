"""Soraya-Planeten, transparent: planeten.py <ziel.png> <kante> <samples> <Sun|Moon|Mercury|...|Pluto> [mondtextur.jpg]
Jeder Planet als kleine Kugel mit eigener Oberflaeche, dazu eine feine goldene Bahn (Soraya-Stil).
Aufruf z. B.: python planeten.py out/sun.png 256 48 Sun"""
import bpy, math, sys
from mathutils import Vector

Z, B, SA, ART = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
MOND = sys.argv[5] if len(sys.argv) > 5 else ""
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
O = bpy.ops.mesh


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def mat(farbe, metall=0, rau=.5, glut=None, st=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True; i = principled(m).inputs
    i['Base Color'].default_value = (*farbe, 1); i['Metallic'].default_value = metall; i['Roughness'].default_value = rau
    if glut: i['Emission Color'].default_value = (*glut, 1); i['Emission Strength'].default_value = st
    return m


def verlauf(m, quelle, stufen, ziel='Base Color', glut=0):
    """Farbverlauf aus einer Textur (stufen = [(pos, (r,g,b)), ...])"""
    nt = m.node_tree; p = principled(m); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = stufen[0][0], (*stufen[0][1], 1)
    e[1].position, e[1].color = stufen[-1][0], (*stufen[-1][1], 1)
    for pos, f in stufen[1:-1]:
        x = e.new(pos); x.color = (*f, 1)
    nt.links.new(quelle, r.inputs[0]); nt.links.new(r.outputs[0], p.inputs[ziel])
    if glut:
        nt.links.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glut
    return r


def rauschen(m, skala, detail=6, verz=0., streck=(1, 1, 1)):
    nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = skala; t.inputs['Detail'].default_value = detail; t.inputs['Distortion'].default_value = verz
    c = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = streck
    nt.links.new(c.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], t.inputs['Vector'])
    return t


def baender(m, stufen, skala=7., verz=3.):
    """Wolkenbaender (Jupiter/Saturn): Wellen in z-Richtung, verwirbelt"""
    nt = m.node_tree; w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.wave_profile = 'SIN'
    w.inputs['Scale'].default_value = skala; w.inputs['Distortion'].default_value = verz; w.inputs['Detail'].default_value = 2; w.inputs['Detail Scale'].default_value = .6
    c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], w.inputs['Vector'])
    return verlauf(m, w.outputs['Fac'], stufen)


def relief(m, staerke=.25, skala=9.):
    nt = m.node_tree; t = rauschen(m, skala, 10, .3); bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = staerke
    nt.links.new(t.outputs[0], bm.inputs['Height']); nt.links.new(bm.outputs[0], principled(m).inputs['Normal'])


def kugel(r, m, ort=(0, 0, 0)):
    O.primitive_uv_sphere_add(segments=128, ring_count=64, radius=r, location=ort)
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def reif(r, d, rot, m):
    O.primitive_torus_add(major_radius=r, minor_radius=d, major_segments=180, minor_segments=20, rotation=rot)
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


gold = mat((.95, .62, .24), 1, .22)
R = .78                                  # Planetenradius
neigung = (math.radians(14), math.radians(-12), 0)   # Bahn leicht schraeg -> Ellipse

if ART == 'Sun':
    m = mat((1, .7, .3)); t = rauschen(m, 5, 8, 1.2)
    verlauf(m, t.outputs[0], [(.3, (.8, .26, .02)), (.55, (1, .52, .1)), (.8, (1, .78, .38))], glut=1.35)
    kugel(R * .92, m)
    # weicher Strahlenkranz: Scheibe mit radialem Leuchten (nur Emission, zur Kamera gedreht)
    kr = bpy.data.materials.new('k'); kr.use_nodes = True; nt = kr.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    co = nt.nodes.new('ShaderNodeTexCoord'); ra = nt.nodes.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements
    e[0].position, e[0].color = 0, (0, 0, 0, 1); e[1].position, e[1].color = .62, (1, 1, 1, 1)
    em.inputs['Color'].default_value = (1, .66, .26, 1); em.inputs['Strength'].default_value = 1.6
    nt.links.new(co.outputs['Object'], gr.inputs['Vector']); nt.links.new(gr.outputs['Fac'], ra.inputs[0])
    nt.links.new(ra.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    O.primitive_circle_add(vertices=96, radius=1.32, fill_type='NGON', location=(0, .9, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(kr)
elif ART == 'Moon':
    m = mat((.8, .78, .74), 0, .92)
    if MOND:
        nt = m.node_tree; img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(MOND)
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['UV'], img.inputs['Vector'])  # UV-Kugel = Kartenprojektion
        nt.links.new(img.outputs['Color'], principled(m).inputs['Base Color'])
        bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .35
        nt.links.new(img.outputs['Color'], bm.inputs['Height']); nt.links.new(bm.outputs[0], principled(m).inputs['Normal'])
    o = kugel(R, m); o.rotation_euler = (0, 0, math.radians(-90))
elif ART == 'Mercury':
    m = mat((.6, .56, .52), 0, .85); t = rauschen(m, 11, 10, .4)
    verlauf(m, t.outputs[0], [(.3, (.24, .22, .21)), (.55, (.56, .52, .48)), (.8, (.78, .74, .68))]); relief(m, .45, 14)
    kugel(R * .8, m)
elif ART == 'Venus':
    m = mat((.95, .82, .55), 0, .55); t = rauschen(m, 3.2, 7, 2.2, (1, 1, 2.2))
    verlauf(m, t.outputs[0], [(.3, (.78, .55, .26)), (.55, (.97, .84, .58)), (.8, (1, .95, .82))])
    kugel(R * .9, m)
elif ART == 'Mars':
    m = mat((.75, .32, .16), 0, .8); t = rauschen(m, 6, 10, .6)
    verlauf(m, t.outputs[0], [(.32, (.36, .12, .06)), (.52, (.72, .30, .13)), (.75, (.92, .55, .32))]); relief(m, .3, 10)
    kugel(R * .84, m)
elif ART == 'Jupiter':
    m = mat((.85, .7, .5), 0, .6)
    baender(m, [(0, (.48, .26, .14)), (.22, (.95, .86, .7)), (.42, (.66, .4, .22)), (.62, (.99, .93, .8)), (.82, (.78, .52, .3)), (1, (.94, .82, .62))], 1.5, 3.2)
    kugel(R, m)
elif ART == 'Saturn':
    m = mat((.9, .78, .55), 0, .6)
    baender(m, [(0, (.72, .55, .32)), (.3, (.97, .89, .68)), (.6, (.8, .64, .4)), (1, (.99, .93, .76))], 1.4, 1.6)
    kugel(R * .74, m)
    ring = mat((.9, .78, .52), .3, .45)
    for rr, d in ((1.0, .08), (1.18, .07), (1.32, .03)):
        o = reif(rr, d, (math.radians(16), math.radians(-14), 0), ring); o.scale = (1, 1, .1)  # flacher Ring, schraeg
elif ART == 'Uranus':
    m = mat((.62, .86, .88), 0, .5); t = rauschen(m, 2.5, 4, .8, (1, 1, 3))
    verlauf(m, t.outputs[0], [(.35, (.42, .72, .78)), (.65, (.72, .92, .93))])
    kugel(R * .82, m)
    o = reif(1.08, .02, (math.radians(10), math.radians(80), 0), mat((.8, .9, .95), .2, .4)); o.scale = (1, 1, .5)
elif ART == 'Neptune':
    m = mat((.2, .35, .85), 0, .5); t = rauschen(m, 3, 6, 1.6, (1, 1, 2.6))
    verlauf(m, t.outputs[0], [(.3, (.06, .12, .45)), (.55, (.18, .34, .82)), (.8, (.5, .66, .98))])
    kugel(R * .82, m)
elif ART == 'Pluto':
    m = mat((.7, .6, .5), 0, .85); t = rauschen(m, 4, 9, .8)
    verlauf(m, t.outputs[0], [(.3, (.34, .26, .22)), (.5, (.66, .55, .45)), (.72, (.93, .86, .76))]); relief(m, .3, 9)
    kugel(R * .62, m)
else:
    raise SystemExit('unbekannt: ' + ART)

# feine goldene Bahn um jeden Planeten (Saturn und Uranus haben ihre eigenen Ringe)
if ART not in ('Saturn', 'Uranus'):
    o = reif(1.22, .018, neigung, gold)

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.05, .035, .06, 1); bg.inputs[1].default_value = .6
for ort, st, gr, fa in (((-4, -5, 3), 900, 1.6, (1, .9, .78)), ((4.5, -2, -1), 260, 2, (.66, .5, 1)), ((2, 4, 2), 380, 1.4, (.8, .62, 1))):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = st; l.shape = 'DISK'; l.size = gr; l.color = fa
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.75
o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -10, 0)
o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = SA; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = Z
bpy.ops.render.render(write_still=True)
