# Barclays Center.   python3 barclays.py <entrada|aire|lado> <ancho> <muestras> salida.png   |   python3 barclays.py glb salida.glb      Necesita shapely.
# Exacto: contorno y altura (NYC Building Footprints), borde de la marquesina (OpenStreetMap) y sus medidas publicadas: a 9,1 m del suelo, vuela unos
# 25 m y tiene un hoyo de 36 x 17 m. Aproximado: las alturas de las franjas de acero, sacadas de cinco fotos (se tocan al frente y se abren en los
# costados; por Dean y la Sexta no hay foto), la curva del techo verde y el lugar de la entrada del metro. Sin el letrero, que es una marca. La vista `foto` (ancho muestras x y mira_x mira_z lente) pone la
# camara donde se tomo una foto real, para comparar. Marco: x a lo largo de la entrada, hacia Flatbush; y hacia el fondo; z arriba. Origen en el medio de la entrada.
import sys,math,random; sys.path.insert(0,__file__.rsplit('/',1)[0])
from piezas import *
import numpy as np
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
random.seed(8); vista,out=sys.argv[1],sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True)
O=(-73.97606,40.68302); RUMBO=220; K=111319.49; KX=K*math.cos(math.radians(O[1])); r=math.radians(RUMBO); S,C=math.sin(r),math.cos(r)
f=lambda q:((q[0]-O[0])*KX*S+(q[1]-O[1])*K*C,-(q[0]-O[0])*KX*C+(q[1]-O[1])*K*S)
NYC=[(-73.975803,40.683329),(-73.974473,40.683057),(-73.974485,40.683029),(-73.974431,40.682958),(-73.974385,40.682826),(-73.974367,40.682667),(-73.974403,40.682467),(-73.974192,40.682422),(-73.974261,40.682234),(-73.974496,40.682285),(-73.974544,40.682218),(-73.974681,40.681829),(-73.975193,40.681933),(-73.975167,40.682006),(-73.975848,40.682144),(-73.976342,40.682873),(-73.976169,40.682953),(-73.976030,40.683062),(-73.975921,40.683168),(-73.975843,40.683294),(-73.975817,40.683289)]
OSM=[(-73.9764936,40.683074),(-73.9764689,40.6831195),(-73.976396,40.6831866),(-73.9763101,40.6832502),(-73.9761404,40.6833523),(-73.976088,40.6833685),(-73.9760094,40.6833691),(-73.9757948,40.6833327),(-73.9744712,40.6830527),(-73.974483,40.6830207),(-73.9744293,40.6829513),(-73.974384,40.682818),(-73.9743659,40.6826589),(-73.9743745,40.6825627),(-73.9744013,40.6824584),(-73.974199,40.6824156),(-73.974272,40.6822169),(-73.9744843,40.6822618),(-73.9745429,40.6822099),(-73.9746795,40.6818206),(-73.9748539,40.6818569),(-73.9748901,40.6817547),(-73.9750431,40.6817867),(-73.9749817,40.6819538),(-73.9758469,40.6821359),(-73.9764872,40.6830279)]
B=Polygon([f(q) for q in NYC]).buffer(0); T=Polygon([f(q) for q in OSM]).buffer(0)
T=T.intersection(Polygon([(-90,-60),(90,-60),(90,14),(-90,14)]))      # de OpenStreetMap, solo la marquesina
if vista=='plano':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    F_,a=plt.subplots(figsize=(9,9)); a.plot(*B.exterior.xy,'k-'); a.plot(*T.exterior.xy,'r--'); a.plot(0,0,'bo'); a.set_aspect('equal'); a.grid(); F_.savefig(out,dpi=70); print([ (round(x),round(y)) for x,y in B.exterior.coords]); print([(round(x),round(y)) for x,y in T.exterior.coords]); raise SystemExit
PEGADAS=[Polygon([f(q) for q in t]).buffer(0) for t in [[(-73.97456, 40.68206), (-73.97449, 40.68227), (-73.97417, 40.68221), (-73.97431, 40.68162), (-73.97461, 40.68168), (-73.97448, 40.68204)], [(-73.97517, 40.68199), (-73.97519, 40.68193), (-73.97486, 40.68186), (-73.9749, 40.68175), (-73.9757, 40.68192), (-73.97584, 40.68213)], [(-73.97409, 40.6824), (-73.9744, 40.68247), (-73.97439, 40.68283), (-73.97447, 40.68306), (-73.97385, 40.68293)]]]; TORRES=unary_union(PEGADAS)      # las tres pegadas al estadio (NYC Building Footprints)
liso=lambda p,a:p.buffer(-a,join_style='round').buffer(2*a,join_style='round').buffer(-a,join_style='round')
suave=lambda a,b,v:(lambda t:t*t*(3-2*t))(min(1,max(0,(v-a)/(b-a))))
cuerpo=liso(B.buffer(3).buffer(-3),6).intersection(B.buffer(.5)).buffer(0); todo=liso(unary_union([T,B]).buffer(3).buffer(-3),6).intersection(unary_union([T,B]).buffer(.5)).buffer(0)
class Anillo:                                                   # borde con puntos parejos, su normal hacia afuera y alturas que se interpolan entre estaciones
    def __init__(s,p,paso,est):
        e=p.exterior if p.exterior.is_ccw else LineString(list(p.exterior.coords)[::-1]); s.e=e; L=e.length; n=round(L/paso); s.p=[]
        for i in range(n):
            d=L*i/n; c,a,b=e.interpolate(d),e.interpolate((d-2)%L),e.interpolate((d+2)%L); u=math.hypot(b.x-a.x,b.y-a.y); s.p.append((c.x,c.y,(b.y-a.y)/u,-(b.x-a.x)/u,d))
        K_=sorted((e.project(Point(x,y)),lo,hi) for x,y,lo,hi in est); K_=[(K_[-1][0]-L,*K_[-1][1:]),*K_,(K_[0][0]+L,*K_[0][1:])]; k=[q[0] for q in K_]
        from scipy.interpolate import PchipInterpolator as I; s.lo,s.hi=I(k,[q[1] for q in K_]),I(k,[q[2] for q in K_])
    def z(s,p): return float(s.lo(p[4])),float(s.hi(p[4]))
    def cerca(s,x,y): return s.z((0,0,0,0,s.e.project(Point(x,y))))
# (x, y, desde, hasta): Atlantic queda a la izquierda (x negativo) y Flatbush a la derecha
baja=Anillo(todo,3.4,[(-6,-33,10.4,16),(-30,-26,10.2,16),(-42,-3,8,15.6),(-50,14,4,14.4),(-60,36,1.6,13),(-74,68,1.0,12),(-88,99,.9,10.4),(-62,135,2,10.5),(-14,155,3,11.5),(27,174,3,11.5),(63,77,2,9.5),(52,48,3.8,10.8),(38,18,6.8,13.4),(29,-10,9.8,15.6),(20,-31,10.4,16)])
alta=Anillo(cuerpo,3.4,[(-5,-1,16.8,25.6),(-39,-4,16.6,28),(-50,18,17.6,30.4),(-61,40,18.8,31),(-74,68,18.2,29.4),(-88,99,13,23),(-62,135,14,24),(-14,155,15,26),(27,174,15,26),(63,77,15,23),(50,45,17.6,24.6),(37,14,17.6,25),(27,-7,16.8,25)])
def franja(A,filas,vuelo):                                      # laminas horizontales: cada fila asoma un poco abajo, y el tono cambia por tramos
    n=len(A.p); Z=[A.z(p) for p in A.p]
    for j in range(filas):
        tono=None
        for i in range(n):
            if tono is None or random.random()<.3: tono=random.choice(('oxido','oxido','oxido2','oxido3'))
            q=[]
            for k,t,o in((i,j/filas,.45),(i+1,j/filas,.45),(i+1,(j+1)/filas,0),(i,(j+1)/filas,0)):
                x,y,nx,ny,_=A.p[k%n]; a,b=Z[k%n]; c=vuelo*math.sin(math.pi*t)-1.05+o if TORRES.distance(Point(x,y))>2.6 else -1.3+o; q.append((x+nx*c,y+ny*c,a+(b-a)*t))
            add(tono,q,[(0,1,2,3)])
franja(baja,5,.3); franja(alta,6,.9)
# el vidrio que queda detras: vestibulos en la calle y los dos "ojos" de los costados
V=[(x-nx*2.2,y-ny*2.2) for x,y,nx,ny,_ in alta.p]; n=len(V)
add('vidrio_ba',[(x,y,z) for z in(0,21) for x,y in V],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
for i in range(n): x,y=V[i]; nx,ny=alta.p[i][2:4]; add('montante',[(x+nx*.1-ny*.12,y+ny*.1+nx*.12,0),(x+nx*.1+ny*.12,y+ny*.1-nx*.12,0),(x+nx*.1+ny*.12,y+ny*.1-nx*.12,21),(x+nx*.1-ny*.12,y+ny*.1+nx*.12,21)],[(0,1,2,3)])
# ---- la marquesina: del borde de la franja de abajo hasta la fachada, con el hoyo de 36 x 17 m; y la repisa que sigue por los costados
cx,cy=-6.5,-17.4; hoyo=[(cx+18*math.copysign(abs(math.cos(t))**.75,math.cos(t)),cy+8.5*math.copysign(abs(math.sin(t))**.85,math.sin(t))) for t in(2*math.pi*i/30 for i in range(30))]; H=Polygon(hoyo)
def malla(pol,paso,z,tono):                                     # superficie curva: puntos del borde y una grilla adentro
    from shapely import delaunay_triangles,MultiPoint
    P=[q for h in(pol.exterior,*pol.interiors) for q in list(h.segmentize(paso).coords)[:-1]]; x0,y0,x1,y1=pol.bounds; I=pol.buffer(-paso*.45)
    P+=[(x+(j%2)*paso/2,y) for j,y in enumerate(np.arange(y0,y1,paso*.87)) for x in np.arange(x0,x1,paso) if I.contains(Point(x+(j%2)*paso/2,y))]
    for t in delaunay_triangles(MultiPoint(P)).geoms:
        c=t.representative_point()
        if pol.buffer(.05).contains(c) and pol.intersection(t).area>.6*t.area: Q=list(t.exterior.coords)[:3]; add(tono(c.x,c.y),[(x,y,z(x,y)) for x,y in Q],[(0,1,2)])
M=todo.buffer(-.5).difference(cuerpo.buffer(-2.6)).difference(H); M=max(getattr(M,'geoms',[M]),key=lambda q:q.area)
def arriba(x,y): return baja.cerca(x,y)[1]+(1.1*suave(0,20,todo.exterior.distance(Point(x,y))) if y<4 else 0)
malla(M.simplify(.15),5,arriba,lambda x,y:'oxido3'); F_=M.intersection(Polygon([(-80,-60),(80,-60),(80,-1),(-80,-1)])); F_=max(getattr(F_,'geoms',[F_]),key=lambda q:q.area)
placa('cielo',[list(h.simplify(.2).coords)[:-1] for h in(F_.exterior,*F_.interiors)],9.4)
n=len(hoyo); add('pantalla',[(x,y,z) for z in(9.9,15) for x,y in hoyo],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
add('oxido2',[(x,y,z) for x,y in hoyo for z in(9.4,9.9,15,arriba(x,y))],[(4*i+a,4*((i+1)%n)+a,4*((i+1)%n)+a+1,4*i+a+1) for i in range(n) for a in(0,2)])
# ---- techo: una terraza gris junto a la franja y, encima, el lomo verde ovalado que llega a los 42 m, con sus costillas
import shapely
base=cuerpo.buffer(-.5); lomo=liso(cuerpo.buffer(-6),26); E_=np.array([-.42,.907]); 
terraza=lambda x,y:alta.cerca(x,y)[1]-1.2
malla(base.difference(lomo.buffer(-1)).simplify(.2),8,terraza,lambda x,y:'techo')
x0,y0,x1,y1=lomo.bounds; h=2.0; GX,GY=np.arange(x0-h,x1+2*h,h),np.arange(y0-h,y1+2*h,h); XX,YY=np.meshgrid(GX,GY); en=shapely.contains_xy(lomo,XX,YY); U=np.zeros_like(XX)
for _ in range(9000): U[1:-1,1:-1]=np.where(en[1:-1,1:-1],.25*(U[:-2,1:-1]+U[2:,1:-1]+U[1:-1,:-2]+U[1:-1,2:]+1),0)      # como una tela tensada desde el borde: curva pareja, sin aristas
U=(U/U.max())**.72
def cupula(x,y):
    i,j=(x-GX[0])/h,(y-GY[0])/h; a,b=int(i),int(j); u,v=i-a,j-b; t=(U[b,a]*(1-u)+U[b,a+1]*u)*(1-v)+(U[b+1,a]*(1-u)+U[b+1,a+1]*u)*v
    w=suave(0,30,lomo.exterior.distance(Point(x,y))); e=(terraza(x,y)-.1)*(1-w)+26.5*w; return e+(42-e)*t
malla(lomo.simplify(.2),7,cupula,lambda x,y:'sedum' if math.sin(x*.07+1.3*math.sin(y*.045))+random.uniform(-.6,.6)>0 else 'sedum2')
N_=np.array([E_[1],-E_[0]]); ce=np.array(lomo.centroid.coords[0])
for k in range(-11,12):
    a=ce+E_*k*7.2; l=LineString([a-N_*90,a+N_*90]).intersection(lomo.buffer(-.8))
    for l in getattr(l,'geoms',[l]):
        if l.is_empty or l.length<6: continue
        m=max(3,round(l.length/7)); P=[l.interpolate(l.length*i/m).coords[0] for i in range(m+1)]; add('costilla',[(p[0]+E_[0]*w,p[1]+E_[1]*w,cupula(*p)+.3) for p in P for w in(-.28,.28)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m)])
# ---- la entrada del metro, en la plaza: una cuna de pasto que mira a la esquina, con costados de acero
mx,my=-17,-50; w0,w1,la,al=5.5,8.5,11,4.8
q=[(mx-w0,my-la,.3),(mx+w0,my-la,.3),(mx+w1,my,al),(mx-w1,my,al)]; add('pasto_h',q,[(0,1,2,3)])
for s_ in(-1,1): add('oxido2',[(mx+s_*w0,my-la,0),(mx+s_*(w0+.9),my-la,0),(mx+s_*(w0+.9),my-la,.9),(mx+s_*w0,my-la,.9),(mx+s_*w1,my,0),(mx+s_*(w1+1.1),my,0),(mx+s_*(w1+1.1),my,al+.7),(mx+s_*w1,my,al+.7),(mx+s_*w1,my+7,0),(mx+s_*(w1+1.1),my+7,0),(mx+s_*(w1+1.1),my+7,al+.7),(mx+s_*w1,my+7,al+.7)],[(3,2,6,7),(1,5,6,2),(0,3,7,4),(0,1,2,3),(7,6,10,11),(5,9,10,6),(8,11,10,9)])
add('oxido3',[(mx-w1,my,al+.1),(mx+w1,my,al+.1),(mx+w1,my+7,al+.1),(mx-w1,my+7,al+.1)],[(0,1,2,3)])
if vista=='glb': exportar(out)
else:
    M_=dict(oxido=((.22,.085,.05),.7),oxido2=((.27,.11,.065),.7),oxido3=((.15,.055,.035),.7),vidrio_ba=((.2,.27,.32),.15),montante=((.1,.1,.1),.6),cielo=((.07,.035,.025),.8),pantalla=((.6,.8,1),.3,2),sedum=((.16,.2,.04),1),sedum2=((.22,.25,.06),1),costilla=((.05,.06,.03),1),techo=((.3,.3,.3),.9),pasto_h=((.14,.22,.03),1),suelo=((.33,.32,.31),1),torre=((.35,.42,.48),.5))
    Vs={'entrada':((25,-120,14),(-4,0,14),26),'aire':((-70,-190,120),(-5,55,10),32),'lado':((-190,30,12),(-60,55,16),30),'foto':(CAMARA:=(FX:=float(sys.argv[4]),FY:=float(sys.argv[5]),1.7),(float(sys.argv[6]),0,float(sys.argv[7])),float(sys.argv[8])) if vista=='foto' else None}[vista]
    fondo=[('suelo',([(-900,-900,-.05),(900,-900,-.05),(900,900,-.05),(-900,900,-.05)],[(0,1,2,3)]))]; tv,tf=[],[]
    for z,t in zip((66,106,156),PEGADAS): q=list(t.exterior.coords)[:-1]; o=len(tv); m=len(q); tv+=[(*p,h_) for h_ in(0,z) for p in q]; tf+=[(o+i,o+(i+1)%m,o+(i+1)%m+m,o+i+m) for i in range(m)]
    if tv: fondo.append(('torre',(tv,tf)))
    imagen(M_,*Vs,int(sys.argv[2]),int(int(sys.argv[2])*(.75 if vista=='foto' else .6)),int(sys.argv[3]),out,sol=(.5,.6,-.62),fondo=fondo)
