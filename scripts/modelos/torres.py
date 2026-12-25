# Empire State y 30 Rockefeller Plaza. Contornos y alturas de cada retranqueo: OpenStreetMap (ODbL).
# python3 torres.py empire|rock  dia|cima <ancho> <muestras> salida.png   |   python3 torres.py empire|rock glb salida.glb
# Marco: x a lo largo del frente, y hacia el fondo, z arriba, en metros. El frente mira al este de la grilla (bearing ~119).
import bpy,math,random,sys,time
from mathutils import Vector
random.seed(11); cual,view,out=sys.argv[1],sys.argv[2],sys.argv[-1]; LITE=view=='glb'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
G={}
def add(m,vs,fs):
    V,F=G.setdefault(m,([],[])); o=len(V); V.extend(vs); F.extend(tuple(i+o for i in f) for f in fs)
def box(m,x0,x1,y0,y1,z0,z1):
    add(m,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def ccw(r):
    r=[p for i,p in enumerate(r) if math.dist(p,r[i-1])>.6]
    # fuera los puntos alineados
    q=[p for i,p in enumerate(r) if abs((p[0]-r[i-1][0])*(r[(i+1)%len(r)][1]-p[1])-(p[1]-r[i-1][1])*(r[(i+1)%len(r)][0]-p[0]))>.02*math.dist(p,r[i-1])*math.dist(p,r[(i+1)%len(r)])]
    a=sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))); return q if a>0 else q[::-1]
def marco(a,b):          # punto (s a lo largo del muro, d hacia afuera, z)
    L=math.dist(a,b); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; return L,lambda s,d,z:(a[0]+ux*s+uy*d,a[1]+uy*s-ux*d,z)
def bloque(m,P,s0,s1,d0,d1,z0,z1): add(m,[P(s0,d0,z0),P(s1,d0,z0),P(s1,d1,z0),P(s0,d1,z0),P(s0,d0,z1),P(s1,d0,z1),P(s1,d1,z1),P(s0,d1,z1)],[(0,1,2,3),(4,7,6,5),(3,2,6,7),(1,5,6,2),(0,3,7,4),(0,4,5,1)])
def quad(m,P,s0,s1,d,z0,z1): add(m,[P(s0,d,z0),P(s1,d,z0),P(s1,d,z1),P(s0,d,z1)],[(0,1,2,3)])
PISO=3.72
def cubre(a,b,rings):
    """tramos del muro a-b que siguen hacia arriba, porque el cuerpo siguiente comparte ese borde"""
    L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L); T=[]
    for r in rings:
        q=ccw(r)
        for k in range(len(q)):
            c,d=q[k],q[(k+1)%len(q)]; p=[((e[0]-a[0])*u[0]+(e[1]-a[1])*u[1],(e[0]-a[0])*u[1]-(e[1]-a[1])*u[0]) for e in(c,d)]
            if all(abs(z[1])<.7 for z in p): lo,hi=sorted((p[0][0],p[1][0])); lo,hi=max(0,lo),min(L,hi); hi-lo>.6 and T.append((lo,hi))
    lib=[];x=0
    for lo,hi in sorted(T):
        if lo-x>.5: lib.append((x,lo))
        x=max(x,hi)
    if L-x>.5: lib.append((x,L))
    return T,lib
def cuerpo(ring,z0,z1,mod,muro='caliza',ventanas=True,techo='techo',par=1.1,sigue=(),eje=(0,0)):
    """mod: (pilar, ventana, parteluz o 0). Un tramo del edificio entre dos retranqueos; `sigue`: lo que va encima."""
    r=ccw(ring); n=len(r); add(techo,[(x,y,z1) for x,y in r],[tuple(range(n))])
    pil,ven,par_=mod; franja=ven*2+par_ if par_ else ven; paso=pil+franja
    for i in range(n):
        a,b=r[i],r[(i+1)%n]; L,P=marco(a,b)
        if L<.8: continue
        T,lib=cubre(a,b,sigue); jz=.006*i
        # franjas alineadas con el eje del edificio, para que suban parejas de un tramo al siguiente
        u=((b[0]-a[0])/L,(b[1]-a[1])/L); t0=(a[0]-eje[0])*u[0]+(a[1]-eje[1])*u[1]; F_=[]
        if ventanas:
            for k in range(math.ceil((t0+.7+franja/2)/paso),math.floor((t0+L-.7-franja/2)/paso)+1): F_.append(k*paso-t0-franja/2)
        arriba=lambda s:z1 if any(lo-.3<=s and s+franja<=hi+.3 for lo,hi in T) else z1-1.3
        if LITE:
            quad(muro,P,0,L,0,z0,z1)
            for lo,hi in lib: quad(muro,P,lo,hi,.02,z1,z1+par); quad(muro,P,hi,lo,-.6,z1,z1+par); add(muro,[P(lo,.02,z1+par),P(hi,.02,z1+par),P(hi,-.6,z1+par),P(lo,-.6,z1+par)],[(0,1,2,3)])
            for s in F_:
                quad('ventana',P,s,s+franja,.18,z0,arriba(s)); z=math.ceil((z0-1)/PISO)*PISO+1.2
                while z<arriba(s)-2.4:
                    if random.random()<.085: quad('encendida',P,s+.15,s+franja-.15,.32,z,z+random.choice((2,2,PISO+2)))
                    z+=PISO
            continue
        quad('antepecho' if F_ else muro,P,0,L,0,z0,z1)
        for lo,hi in lib:
            e0,e1=(.0 if lo>.1 else .3),(.0 if hi<L-.1 else .3); bloque(muro,P,lo-e0,hi+e1,-.4,.45,z1-1.3+jz,z1+par+jz); bloque('remate',P,lo-e0-.1,hi+e1+.1,-.5,.6,z1+par+jz,z1+par+.28+jz)
        x=-.35
        for s in F_+[None]:
            e=s if s is not None else L+.35; bloque(muro,P,x,e,0,.36+jz*.1,z0,z1)
            if s is None: break
            x=s+franja; zt=arriba(s)
            if par_: bloque('acero',P,s+ven,s+ven+par_,0,.26,z0,zt)
            for q in((s,s+ven+par_) if par_ else (s,)):
                z=math.ceil((z0-1)/PISO)*PISO+1
                while z<zt-2.1:
                    quad('vidrio' if random.random()<.88 else 'persiana',P,q+.08,q+ven-.08,.05,z,z+2.05); bloque('acero',P,q+.05,q+ven-.05,.04,.1,z+1.0,z+1.07); z+=PISO
def lathe(m,cx,cy,prof,n):
    vs=[(cx+r*math.cos(2*math.pi*i/n+math.pi/n),cy+r*math.sin(2*math.pi*i/n+math.pi/n),z) for r,z in prof for i in range(n)]
    add(m,vs,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]+[tuple(range((len(prof)-1)*n,len(prof)*n))])
if cual=='empire':
    ALTO=443.2
    Z=lambda r:[(x,-z) for x,z in r]
    LOT=[[-29.5,-64.8],[-29.3,64.4],[30,64.7],[29.8,-64.5]]
    T75=[[-22.7,-46.9],[-22.7,-35.7],[-27.5,-35.7],[-27.6,-14.3],[-22.8,-14.2],[-22.8,13.9],[-27.5,13.8],[-27.5,35.2],[-22.8,35.3],[-22.7,47],[18.3,47.3],[18.3,35.5],[22.8,35.5],[22.8,14.1],[18.3,14.1],[18.3,-14],[22.7,-14],[22.7,-35.4],[18.3,-35.4],[18.3,-46.6]]
    T90=[[22.8,14.1],[18.3,14.1],[18.3,-14],[22.7,-14],[22.7,-35.4],[4.8,-35.5],[4.8,-33.9],[-9.6,-34.1],[-9.6,-35.6],[-27.5,-35.7],[-27.6,-14.3],[-22.8,-14.2],[-22.8,13.9],[-27.5,13.8],[-27.5,35.2],[-10,35.4],[-10,33.7],[4.7,33.8],[4.7,35.4],[22.8,35.5]]
    T115=[[18.3,-27.8],[12,-27.9],[12,-33.9],[-16.1,-34.1],[-16.1,-28.1],[-22.8,-28.1],[-22.8,27.5],[-16.2,27.6],[-16.2,33.7],[11.9,33.9],[11.9,27.8],[18.3,27.8]]
    T255=[[-22.8,-28.1],[-22.8,-9.3],[-16.6,-9.2],[-16.7,8.9],[-22.8,8.8],[-22.8,27.5],[18.3,27.8],[18.3,9.2],[12,9.1],[12,-9],[18.3,-8.9],[18.3,-27.8]]
    T290=[[-16.7,10.9],[-20.8,10.8],[-20.8,25.5],[16.3,25.8],[16.3,11.2],[12,11.2],[12,-10.9],[16.3,-10.9],[16.3,-25.8],[-20.8,-26.1],[-20.8,-11.2],[-16.6,-11.2]]
    T310=[[10.1,-22.3],[-14.7,-22.5],[-16.6,-20.7],[-16.7,20.7],[-15,22.6],[9.6,22.8],[12,20.3],[12,-20.2]]
    T320=[[9.6,-21.3],[-14.3,-21.5],[-15.6,-20.2],[-15.7,20.1],[-14.4,21.6],[8.3,21.7],[11,19.1],[11,-19.7]]
    T330=[[6.5,-18.3],[-11.3,-18.5],[-12.6,-17.1],[-12.7,17],[-11.2,18.6],[6.5,18.7],[8,17.3],[8.1,-16.8]]
    M=(1.55,1.4,.42) if not LITE else (2.0,1.2,.35)
    EJ=(-2.3,-.4); cuerpo(Z(LOT),7 if not LITE else 0,24,(1.9,1.5,.5))
    if not LITE:
        r=ccw(Z(LOT))
        for i in range(4):                 # locales de la calle
            L,P=marco(r[i],r[(i+1)%4]); quad('granito_n',P,0,L,.02,0,7); k=int(L//6.4)
            for j in range(k): s=(L-k*6.4)/2+j*6.4; bloque('caliza',P,s-.55,s+.55,0,.42,0,7); quad('vidrio',P,s+.8,s+5.6,.06,.7,5.4)
            bloque('caliza',P,-.4,L+.4,0,.5,6.2,7.2)
    TT=[(T75,24,75),(T90,75,90),(T115,90,115),(T255,115,255),(T290,255,290),(T310,290,310),(T320,310,320)]
    for k,(q,a,b) in enumerate(TT): cuerpo(Z(q),a,b,M,muro='caliza' if a<255 else 'corona',sigue=[Z(TT[k+1][0])] if k<6 else [],eje=EJ)
    # portal de la Quinta Avenida
    y=-64.75
    for x in(-5.2,-1.9,1.9,5.2): box('caliza',x-.7,x+.7,y-1.1,y,0,16.5)
    box('caliza',-6.2,6.2,y-1.3,y,16.5,19); box('ventana' if LITE else 'vidrio',-4.6,4.6,y-.3,y-.2,4.5,16.3); box('acero',-6.4,6.4,y-2.6,y,4.0,4.6)
    # mirador del piso 86 y mastil
    cuerpo(Z(T330),320,327.5,(.7,2.0,0),muro='metal',par=.4)
    cx,cy=-2.3,-.4
    o=ccw(Z(T320))
    if not LITE:
        for i in range(len(o)):
            L,P=marco(o[i],o[(i+1)%len(o)])
            for j in range(int(L//1.6)+1): bloque('acero',P,j*1.6,j*1.6+.07,-.35,-.28,321.3,323.9)
            for z in(322.2,323.0,323.8): bloque('acero',P,0,L,-.36,-.3,z,z+.06)
    for h,z0,z1 in((8.6,327.5,331),(7.4,331,334.5),(6.5,334.5,338)):
        c=h*.72; oc=[(cx+a,cy+b) for a,b in((h,-c),(h,c),(c,h),(-c,h),(-h,c),(-h,-c),(-c,-h),(c,-h))]; cuerpo(oc,z0,z1,(1,1,0),muro='metal',ventanas=False,par=.3)
    N=16 if LITE else 48
    lathe('metal',cx,cy,[(5.1,338),(5.1,362),(5.35,362),(5.35,363)],N)
    for i in range(8 if LITE else 16):          # vidrios del mastil
        a=2*math.pi*(i+.5)/(8 if LITE else 16); w=.8 if LITE else .42; t=(-math.sin(a)*w,math.cos(a)*w); r=5.2
        add('faro',[(cx+r*math.cos(a)+s*t[0],cy+r*math.sin(a)+s*t[1],z) for s,z in((-1,339),(1,339),(1,361),(-1,361))],[(0,1,2,3)])
    for k in range(4):                          # alas art deco
        a=math.pi/4+k*math.pi/2; c,s=math.cos(a),math.sin(a); t=.75
        pr=[(4.8,338),(8.9,338),(8.7,344),(7.6,351),(6.6,357),(5.9,363.5),(4.8,363.5)]
        vs=[(cx+c*r-s*q,cy+s*r+c*q,z) for q in(-t,t) for r,z in pr]; n=len(pr); add('metal',vs,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    lathe('faro',cx,cy,[(4.9,363),(4.9,367.5)],N); lathe('metal',cx,cy,[(5.2,367.5),(5.2,368.4),(4.4,368.4),(4.4,369.2)],N); lathe('faro',cx,cy,[(4.1,369.2),(4.0,372.6)],N)
    lathe('metal',cx,cy,[(4.5,372.6),(4.4,373.4),(3.6,375.6),(2.3,378),(1.7,381)],N)
    lathe('antena',cx,cy,[(1.55,381),(1.45,398),(1.0,398.2),(.95,415),(.6,415.2),(.5,432),(.22,432.2),(.12,443.2)],6 if LITE else 12)
    if not LITE:
        for z in range(383,430,4): lathe('antena',cx,cy,[(1.72 if z<398 else 1.12 if z<415 else .72,z),(1.72 if z<398 else 1.12 if z<415 else .72,z+.3)],10)
else:
    ALTO=260
    import json
    d=json.load(open(__file__.replace('torres.py','rockefeller-osm.json'))); A=(-73.979650157,40.759162607); kx=111320*math.cos(math.radians(A[1])); br=math.radians(119.4)
    def loc(g):
        e,n=(g['lon']-A[0])*kx,(g['lat']-A[1])*111320; return(-e*math.cos(br)+n*math.sin(br),-(e*math.sin(br)+n*math.cos(br)))
    W={e['id']:[loc(g) for g in e['geometry']][:-1] for e in d['elements'] if e['type']=='way' and 'geometry' in e}
    M=(1.35,1.55,0) if not LITE else (2.1,2.0,0)
    EJ=(-.85,0); U=[145341256,145341286,145341288,145341276,145341282,145341268,145341275,145341266,145341259]
    cuerpo(W[771918436],0,10,(2.2,3.2,0),sigue=[W[145341279],W[145341294],W[145341256]],eje=EJ)
    cuerpo(W[145341279],10,20,M,sigue=[W[145341265]],eje=EJ); cuerpo(W[145341265],20,40,M,sigue=[W[145341264]],eje=EJ)
    cuerpo(W[145341264],40,43,M,eje=EJ)
    cuerpo(W[145341294],10,70,M,eje=EJ)
    ant=10
    for k,(i,z) in enumerate(zip(U,(45,125,133,175,190,220,235,245,256.5))): cuerpo(W[i],ant,z,M,muro='caliza' if z<246 else 'corona',sigue=[W[U[k+1]]] if k<8 else [],eje=EJ); ant=z
    # frente a la plaza: tres arcos altos
    y=min(p[1] for p in W[145341286]); x0=sum(p[0] for p in W[145341286])/len(W[145341286]); xc=(8.7-10.5)/2*1.0
    xs=[p[0] for p in W[145341256] if p[1]<y+3]; xc=(min(xs)+max(xs))/2
    for x,h,w in((xc,11.3,2.2),(xc-6.1,8.2,2.0),(xc+6.1,8.2,2.0)): box('ventana' if LITE else 'vidrio',x-w,x+w,y-.55,y-.4,0,h); box('oro',x-w-.35,x+w+.35,y-.75,y-.4,h,h+.5)
    # Top of the Rock: tres terrazas con barandas de vidrio, casetas y baliza
    top=ccw(W[145341259]); X=[p[0] for p in top]; Y=[p[1] for p in top]; a0,a1,b0,b1=min(X),max(X),min(Y),max(Y)
    box('corona',a0+2.4,a1-2.4,b0+9,b1-7,256.5,259.6); box('techo',a0+2.4,a1-2.4,b0+9,b1-7,259.6,259.7)
    box('metal',a0+5.5,a1-5.5,b0+22,b1-16,259.6,262.6)
    for (p,q,r,s,z) in((a0+.5,a1-.5,b0+.5,b1-.5,257.6),(a0+2.6,a1-2.6,b0+9.2,b1-7.2,259.6)):
        for m0,m1,n0,n1 in((p,q,r,r+.08),(p,q,s-.08,s),(p,p+.08,r,s),(q-.08,q,r,s)): box('baranda',m0,m1,n0,n1,z,z+(2.4 if not LITE else 1.8))
    cx,cy=(a0+a1)/2,b0+15
    lathe('metal',cx,cy,[(1.0,259.6),(.8,264)],12); lathe('faro',cx,cy,[(.3,264),(1.5,264.7),(2.0,266),(1.5,267.3),(.3,268)],14)
    lathe('antena',cx,(b0+b1)/2+6,[(.35,262.6),(.12,279)],6)
print('triangulos',sum(len(x)-2 for V,F in G.values() for x in F))
if LITE:
    J={'caliza':'fuste','remate':'fuste','acero':'metal'}; H={}
    for k,(V,F) in G.items():
        A_=H.setdefault(J.get(k,k),([],[])); o=len(A_[0]); A_[0].extend(V); A_[1].extend(tuple(i+o for i in x) for x in F)
    for k,(V,F) in H.items():
        me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(bpy.data.materials.new(k)); sc.collection.objects.link(bpy.data.objects.new(k,me)); print(k,sum(len(x)-2 for x in F))
    bpy.ops.export_scene.gltf(filepath=out,export_yup=False,export_normals=False,export_texcoords=False,export_apply=True); raise SystemExit
def mat(n,c,r=.8,met=0,ruido=0,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    if ruido:
        N,L=t.nodes.new,t.links.new; g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.12); L(g.outputs['Position'],mp.inputs[0]); no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.22; no.inputs['Detail'].default_value=9; L(mp.outputs[0],no.inputs['Vector']); ra=N('ShaderNodeValToRGB'); L(no.outputs[0],ra.inputs[0]); e=ra.color_ramp.elements; e[0].position=.3; e[0].color=(*[x*(1-ruido) for x in c],1); e[1].position=.68; e[1].color=(*[min(1,x*1.08) for x in c],1); L(ra.outputs[0],b.inputs['Base Color'])
    return m
cal=(.60,.545,.455) if cual=='empire' else (.58,.535,.455)
MM=dict(caliza=mat('ca',cal,.85,0,.28),corona=mat('co',cal,.85,0,.22),remate=mat('re',tuple(x*.93 for x in cal),.85,0,.2),antepecho=mat('an',(.27,.27,.265),.45,.35),acero=mat('ac',(.55,.56,.57),.3,.85),metal=mat('me',(.50,.51,.52),.34,.75),vidrio=mat('vi',(.035,.05,.065),.06),persiana=mat('pe',(.30,.29,.26),.35),techo=mat('te',(.24,.235,.225),.9,0,.3),granito_n=mat('gn',(.03,.03,.032),.25),faro=mat('fa',(.32,.42,.48),.12,.2),antena=mat('at',(.42,.42,.43),.45,.6),oro=mat('or',(.75,.5,.15),.3,1),baranda=mat('ba',(.35,.45,.5),.1,.1),ventana=mat('ve',(.05,.06,.07),.2))
def obj(n,V,F,m):
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(m); me.update(); sc.collection.objects.link(bpy.data.objects.new(n,me))
for k,(V,F) in G.items(): obj(k,V,F,MM[k])
# entorno: manzanas genericas, solo para dar escala
G={}
box('suelo',-3000,3000,-3000,3000,-1,-.02)
fx,fy=(44,110) if cual=='empire' else (44,105)
for i in range(-9,10):
    for j in range(-6,7):
        X0,Y0=i*80.5,j*(285 if j else 0)
        for k in range(6):
            w=44; y=Y0-132+k*44+random.uniform(-2,2)
            for s in(-1,1):
                x=X0+s*15.5+(0 if cual=='empire' else 0)
                if i==0 and j==0: continue
                if j==0 and abs(i)<2 and False: continue
                dist=math.hypot(x,y); h=random.uniform(22,95) if dist>150 else random.uniform(20,62)
                if y<-60 and abs(x)<210: h=min(h,30)
                box('ciudad' if random.random()<.6 else 'ciudad2',x-14.5,x+14.5,y-w/2+.6,y+w/2-.6,0,h)
CI=dict(suelo=mat('su',(.11,.11,.115),.9),ciudad=mat('c1',(.43,.43,.43),.9),ciudad2=mat('c2',(.36,.365,.375),.9))
for k,(V,F) in G.items(): obj(k,V,F,CI[k])
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nn,ll=w.node_tree.nodes,w.node_tree.links; bg=nn['Background']
tc=nn.new('ShaderNodeTexCoord'); se=nn.new('ShaderNodeSeparateXYZ'); ll.new(tc.outputs['Generated'],se.inputs[0]); r1=nn.new('ShaderNodeValToRGB'); ll.new(se.outputs[2],r1.inputs[0]); e=r1.color_ramp.elements; e[0].position=0; e[0].color=(.66,.76,.86,1); e[1].position=.6; e[1].color=(.13,.29,.6,1)
mp=nn.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.4); no=nn.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2; no.inputs['Detail'].default_value=10; no.inputs['Distortion'].default_value=.5; ll.new(tc.outputs['Generated'],mp.inputs[0]); ll.new(mp.outputs[0],no.inputs['Vector']); r2=nn.new('ShaderNodeValToRGB'); ll.new(no.outputs[0],r2.inputs[0]); r2.color_ramp.elements[0].position=.55; r2.color_ramp.elements[1].position=.82
mx=nn.new('ShaderNodeMix'); mx.data_type='RGBA'; ll.new(r2.outputs[0],mx.inputs[0]); ll.new(r1.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.94,.95,.96,1); ll.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.8
s=bpy.data.lights.new('s','SUN'); s.energy=3.4; s.color=(1,.92,.8); s.angle=.01; so=bpy.data.objects.new('s',s); so.rotation_euler=Vector((.42,.80,-.62)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=9000; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
K={('empire','dia'):((-330,-520,190),(0,0,212),46),('empire','cima'):((-62,-118,352),(-2,0,346),36),('rock','dia'):((-235,-370,135),(-1,-10,128),48),('rock','cima'):((-52,-150,292),(-1,-38,246),40)}[(cual,view)]
co.location=K[0]; co.rotation_euler=(Vector(K[1])-Vector(K[0])).to_track_quat('-Z','Y').to_euler(); cam.lens=K[2]
rx=int(sys.argv[3]); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=int(sys.argv[4]); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03
r.resolution_x=rx; r.resolution_y=int(rx*1.25); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.1
r.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('segundos',time.time()-t)
