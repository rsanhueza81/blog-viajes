# Puente de Brooklyn.  python3 brooklyn.py glb crudo.glb   |   python3 brooklyn.py lado|torre <ancho> <muestras> salida.png
# Despues, weld y meshopt como en met.py.
# Origen: la torre de Manhattan (carta nautica de NOAA, corrida 1 m para quedar al medio de las dos calzadas oficiales).
# x va hacia Brooklyn (rumbo 136,24), y hacia el noreste. El mapa es plano: 0 es el nivel del agua.
# Medidas publicadas (National Park Service y HAER NY-18): vano central 486,3 m; laterales 283,5 m; torres 84,3 m sobre el
# agua, 42,7 x 18 m abajo y 41,5 x 16,2 m arriba; arcos de 10,3 m de ancho; calzada a 36,35 m en las torres; ancho 25,9 m;
# anclajes de 39,3 x 36,3 m; cuatro cables. Aproximado: molduras, reticulado, y la bajada de los accesos (en la realidad
# el terreno sube; aqui bajan hasta el suelo plano). Los cables van mas gruesos que los reales, para que se vean de lejos.
import sys,math; sys.path.insert(0,__file__.rsplit('/',1)[0])
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from piezas import *
view=sys.argv[1]; LITE=view=='glb'
V0,VL,AN=486.3,283.5,39.3; A0,A1=-VL,V0+VL; FM,FB=-688,1058   # anclajes y fin de los accesos
CALLES=[(-383,14),(-611,6.5)]                                   # Pearl y Rose: ahi el acceso va abierto
PEND=.0325; ZA=27.1; ZT=36.35; ZM=41.15; ZE=ZA-AN*PEND
def z(x):
    if x<A0-AN: return .4+(ZE-.4)*(x-FM)/(A0-AN-FM)
    if x>A1+AN: return .4+(ZE-.4)*(FB-x)/(FB-A1-AN)
    if x<A0: return ZA-(A0-x)*PEND
    if x>A1: return ZA-(x-A1)*PEND
    if x<0: return ZT+(ZT-ZA)*x/VL
    if x>V0: return ZT-(ZT-ZA)*(x-V0)/VL
    t=(x-V0/2)/(V0/2); return ZT+(ZM-ZT)*(1-t*t)
def sube(x):                                                    # la pasarela va 5,5 m sobre la calzada y baja en los accesos
    d=max(A0-x,x-A1,0); return 5.5 if d<AN else max(.5,5.5-(d-AN)/22)
def tramos(a,b,paso):
    n=max(1,round((b-a)/paso)); return [a+(b-a)*i/n for i in range(n+1)]
def cinta(m,xs,y0,y1,za,zb):                                    # losa que sigue la calzada
    n=len(xs); V=[(x,y,h(x)) for h in(za,zb) for x in xs for y in(y0,y1)]; F=[]
    for i in range(n-1):
        a,b,c,d=2*i,2*i+1,2*i+3,2*i+2; o=2*n; F+=[(a,b,c,d),(a+o,b+o,c+o,d+o),(a,d,d+o,a+o),(b,c,c+o,b+o)]
    add(m,V,F)
OE,OI=12.45,3.05
XS=sorted(set(tramos(A0,0,40)+tramos(0,V0,24)+tramos(V0,A1,40)))
for s in(-1,1): cinta('asfalto_p',XS,s*3.4,s*12.1,lambda x:z(x)-.3,lambda x:z(x)+.05); cinta('acero_p',XS,s*2.9,s*12.6,lambda x:z(x)-1.6,lambda x:z(x)-.32)
XP=sorted(set(XS+tramos(A0-AN-90,A0,20)+tramos(A1,A1+AN+90,20)+[FM+30,FB-30]))
cinta('tablas',XP,-2.55,2.55,lambda x:z(x)+sube(x)-.35,lambda x:z(x)+sube(x))
# vigas de reticulado: dos por fuera y dos bajo la pasarela
def viga(y,alto,sep):
    X=tramos(A0,A1,sep)
    for h in(-1.2,alto): cinta('acero_p',XS,y-.3,y+.3,lambda x:z(x)+h-.32,lambda x:z(x)+h+.32)
    for a,b in zip(X,X[1:]):
        if min(abs(a),abs(b),abs(a-V0),abs(b-V0))<8 and not LITE: pass
        for (xa,za),(xb,zb) in(((a,-1.2),(b,alto)),((a,alto),(b,-1.2))):
            w=.2; add('reja',[(xa-w,y,z(xa)+za),(xa+w,y,z(xa)+za),(xb+w,y,z(xb)+zb),(xb-w,y,z(xb)+zb)],[(0,1,2,3)])
for s in(-1,1): viga(s*OE,4.4,9.14 if LITE else 4.57); viga(s*OI,5.1,9.14 if LITE else 4.57)
# ---- torres
def ojiva(a,b,ys,ya,n):
    w,h=b-a,ya-ys; R=(w*w/4+h*h)/w; t=math.acos(((a+b)/2-a-R)/R); L=[(a+R+R*math.cos(math.pi+(t-math.pi)*i/n),ys+R*math.sin(math.pi+(t-math.pi)*i/n)) for i in range(n+1)]
    return L+[(a+b-y,q) for y,q in L[-2::-1]]
VA=((-12.89,-2.6),(2.6,12.89)); PISO,ARR,APEX=34.9,60.2,72; NA=5 if LITE else 14
def torre(x0):
    f=lambda y,q,x:(x0+x,y,q)
    talud('sillar_b',x0,0,9,21.35,-1,8.5,20.95,33.4); caja('moldura',x0-9.3,x0+9.3,-21.8,21.8,33.4,PISO)
    P=[(-20.75,PISO)]
    for a,b in VA: P+=[(a,PISO)]+ojiva(a,b,ARR,APEX,NA)+[(b,PISO)]
    P+=[(20.75,PISO),(20.75,80.6),(-20.75,80.6)]; prisma('sillar_b',P,-8.1,8.1,f)
    for s in(-1,1):
        for a,b in VA:                                          # moldura de cada arco
            o,i=ojiva(a-1.5,b+1.5,ARR,APEX+2.1,NA),ojiva(a-.1,b+.1,ARR,APEX+.1,NA); n=len(o); x=s*8.1; X=s*8.75
            add('moldura',[f(*p,X) for p in o]+[f(*p,X) for p in i]+[f(*p,x) for p in o]+[f(*p,x) for p in i],[t for k in range(n-1) for t in((k,k+1,n+k+1,n+k),(k,k+1,2*n+k+1,2*n+k),(n+k,n+k+1,3*n+k+1,3*n+k))])
        for y0,y1 in((-1.7,1.7),(-20.75,-18.2),(18.2,20.75)): caja('sillar_b',x0+s*8.1,x0+s*9.1,y0,y1,PISO,59.6); caja('sillar_b',x0+s*8.1,x0+s*8.8,y0+.2,y1-.2,59.6,79.6)
        for y0,y1 in((-21.4,-13.9),(-2.1,2.1),(13.9,21.4)): caja('moldura',x0+s*7.9,x0+s*9.4,y0,y1,59.5,60.4)
        for k in(-1,1): caja('sillar_b',x0+k*8.1,x0+k*5.6,s*20.75,s*21.45,PISO,79.6)
        caja('moldura',x0-9.4,x0+9.4,s*20.5,s*21.9,59.5,60.4)
    caja('moldura',x0-8.8,x0+8.8,-21.5,21.5,79.6,80.6); caja('moldura',x0-9.4,x0+9.4,-22.1,22.1,80.6,82); caja('sillar_b',x0-8.4,x0+8.4,-21,21,82,83.8); caja('moldura',x0-8.7,x0+8.7,-21.3,21.3,83.8,84.3)
    for y in(-OE,-OI,OI,OE): caja('acero_p',x0-4.4,x0+4.4,y-1.2,y+1.2,84.3,85.9)
torre(0); torre(V0)
# ---- anclajes y accesos de piedra
def arcos(xs,h,y,m='arco_b'):                                   # arcos ciegos en los costados
    for a,b in xs:
        c,w=(a+b)/2,(b-a)/2; t=h(c)-w; t=max(t,1); add(m,[(a,y,.05),(b,y,.05)]+[(c+w*math.cos(math.pi*i/8),y,t+w*math.sin(math.pi*i/8)) for i in range(9)],[tuple(range(11))])
for x0,s in((A0,-1),(A1,1)):
    c=x0+s*AN/2; t=z(c)-3; talud('sillar_b',c,0,AN/2,18.15,0,AN/2-1.8,15.9,t); caja('moldura',c-AN/2+.9,c+AN/2-.9,-16.9,16.9,t,t+1.3); X=tramos(min(x0,x0+s*AN),max(x0,x0+s*AN),20)
    cinta('sillar_b',X,-15.6,15.6,lambda x:t+1.2,lambda x:z(x)-.2)
    for k in(-1,1):
        cinta('asfalto_p',X,k*2.9,k*12.4,lambda x:z(x)-.3,lambda x:z(x)+.05); cinta('moldura',X,k*14.9,k*15.8,lambda x:z(x)-.3,lambda x:z(x)+1.2)
        q=17.6/2-.6
        for d in(-1,1):
            w=6; e=c+d*8.7; zt=t-3; V=[(e-w,1.5),(e+w,1.5)]+[(e+w*math.cos(math.pi*i/8),zt-w+w*math.sin(math.pi*i/8)) for i in range(9)]
            add('arco_b',[(x,k*(18.15-(18.15-15.9)*h/t+.12),h) for x,h in V],[tuple(range(11))])
def acceso(a,b):
    cortes=[(c-m,c+m) for c,m in CALLES if a<c<b]; ini=a
    for c0,c1 in cortes+[(b,b)]:
        if c0>ini:
            X=tramos(ini,c0,30); cinta('sillar_b',X,-12.6,12.6,lambda x:0,lambda x:z(x)-.25)
            for k in(-1,1): L=[(x+1.6,x+12.4) for x in tramos(ini,c0,14)[:-1] if z(x+7)>9 and x+13<c0]; arcos(L,lambda x:z(x)-2.4,k*12.7)
        if c1>c0: cinta('acero_p',[c0,c1],-12.6,12.6,lambda x:z(x)-1.3,lambda x:z(x)-.25)
        ini=c1
    X=tramos(a,b,30)
    for k in(-1,1): cinta('asfalto_p',X,k*2.6,k*12,lambda x:z(x)-.3,lambda x:z(x)+.05); cinta('moldura',X,k*12,k*12.95,lambda x:z(x)-.5,lambda x:z(x)+1.1)
acceso(FM,A0-AN); acceso(A1+AN,FB)
# ---- cables, tirantes y luces
TOP=85.6
def cable(y):
    alto=5.1 if abs(y)<5 else 4.4; f=TOP-(ZM+alto+1.4); g=f*(VL/V0)**2; za=ZA+1.4
    def c(x):
        if x<0: t=(x-A0)/VL; return za+(TOP-za)*t-4*g*t*(1-t)
        if x>V0: t=(A1-x)/VL; return za+(TOP-za)*t-4*g*t*(1-t)
        t=x/V0; return TOP-4*f*t*(1-t)
    tubo('cable',[(x,y,c(x)) for x in tramos(A0,0,20)+tramos(0,V0,20)[1:]+tramos(V0,A1,20)[1:]],.48)
    for x in tramos(A0,A1,9.14 if LITE else 4.57)[1:-1]:
        if min(abs(x),abs(x-V0))>10 and c(x)-z(x)-alto>1.2: vara('tirante',(x,y,z(x)+alto),(x,y,c(x)),.15 if LITE else .08)
    for x0 in(0,V0):
        for d in(-1,1):
            for k in range(4,29,4 if LITE else 1): x=x0+d*k*4.57; vara('tirante',(x0+d*6.5,y,TOP-1.4),(x,y,z(x)+alto),.17 if LITE else .09)
    if abs(y)>5:
        for x in tramos(A0+6,A1-6,14):
            if min(abs(x),abs(x-V0))>9: h=c(x)+.9; add('perla',[(x+a,y+b,h+e) for a,b,e in((.75,0,0),(0,.75,0),(-.75,0,0),(0,-.75,0),(0,0,.75),(0,0,-.75))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)])
for y in(-OE,-OI,OI,OE): cable(y)
if LITE: exportar(sys.argv[-1]); raise SystemExit
CO={'sillar_b':((.44,.39,.32),.95),'moldura':((.52,.47,.39),.9),'arco_b':((.17,.15,.13),1),'asfalto_p':((.09,.09,.095),.9),'acero_p':((.42,.37,.28),.6),'reja':((.42,.37,.28),.6),'tablas':((.33,.24,.16),.85),'cable':((.42,.38,.31),.5),'tirante':((.36,.34,.30),.5),'perla':((.95,.93,.85),.4),'agua':((.035,.075,.09),.12),'suelo':((.16,.16,.155),.95),'ciudad':((.42,.42,.42),.9)}
F=[('agua',([(-4000,-4000,-.2),(5000,-4000,-.2),(5000,4000,-.2),(-4000,4000,-.2)],[(0,1,2,3)]))]+ciudad((-73.998336,40.707273),136.24,2600,lambda x,y,h:abs(y)<15 or x>-95)
F.append(('suelo',([(-4000,-4000,-.1),(-105,-4000,-.1),(-105,4000,-.1),(-4000,4000,-.1)],[(0,1,2,3)])))
a,b,l={'lado':((800,-330,95),(130,10,42),30),'torre':((95,-9,47.5),(0,0,60),26)}[view]
imagen(CO,a,b,l,int(sys.argv[2]),int(int(sys.argv[2])*.6),int(sys.argv[3]),sys.argv[-1],sol=(-.35,.8,-.55),fondo=F)
