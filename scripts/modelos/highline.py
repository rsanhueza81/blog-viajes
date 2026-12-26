# The High Line.   python3 highline.py cscl_manhattan.json nycparks_manhattan.json <vista|glb> [ancho muestras] salida   (los dos json, de tools/data en
# github.com/mrdoob/slop-newyork). Con glb escribe tambien contornos/nueva-york.json y la zona que se toca. Necesita shapely y edificios.bin.gz.
# Exacto: el eje completo (calles oficiales de la ciudad, CSCL) y el borde hasta la calle 30 (NYC Parks). Aproximado: la altura (9 m; se publica
# entre 5,5 y 9), las columnas, el ancho desde la calle 30 al norte y las plantas, que siguen los sectores que publica el parque. Sin escaleras.
import sys,json,math,random; sys.path.insert(0,__file__.rsplit('/',1)[0])
from piezas import *
import numpy as np, shapely
from shapely.geometry import shape,LineString,Polygon,Point,box
from shapely.ops import unary_union,linemerge
import edificios as ED
cscl,parques,vista,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[-1]; random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True)
O=(-74.00474,40.74793); RUMBO=29; K=111319.49; KX=K*math.cos(math.radians(O[1])); r=math.radians(RUMBO); S,C=math.sin(r),math.cos(r)   # metros como los mide el mapa (esfera)
f=lambda q:((q[0]-O[0])*KX*S+(q[1]-O[1])*K*C,-(q[0]-O[0])*KX*C+(q[1]-O[1])*K*S); g=lambda p:(O[0]+(p[0]*S-p[1]*C)/KX,O[1]+(p[0]*C+p[1]*S)/K)
D=json.load(open(cscl)); L=[(LineString([f(q) for q in l]),' '.join(s['full_street_name'].split()),s) for s in D if s.get('the_geom') and s.get('full_street_name') for l in s['the_geom']['coordinates']]
HL=[(l,s) for l,n,s in L if n=='HIGH LINE' and '13' not in(s['from_level_code'],s['to_level_code'])or n=='HIGH LINE' and l.distance(Point(f((-74.00826,40.73938))))<5]
todo=unary_union([l for l,n,_ in L if n=='HIGH LINE']); bajo=[l for l,n,s in L if n=='HIGH LINE' and s['to_level_code']=='13' and f((-74.0063,40.7455))[0]+300<l.centroid.x and l.length>40]
parque=unary_union([Polygon([f(q) for q in a[0]]).buffer(0) for p in json.load(open(parques)) if 'High Line' in str(p.get('signname')) for a in p['multipolygon']['coordinates']])
norte=todo.difference(unary_union([parque.buffer(4),*[b.buffer(.5) for b in bajo]])); con=lambda x:g(x)[0]>-73.99995                                                  # el conector de 2023, al oriente
norte=[l for l in getattr(norte,'geoms',[norte]) if l.length>5]; tabl=unary_union([parque]+[l.buffer(4 if con(l.interpolate(.5,True).coords[0]) else 6.2,cap_style='flat',join_style='round') for l in norte])
junta=Point(f((-74.0014,40.7532))).buffer(75); tabl=unary_union([tabl.buffer(1.2).buffer(-1.2),tabl.intersection(junta).buffer(5).buffer(-5)]).simplify(.35); chelsea=[f(q) for q in((-74.007134,40.743343),(-74.004612,40.742279),(-74.004972,40.741787),(-74.007491,40.742845))]
CH=Polygon(chelsea).buffer(1.5); eje=linemerge(todo); ejes=[l for l in getattr(eje,'geoms',[eje]) if l.length>30]
tabl=tabl.difference(CH.difference(todo.buffer(5.9))).buffer(0); tabl=unary_union([p for p in getattr(tabl,'geoms',[tabl]) if p.area>60])                    # dentro de Chelsea Market pasa por su tunel de 13 m
print('tablero',round(tabl.area),'m2, partes',len(getattr(tabl,'geoms',[tabl])),'eje',round(todo.length))
ALTO,VIGA,PRETIL=9.3,6.9,10.2
cruce=lambda n:next(l.intersection(todo.buffer(.05)).centroid for l,m,_ in L if m==n and l.distance(todo)<.05)
cal={n:cruce(f'W {n} ST').x for n in(*range(13,34),)if any(m==f'W {n} ST' and l.distance(todo)<.05 for l,m,_ in L)}; print({k:round(v) for k,v in cal.items()})
def tramo(a,b,ancho=60): return box(cal[a]+9,-600,cal[b]-9,600).intersection(tabl)
# ---- el piso: paseo, cesped de la calle 23, plantas. Cada uno en su pedazo, sin encimarse
paso=todo.buffer(1.75,cap_style='flat',join_style='round'); decima=cruce('10 AVE'); plaza10=decima.buffer(11).intersection(tabl)
patios=unary_union([l.buffer(2.6) for l in norte if not con(l.interpolate(.5,True).coords[0])])
soli=tramo(14,15).intersection(todo.buffer(4)); ramal=tabl.intersection(Point(f((-74.00125,40.75275))).buffer(24))
paso=unary_union([paso,plaza10,patios,soli,ramal]).intersection(tabl.buffer(-.35)); verde23=tramo(22,23).buffer(-.6).difference(todo.buffer(1.75))
paso=paso.difference(verde23).buffer(0); vuelo=tramo(25,26); lecho=tabl.difference(unary_union([paso,verde23])).buffer(0)
def piso(m,s,z,t=.12):
    for q in getattr(s,'geoms',[s]):
        q=q.simplify(t)
        if q.geom_type=='Polygon' and q.area>1.5: placa(m,[list(h.coords)[:-1] for h in(q.exterior,*q.interiors)],z)
piso('lecho',lecho,ALTO); piso('paseo_h',paso,ALTO); piso('pasto_h',verde23,ALTO)
for q in getattr(tabl,'geoms',[tabl]):
    for h in(q.exterior,*q.interiors):
        P=list(h.simplify(.3).coords)[:-1]; prisma('viga',P,VIGA,PRETIL,tapas=(False,False))
# la rampa hasta la calle 34, y la bajada del paseo por la vuelta
R=linemerge(unary_union(bajo)); R=list(getattr(R,'geoms',[R]))[0]; tb=tabl.buffer(2)
if tb.distance(Point(R.coords[0]))>tb.distance(Point(R.coords[-1])): R=LineString(list(R.coords)[::-1])
n=14; Q=[]
for i in range(n+1):
    d=R.length*i/n; a,b=R.interpolate(max(0,d-1)),R.interpolate(min(R.length,d+1)); u=math.hypot(b.x-a.x,b.y-a.y); nx,ny=-(b.y-a.y)/u,(b.x-a.x)/u; c=R.interpolate(d); z=ALTO*(1-i/n)+.15
    Q+=[(c.x+nx*w,c.y+ny*w,z) for w in(-6.2,-2.6,2.6,6.2)]+[(c.x+nx*w,c.y+ny*w,max(0,z-2.4)) for w in(-6.2,6.2)]+[(c.x+nx*w,c.y+ny*w,z+.9) for w in(-6.2,6.2)]
add('lecho',Q,[(8*i+a,8*i+a+1,8*i+a+9,8*i+a+8) for i in range(n) for a in(0,2)]); add('paseo_h',Q,[(8*i+1,8*i+2,8*i+10,8*i+9) for i in range(n)]); add('viga',Q,[(8*i+a,8*i+a+8,8*i+b+8,8*i+b) for i in range(n) for a,b in((4,6),(5,7))])
# rieles que quedaron entre las plantas
for l in ejes:
    for w in(2.5,3.9):
        p=l.offset_curve(w).simplify(.5).intersection(lecho.buffer(-.3))
        for q in getattr(p,'geoms',[p]):
            if q.geom_type=='LineString' and q.length>9:
                c=list(q.coords)
                for a,b in zip(c,c[1:]): u=math.dist(a,b); nx,ny=-(b[1]-a[1])/u*.11,(b[0]-a[0])/u*.11; add('riel',[(a[0]-nx,a[1]-ny,ALTO+.18),(b[0]-nx,b[1]-ny,ALTO+.18),(b[0]+nx,b[1]+ny,ALTO+.18),(a[0]+nx,a[1]+ny,ALTO+.18)],[(0,1,2,3)])
# ---- columnas de a pares cada 15 m, nunca en la calzada ni dentro de un edificio
calz=unary_union([l.buffer(float(s.get('streetwidth') or 30)*.3048/2+.6,cap_style='flat') for l,n,s in L if s['rw_type'] in('1','2','3','9') and n!='HIGH LINE' and l.distance(tabl)<40]); shapely.prepare(calz)
E=[]
for q in ED.B:
    for p in q['P']:
        a=Polygon([f(ED.inv(*v)) for v in p[0]]).buffer(0)
        if a.distance(tabl)<45: E.append((q['h'],a))
casas=unary_union([a for h,a in E]).buffer(.5); shapely.prepare(casas); COL=[]
for l in ejes:
    for d in np.arange(4,l.length-3,15.2):
        c,a,b=l.interpolate(d),l.interpolate(d-1),l.interpolate(d+1); nx,ny=-(b.y-a.y)/2,(b.x-a.x)/2; s=LineString([(c.x-nx*30,c.y-ny*30),(c.x+nx*30,c.y+ny*30)]).intersection(tabl); s=[k for k in getattr(s,'geoms',[s]) if k.length>4 and k.distance(c)<1]
        if not s: continue
        for e in(1.1,s[0].length-1.1):
            p=s[0].interpolate(e)
            if calz.contains(p) or casas.contains(p) or any(math.dist(p.coords[0],k)<5 for k in COL): continue
            COL.append(p.coords[0]); x,y=p.coords[0]; prisma('viga',[(x-.35,y-.35),(x+.35,y-.35),(x+.35,y+.35),(x-.35,y+.35)],0,VIGA,tapas=(False,False))
print('columnas',len(COL))
# ---- la plaza de la Decima: graderia que baja hacia una ventana sobre la avenida
av=next(l for l,m,_ in L if m=='10 AVE' and l.distance(todo)<.05); a,b=av.coords[0],av.coords[-1]; u=math.dist(a,b); dx,dy=(b[0]-a[0])/u,(b[1]-a[1])/u
if dx<0: dx,dy=-dx,-dy
P=lambda s,t,z:(decima.x+dx*s-dy*t,decima.y+dy*s+dx*t,z)
for i in range(5): add('tablon',[P(1+i*1.5,-5,ALTO+.3-i*.8),P(2.5+i*1.5,-5,ALTO+.3-i*.8),P(2.5+i*1.5,5,ALTO+.3-i*.8),P(1+i*1.5,5,ALTO+.3-i*.8)],[(0,1,2,3)])
add('encendida',[P(8.9,-5,5.6),P(8.9,5,5.6),P(8.9,5,9),P(8.9,-5,9)],[(0,1,2,3)])
# ---- el puente que sube entre los arboles, calles 25 a 26
lin=todo.intersection(vuelo); lin=max(getattr(lin,'geoms',[lin]),key=lambda q:q.length); n=10; Q=[]
for i in range(n+1):
    d=lin.length*i/n; c,a,b=lin.interpolate(d),lin.interpolate(max(0,d-1)),lin.interpolate(min(lin.length,d+1)); u=math.hypot(b.x-a.x,b.y-a.y); nx,ny=-(b.y-a.y)/u,(b.x-a.x)/u; z=ALTO+.2+2.5*min(1,i/2.5,(n-i)/2.5); Q+=[(c.x+nx*w,c.y+ny*w,z+h) for w,h in((-1.3,.9),(-1.3,0),(1.3,0),(1.3,.9))]
add('paseo_h',Q,[(4*i+1,4*i+2,4*i+6,4*i+5) for i in range(n)]); add('viga',Q,[(4*i+a,4*i+a+1,4*i+a+5,4*i+a+4) for i in range(n) for a in(0,2)])
# ---- plantas: bosque en Gansevoort, el matorral de la 20 a la 22 y el puente de la 25; el resto, pastos y arbustos bajos
def mata(m,x,y,z,rad,h,lados=5):
    a0=random.random()*6; add(m,[(x+rad*math.cos(a0+6.283*i/lados),y+rad*math.sin(a0+6.283*i/lados),z+h*.38) for i in range(lados)]+[(x,y,z+h),(x,y,z)],[(i,(i+1)%lados,lados) for i in range(lados)]+[((i+1)%lados,i,lados+1) for i in range(lados)])
B=lecho.buffer(-.5); shapely.prepare(B); denso=[(-9e9,cal[13]-30),(cal[20],cal[22]),(cal[25],cal[26])]; medio=[(cal[14],cal[17]),(cal[29],cal[30]+60)]
copa=B.intersection(todo.buffer(7)); x0,y0,x1,y1=B.bounds; puestos=[]; N=[0,0]
for l in ejes:
    for d in np.arange(1,l.length-1,1.0):
        c,a,b=l.interpolate(d),l.interpolate(max(0,d-1)),l.interpolate(d+1); u=math.hypot(b.x-a.x,b.y-a.y) or 1; w=random.uniform(2.2,9)*random.choice((-1,1)); x,y=c.x-(b.y-a.y)/u*w,c.y+(b.x-a.x)/u*w
        if not B.contains(Point(x,y)) or CH.contains(Point(x,y)): continue
        k=2 if any(p<x<q for p,q in denso) else 1 if any(p<x<q for p,q in medio) else 0
        arbol=random.random()<(.62,.3,.12)[2-k]; s=random.uniform(1.7,2.9) if arbol else random.uniform(.7,1.25)
        if any(math.dist((x,y),q[:2])<(s+q[2])*(.72 if k==2 else .95) for q in puestos[-60:]): continue
        if not arbol and random.random()<.35: continue
        puestos.append((x,y,s)); N[arbol]+=1; mata(random.choice(('hoja_a','hoja_b')) if arbol else random.choice(('mata_a','mata_b')),x,y,ALTO+(.9 if arbol else 0),s,random.uniform(3.4,5.6) if arbol else random.uniform(.8,1.5),5 if arbol else 4)
print('arbustos y arboles',N)
print('largo en x',[round(v) for v in tabl.bounds])
if vista=='glb':
    exportar(out); seis=lambda s,t:[[[round(a,6) for a in g(p)] for p in h.coords] for q in getattr(s.simplify(t),'geoms',[s.simplify(t)]) for h in [q.exterior]]
    ruta=__file__.rsplit('/',1)[0]+'/contornos/nueva-york.json'; c=json.load(open(ruta)); oficial=unary_union([parque,tabl.difference(parque.buffer(3))]+[l.buffer(6.2,cap_style='flat') for l in bajo]).difference(CH.difference(todo.buffer(5.9)))      # el tramo dentro de Chelsea Market se angosta a su tunel
    c['modelos']['highline']=dict(fuente='eje: calles oficiales de la ciudad (CSCL); borde hasta la calle 30: NYC Parks; desde ahí, ancho supuesto de 12 m; dentro de Chelsea Market, solo su túnel',alto=ALTO,medida='techo',plantas=['hoja_a','hoja_b','mata_a','mata_b'],extras=[],apoyos=[[round(v,1) for v in(x-.4,y-.4,x+.4,y+.4)] for x,y in COL],contorno=seis(oficial,.3),vecinos=[])
    json.dump(c,open(ruta,'w'),ensure_ascii=False,separators=(',',':'))
    t=max(getattr(z:=unary_union([l.buffer(9,cap_style='flat') for l in ejes]),'geoms',[z]),key=lambda q:q.area).simplify(4); print('toque',[[round(a),round(b)] for a,b in t.exterior.coords[:-1]])
    print('calle 23',round(cal[23]),'punto',[round(v,6) for v in O])
else:
    M=dict(viga=((.07,.09,.09),.6),paseo_h=((.55,.53,.49),.8),lecho=((.16,.2,.07),1),pasto_h=((.17,.36,.07),1),riel=((.3,.17,.1),.5),tablon=((.36,.2,.09),.7),encendida=((1,.8,.5),.2,1.5),hoja_a=((.1,.24,.05),1),hoja_b=((.2,.32,.06),1),mata_a=((.3,.33,.1),1),mata_b=((.42,.33,.14),1),ciudad=((.5,.46,.42),.9),suelo=((.2,.2,.21),1))
    x=cal[17]
    V={'plaza':((x+95,150,95),(x-25,-10,6),30),'arriba':((cal[23]-150,-10,190),(cal[23]+10,0,5),30),'sur':((cal[14]-190,60,120),(cal[14]-20,-5,8),32)}[vista]
    fondo=ciudad(O,RUMBO,700,lambda x,y,h:False); fondo.append(('suelo',([(-1500,-900,-.05),(1500,-900,-.05),(1500,900,-.05),(-1500,900,-.05)],[(0,1,2,3)])))
    imagen(M,*V,int(sys.argv[4]),int(int(sys.argv[4])*.75),int(sys.argv[5]),out,fondo=fondo)
