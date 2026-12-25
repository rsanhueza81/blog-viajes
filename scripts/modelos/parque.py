# Central Park: prados, paseos y arboles.   python3 parque.py osm_centralpark.json cscl_manhattan.json arboles.glb parque.json contornos/nueva-york.json
# Necesita shapely, numpy y edificios.bin.gz (ver edificios.py). Los dos primeros archivos estan en tools/data de github.com/mrdoob/slop-newyork.
# Contornos (parque, lagos, prados, canchas, rocas, paseos): OpenStreetMap. La posicion de cada arbol es inventada: la ciudad
# no publica los del parque. Van mas juntos en el Ramble, North Woods y Hallett, en hileras en el Mall y el borde, y nunca
# sobre agua, prados, canchas, paseos ni edificios. Cada uno representa a varios: el parque real tiene muchos mas.
import sys,json,math,struct,random; sys.path.insert(0,__file__.rsplit('/',1)[0])
import numpy as np, shapely
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
import edificios as ED
O=(-73.9655,40.7825); RUMBO=29; random.seed(5); rng=np.random.default_rng(5)
# metros tal como los mide el mapa (esfera), para que en 4 km no se corra nada
K=111319.49; r=math.radians(RUMBO); S,C=math.sin(r),math.cos(r); KX=K*math.cos(math.radians(O[1]))
def f(q): e,n=(q[0]-O[0])*KX,(q[1]-O[1])*K; return e*S+n*C,-e*C+n*S
def g(p): x,y=p; return O[0]+(x*S-y*C)/KX,O[1]+(x*C+y*S)/K
E=json.load(open(sys.argv[1]))['elements']; T=lambda e:e.get('tags',{}); N=lambda e:T(e).get('name','')
anillo=lambda G:Polygon([f((q['lon'],q['lat'])) for q in G]).buffer(0)
def unir(partes):                                               # anillos de una relacion, que vienen en trozos
    L=[LineString([f((q['lon'],q['lat'])) for q in p]) for p in partes if len(p)>1]; return unary_union(list(shapely.ops.polygonize(unary_union(L)))) if L else Polygon()
def forma(e):
    if e['type']=='way': return anillo(e['geometry']) if len(e.get('geometry') or [])>3 else Polygon()
    m=[q for q in e.get('members',[]) if q.get('geometry')]; return unir([q['geometry'] for q in m if q.get('role')!='inner']).difference(unir([q['geometry'] for q in m if q.get('role')=='inner']))
PARQUE=next(forma(e) for e in E if e['id']==427818536)
en=[(e,s) for e in E for s in [forma(e)] if not s.is_empty and PARQUE.buffer(5).contains(s.representative_point())]
agua=unary_union([s for e,s in en if T(e).get('natural')=='water'])
NO={'The Dene','Cedar Hill','Nell Singer Lilac Walk'}            # praderas con arboles: se ven como bosque ralo
prados=unary_union([s for e,s in en if (T(e).get('landuse')=='grass' or T(e).get('leisure')=='pitch' or N(e)=='Conservatory Garden') and N(e) not in NO and s.area>900]).difference(agua)
duro=unary_union([s for e,s in en if T(e).get('leisure') in('playground','ice_rink','sports_centre','bandstand') or T(e).get('tourism')=='zoo' or T(e).get('amenity')=='theatre' or T(e).get('building') or (T(e).get('natural')=='bare_rock' and s.area>150) or (T(e).get('highway')=='pedestrian' and T(e).get('area')=='yes')])
edif=[]
for h in ED.B:
    for q in h['P']:
        s=Polygon([f(ED.inv(*p)) for p in q[0]]).buffer(0)
        if s.intersects(PARQUE): edif.append(s)
edif=unary_union(edif)
paseos,calles=[],[]
ANCHO={'pedestrian':11,'secondary':12,'footway':5,'service':7,'unclassified':9,'track':8,'path':4,'cycleway':5}
for e in E:
    h=T(e).get('highway')
    if h in ANCHO and T(e).get('area')!='yes' and len(e.get('geometry') or [])>1:
        l=LineString([f((q['lon'],q['lat'])) for q in e['geometry']])
        if l.intersects(PARQUE): calles.append(l.buffer(ANCHO[h]/2)); h in('pedestrian','service') and paseos.append(l)
mall=[]
for s in json.load(open(sys.argv[2])):
    if not s.get('the_geom'): continue
    for l in s['the_geom']['coordinates']:
        q=LineString([f(p) for p in l])
        if PARQUE.buffer(-6).intersects(q):
            q=q.intersection(PARQUE); calles.append(q.buffer(max(float(s.get('streetwidth') or 0)*.3048,5)/2))
            if s['rw_type'] in('6','10'): paseos.append(q)
            if 'MALL' in s['full_street_name'] or 'LITERARY' in s['full_street_name']: mall.append(q)
calles=unary_union(calles)
# lugares que van a llevar un hito: despejados
HITO={'fuente Bethesda':((-73.97093,40.77429),34),'Belvedere':((-73.96908,40.77943),17),'obelisco':((-73.96539,40.77963),17)}
hitos=unary_union([Point(f(p)).buffer(d) for p,d in HITO.values()])
mall=[shapely.line_merge(unary_union(mall))] if mall else []
paseo_mall=unary_union(mall).buffer(21,cap_style=2) if mall else Polygon()
libre=PARQUE.buffer(-4).difference(unary_union([agua.buffer(3.5),prados.buffer(3),duro.buffer(3),edif.buffer(4.5),calles.buffer(3.6),hitos])); shapely.prepare(libre)
# espesura: 0 ralo, 1 bosque
circ=lambda p,a,b:shapely.affinity.scale(Point(f(p)).buffer(1),a,b)
bosque=unary_union([circ((-73.9690,40.7772),190,230),circ((-73.9563,40.7975),260,190),circ((-73.9595,40.7945),190,120)]+[s for e,s in en if T(e).get('natural')=='wood']); shapely.prepare(bosque)
borde=PARQUE.difference(PARQUE.buffer(-16)); shapely.prepare(borde)
fase=rng.uniform(0,6.28,(7,)); frec=rng.uniform(.006,.022,(7,2))*rng.choice([-1,1],(7,2))
def mancha(X,Y): return .5+.5*np.tanh(sum(np.sin(a*X+b*Y+c) for (a,b),c in zip(frec,fase))/2.1)
x0,y0,x1,y1=PARQUE.bounds; n=260000; X,Y=rng.uniform(x0,x1,n),rng.uniform(y0,y1,n); ok=shapely.contains_xy(libre,X,Y)&~shapely.contains_xy(paseo_mall,X,Y); X,Y=X[ok],Y[ok]
sep=np.where(shapely.contains_xy(bosque,X,Y),11.2,np.where(shapely.contains_xy(borde,X,Y),12.5,25-11.5*mancha(X,Y)))
P=[]; G={}; cel=9.0
def poner(x,y,s,fijo=False):
    i,j=int(x//cel),int(y//cel); k=int(s//cel)+1
    if not fijo:
        for a in range(i-k,i+k+1):
            for b in range(j-k,j+k+1):
                for q in G.get((a,b),()):
                    if (q[0]-x)**2+(q[1]-y)**2<(.5*(s+q[2]))**2: return
    G.setdefault((i,j),[]).append((x,y,s)); P.append((x,y,s))
estorbo=unary_union([edif.buffer(3),duro.buffer(2),hitos,agua.buffer(3),calles.difference(unary_union(mall).buffer(8)).buffer(1.5)]); shapely.prepare(estorbo)
for l in mall:                                                  # los olmos del Mall, dos hileras por lado
    for q in getattr(l,'geoms',[l]):
        for d in np.arange(6,q.length-4,11):
            a,b=q.interpolate(d-1),q.interpolate(d+1); ux,uy=(b.x-a.x)/2,(b.y-a.y)/2; c=q.interpolate(d)
            for k in(-17.5,-9.5,9.5,17.5):
                p=Point(c.x-uy*k,c.y+ux*k)
                if not estorbo.contains(p) and PARQUE.contains(p): poner(p.x,p.y,9.5,True)
print('Mall',len(P))
for x,y,s in zip(X,Y,sep): poner(x,y,s)
print('arboles',len(P),'parque %.0f ha, agua %.0f, prados %.0f, libre %.0f'%(PARQUE.area/1e4,agua.area/1e4,prados.area/1e4,libre.area/1e4))
# ---- arboles.glb: una sola forma, repetida
L=5; an=[(.2,.96),(.72,.86)]; V=[(q*math.cos(2*math.pi*(i+j*.5)/L),q*math.sin(2*math.pi*(i+j*.5)/L),z) for j,(z,q) in enumerate(an) for i in range(L)]+[(0,0,1)]
F=[]
for j in range(len(an)-1):
    for i in range(L): a,b,c,d=j*L+i,j*L+(i+1)%L,(j+1)*L+(i+1)%L,(j+1)*L+i; F+=[(a,b,c),(a,c,d)] if j%2 else [(a,b,d),(b,c,d)]
n=len(an)-1; F+=[(n*L+i,n*L+(i+1)%L,n*L+L) for i in range(L)]
P.sort(key=lambda p:(int(p[0]//60),p[1])); grupos=[[],[],[]]
for x,y,s in P: grupos[rng.choice(3,p=(.5,.3,.2))].append((x,y,s))
bina=b''; vistas=[]; acc=[]
def acceso(a,tipo,comp,blanco=None):
    global bina
    while len(bina)%4: bina+=b'\0'
    vistas.append(dict(buffer=0,byteOffset=len(bina),byteLength=a.nbytes,**({'target':blanco} if blanco else {}))); bina+=a.tobytes()
    d=dict(bufferView=len(vistas)-1,componentType=comp,count=len(a) if tipo!='SCALAR' else a.size,type=tipo)
    if tipo=='VEC3': d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    acc.append(d); return len(acc)-1
pv=acceso(np.array(V,np.float32),'VEC3',5126,34962); pi=acceso(np.array(F,np.uint16).ravel(),'SCALAR',5123,34963); nodos=[]
for k,q in enumerate(grupos):
    t=np.array([(round(x*2)/2,round(y*2)/2,0) for x,y,_ in q],np.float32); rd=[min(6.6,.5*s)*rng.uniform(.88,1.12) for *_,s in q]; e=np.array([(round(a*4)/4,round(a*4)/4,round((7+a*1.35)*rng.uniform(.88,1.12)*4)/4) for a in rd],np.float32)
    nodos.append(dict(name=f'arbol{k+1}',mesh=k,extensions={'EXT_mesh_gpu_instancing':{'attributes':{'TRANSLATION':acceso(t,'VEC3',5126),'SCALE':acceso(e,'VEC3',5126)}}}))
doc=dict(asset=dict(version='2.0'),extensionsUsed=['EXT_mesh_gpu_instancing'],extensionsRequired=['EXT_mesh_gpu_instancing'],scene=0,scenes=[dict(nodes=[0,1,2])],nodes=nodos,meshes=[dict(name=f'arbol{k+1}',primitives=[dict(attributes=dict(POSITION=pv),indices=pi,material=k)]) for k in range(3)],materials=[dict(name=f'arbol{k+1}') for k in range(3)],accessors=acc,bufferViews=vistas,buffers=[dict(byteLength=len(bina))])
j=json.dumps(doc,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); bina+=b'\0'*(-len(bina)%4)
open(sys.argv[3],'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bina))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bina),b'BIN\0')+bina)
# ---- parque.json: lo que va pintado en el suelo
def anillos(s,t):
    s=s.simplify(t); return [[[round(a,5) for a in g(p)] for p in q.exterior.coords] for q in getattr(s,'geoms',[s]) if q.geom_type=='Polygon' and q.area>250]
lin=shapely.line_merge(unary_union([p.intersection(PARQUE) for p in paseos])).simplify(1.2)
D=dict(borde=anillos(PARQUE,1.5)[0],claros=anillos(prados.buffer(1.5).buffer(-1.5),1.5),senderos=[[[round(a,5) for a in g(p)] for p in q.coords] for q in getattr(lin,'geoms',[lin]) if q.length>8])
json.dump(D,open(sys.argv[4],'w'),separators=(',',':')); print('prados',len(D['claros']),'paseos',len(D['senderos']),'bytes',len(json.dumps(D)))
# ---- para validar.mjs: donde no puede haber un arbol
c=json.load(open(sys.argv[5])); seis=lambda s,t:[[[round(a,6) for a in g(p)] for p in h.coords] for q in getattr(s.simplify(t),'geoms',[s.simplify(t)]) for h in [q.exterior,*q.interiors]]   # las islas van como anillo aparte
c['modelos']['parque']=dict(fuente=OSM if (OSM:='OpenStreetMap, © colaboradores de OpenStreetMap (ODbL); edificios: NYC Building Footprints') else '',arboles=True,contorno=seis(PARQUE,.5),despejado={'agua':seis(agua,.5),'prados y canchas':seis(prados,.5),'juegos, rocas y zoológico':seis(duro,.5),'edificios':seis(edif,.3)},paseos=[[round(b,1),[[round(a,6) for a in g(p)] for p in q.coords]] for q,b in [(q,8) for q in getattr(lin,'geoms',[lin])]])
json.dump(c,open(sys.argv[5],'w'),ensure_ascii=False,separators=(',',':'))
json.dump([[[list(g(p)) for p in q.exterior.coords]]+[[list(g(p)) for p in h.coords] for h in q.interiors] for q in getattr(agua,'geoms',[agua])],open('/tmp/agua-parque.json','w'))
