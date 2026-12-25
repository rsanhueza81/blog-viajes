# MoMA y Chelsea Market. Contornos y alturas: NYC Open Data (Building Footprints). Fachadas, aproximadas.
# python3 barrio.py moma|chelsea <vista> <ancho> <muestras> salida.png   |   python3 barrio.py moma|chelsea glb salida.glb
# Marco: x a lo largo del frente, y hacia el fondo, z arriba, en metros. (0,0) es el centro del terreno.
import bpy,math,random,sys,time
from mathutils import Vector
random.seed(5); cual,view,out=sys.argv[1],sys.argv[2],sys.argv[-1]; LITE=view=='glb'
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
def lathe(m,cx,cy,prof,n):
    vs=[(cx+r*math.cos(2*math.pi*i/n+math.pi/n),cy+r*math.sin(2*math.pi*i/n+math.pi/n),z) for r,z in prof for i in range(n)]
    add(m,vs,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]+[tuple(range((len(prof)-1)*n,len(prof)*n))])

rect=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def caras(ring):
    r=ccw(ring); return [marco(r[i],r[(i+1)%len(r)]) for i in range(len(r))]
def solido(m,ring,z0,z1,techo='techo',par=0):
    r=ccw(ring); n=len(r); add(m,[(x,y,z0) for x,y in r]+[(x,y,z1+par) for x,y in r],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); add(techo,[(x,y,z1) for x,y in r],[tuple(range(n))])
def ladrillo(m,ring,z0,z1,piso=4.3,paso=3.7,lados=None,base='caliza',arco=True,ven=2.15):
    """Fabrica de ladrillo: ventanas grandes de arco rebajado, pilastras y cornisa."""
    solido(m,ring,z0,z1,par=.9)
    for i,(L,P) in enumerate(caras(ring)):
        if lados is not None and i not in lados: continue
        k=int((L-1.2)//paso); m0=(L-k*paso)/2; np_=max(1,round((z1-z0-1.6)/piso)); h=(z1-z0-1.6)/np_
        bloque('remate',P,-.35,L+.35,-.3,.5,z1+.25,z1+1.0)
        if not LITE: bloque('remate',P,-.2,L+.2,-.1,.3,z1-.7,z1-.35); bloque(base,P,-.15,L+.15,-.1,.18,z0,z0+.9)
        for j in range(k+1):
            if not LITE and j%2==0: s=m0+j*paso; bloque(m,P,s-.38,s+.38,0,.22,z0,z1-.7)
        for f in range(np_):
            zb=z0+(1.0 if f else .7)+f*h; zt=z0+(f+1)*h-(1.05 if arco else .8)
            if not LITE and f: bloque('remate',P,0,L,0,.1,z0+f*h+.12,z0+f*h+.32)
            for j in range(k):
                c=m0+(j+.5)*paso; a,b=c-ven/2,c+ven/2; d=.12 if LITE else .03
                mm='encendida' if LITE and random.random()<.16 else 'ventana' if LITE else 'vidrio'
                if arco: add(mm,[P(a,d,zb),P(b,d,zb),P(b,d,zt),P(c+ven*.25,d,zt+.3),P(c-ven*.25,d,zt+.3),P(a,d,zt)],[(0,1,2,3,4,5)])
                else: quad(mm,P,a,b,d,zb,zt)
                if LITE: continue
                bloque('remate',P,a-.12,b+.12,0,.17,zb-.2,zb)
                for q in range(1,4): s=a+ven*q/4; bloque('marcov',P,s-.035,s+.035,.03,.09,zb,zt+.1)
                for q in range(1,4): zz=zb+(zt-zb)*q/4; bloque('marcov',P,a,b,.03,.09,zz-.035,zz+.035)
def cortina(m,P,s0,s1,z0,z1,ps,pz,perfil='metal',d=.06,e=.1):
    """Muro cortina: un vidrio con su trama de perfiles."""
    quad(m,P,s0,s1,d,z0,z1); n=max(1,round((s1-s0)/ps)); k=max(1,round((z1-z0)/pz)); g=.09 if LITE else .05
    if LITE and (s1-s0)/n<2.2: return
    for i in range(n+1): s=s0+(s1-s0)*i/n; (quad(perfil,P,s-g,s+g,d+.06,z0,z1) if LITE else bloque(perfil,P,s-g,s+g,0,d+e,z0,z1))
    for i in range(k+1): z=z0+(z1-z0)*i/k; (quad(perfil,P,s0,s1,d+.07,z-g,z+g) if LITE else bloque(perfil,P,s0,s1,0,d+e*.8,z-g,z+g))
def arbol(x,y,h,r):
    lathe('tronco',x,y,[(.16,0),(.1,h*.6)],5)
    if LITE:
        for k in range(2): lathe('hoja',x+random.uniform(-.5,.5),y+random.uniform(-.5,.5),[(r*.35,h*(.32+.2*k)),(r*(1-.2*k),h*(.5+.2*k)),(r*.3,h*(.76+.24*k))],6)
        return
    bl=[(x+random.gauss(0,r*.45),y+random.gauss(0,r*.45),h*random.uniform(.45,.92),r*random.uniform(.35,.6)) for _ in range(12)]
    for _ in range(3500):
        a,b,c,q=random.choice(bl); u=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(); p=Vector((a,b,c))+u*q*random.uniform(.75,1.05); t=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*.16; w=t.orthogonal().normalized()*.1
        add('hoja',[tuple(p-t),tuple(p+w),tuple(p+t),tuple(p-w)],[(0,1,2,3)])
if cual=='moma':
    # terreno: grilla x -227..-53, z -950.5..-889.5 (calle 54 a calle 53). Frente: calle 53. x hacia la Quinta Avenida.
    CG=(-140.0,-920.0); X=lambda x:x-CG[0]; Y=lambda z:-(z-CG[1]); R=lambda x0,x1,za,zb:rect(X(x0),X(x1),Y(zb),Y(za))   # za norte, zb sur
    # 1. Edificio David y Peggy Rockefeller (Taniguchi, 2004) y su bloque de oficinas
    A=[(X(-226.8),Y(-889.7)),(X(-171.2),Y(-889.7)),(X(-171.2),Y(-924.3)),(X(-149),Y(-924.3)),(X(-149),Y(-950.5)),(X(-226.8),Y(-950.5))]
    solido('granito',A,0,36,'losa',.8); C=caras(A)
    L,P=C[0]; cortina('vidrio_c',P,4,34,.3,31,2.5,4.1); quad('ventana' if LITE else 'vidrio',P,37,L-1.5,.05,4.6,8.4)
    for z in(12,18,24,30): quad('ventana' if LITE else 'vidrio',P,37,L-1.5,.05,z,z+1.6)
    bloque('metal',P,8,21,0,3.8,5.0,5.25)                                                    # marquesina de la entrada, 2019
    L,P=C[3]; cortina('vidrio_c',P,.8,L-.8,1,33,2.6,4.1)                                       # hacia el jardin
    bloque('aluminio',P,-.6,L+.6,-1,8.5,35.0,36.1)                                           # el alero del portico
    for s in(.3,L-.3): bloque('aluminio',P,s-.3,s+.3,0,8.3,0,35)
    L,P=C[4]; cortina('vidrio_g',P,1,24,1,33,2.6,4.1); quad('ventana' if LITE else 'vidrio',P,30,L-5,.05,1,5)
    for z in(14,20,26): quad('ventana' if LITE else 'vidrio',P,30,L-5,.05,z,z+1.8)
    OF=R(-226,-192,-946,-896); solido('granito',OF,36,75,'losa',.8)
    for L,P in caras(OF): cortina('vidrio_g',P,1.2,L-1.2,37.5,73.5,2.7,3.9)
    # 2. Museum Tower (Cesar Pelli, 1984)
    T=R(-171,-148.7,-924.2,-890.0); solido('torre',T,0,180,'losa',.8)
    for k,(L,P) in enumerate(caras(T)):
        for f in range(45):
            z=30+f*3.33
            if LITE: 
                quad('ventana',P,.5,L-.5,.1,z,z+2.0)
                if random.random()<.5: s=random.uniform(1,L-6); quad('encendida',P,s,s+random.uniform(2,4.5),.22,z,z+2)
            else:
                n=int(L//1.55)
                for j in range(n): s=(L-n*1.55)/2+j*1.55; quad(random.choice(('vt1','vt2','vt3')),P,s+.06,s+1.49,.04,z,z+2.0)
        if k==0: cortina('vidrio_b',P,.6,L-.6,.4,28.5,1.9,4.1)
    if not LITE:
        for L,P in caras(T):
            n=int(L//1.55)
            for j in range(n+1): s=(L-n*1.55)/2+j*1.55; bloque('torre',P,s-.05,s+.05,0,.1,29.5,179.5)
    # 3. Edificio original de 1939 (Goodwin y Stone): marmol blanco, vidrio Thermolux y el alero con perforaciones
    H=R(-148.4,-109.3,-924.2,-889.8); solido('marmol',H,0,25.5,'losa',0); C=caras(H); L,P=C[0]
    quad('ventana' if LITE else 'vidrio',P,.8,L-9,.05,.4,4.4); cortina('vidrio_b',P,6.5,L-1.2,9.4,17.6,1.6,4.1,'metal'); 
    for z in(6.2,): quad('vidrio_b',P,6.5,L-1.2,.06,z,z+1.9)
    for z in(19,22.4): quad('ventana' if LITE else 'vidrio',P,6.5,L-1.2,.05,z,z+1.7)
    cur=[P(L-10+7.5*t,1.0+2.8*math.sin(math.pi*min(1,t*1.05))**.7,0)[:2] for t in[i/10 for i in range(11)]]; b=[P(L-2.5,0,0)[:2],P(L-10,0,0)[:2]]; q=cur+b; add('marmol',[(x,y,z) for z in(4.6,4.95) for x,y in q],[tuple(range(len(q)))[::-1],tuple(range(len(q),2*len(q)))]+[(i,(i+1)%len(q),(i+1)%len(q)+len(q),i+len(q)) for i in range(len(q))])
    solido('vidrio_b',R(-147,-110.6,-921,-895.5),25.5,29.3,'losa',0)
    x0,x1,y0,y1=X(-148.4),X(-109.3),Y(-889.8)-.3,Y(-896)                                    # losa del ultimo piso, con sus huecos redondos
    nh=8; ph=(x1-x0)/nh
    for z in(29.3,29.75):
        for i in range(nh):
            a0=x0+i*ph; cx,cy=a0+ph/2,(y0+y1)/2; rr=1.45; N=12; ci=[(cx+rr*math.cos(2*math.pi*j/N+math.pi/4),cy+rr*math.sin(2*math.pi*j/N+math.pi/4),z) for j in range(N)]; co_=[(a0+ph,y1,z),(a0,y1,z),(a0,y0,z),(a0+ph,y0,z)]
            add('marmol',ci+co_,[tuple([N+q]+[(q*3+j)%N for j in range(3,-1,-1)]) for q in range(4)]+[(N+q,(q*3+3)%N,N+(q+1)%4) for q in range(4)])
    box('marmol',x0,x1,y0,y0+.15,29.3,29.75); solido('marmol',R(-148.4,-109.3,-924.2,-896),29.3,29.75,'losa',0); solido('marmol',R(-140,-118,-920,-903),29.75,33,'losa',0)
    # 4. Ala este (Philip Johnson, 1964): acero negro y vidrio
    J=R(-109.1,-94.8,-924.2,-889.8); solido('granito',J,0,31,'losa',.6)
    for k,(L,P) in enumerate(caras(J)):
        if k in(0,2):
            for f in range(6):
                for j in range(2): quad('ventana' if LITE else 'vidrio',P,.7+j*(L/2-.1),L/2-.5+j*(L/2-.1),.06,1+f*5,5.2+f*5)
    # 5. Edificio de Educacion e Investigacion (Taniguchi, 2006), al otro extremo del jardin
    E=R(-90.8,-52.8,-950.3,-920.7); solido('granito',E,0,34.5,'losa',.8); C=caras(E)
    L,P=C[3]; cortina('vidrio_c',P,.8,L-.8,1,32,2.6,4.1); bloque('aluminio',P,-.6,L+.6,-1,7.5,33.6,34.7)
    for s in(.3,L-.3): bloque('aluminio',P,s-.3,s+.3,0,7.3,0,33.6)
    L,P=C[2]; cortina('vidrio_g',P,14,L-1,1,32,2.6,4.1)
    # fachada del museo hacia el jardin
    for (a,b_,h) in((-148.4,-109.3,25),(-109.1,-94.8,30)):
        L,P=marco((X(b_),Y(-924.3)),(X(a),Y(-924.3))); cortina('vidrio_c',P,.5,L-.5,.5,h,2.4,4.1)
    # 6. Jardin de esculturas: marmol gris, dos espejos de agua, abedules y el muro de la calle 54
    g=(X(-148.8),X(-91),Y(-924.6),Y(-950.3)); add('jardin',[(g[0],g[2],.12),(g[1],g[2],.12),(g[1],g[3],.12),(g[0],g[3],.12)],[(0,1,2,3)])
    box('aluminio',g[0],g[1],g[3]-.35,g[3],0,4.6)
    for a,b_,c,d in((-136,-117,-934.5,-938.2),(-122,-101,-941,-944.4)): box('agua',X(a),X(b_),Y(c),Y(d),.12,.3); 
    for x,z,h,r in((-141,-931,9,2.6),(-139.5,-944,10,2.8),(-131,-944.5,8.5,2.4),(-126,-930,9.5,2.6),(-113,-931.5,10,2.8),(-107,-936,8.5,2.4),(-98,-932,9.5,2.6),(-97,-945,10,2.8),(-111,-946.5,8,2.2),(-145,-937.5,8.5,2.3)): arbol(X(x),Y(z),h,r)
    ALTO=182
else:
    # terreno: 62,8 m por la Novena Avenida (frente) y 243,5 m de largo hasta la Decima. x hacia la calle 16.
    W=31.3; F=121.7; HL=(104.5,117.5)
    S=[(-F,-92,15.6,'ladrillo2'),(-92,-60,20,'ladrillo2'),(-60,-26,29,'ladrillo'),(-26,12,38,'ladrillo'),(12,48,30,'ladrillo3'),(48,84,25.6,'ladrillo')]
    N_=[(-F,-97,15.6,'ladrillo'),(-97,-63,24,'ladrillo3'),(-63,-20,33.5,'ladrillo'),(-20,22,29,'ladrillo3'),(22,58,33,'ladrillo'),(58,84,25.6,'ladrillo3')]
    for a,b_,h,m in S: ladrillo(m,rect(-W,-5.5,a,b_),0,h)
    for a,b_,h,m in N_: ladrillo(m,rect(5.5,W,a,b_),0,h)
    # el pasaje interior, con su techo vidriado, y puentes entre los dos costados
    box('ladrillo3',-5.5,5.5,-F+3,84,0,8.6)
    for k in range(13):
        y=-108+k*15; add('claraboya',[(-3.6,y,8.65),(3.6,y,8.65),(3.6,y+10,8.65),(-3.6,y+10,8.65),(0,y,10.4),(0,y+10,10.4)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)])
    for y,z in((-44,13),(-6,17),(35,13)): box('aluminio',-5.6,5.6,y,y+3.4,z,z+3.4); box('ventana',-5.6,5.6,y-.05,y+3.45,z+1,z+2.6)
    # cuerpo de la Decima Avenida (1934), atravesado por el High Line
    a0,a1=HL; ladrillo('ladrillo4',rect(-W,W,84,a0),0,25.6,arco=False,ven=2.7,paso=3.9,lados=(0,1,3)); ladrillo('ladrillo4',rect(-W,W,a1,F),0,25.6,arco=False,ven=2.7,paso=3.9,lados=(0,2,1,3))
    for x0,x1 in((-W,W),): box('ladrillo4',x0,x1,a0,a1,0,7.6); box('ladrillo4',x0,x1,a0,a1,16.2,25.6); box('techo',x0,x1,a0,a1,25.6,25.75)
    for s in(-1,1): 
        x=s*W; box('remate',x-.5,x+.5,a0-.2,a1+.2,25.9,26.6); box('hueco_o',s*(W-9)-.1,s*(W-9)+.1,a0,a1,7.6,16.2)
        for z in(18.4,22.4): box('ventana' if LITE else 'vidrio',x-.08,x+.08,a0+1,a1-1,z,z+2.4)
        # tramo del High Line que asoma por las calles 15 y 16
        x0,x1=sorted((s*(W-9),s*(W+18))); box('acero_o',x0,x1,a0+.8,a1-.8,6.6,8.2); 
        for y in(a0+.8,a1-1.1): box('acero_o',x0,x1,y,y+.3,8.2,9.4)
        box('hoja',x0,x1,a0+1.4,a0+3.4,8.2,9.2); box('hoja',x0,x1,a1-3.6,a1-1.4,8.2,9.0); box('paseo',x0,x1,a0+3.6,a1-3.8,8.2,8.3)
        for y in(a0+1.6,a1-2.2): xx=s*(W+15); box('acero_o',xx-.4,xx+.4,y,y+.6,0,6.6)
    # puente de aluminio sobre la Decima Avenida, hacia el 85 Tenth Avenue
    y1=F+30.5
    for z in(12.4,16.4): box('aluminio',-3.4,3.4,F-.2,y1,z,z+3.9); [box('ventana' if LITE else 'vidrio',x-.05,x+.05,F+1,y1-1,z+1.1,z+2.9) for x in(-3.42,3.42)]
    for k in range(9 if not LITE else 4): y=F+2+k*(26.5/(8 if not LITE else 3)); [box('acero_o',x-.12,x+.12,y,y+.3,12.2,20.5) for x in(-3.5,3.5)]
    box('acero_o',-3.7,3.7,F-.2,y1,11.9,12.4); box('acero_o',-3.7,3.7,F-.2,y1,20.3,20.6)
    # puente de la calle 15
    box('cobre2',-W-18.4,-W,58,63,16.5,24.5); [box('ventana' if LITE else 'vidrio',-W-18.4,-W,y-.05,y+.05,z,z+2.2) for y in(57.97,63.03) for z in(17.6,21)]
    # entrada de la Novena Avenida: portal y marquesina
    y=-F; box('ladrillo',-5.5,5.5,y,y+3.2,0,15.6); box('remate',-6,6,y-.4,y+.4,15.9,16.7)
    add('ventana' if LITE else 'vidrio',[(-3.6,y-.1,.2),(3.6,y-.1,.2),(3.6,y-.1,6),(2.2,y-.1,7.4),(0,y-.1,8),(-2.2,y-.1,7.4),(-3.6,y-.1,6)],[tuple(range(7))])
    for z in(9.8,): box('ventana' if LITE else 'vidrio',-3.2,3.2,y-.12,y-.02,z,z+3.4)
    box('acero_o',-24,24,y-3.6,y,4.2,4.5)
    # estanque de agua y casetas en el techo
    def estanque(x,yy,z):
        for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1)): box('acero_o',x+a*1.7-.14,x+a*1.7+.14,yy+b_*1.7-.14,yy+b_*1.7+.14,z,z+5)
        lathe('madera',x,yy,[(2.5,z+5),(2.4,z+9.6)],10 if LITE else 24); lathe('techo',x,yy,[(2.7,z+9.6),(.1,z+11.6)],10 if LITE else 24)
    estanque(-16,-8,38); estanque(19,40,33); estanque(16,-44,33.5)
    for x,yy,z,a,b_,h in((-20,2,38,9,7,4),(18,-34,33.5,8,10,3.6),(-18,-46,29,7,8,3.4),(17,0,29,8,9,3.4),(-17,30,30,9,8,3.5),(12,117,25.6,10,5,3.2),(-15,90,25.6,9,8,3.4),(16,-80,24,7,7,3)): box('ladrillo3',x-a/2,x+a/2,yy-b_/2,yy+b_/2,z,z+h); box('techo',x-a/2,x+a/2,yy-b_/2,yy+b_/2,z+h,z+h+.1)
    ALTO=40
print('triangulos',sum(len(x)-2 for V,F_ in G.values() for x in F_))
if LITE:
    J={'caliza':'remate','marcov':'acero_o','hueco_o':'acero_o','paseo':'jardin','vidrio':'ventana'}; H={}
    for k,(V,F_) in G.items():
        if k=='tronco': continue
        A_=H.setdefault(J.get(k,k),([],[])); o=len(A_[0]); A_[0].extend(V); A_[1].extend(tuple(i+o for i in x) for x in F_)
    for k,(V,F_) in H.items():
        me=bpy.data.meshes.new(k); me.from_pydata(V,[],F_); me.materials.append(bpy.data.materials.new(k)); sc.collection.objects.link(bpy.data.objects.new(k,me)); print(k,sum(len(x)-2 for x in F_))
    bpy.ops.export_scene.gltf(filepath=out,export_yup=False,export_normals=False,export_texcoords=False,export_apply=True); raise SystemExit
def mat(n,c,r=.8,met=0,ruido=0,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    if ruido:
        N,L=t.nodes.new,t.links.new; g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.12); L(g.outputs['Position'],mp.inputs[0]); no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.22; no.inputs['Detail'].default_value=9; L(mp.outputs[0],no.inputs['Vector']); ra=N('ShaderNodeValToRGB'); L(no.outputs[0],ra.inputs[0]); e=ra.color_ramp.elements; e[0].position=.3; e[0].color=(*[x*(1-ruido) for x in c],1); e[1].position=.68; e[1].color=(*[min(1,x*1.08) for x in c],1); L(ra.outputs[0],b.inputs['Base Color'])
    return m

MM=dict(ventana=mat('ve',(.04,.055,.065),.08),granito=mat('gr',(.055,.057,.062),.3),vidrio_c=mat('vc',(.20,.27,.30),.06,.1),vidrio_g=mat('vg',(.075,.09,.10),.07,.1),vidrio_b=mat('vb',(.62,.68,.68),.22),vidrio=mat('vi',(.035,.05,.06),.06),marmol=mat('ma',(.74,.73,.70),.45,0,.08),torre=mat('to',(.17,.18,.19),.35,.3),vt1=mat('v1',(.10,.14,.17),.07,.2),vt2=mat('v2',(.16,.20,.22),.07,.2),vt3=mat('v3',(.07,.09,.12),.07,.2),losa=mat('lo',(.33,.33,.33),.9,0,.2),techo=mat('te',(.20,.195,.19),.95,0,.3),metal=mat('me',(.55,.56,.57),.35,.8),aluminio=mat('al',(.62,.63,.64),.35,.6),jardin=mat('ja',(.50,.50,.49),.7,0,.12),agua=mat('ag',(.02,.05,.06),.04),hoja=mat('ho',(.09,.17,.035),.8,0,.35),tronco=mat('tr',(.35,.33,.30),.9),
 ladrillo=mat('l1',(.255,.105,.07),.92,0,.3),ladrillo2=mat('l2',(.36,.185,.10),.92,0,.28),ladrillo3=mat('l3',(.20,.09,.066),.92,0,.3),ladrillo4=mat('l4',(.31,.16,.105),.92,0,.28),remate=mat('re',(.45,.33,.24),.85,0,.2),caliza=mat('ca',(.36,.33,.29),.9,0,.2),marcov=mat('mv',(.045,.075,.06),.5),acero_o=mat('ao',(.055,.06,.065),.5,.4),hueco_o=mat('hu',(.01,.01,.01),1),claraboya=mat('cl',(.35,.45,.48),.1,.2),cobre2=mat('c2',(.20,.33,.28),.6,.2),madera=mat('md',(.22,.14,.085),.9,0,.3),paseo=mat('pa',(.42,.41,.39),.8))
def obj(n,V,F_,m):
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F_); me.materials.append(m); me.update(); sc.collection.objects.link(bpy.data.objects.new(n,me))
for k,(V,F_) in G.items(): obj(k,V,F_,MM[k])
# entorno: los edificios vecinos reales, sin detalle
sys.path.insert(0,__file__.rsplit('/',1)[0]); import edificios as ED   # solo para las imagenes
G={}
if cual=='moma': ce=(-140,-920); loc=lambda p:(p[0]-ce[0],-(p[1]-ce[1])); prop=lambda g:-227.5<g['c'][0]<-50 and -952<g['c'][1]<-889 and not(g['h']==45)
else: ce=(-1269.75,2092); loc=lambda p:(-(p[1]-ce[1]),-(p[0]-ce[0])); prop=lambda g:math.dist(g['c'],ce)<3
box('suelo',-3000,3000,-3000,3000,-1,-.03)
VISTA={'moma':{'jardin':((118,262,190),(-14,2,68),50),'calle':((125,-262,120),(-14,0,66),40)},'chelsea':{'decima':((-215,232,125),(-4,38,6),44),'novena':((-120,-235,105),(0,-30,8),42)}}[cual][view]
cx_,cy_=VISTA[0][0],VISTA[0][1]
for g in ED.B:
    if math.dist(g['c'],ce)>900 or prop(g): continue
    for q in g['P']:
        r=[loc(p) for p in q[0]]; mx_=sum(p[0] for p in r)/len(r); my_=sum(p[1] for p in r)/len(r)
        # lo que quedaria entre la camara y el edificio se saca
        t=((mx_-cx_)*(-cx_)+(my_-cy_)*(-cy_))/(cx_**2+cy_**2); dd=math.dist((mx_,my_),(cx_*(1-t),cy_*(1-t)))
        if -.4<t<.93 and dd<(150 if cual=='moma' else 92) and g['h']>(12 if cual=='moma' else 18): continue
        r=ccw(r); n=len(r)
        if n>2: m='ciudad' if random.random()<.6 else 'ciudad2'; add(m,[(x,y,0) for x,y in r]+[(x,y,g['h']) for x,y in r],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n))])
CI=dict(suelo=mat('su',(.13,.13,.135),.9),ciudad=mat('c1',(.43,.43,.43),.9),ciudad2=mat('c3',(.36,.365,.375),.9))
for k,(V,F_) in G.items(): obj(k,V,F_,CI[k])
if cual=='moma':
    for o in sc.objects:
        if o.name.startswith('ciudad'): o.visible_shadow=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nn,ll=w.node_tree.nodes,w.node_tree.links; bg=nn['Background']
tc=nn.new('ShaderNodeTexCoord'); se=nn.new('ShaderNodeSeparateXYZ'); ll.new(tc.outputs['Generated'],se.inputs[0]); r1=nn.new('ShaderNodeValToRGB'); ll.new(se.outputs[2],r1.inputs[0]); e=r1.color_ramp.elements; e[0].position=0; e[0].color=(.66,.76,.86,1); e[1].position=.6; e[1].color=(.13,.29,.6,1)
mp=nn.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.4); no=nn.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2; no.inputs['Detail'].default_value=10; no.inputs['Distortion'].default_value=.5; ll.new(tc.outputs['Generated'],mp.inputs[0]); ll.new(mp.outputs[0],no.inputs['Vector']); r2=nn.new('ShaderNodeValToRGB'); ll.new(no.outputs[0],r2.inputs[0]); r2.color_ramp.elements[0].position=.55; r2.color_ramp.elements[1].position=.82
mx=nn.new('ShaderNodeMix'); mx.data_type='RGBA'; ll.new(r2.outputs[0],mx.inputs[0]); ll.new(r1.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.94,.95,.96,1); ll.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.8
s=bpy.data.lights.new('s','SUN'); s.energy=3.4; s.color=(1,.92,.8); s.angle=.01; so=bpy.data.objects.new('s',s); so.rotation_euler=Vector((.42,.80,-.62)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)

so.rotation_euler=Vector((-.80,-.18,-.62) if cual=='moma' and view=='jardin' else (.78,-.12,-.62) if cual=='chelsea' and view=='decima' else (.45,.75,-.62)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=9000; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36
co.location=VISTA[0]; co.rotation_euler=(Vector(VISTA[1])-Vector(VISTA[0])).to_track_quat('-Z','Y').to_euler(); cam.lens=VISTA[2]
rx=int(sys.argv[3]); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=int(sys.argv[4]); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03
r.resolution_x=rx; r.resolution_y=int(rx*(1.2 if cual=='moma' else .75)); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.15
r.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('segundos',time.time()-t)
