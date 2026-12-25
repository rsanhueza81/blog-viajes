# Pasos: figura (libertad-figura.py), python3 libertad.py glb crudo.glb, y despues weld y meshopt como en met.py
# Estatua de la Libertad. Vistas: frente|cuerpo|cabeza|mapa <ancho> <muestras> <salida>  |  glb <salida>
import bpy,math,random,sys,time,os,numpy as np
from mathutils import Vector
random.seed(7); D=os.path.dirname(os.path.abspath(__file__))
view=sys.argv[1]; LITE=view=='glb'; out=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
G={}
def add(m,vs,fs):
    V,F=G.setdefault(m,([],[])); o=len(V); V.extend(vs); F.extend(tuple(i+o for i in f) for f in fs)
def frus(m,h0,h1,z0,z1,c=(0,0)):      # tronco de piramide cuadrado, medio ancho h0 abajo y h1 arriba
    x,y=c; add(m,[(x+a*h,y+b*h,z) for h,z in((h0,z0),(h1,z1)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def rot(p,k):                          # k cuartos de vuelta: las cuatro caras son iguales
    x,y,z=p
    for _ in range(k): x,y=-y,x
    return(x,y,z)
def cbox(m,x0,x1,y0,y1,z0,z1,ks=range(4)):   # caja en la cara -y, repetida en las cuatro
    vs=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    for k in ks: add(m,[rot(p,k) for p in vs],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
P='granito'
# ---- Fort Wood: estrella de once puntas, con una punta al frente
# las puntas no son parejas: angulo desde el frente y radio de cada vertice (NYC Building Footprints)
PT=[(0,49.5),(29.5,36.2),(44.3,48),(66,36.7),(80.3,47.2),(94,35.3),(107.5,48),(120.5,38.8),(137,49),(154.5,39.7),(168,50.1),(180,41)]; PT+=[(360-a,r) for a,r in PT[-2:0:-1]]
def estrella(R,r,ry=1):    # R,r: punta y entrante; aqui solo cuentan como diferencia con R0,r0
    return [((q+(R-R0 if i%2==0 else r-r0))*math.sin(math.radians(a)),-(q+(R-R0 if i%2==0 else r-r0))*math.cos(math.radians(a))) for i,(a,q) in enumerate(PT)]
def prisma(m,a,b,z0,z1,tapa=True):
    n=len(a); add(m,[(x,y,z0) for x,y in a]+[(x,y,z1) for x,y in b],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+([] if not tapa else [tuple(range(n,2*n))]))
def abanico(m,a,z): add(m,[(0,0,z)]+[(x,y,z) for x,y in a],[(0,i+1,(i+1)%len(a)+1) for i in range(len(a))])
R0,r0=49.5,36.5
prisma('muralla',estrella(R0,r0),estrella(R0-.9,r0-.7),0,6.2,False)
prisma('cordon',estrella(R0-.5,r0-.4),estrella(R0-.5,r0-.4),6.2,6.7,False)
prisma('muralla',estrella(R0-.9,r0-.7),estrella(R0-1,r0-.8),6.7,7.5,False)
a,b=estrella(R0-1,r0-.8),estrella(R0-2.4,r0-1.9); n=22
add('cordon',[(x,y,7.5) for x,y in a]+[(x,y,7.5) for x,y in b],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
prisma('muralla',b,b,5.9,7.5,False); abanico('terraza',b,5.9)
if not LITE:
    for i in range(22):                 # hiladas de la muralla
        (x0,y0),(x1,y1)=estrella(R0,r0)[i],estrella(R0,r0)[(i+1)%22]
        for k in range(1,8):
            t=k/8; f=1-.019*t; add('junta',[(x0*f*1.0006,y0*f*1.0006,6.2*t),(x1*f*1.0006,y1*f*1.0006,6.2*t),(x1*f*1.0006,y1*f*1.0006,6.2*t+.06),(x0*f*1.0006,y0*f*1.0006,6.2*t+.06)],[(0,1,2,3)])
# ---- cimiento en talud y paseo
frus('talud',18.2,13.2,5.9,17.6); frus('cordon',13.7,13.7,17.6,18.1); frus('terraza',13.4,13.4,18.1,18.25)
cbox('talud',-13.4,13.0,-13.4,-13.0,18.1,19.3)
for k in range(14):
    t=k/14; cbox('escala',-3,3,-(18.2-5*t)-1.3,-(18.2-5*t)+1,5.9+11.7*t-.9,5.9+11.7*(t+1/14),ks=(2,))
if not LITE:
    for k in range(1,13):
        t=k/13; h=18.2-5*t; frus('junta',h+.012,h-.01,5.9+11.7*t,5.9+11.7*t+.055)
# ---- pedestal (Richard Morris Hunt): 19 m de lado abajo, 12 arriba
frus(P,9.5,9.5,18.1,19.3); frus(P,9.3,9.1,19.3,20.6); frus('cordon',9.25,9.25,20.6,20.95)
def hiladas(z0,z1,h0,h1,n,m=P,x_in=0):  # sillares toscos
    for i in range(n):
        a,b=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; ha=h0+(h1-h0)*i/n; hb=h0+(h1-h0)*(i+1)/n
        frus(m,ha,hb,a,b-.07)
        if LITE: continue
        frus('junta',ha-.05,ha-.05,b-.08,b)
        w=2*ha; c=9 if i%2 else 8
        for j in range(c):
            x0=-ha+w*j/c+.04; x1=-ha+w*(j+1)/c-.04; [cbox(m,x0,x1,-ha-random.uniform(.03,.17),-ha+.2,a+.04,b-.11,ks=(q,)) for q in range(4)]
hiladas(20.95,27.2,8.85,8.1,3 if LITE else 7)
# portal dorico en cada cara
cbox('liso',-3.1,3.1,-9.35,-8,20.95,21.5)
for s in(-1,1): cbox('liso',s*2.35-.55,s*2.35+.55,-9.25,-8,21.5,26.0); cbox('liso',s*2.35-.7,s*2.35+.7,-9.4,-8,25.6,26.0)
cbox('liso',-3.2,3.2,-9.35,-8,26.0,27.0); cbox('cordon',-3.45,3.45,-9.65,-8,27.0,27.45)
cbox('oscuro',-1.75,1.75,-8.95,-8.2,21.5,25.9)
if not LITE:
    for x in(-1.0,0,1.0): cbox('bronce',x-.05,x+.05,-9.0,-8.9,21.5,25.9)
    cbox('bronce',-1.7,1.7,-9.0,-8.9,24.6,24.75)
# friso con los diez discos por lado
frus('liso',8.0,7.95,27.2,29.5); frus('cordon',8.15,8.15,27.2,27.5); frus('cordon',8.3,8.45,29.5,29.85); frus('cordon',8.6,8.6,29.85,30.2)
for k in range(4):
    for j in range(10):
        x=-7.0+14*j/9; n=8 if LITE else 24
        c=[(x+.52*math.cos(2*math.pi*i/n),-8.22,28.5+.52*math.sin(2*math.pi*i/n)) for i in range(n)]; q=[(a,-7.9,b) for a,_,b in c]
        add('disco',[rot(p,k) for p in c+q],[tuple(range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
# fuste: esquinas toscas y logia con pilares
def fuste(z): return 7.35-(z-30.2)/10.8*.55
Lx=3.75; z0,z1=30.2,41.0; n=4 if LITE else 12
for i in range(n):
    a,b=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; h=fuste(a)
    for s in(-1,1):
        x0,x1=sorted((s*Lx,s*h)); cbox(P,x0,x1,-h,-h+3.4,a,b-(.0 if LITE else .07))
        if not LITE:
            cbox('junta',x0+.03,x1-.03,-h+.03,-h+3.3,b-.08,b)
            c=2 if i%2 else 3
            for j in range(c): cbox(P,x0+(x1-x0)*j/c+.04,x0+(x1-x0)*(j+1)/c-.04,-h-random.uniform(.05,.2),-h+.2,a+.04,b-.11)
cbox('oscuro',-Lx,Lx,-4.6,-4.3,30.2,41); frus('liso',4.5,4.5,30.2,41)
cbox('liso',-Lx,Lx,-7.3,-4.3,38.6,41); cbox('cordon',-Lx-.1,Lx+.1,-7.25,-6.6,38.3,38.75)
for x in(-1.35,1.35): cbox('liso',x-.42,x+.42,-7.0,-6.1,32,38.3); cbox('cordon',x-.6,x+.6,-7.15,-5.95,37.8,38.3); cbox('cordon',x-.58,x+.58,-7.12,-5.98,31.9,32.4)
for s in(-1,1): cbox('liso',s*(Lx-.3)-.3,s*(Lx-.3)+.3,-7.1,-6,32,38.3)
cbox('liso',-Lx-.35,Lx+.35,-8.35,-6.9,30.2,30.75); cbox('liso',-Lx-.25,Lx+.25,-8.25,-7.9,30.75,32.0); cbox('cordon',-Lx-.35,Lx+.35,-8.35,-7.8,32.0,32.22)
for s in(-1,1): cbox('liso',s*(Lx+.02)-.2,s*(Lx+.02)+.2,-8.2,-6.7,30.72,31.98)
# cornisa, mirador y remate
frus('cordon',6.85,7.1,41,41.5); frus('cordon',7.35,7.5,41.5,42.1); frus('cordon',7.65,7.65,42.1,42.5)
if not LITE:
    for j in range(22): x=-6.9+13.8*j/21; cbox('cordon',x-.17,x+.17,-7.5,-7,41.55,42.0)
cbox('liso',-7.45,7.1,-7.45,-7.1,42.5,43.6); cbox('cordon',-7.55,7.0,-7.55,-7.0,43.6,43.8)
frus('liso',5.75,5.6,42.5,45.6)
for s in(-1,0,1): cbox('oscuro',s*3.2-.6,s*3.2+.6,-5.8,-5.5,42.6,44.9)
frus('cordon',5.9,6.05,45.6,46.2); frus('cordon',6.1,6.0,46.2,46.94)
# ---- figura
Z=46.94
d=np.load(f'{D}/figura-{"mapa" if LITE else "fina"}.npz'); v=d['v']+np.array([0,0,Z]); f=d['f']
cent=v[f].mean(1); H=46.05; zf=cent[:,2]-Z
llama=(zf>43.85)
def pieza(m,sel):
    fs=f[sel]; u,inv=np.unique(fs,return_inverse=True); add(m,[tuple(p) for p in v[u].tolist()],[tuple(t) for t in inv.reshape(-1,3).tolist()])
pieza('cobre',~llama); pieza('oro',llama)
# corona: siete rayos nuevos, los de la replica venian quebrados
S=4.520644768617595; e2=Vector((0,-.80,.60)); c0=Vector(((.025-.01)*S,(-.24-.18)*S,(4.90+2.50)*S+Z))
for k in range(7):
    t=math.radians(-81+27*k); dr=Vector((math.sin(t),0,0))+e2*math.cos(t); dr.normalize()
    p=c0+Vector((math.sin(t)*.40*S,-math.cos(t)*.40*S,math.cos(t)*.13*S))-dr*.35
    nrm=Vector((1,0,0)).cross(e2).normalized(); lat=dr.cross(nrm).normalized(); L=3.1; w,h=.27,.17
    q=[p+lat*w,p+nrm*h,p-lat*w,p-nrm*h]; tip=p+dr*L
    add('cobre',[tuple(x) for x in q]+[tuple(tip)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
tri=sum(len(x)-2 for V,F in G.values() for x in F); print('triangulos',tri)
if LITE:
    J={'cordon':'piedra','liso':'piedra','granito':'sillar','talud':'piedra','muralla':'muralla','disco':'piedra','escala':'piedra','terraza':'terraza','oscuro':'hueco'}
    H_={}
    for k,(V,F) in G.items():
        A=H_.setdefault(J.get(k,k),([],[])); o=len(A[0]); A[0].extend(V); A[1].extend(tuple(i+o for i in x) for x in F)
    for k,(V,F) in H_.items():
        me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(bpy.data.materials.new(k)); sc.collection.objects.link(bpy.data.objects.new(k,me)); print(k,sum(len(x)-2 for x in F))
    bpy.ops.export_scene.gltf(filepath=out,export_yup=False,export_normals=False,export_texcoords=False,export_apply=True); raise SystemExit
# ---------- imagenes
noche=view=='mapa'
def mat(n,c,r=.8,met=0,kind=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met
    if kind:
        N,L=t.nodes.new,t.links.new; g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); L(g.outputs['Position'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1,1,.22) if kind=='cobre' else (1,1,1)
        no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.55 if kind=='cobre' else .8; no.inputs['Detail'].default_value=10; no.inputs['Roughness'].default_value=.65; L(mp.outputs[0],no.inputs['Vector'])
        ra=N('ShaderNodeValToRGB'); L(no.outputs[0],ra.inputs[0]); e=ra.color_ramp.elements
        if kind=='cobre': e[0].position=.28; e[0].color=(c[0]*.45,c[1]*.6,c[2]*.6,1); e[1].position=.66; e[1].color=(c[0]*1.25,c[1]*1.12,c[2]*1.1,1)
        else: e[0].position=.3; e[0].color=(*[x*.68 for x in c],1); e[1].position=.68; e[1].color=(*[min(1,x*1.15) for x in c],1)
        L(ra.outputs[0],b.inputs['Base Color'])
        if kind=='cobre':
            ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=1.6; mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.75; L(ra.outputs[0],mx.inputs[6]); L(ao.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
    if kind=='agua': pass
    return m
gr=(.47,.375,.30)
MM=dict(cobre=mat('cobre',(.225,.42,.34),.62,.0,'cobre'),oro=mat('oro',(1,.62,.16),.22,1),granito=mat('g',gr,.9,0,'p'),liso=mat('l',(.50,.41,.33),.85,0,'p'),cordon=mat('c',(.53,.44,.36),.85,0,'p'),talud=mat('t',(.42,.36,.31),.9,0,'p'),muralla=mat('mu',(.33,.29,.26),.92,0,'p'),terraza=mat('te',(.36,.34,.31),.9,0,'p'),junta=mat('j',(.27,.21,.17),.95),oscuro=mat('o',(.03,.028,.028),.6),disco=mat('d',(.55,.46,.38),.8,0,'p'),bronce=mat('b',(.09,.06,.04),.4,.7),escala=mat('e',(.40,.37,.33),.9,0,'p'))
for k,(V,F) in G.items():
    me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(MM[k]); me.update()
    if k in('cobre','oro'): me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    sc.collection.objects.link(bpy.data.objects.new(k,me))
def disco(m,rx,ry,z,cy=0,n=96):
    me=bpy.data.meshes.new('s'); me.from_pydata([(rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n),z) for i in range(n)],[],[tuple(range(n))]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('s',me))
pasto=mat('pasto',(.075,.13,.04) if not noche else (.02,.055,.04),.95,0,'p'); disco(pasto,82,175,-.02,92); disco(mat('paseo',(.3,.29,.27) if not noche else (.05,.06,.075),.9),86,179,-.06,92)
ag=mat('agua',(.018,.045,.055) if not noche else (.004,.008,.014),.12); nt=ag.node_tree; g=nt.nodes.new('ShaderNodeNewGeometry'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.16; no.inputs['Detail'].default_value=9; bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=1.3; nt.links.new(g.outputs['Position'],no.inputs['Vector']); nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); disco(ag,6000,6000,-2.2)
if not noche:
    hoja=mat('hoja',(.05,.10,.025),.8,0,'p')
    def arbol(x,y,s):
        V=[];F=[]
        bl=[(random.gauss(0,1.9),random.gauss(0,1.9),random.uniform(4.5,8.5),random.uniform(1.5,2.6)) for _ in range(9)]
        for _ in range(2600):
            a,b,c,r=random.choice(bl); u=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); p=Vector((a,b,c))+u*r*random.uniform(.8,1.05); t=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*.34; w=t.orthogonal().normalized()*.22; o=len(V); V+=[tuple((p-t)*s+Vector((x,y,0))),tuple((p+w)*s+Vector((x,y,0))),tuple((p+t)*s+Vector((x,y,0))),tuple((p-w)*s+Vector((x,y,0)))]; F.append((o,o+1,o+2,o+3))
        me=bpy.data.meshes.new('a'); me.from_pydata(V,[],F); me.materials.append(hoja); sc.collection.objects.link(bpy.data.objects.new('a',me))
    for _ in range(70):
        a=random.uniform(0,math.pi); x=random.uniform(-70,70); y=random.uniform(62,240)
        if abs(x)<16 or (x/80)**2+((y-92)/170)**2>1: continue
        arbol(x,y,random.uniform(.8,1.3))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nn,ll=w.node_tree.nodes,w.node_tree.links; bg=nn['Background']
if noche: bg.inputs[0].default_value=(.05,.075,.115,1); bg.inputs[1].default_value=1.7
else:
    tc=nn.new('ShaderNodeTexCoord'); se=nn.new('ShaderNodeSeparateXYZ'); ll.new(tc.outputs['Generated'],se.inputs[0]); r1=nn.new('ShaderNodeValToRGB'); ll.new(se.outputs[2],r1.inputs[0]); e=r1.color_ramp.elements; e[0].position=0; e[0].color=(.62,.74,.86,1); e[1].position=.55; e[1].color=(.13,.30,.62,1)
    mp=nn.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.5); no=nn.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.1; no.inputs['Detail'].default_value=10; no.inputs['Distortion'].default_value=.5; ll.new(tc.outputs['Generated'],mp.inputs[0]); ll.new(mp.outputs[0],no.inputs['Vector']); r2=nn.new('ShaderNodeValToRGB'); ll.new(no.outputs[0],r2.inputs[0]); r2.color_ramp.elements[0].position=.52; r2.color_ramp.elements[1].position=.78
    mx=nn.new('ShaderNodeMix'); mx.data_type='RGBA'; ll.new(r2.outputs[0],mx.inputs[0]); ll.new(r1.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.93,.94,.96,1); ll.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.75
s=bpy.data.lights.new('s','SUN'); s.energy=.35 if noche else 3.6; s.color=(.6,.75,1) if noche else (1,.93,.82); s.angle=.01; so=bpy.data.objects.new('s',s); so.rotation_euler=Vector((.78,.55,-.62)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)
if noche:
    for a in(-60,0,60,130,180,230):
        l=bpy.data.lights.new('l','AREA'); l.energy=26000 if abs(a)<90 else 11000; l.color=(1,.86,.66); l.size=6; q=math.radians(a); p=Vector((41*math.sin(q),-41*math.cos(q),7.5)); ob=bpy.data.objects.new('l',l); ob.location=p; ob.rotation_euler=(Vector((0,0,62))-p).to_track_quat('-Z','Y').to_euler(); ob.visible_camera=False; sc.collection.objects.link(ob)
    MM['oro'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.6,.15,1); MM['oro'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.2
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=9000
K={'frente':((-62,-168,7),(1,0,45),54),'cuerpo':((-30,-74,62),(.2,0,71),40),'cabeza':((-9,-34,80),(-1.2,0,83),42),'pedestal':((-34,-62,36),(0,0,31),34),'mapa':((-95,-150,120),(0,4,38),32)}[view]
co.location=K[0]; co.rotation_euler=(Vector(K[1])-Vector(K[0])).to_track_quat('-Z','Y').to_euler(); cam.lens=K[2]; cam.sensor_fit='VERTICAL' ; cam.sensor_height=36
rx=int(sys.argv[2]); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=int(sys.argv[3]); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03
r.resolution_x=rx; r.resolution_y=int(rx*1.25); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0 if noche else .1
r.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('segundos',time.time()-t)
