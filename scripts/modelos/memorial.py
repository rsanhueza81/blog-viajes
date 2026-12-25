# Memorial del 11 de septiembre.  python3 memorial.py glb crudo.glb   |   python3 memorial.py aire|pileta <ancho> <muestras> salida.png
# Origen: el punto medio entre las dos piletas. x corre hacia el oriente (rumbo 119,12) e y hacia el norte de Manhattan.
# Piletas: contorno y centro segun OpenStreetMap (54,3 m por lado, con un vacio de 14,5 m al medio); caen 9,1 m y el vacio 6,1 m
# mas (sitio del memorial). Pabellon del museo: contorno y altura de NYC Building Footprints. Plaza: bordes segun los ejes de
# calle oficiales. Aproximado: los arboles (son cerca de 400; aqui van en hileras), los muros del pabellon y las franjas verdes.
import sys,math,random; sys.path.insert(0,__file__.rsplit('/',1)[0])
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from piezas import *
view=sys.argv[1]; LITE=view=='glb'; random.seed(11)
C=((-33.53,52),(33.53,-52)); H=27.13; V=7.25; HB,HV=-9.1,-15.2; Z=.25
PLAZA=[(-55.5,-104),(98.5,-104),(82.5,-38),(62.8,36),(49.7,90),(-121,90),(-107.5,45),(-86.5,-14),(-71.5,-55)]
PAB=[(64.6,-2.8),(56.8,32.5),(25.4,15.9),(6.4,10.6),(4.1,-4.2),(28.7,-4.8)]
VENT=[[(-56.1,-37.6),(-48.6,-63.1),(-57.5,-63.5),(-66.9,-37.8)],[(-59.3,-26.2),(-71.9,-29.7),(-84,6.9),(-68.1,7.1)]]
cuad=lambda c,h:[(c[0]-h,c[1]-h),(c[0]+h,c[1]-h),(c[0]+h,c[1]+h),(c[0]-h,c[1]+h)]
placa('plaza',[PLAZA]+[cuad(c,H) for c in C],Z)
n=len(PLAZA); add('plaza',[(x,y,z) for z in(0,Z) for x,y in PLAZA],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
giro=lambda c,k:(lambda a,b:(c[0]+[a,-b,-a,b][k],c[1]+[b,a,-b,-a][k]))   # los cuatro lados son iguales
for c in C:
    for k in range(4):
        g=giro(c,k); W=H-1.9                                    # el muro del agua
        q=lambda m,P:add(m,[(*g(a,b),z) for a,b,z in P],[(0,1,2,3)])
        # baranda de bronce con los nombres: inclinada hacia quien lee
        q('bronce_m',[(-H,-H,Z),(H,-H,Z),(H,-H,1.0),(-H,-H,1.0)]); q('nombres',[(-H,-H,1.0),(H,-H,1.0),(W,-W,1.25),(-W,-W,1.25)]); q('bronce_m',[(-W,-W,1.25),(W,-W,1.25),(W,-W,.5),(-W,-W,.5)])
        q('granito_m',[(-W,-W,.5),(W,-W,.5),(W,-W,HB),(-W,-W,HB)])
        N=34 if LITE else 150; d=2*W/N                          # la cascada, en hilos
        for i in range(N):
            a=-W+d*(i+.14); b=a+d*.72; q('cascada',[(a,-W+.25,.35),(b,-W+.25,.35),(b,-W+.55,HB),(a,-W+.55,HB)])
        q('espuma',[(-W+.4,-W+.4,HB+.12),(W-.4,-W+.4,HB+.12),(W-2.2,-W+2.2,HB+.12),(-W+2.2,-W+2.2,HB+.12)])
        # el vacio del centro
        q('vacio',[(-V,-V,HB),(V,-V,HB),(V,-V,HV),(-V,-V,HV)]); q('espuma',[(-V-.7,-V-.7,HB+.12),(V+.7,-V-.7,HB+.12),(V,-V,HB+.05),(-V,-V,HB+.05)])
        M=8 if LITE else 40
        for i in range(M): a=-V+2*V*(i+.2)/M; b=a+2*V*.55/M; q('cascada',[(a,-V+.12,HB),(b,-V+.12,HB),(b,-V+.2,HV),(a,-V+.2,HV)])
    placa('estanque',[cuad(c,H-1.9),cuad(c,V)],HB); placa('vacio',[cuad(c,V)],HV)
# ---- pabellon del museo: bajo, de caras inclinadas, acero y vidrio
def alto(x,y): return 20+3.8*max(0,min(1,(y+5)/37))             # 20 a 23,8 m
n=len(PAB); T=[(x*.985+.5,y*.97+.3,alto(x,y)) for x,y in PAB]
for i in range(n):
    j=(i+1)%n; a,b=PAB[i],PAB[j]; A,B=T[i],T[j]; L=math.dist(a,b); vid=i in(2,3)       # el atrio, hacia la pileta norte
    P=lambda s,t:tuple((a[k]+(b[k]-a[k])*s)*(1-t)+(A[k]+(B[k]-A[k])*s)*t for k in(0,1))+(Z*(1-t)+(A[2]+(B[2]-A[2])*s)*t,)
    if vid: add('vidrio_c',[P(0,0),P(1,0),P(1,.86),P(0,.86)],[(0,1,2,3)]); add('acero_m',[P(0,.86),P(1,.86),P(1,1),P(0,1)],[(0,1,2,3)])
    else:
        m=max(2,round(L/6))                                     # planchas en diagonal, de dos tonos
        for k in range(m): add('acero_m' if k%2 else 'acero_n',[P(k/m,0),P((k+1)/m,0),P((k+1)/m,1),P(k/m,1)],[(0,1,2,3)])
add('acero_m',T,relleno([[(x,y) for x,y,_ in T]])); xs=[(X,Y,alto((X-.5)/.985,(Y-.3)/.97)+.2) for X,Y in((x*.55+15.5,y*.55+4) for x,y,z in T)]; add('techo',xs,relleno([[(x,y) for x,y,_ in xs]]))
if not LITE: [prisma('acero_n',v,Z,8 if i else 11) for i,v in enumerate(VENT)]
# ---- franjas verdes y arboles en hileras
def dentro(p,Q):
    r=False
    for i in range(len(Q)):
        (x1,y1),(x2,y2)=Q[i],Q[(i+1)%len(Q)]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: r=not r
    return r
def lejos(p,Q,d): 
    m=1e9
    for i in range(len(Q)):
        (x1,y1),(x2,y2)=Q[i],Q[(i+1)%len(Q)]; l=(x2-x1)**2+(y2-y1)**2; t=max(0,min(1,((p[0]-x1)*(x2-x1)+(p[1]-y1)*(y2-y1))/l)); m=min(m,math.dist(p,(x1+t*(x2-x1),y1+t*(y2-y1))))
    return m>d
def libre(p,d): return dentro(p,PLAZA) and lejos(p,PLAZA,d*.8) and all(max(abs(p[0]-c[0]),abs(p[1]-c[1]))>H+d*1.7 for c in C) and all(not dentro(p,Q) and lejos(p,Q,d) for Q in [PAB]+VENT)
def roble(x,y,r,h):
    K=6 if LITE else 9; vara('tronco',(x,y,Z),(x,y,h*.45),.22 if LITE else .16,3); a0=random.random()*6
    an=[(r*f*random.uniform(.85,1.1),h*t) for f,t in((.62,.36),(1,.58),(.72,.84))]; P=[(x,y,h*.3)]+[(x+q*math.cos(a0+2*math.pi*i/K+j*.4),y+q*math.sin(a0+2*math.pi*i/K+j*.4),z) for j,(q,z) in enumerate(an) for i in range(K)]+[(x,y,h)]
    F=[(0,1+(i+1)%K,1+i) for i in range(K)]
    for j in range(2): F+=[(1+j*K+i,1+j*K+(i+1)%K,1+(j+1)*K+(i+1)%K,1+(j+1)*K+i) for i in range(K)]
    add('roble',P,F+[(1+2*K+i,1+2*K+(i+1)%K,3*K+1) for i in range(K)])
total=0; y=-99
while y<88:
    x=-120; tramo=None
    while x<100:
        ok=libre((x,y),4.2) and random.random()<.985
        if ok: roble(x+random.uniform(-.5,.5),y+random.uniform(-.3,.3),random.uniform(2.5,3.2),random.uniform(9,12)); total+=1
        if ok and tramo is None: tramo=x-2.5
        if not ok and tramo is not None: add('cesped',[(tramo,y-1.1,Z+.06),(x-4,y-1.1,Z+.06),(x-4,y+1.1,Z+.06),(tramo,y+1.1,Z+.06)],[(0,1,2,3)]); tramo=None
        x+=6.2
    y+=6.4
print('arboles',total)
if LITE: exportar(sys.argv[-1]); raise SystemExit
CO={'plaza':((.33,.32,.30),.8),'bronce_m':((.09,.065,.04),.35),'nombres':((.14,.10,.06),.3),'granito_m':((.05,.052,.056),.4),'cascada':((.80,.88,.92),.25),'espuma':((.75,.84,.88),.4),'estanque':((.04,.085,.10),.06),'vacio':((.012,.014,.016),.5),'acero_m':((.52,.54,.55),.35),'acero_n':((.38,.40,.41),.35),'vidrio_c':((.12,.19,.21),.06),'vidrio_g':((.05,.08,.09),.06),'techo':((.30,.31,.31),.8),'cesped':((.08,.15,.04),.95),'roble':((.10,.20,.045),.85),'tronco':((.09,.065,.045),.95),'suelo':((.16,.16,.16),.95),'ciudad':((.42,.42,.42),.9)}
S=[(-2000,-2000),(2000,-2000),(2000,2000),(-2000,2000)]; P=[p for a in [S]+[cuad(c,H+3) for c in C] for p in a]; F=[('suelo',([(x,y,-.05) for x,y in P],relleno([S]+[cuad(c,H+3) for c in C])))]
F+=ciudad((-74.013129,40.711585),119.12,420,lambda x,y,h:h in(8,11) or (0<x<62 and -10<y<33) or y<-60 or x>70 and y<40)
a,b,l={'aire':((95,-235,200),(-6,14,8),36),'pileta':((72,-104,17),(26,-44,-3),24)}[view]
imagen(CO,a,b,l,int(sys.argv[2]),int(int(sys.argv[2])*.7),int(sys.argv[3]),sys.argv[-1],sol=(-.35,.55,-.7),fondo=F)
