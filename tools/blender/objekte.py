"""Einzelne Soraya-Objekte, transparent: ding.py <ziel.png> <kante> <samples> <kugel|ringe|portal|zeichen:N>"""
import bpy,math,random,sys
from mathutils import Vector
Z,B,SA,ART=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; N=int(sys.argv[5]) if len(sys.argv)>5 else 0; VON,BIS=(int(sys.argv[6]),int(sys.argv[7])) if N else (0,0); TUN=[]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; O=bpy.ops.mesh
def mat(farbe,metall=0,rau=.5,glut=None,st=0,trans=0,alpha=1):
    m=bpy.data.materials.new('m'); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); i=p.inputs
    i['Base Color'].default_value=(*farbe,1); i['Metallic'].default_value=metall; i['Roughness'].default_value=rau; i['Transmission Weight'].default_value=trans; i['IOR'].default_value=1.45; i['Alpha'].default_value=alpha
    if glut: i['Emission Color'].default_value=(*glut,1); i['Emission Strength'].default_value=st
    return m
gold=mat((.95,.62,.24),1,.2); stern=mat((1,1,1),0,.5,(1,.86,.6),14)
def fertig(m,glatt=True):
    o=bpy.context.object; o.data.materials.append(m)
    if glatt: bpy.ops.object.shade_smooth()
    return o
def reif(r,d,ort=(0,0,0),rot=(0,0,0),m=gold): O.primitive_torus_add(major_radius=r,minor_radius=d,major_segments=160,minor_segments=28,location=ort,rotation=rot); return fertig(m)
def kugel(r,ort,m): O.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=ort); return fertig(m)
def funkel(r,ort,m=None):          # vierzackiger Stern
    v=[];n=8
    for k in range(n): a=math.pi/2+2*math.pi*k/n; q=r if k%2==0 else r*.22; v.append((q*math.cos(a),0,q*math.sin(a)))
    v+=[(0,-r*.12,0),(0,r*.12,0)]; f=[(k,(k+1)%n,n) for k in range(n)]+[((k+1)%n,k,n+1) for k in range(n)]
    me=bpy.data.meshes.new('s'); me.from_pydata(v,[],f); o=bpy.data.objects.new('s',me); sc.collection.objects.link(o); o.location=ort; o.data.materials.append(m or gold); return o
skala=3.0; random.seed(4)
if ART=='kugel':
    nebel=mat((.10,.03,.22),0,.6,(.30,.09,.62),.5); nt=nebel.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.9; t.inputs['Detail'].default_value=8; t.inputs['Distortion'].default_value=1.4; r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=.36; e[0].color=(.010,.004,.035,1); e[1].position=.70; e[1].color=(.36,.11,.62,1); x=e.new(.54); x.color=(.055,.016,.16,1)
    c=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); nt.links.new(c.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],t.inputs['Vector']); TUN.append(lambda w: setattr(mp.inputs['Location'],'default_value',(.22*math.cos(w),.22*math.sin(w),.10*math.sin(w)))); nt.links.new(t.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],p.inputs['Emission Color']); nt.links.new(r.outputs[0],p.inputs['Base Color'])
    i=p.inputs; i['Coat Weight'].default_value=1; i['Coat Roughness'].default_value=.03; i['Emission Strength'].default_value=.9
    kugel(1.0,(0,0,.22),nebel)
    for _ in range(46):
        a,b=random.uniform(-1.1,1.1),random.uniform(-1.0,1.1); O.primitive_ico_sphere_add(radius=random.choice([.007,.010,.016]),location=(1.012*math.sin(a)*math.cos(b),-1.012*math.cos(a)*math.cos(b),.22+1.012*math.sin(b))); fertig(stern)
    fu=funkel(.17,(-.12,-1.06,.42),stern); TUN.append(lambda w: setattr(fu,'scale',(1+.28*math.sin(2*w),)*3))
    for z,rr,d in ((-.80,.66,.055),(-.93,.60,.035),(-1.10,.80,.06)): reif(rr,d,(0,0,z))
    O.primitive_cone_add(vertices=96,radius1=.76,radius2=.58,depth=.26,location=(0,0,-.98)); fertig(gold)
elif ART=='ringe':
    r1=reif(.80,.085,(-.46,0,0),(math.radians(78),math.radians(14),math.radians(16))); r2=reif(.80,.085,(.46,0,0),(math.radians(78),math.radians(-14),math.radians(-28)))
    TUN.append(lambda w: (setattr(r1,'rotation_euler',(math.radians(78+6*math.sin(w)),math.radians(14),math.radians(16+15*math.sin(w)))),setattr(r2,'rotation_euler',(math.radians(78-6*math.sin(w)),math.radians(-14),math.radians(-28-15*math.sin(w))))))
    f3=funkel(.20,(0,-.55,1.02)); TUN.append(lambda w: setattr(f3,'scale',(1+.22*math.sin(2*w),)*3)); funkel(.09,(1.28,-.2,.72)); funkel(.07,(-1.28,-.2,-.70)); skala=3.1
elif ART=='portal':
    def bogen(b,h,d):
        cu=bpy.data.curves.new('b','CURVE'); cu.dimensions='3D'; cu.bevel_depth=d; cu.bevel_resolution=8; sp=cu.splines.new('POLY')
        pk=[(-b,-h)]+[(-b*math.cos(math.pi*k/48),b*math.sin(math.pi*k/48)*1.12) for k in range(49)]+[(b,-h)]; sp.points.add(len(pk)-1)
        for q,(x,z) in zip(sp.points,pk): q.co=(x,0,z,1)
        o=bpy.data.objects.new('b',cu); sc.collection.objects.link(o); o.data.materials.append(gold); return pk
    bogen(.98,1.15,.055); pk=bogen(.84,1.15,.026)
    tief=mat((.018,.006,.05),0,.45,(.05,.014,.14),.30); me=bpy.data.meshes.new('f'); me.from_pydata([(x,.12,z) for x,z in pk],[],[tuple(range(len(pk)))]); o=bpy.data.objects.new('f',me); sc.collection.objects.link(o); o.data.materials.append(tief)
    for k in range(13):
        a=math.radians(12+13*k); l=min(.98,.66/max(.01,abs(math.cos(a)))); O.primitive_cylinder_add(radius=.006,depth=l,location=(math.cos(a)*(l/2+.12),.09,-1.12+math.sin(a)*(l/2+.12)),rotation=(0,math.pi/2-a,0)); fertig(gold)
    O.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.36,location=(0,-.04,.28)); mo=fertig(mat((.98,.80,.45),1,.28)); mo.scale.y=.25
    O.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.31,location=(.15,-.04,.35)); sn=fertig(tief); sn.scale.y=2
    md=mo.modifiers.new('b','BOOLEAN'); md.object=sn; md.operation='DIFFERENCE'; md.solver='EXACT'; sn.hide_render=True
    funkel(.21,(0,-.05,-.38)); O.primitive_cube_add(size=1,location=(0,-.02,-1.185)); q=fertig(gold,False); q.scale=(2.3,.36,.09); q=q.modifiers.new('r','BEVEL'); q.width=.02
    for x,z,r in ((-1.2,.75,.10),(1.22,.45,.12),(1.12,1.12,.07)): funkel(r,(x,-.1,z))
    skala=2.75
else:
    k=int(ART.split(':')[1]); f=bpy.data.fonts.load('/home/user/soraya-agent/fonts/NotoSansSymbols-Zodiac.ttf'); cu=bpy.data.curves.new('z','FONT'); cu.body=chr(0x2648+k); cu.font=f; cu.size=1.55; cu.extrude=.07; cu.bevel_depth=.028; cu.bevel_resolution=5; cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new('z',cu); sc.collection.objects.link(o); o.data.materials.append(gold); o.rotation_euler=(math.pi/2,0,math.radians(-14)); bpy.context.view_layer.update()
    m=sum((o.matrix_world@Vector(q) for q in o.bound_box),Vector())/8; o.location=-m
    reif(1.18,.035,rot=(math.pi/2,0,0)); reif(1.06,.012,rot=(math.pi/2,0,0))
    O.primitive_cylinder_add(vertices=128,radius=1.17,depth=.04,location=(0,.32,0),rotation=(math.pi/2,0,0)); fertig(mat((.014,.005,.04),0,.45,(.04,.012,.11),.25),False)
    for a in range(12):
        w=math.pi*a/6; kugel(.028,(1.12*math.cos(w),-.02,1.12*math.sin(w)),gold)
    skala=2.6
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=next(x for x in n.nodes if x.type=='BACKGROUND'); t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=2.6; r=n.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.44; e[0].color=(.02,.012,.02,1); e[1].position=.6; e[1].color=(.75,.50,.26,1); c=n.nodes.new('ShaderNodeTexCoord')
n.links.new(c.outputs['Generated'],t.inputs['Vector']); n.links.new(t.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],bg.inputs[0])
for ort,st,gr,fa in (((-4,-5,4),700,1.6,(1,.84,.62)),((4.5,-3,-1),330,2,(.72,.5,1)),((1,-5,5),260,1.2,(1,.9,.75))):
    l=bpy.data.lights.new('l','AREA'); l.energy=st; l.shape='DISK'; l.size=gr*.8; l.color=fa; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=ort; o.rotation_euler=(-Vector(ort)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=skala; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=(0,-10,.9 if ART in('kugel','ringe') else 0); o.rotation_euler=(Vector((0,0,-.05))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.samples=SA; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=B; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.filepath=Z
if not N: bpy.ops.render.render(write_still=True)
else:
    sc.render.use_persistent_data=True
    for q in range(VON,BIS):
        for t in TUN: t(2*math.pi*q/N)
        bpy.context.view_layer.update(); sc.render.filepath=f'{Z}/b_{q:03d}.png'; bpy.ops.render.render(write_still=True)
