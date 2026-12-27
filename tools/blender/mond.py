"""Goldene Armillarsphaere mit Tierkreis und Mond, nahtlose Schleife. szene.py <ordner> <breite> <samples> <bilder> [einzelbild]"""
import bpy, math, random, sys
from mathutils import Vector
O,B,SA,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); ART=sys.argv[6]; EINZEL=int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5]!='0' else None
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(name,farbe,metall=0,rau=.5,glut=None,staerke=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*farbe,1); p.inputs['Metallic'].default_value=metall; p.inputs['Roughness'].default_value=rau
    if glut: p.inputs['Emission Color'].default_value=(*glut,1); p.inputs['Emission Strength'].default_value=staerke
    return m,p
gold,_=mat('gold',(.95,.62,.24),1,.22); mond,mp=mat('mond',(.92,.86,.76),0,.85,(1,.86,.62),.03); stern,_=mat('stern',(1,1,1),0,.5,(1,.88,.7),9)
nt=mond.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.6; no.inputs['Detail'].default_value=9
ra=nt.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.40; ra.color_ramp.elements[0].color=(.34,.28,.30,1); ra.color_ramp.elements[1].position=.60; ra.color_ramp.elements[1].color=(.95,.88,.76,1)
bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.08
tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector']); f=no.outputs[0]
nt.links.new(f,ra.inputs[0]); nt.links.new(ra.outputs[0],mp.inputs['Base Color']); nt.links.new(ra.outputs[0],mp.inputs['Emission Color']); nt.links.new(f,bu.inputs['Height']); nt.links.new(bu.outputs[0],mp.inputs['Normal'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.78); mo=bpy.context.object; mo.data.materials.append(mond); bpy.ops.object.shade_smooth()
def leer(rot): bpy.ops.object.empty_add(); e=bpy.context.object; e.rotation_euler=rot; return e
def ring(r,d,eltern,flach=1):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=d,major_segments=160,minor_segments=20); o=bpy.context.object; o.scale.z=flach; o.data.materials.append(gold); bpy.ops.object.shade_smooth(); o.parent=eltern; return o
def drehe(o,achse,runden):
    s=o.rotation_euler[achse]
    for b,w in ((1,s),(N+1,s+2*math.pi*runden)): o.rotation_euler[achse]=w; o.keyframe_insert('rotation_euler',index=achse,frame=b)
    a=o.animation_data.action
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
# Tierkreis: zwei Reifen mit 12 Zeichen dazwischen, fast frontal
kipp=leer((math.radians(90),0,0)); rad=leer((0,0,0)); rad.parent=kipp
ring(2.05,.035,rad); ring(1.55,.022,rad)
font=bpy.data.fonts.load('/home/user/soraya-agent/fonts/NotoSansSymbols-Zodiac.ttf')
for i in range(12):
    a=2*math.pi*i/12
    cu=bpy.data.curves.new('z','FONT'); cu.body=chr(0x2648+i); cu.font=font; cu.size=.40; cu.extrude=.02; cu.bevel_depth=.006; cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new('z',cu); sc.collection.objects.link(o); o.data.materials.append(gold); o.parent=rad; o.location=(1.8*math.cos(a),1.8*math.sin(a),0); o.rotation_euler=(0,0,a-math.pi/2)
    b=a+math.pi/12; bpy.ops.mesh.primitive_cylinder_add(radius=.012,depth=.5); s=bpy.context.object; s.data.materials.append(gold); s.parent=rad; s.location=(1.8*math.cos(b),1.8*math.sin(b),0); s.rotation_euler=(0,math.pi/2,b)
drehe(rad,2,1/12)                                   # ein Zeichen weiter = nahtlos (bis auf das Symbol)
for r,d,rot,ach,u in ((1.28,.018,(math.radians(60),math.radians(25),0),2,1),(1.12,.014,(math.radians(100),math.radians(-35),0),0,1)):
    e=leer(rot); g=leer((0,0,0)); g.parent=e; o=ring(r,d,g); drehe(g,ach,u)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.06); k=bpy.context.object; k.data.materials.append(gold); bpy.ops.object.shade_smooth(); k.parent=g; k.location=(r,0,0)
drehe(mo,2,0)
random.seed(7)
bpy.ops.mesh.primitive_ico_sphere_add(radius=1); vor=bpy.context.object; vor.data.materials.append(stern); vor.location=(0,50,0)
for i in range(170):
    o=vor.copy(); sc.collection.objects.link(o); o.location=(random.uniform(-7,7),random.uniform(5,11),random.uniform(-11,11)); g=random.choice([.005,.007,.010,.016]); o.scale=(g,)*3
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; wn=w.node_tree; bg=next(n for n in wn.nodes if n.type=='BACKGROUND')
co=wn.nodes.new('ShaderNodeTexCoord'); n2=wn.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.7; n2.inputs['Detail'].default_value=6; r2=wn.nodes.new('ShaderNodeValToRGB')
e=r2.color_ramp.elements; e[0].position=.38; e[0].color=(.004,.002,.013,1); e[1].position=.75; e[1].color=(.045,.012,.10,1)
wn.links.new(co.outputs['Generated'],n2.inputs['Vector']); wn.links.new(n2.outputs[0],r2.inputs[0]); wn.links.new(r2.outputs[0],bg.inputs[0])
def licht(ort,staerke,groesse,farbe):
    l=bpy.data.lights.new('l','AREA'); l.energy=staerke; l.size=groesse; l.color=farbe; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=ort; o.rotation_euler=(-Vector(ort)).to_track_quat('-Z','Y').to_euler()
licht((-4,-4,4),520,3,(1,.84,.62)); licht((4.5,-2,-2),260,4,(.55,.35,1)); licht((0,-6,-5),120,5,(1,.7,.5)); licht((2,4,5),300,2,(.8,.6,1))
c=bpy.data.cameras.new('c'); c.lens=50; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); co.location=(0,-11.4,.0); co.rotation_euler=(math.pi/2,0,0); c.shift_y=0; c.type="ORTHO"; c.ortho_scale=4.4 if ART=="rad" else 2.9; sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SA; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.use_persistent_data=True
sc.render.resolution_x=B; sc.render.resolution_y=B; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.film_transparent=True

for o in list(sc.objects):
    if o.type in('LIGHT','CAMERA'): continue
    stern_=o.type=='MESH' and o.data.materials and o.data.materials[0].name=='stern'
    e=o
    while e.parent: e=e.parent
    imrad=e==kipp
    if stern_ or (ART=='rad')!=imrad: o.hide_render=True
sc.frame_start=1; sc.frame_end=N; sc.render.fps=20
if EINZEL: sc.frame_set(EINZEL); sc.render.filepath=f'{O}/bild.png'; bpy.ops.render.render(write_still=True)
else: sc.render.filepath=f'{O}/b_'; bpy.ops.render.render(animation=True)
