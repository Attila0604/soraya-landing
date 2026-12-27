"""Facebook-Titelbild (transparent, Hintergrund kommt aus hintergrund.py): titel.py <ziel.png> <breite> <samples>"""
import bpy,math,random,sys
from mathutils import Vector
Z,B,SA=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F='/home/user/soraya-agent/fonts/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; O=bpy.ops.mesh
def mat(farbe,metall=0,rau=.5,glut=None,st=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); i=p.inputs
    i['Base Color'].default_value=(*farbe,1); i['Metallic'].default_value=metall; i['Roughness'].default_value=rau
    if glut: i['Emission Color'].default_value=(*glut,1); i['Emission Strength'].default_value=st
    return m,p
gold,_=mat((1,.72,.34),1,.17); goldm,_=mat((.95,.60,.22),1,.30); emaille,ep=mat((.022,.007,.06),0,.28,(.06,.018,.16),.25); ep.inputs['Coat Weight'].default_value=.6
stern,_=mat((1,1,1),0,.5,(1,.84,.55),16)
mond,mp=mat((.5,.45,.5),0,.95); nt=mond.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord')
def noise(s,d): n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; nt.links.new(tc.outputs['Object'],n.inputs['Vector']); return n
n1=noise(.9,10); ra=nt.nodes.new('ShaderNodeValToRGB'); e=ra.color_ramp.elements; e[0].position=.40; e[0].color=(.20,.15,.22,1); e[1].position=.62; e[1].color=(.92,.82,.72,1); nt.links.new(n1.outputs[0],ra.inputs[0]); nt.links.new(ra.outputs[0],mp.inputs['Base Color'])
vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=3.2; nt.links.new(tc.outputs['Object'],vo.inputs['Vector']); vr=nt.nodes.new('ShaderNodeValToRGB'); e=vr.color_ramp.elements; e[0].position=.0; e[0].color=(.35,)*3+(1,); e[1].position=.36; e[1].color=(.6,)*3+(1,); x=e.new(.26); x.color=(.9,)*3+(1,); x=e.new(.18); x.color=(.4,)*3+(1,)
nt.links.new(vo.outputs[0],vr.inputs[0]); b1=nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.5; b1.inputs['Distance'].default_value=.10; nt.links.new(vr.outputs[0],b1.inputs['Height']); n3=noise(7,12); b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.5; b2.inputs['Distance'].default_value=.06; nt.links.new(n3.outputs[0],b2.inputs['Height']); nt.links.new(b1.outputs[0],b2.inputs['Normal']); nt.links.new(b2.outputs[0],mp.inputs['Normal'])
def fertig(m):
    o=bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def kugel(r,ort,m,el=None): O.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=ort); o=fertig(m); o.parent=el; return o
def reif(r,d,el,z=0): O.primitive_torus_add(major_radius=r,minor_radius=d,major_segments=256,minor_segments=20,location=(0,0,z)); o=fertig(gold); o.parent=el; return o
M=(0,3.2,.60); mo=kugel(1.90,M,mond); mo.rotation_euler=(.4,.2,1.1)
bpy.ops.object.empty_add(location=(M[0],M[1],.30)); k=bpy.context.object; k.rotation_euler=(math.radians(17),math.radians(-5),0)
RI,RA=3.75,4.95
# Emaille-Ring
me=bpy.data.meshes.new('r'); n=256; v=[];f=[]
for h in (-.05,.0):
    for r in (RI,RA): v+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),h) for i in range(n)]
for i in range(n):
    j=(i+1)%n; f+=[(2*n+i,3*n+i,3*n+j,2*n+j),(i,j,n+j,n+i),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)]
me.from_pydata(v,[],f); o=bpy.data.objects.new('r',me); sc.collection.objects.link(o); o.data.materials.append(emaille); o.parent=k
reif(RI,.055,k); reif(RA,.07,k); reif(RI+.13,.014,k,.01); reif(RA-.15,.014,k,.01)
font=bpy.data.fonts.load(F+'NotoSansSymbols-Zodiac.ttf'); rm=(RI+RA)/2
for i in range(12):
    a=-math.pi/2+2*math.pi*(i-7)/12+math.pi/12
    cu=bpy.data.curves.new('z','FONT'); cu.body=chr(0x2648+i); cu.font=font; cu.size=.98; cu.extrude=.045; cu.bevel_depth=.014; cu.bevel_resolution=3; cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new('z',cu); sc.collection.objects.link(o); o.data.materials.append(gold); o.parent=k; o.location=(rm*math.cos(a),rm*math.sin(a),.05); o.rotation_euler=(0,0,a+math.pi/2)
    b=a+math.pi/12; O.primitive_cylinder_add(radius=.016,depth=RA-RI); s=fertig(gold); s.parent=k; s.location=(rm*math.cos(b),rm*math.sin(b),.02); s.rotation_euler=(0,math.pi/2,b)
    for q in range(1,6):
        w=b+q*math.pi/36; kugel(.022,((RA-.075)*math.cos(w),(RA-.075)*math.sin(w),.03),gold,k)
def schrift(t,datei,groesse,ort,ex,bev,sp,m,xs=1):
    cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.font=bpy.data.fonts.load(datei if '/' in datei else F+datei); cu.size=groesse; cu.extrude=ex; cu.bevel_depth=bev; cu.bevel_resolution=5; cu.space_character=sp; cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); o.data.materials.append(m); o.location=ort; o.rotation_euler=(math.pi/2,0,0); return o
sg,sp_=mat((1,.74,.36),.9,.27,(1,.6,.2),1); nt=sg.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); vr=nt.nodes.new('ShaderNodeValToRGB'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.52; mr.inputs[2].default_value=.52
e=vr.color_ramp.elements; e[0].color=(.34,.14,.03,1); e[1].color=(1,.88,.58,1); x=e.new(.34); x.color=(.66,.36,.10,1); x=e.new(.66); x.color=(1,.80,.42,1)
nt.links.new(tc.outputs['Object'],sx.inputs[0]); nt.links.new(sx.outputs[1],mr.inputs[0]); nt.links.new(mr.outputs[0],vr.inputs[0]); nt.links.new(vr.outputs[0],sp_.inputs['Emission Color']); sp_.inputs['Emission Strength'].default_value=.62
schrift('SORAYA','./cinzel-glatt.ttf',1.50,(0.06,-2.2,.66),.09,.026,1.12,sg)
# Planeten links und rechts (nur am PC zu sehen)
viol,vp=mat((.22,.07,.42),0,.45,(.16,.04,.34),.15); nt=viol.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.inputs['Scale'].default_value=1.6; wv.inputs['Distortion'].default_value=3; wv.inputs['Detail'].default_value=4; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.10,.025,.24,1); cr.color_ramp.elements[1].color=(.34,.12,.42,1); nt.links.new(tc.outputs['Object'],wv.inputs['Vector']); nt.links.new(wv.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],vp.inputs['Base Color'])
p=kugel(.62,(-6.1,3,1.55),viol); p.rotation_euler=(.35,.4,0)
bpy.ops.object.empty_add(location=(-6.1,3,1.55)); e2=bpy.context.object; e2.rotation_euler=(math.radians(18),math.radians(24),0)
for r,d in ((.92,.022),(1.02,.040),(1.13,.014)): reif(r,d,e2)
kugel(.30,(6.35,2,1.75),goldm); kugel(.13,(5.6,1,.95),viol); kugel(.10,(-4.9,1,.55),goldm)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=next(x for x in n.nodes if x.type=='BACKGROUND'); t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=2.4; t.inputs['Detail'].default_value=3; r=n.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.43; e[0].color=(.018,.008,.03,1); e[1].position=.62; e[1].color=(.62,.40,.24,1); x=e.new(.52); x.color=(.10,.04,.20,1); c=n.nodes.new('ShaderNodeTexCoord')
n.links.new(c.outputs['Generated'],t.inputs['Vector']); n.links.new(t.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.8
w.cycles_visibility.diffuse=False
def licht(ort,ziel,st,gr,fa,typ='AREA'):
    l=bpy.data.lights.new('l',typ); l.energy=st; l.color=fa
    if typ=='AREA': l.shape='DISK'; l.size=gr
    o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=ort; o.rotation_euler=(Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); return o
licht((-3.5,7.2,9.5),M,9000,2.2,(1,.84,.64)); licht((7,6.5,3),M,1500,3,(.50,.28,1))      # Mond: Licht von hinten oben, unten dunkel
licht((-5,-9,6),(0,-2,.5),560,2.2,(1,.92,.80)); licht((6,-9,3),(0,-2,.4),300,2,(1,.84,.68)); licht((0,-8,-4),(0,-1,-.5),160,4,(.75,.5,1)); licht((0,-6,7),(0,-1,-1),170,3,(1,.9,.75))
vorn=bpy.data.collections.new('vorn'); nurm=bpy.data.collections.new('nurm'); nurm.objects.link(mo); fl=licht((1,-6,-1),M,260,5,(.42,.24,1))
for q in sc.objects:
    if q.type in('MESH','FONT') and q!=mo: vorn.objects.link(q)
for q in sc.objects:
    if q.type=='LIGHT' and q.location.y<0 and q!=fl: q.light_linking.receiver_collection=vorn
fl.light_linking.receiver_collection=nurm
c=bpy.data.cameras.new('c'); c.lens=50; c.sensor_width=36; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=(0,-17.2,1.15); o.rotation_euler=(Vector((0,0,.10))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.samples=SA; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.film_transparent=True; sc.render.resolution_x=B; sc.render.resolution_y=round(B*315/851); sc.view_settings.view_transform='Khronos PBR Neutral'; sc.render.filepath=Z
bpy.ops.render.render(write_still=True)
