# Catedral de San Patricio, Biblioteca Publica, Grand Central, Trinity Church y el arco de Washington Square.
#   python3 hitos.py <lugar> glb crudo.glb      |      python3 hitos.py <lugar> <frente|lado|arriba> <ancho> <muestras> salida.png
#   Despues: npx gltf-transform weld crudo.glb w.glb && npx gltf-transform meshopt w.glb src/assets/modelos/<lugar>.glb --level high
# Contorno y altura: NYC Building Footprints (los deja contorno.py en hitos.json, en metros: origen al centro del frente,
# x a lo largo del frente, y hacia el fondo). Todo lo demas es aproximado: se modelo la silueta (torres, agujas, techos,
# porticos, arcos) mirando las fotos de Roberto y fotos conocidas de cada edificio, sin el adorno fino.
#   Catedral: agujas de 100 m (medida publicada: 330 pies). Trinity: 84 m con la aguja, que es el dato oficial.
#   Arco: 20 m segun la ciudad (la medida que se suele publicar es 23,5 m).
#   Las lapidas de Trinity tienen posicion inventada, dentro del cementerio real a los dos lados de la iglesia.
import sys,math,json,random; sys.path.insert(0,__file__.rsplit('/',1)[0])
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from piezas import *
random.seed(7); cual,view=sys.argv[1],sys.argv[2]; LITE=view=='glb'
H=json.load(open(__file__.rsplit('/',1)[0]+'/hitos.json'))[cual]; RING=[tuple(p) for p in H['contorno']]
def ccw(r):
    a=sum(r[i-1][0]*r[i][1]-r[i][0]*r[i-1][1] for i in range(len(r))); return r if a>0 else r[::-1]
RING=ccw(RING)
rect=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def techo2(m,x0,x1,y0,y1,z0,z1,eje='y',cadera=0):      # techo a dos aguas; con `cadera`, a cuatro
    if eje=='y': xm=(x0+x1)/2; V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(xm,y0+cadera,z1),(xm,y1-cadera,z1)]
    else: ym=(y0+y1)/2; V=[(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0+cadera,ym,z1),(x1-cadera,ym,z1)]
    add(m,V,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)])
def vx(m,x,y0,y1,z0,z1,arco=0):                         # ventana en un muro de x fijo (mira hacia afuera)
    ym=(y0+y1)/2; add(m,[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,ym,z1+arco),(x,y0,z1)],[(0,1,2,3,4)])
def vy(m,y,x0,x1,z0,z1,arco=0):
    xm=(x0+x1)/2; add(m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(xm,y,z1+arco),(x0,y,z1)],[(0,1,2,3,4)])
def fila(f,fijo,a,b,n,ancho,z0,z1,arco=0,p=.2):
    for i in range(n):
        c=a+(b-a)*(i+.5)/n; f('encendida' if random.random()<p else 'ventana',fijo,c-ancho/2,c+ancho/2,z0,z1,arco)
def aguja(m,cx,cy,r,z0,z1,n=8):                         # aguja de n lados
    add(m,[(cx+r*math.cos(2*math.pi*(i+.5)/n),cy+r*math.sin(2*math.pi*(i+.5)/n),z0) for i in range(n)]+[(cx,cy,z1)],[(i,(i+1)%n,n) for i in range(n)])
def columna(m,cx,cy,r,z0,z1,n=6):
    add(m,[(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n),z) for z in(z0,z1) for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
E_=.14                                                    # cuanto sobresale una ventana del muro
X0,X1=min(p[0] for p in RING),max(p[0] for p in RING); Y1=max(p[1] for p in RING)

if cual=='catedral':
    # Cruz latina: naves bajas hasta 20 m, nave central y crucero hasta 33 m, cumbrera a 42 m (dato oficial), agujas a 100 m.
    prisma('marmol',RING,0,20)
    caja('marmol',-7.5,7.5,9,96,20,33); techo2('techo',-8,8,9,96,33,42)
    caja('marmol',-22.3,23.6,51,66,20,33); techo2('techo',-22.3,23.6,50.5,66.5,33,41.5,'x')
    for s in(-1,1):                                        # torres y agujas, al frente
        cx=s*13.6; caja('marmol',cx-4.6,cx+4.6,.3,9.5,20,44); talud('marmol',cx,4.9,4.1,4.1,44,3.1,3.1,56); aguja('marmol',cx,4.9,3.6,56,100)
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): aguja('marmol',cx+a*4,4.9+b*4,.9,44,54,4)
        vy('ventana',.3-E_,cx-1.6,cx+1.6,24,38,2.5); vy('hueco',-E_,cx-2.2,cx+2.2,0,7,2.5)
    add('marmol',[(-9,.6,20),(9,.6,20),(0,.6,45.5),(-9,9,20),(9,9,20),(0,9,45.5)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)])   # hastial del frente
    n=14; add('vidrio',[(0,.6-E_,29)]+[(4.2*math.cos(2*math.pi*i/n),.6-E_,29+4.2*math.sin(2*math.pi*i/n)) for i in range(n)],[(0,1+i,1+(i+1)%n) for i in range(n)])  # roseton
    vy('hueco',-E_,-3.6,3.6,0,10,4)
    fila(vx,X0+3.3-E_,12,42,7,2.4,5,15,2); fila(vx,19+E_,12,42,7,2.4,5,15,2)
    fila(vx,-7.5-E_,12,49,8,2.2,23,30,1.6,.5); fila(vx,7.5+E_,12,49,8,2.2,23,30,1.6,.5)
    fila(vx,-7.5-E_,68,94,6,2.2,23,30,1.6,.5); fila(vx,7.5+E_,68,94,6,2.2,23,30,1.6,.5)
    for s,x in((-1,-22.3-E_),(1,23.6+E_)): vx('vidrio',x,54.5,62.5,8,26,4)
    aguja('marmol',0,58.5,1.6,41,58,6)                    # la fleche del crucero
    caja('marmol',-3.4,6.6,101.8,114,20,24); techo2('techo',-3.4,6.6,101.8,114,24,29)   # capilla de la Virgen, atras

elif cual=='biblioteca':
    # Beaux-Arts de marmol. Cuerpo hasta 27 m; atras, la sala de lectura con techo a cuatro aguas hasta 38 m (dato oficial).
    prisma('marmol',RING,0,27); caja('cornisa',X0-.2,X1+.2,6.3,Y1+.2,27,28.2)
    caja('marmol',-50,50,58,86,28.2,33); techo2('techo',-51,51,57,87,33,38.6,'x',14)
    techo2('techo',X0+2,X1-2,8.5,24,28.2,32,'x',8)
    # portico: tres arcos entre columnas pareadas y el atico encima
    caja('marmol',-14.7,14.7,.1,6.5,27,31.5); caja('cornisa',-15,15,-.15,6.5,31.5,32.3)
    for c in(-8.4,0,8.4): vy('hueco',.1-E_,c-2.7,c+2.7,1.2,15,2.7)
    for c in(-13.4,-12,-5.4,-3.9,3.9,5.4,12,13.4): columna('marmol',c,-.55,.62,1.2,22)
    caja('marmol',-14.7,14.7,-1.2,.1,22,24.5); caja('grada',-14.7,14.7,-1.2,.1,0,1.2)
    caja('grada',-24,24,-9,-1.2,0,.5); caja('grada',-21,21,-6,-1.2,.5,.9)          # escalinata y terraza
    for s in(-1,1): caja('marmol',s*18-1.6,s*18+1.6,-7.6,-6.2,.5,2.1); caja('marmol',s*18-.7,s*18+.7,-8.6,-5.4,2.1,3.5)   # los leones, en bloques
    for s,(a,b) in((-1,(X0+4,-17)),(1,(17,X1-4))): fila(vy,6.5-E_,a,b,6,3,4,11,1.5); fila(vy,6.5-E_,a,b,6,3,14,22,1.5,.5)
    for x,sg in((X0,-1),(X1,1)): fila(vx,x+sg*E_,10,85,11,3,4,11,1.5); fila(vx,x+sg*E_,10,85,11,3,14,22,1.5,.5)
    fila(vy,Y1-.5+E_,-45,45,13,2.6,4,24,0,.6); fila(vy,58-E_,-48,48,9,4,29,32.4,0,.9)

elif cual=='grandcentral':
    # Fachada de la calle 42: tres ventanales de arco entre columnas pareadas, y arriba el reloj con el grupo de esculturas.
    prisma('piedra',RING,0,30); caja('cornisa',-43,43,-.3,20.2,30,31.4); caja('piedra',-42.5,42.5,.2,20,31.4,35)
    caja('piedra',-39,39,22,84,30,38.5); techo2('cobre2',-40,40,21,85,38.5,46.5,'x',10)      # la nave del hall, techo de cobre
    for c in(-21.5,0,21.5):
        vy('vidrio',-E_,c-6.2,c+6.2,7.5,22,5.5); vy('hueco',-E_,c-3,c+3,0,5.2)
        for s in(-1,1):
            for d in(8.2,10.2):
                if abs(c+s*d)>9: columna('piedra',c+s*d,-.2,.85,6.5,27,6)
    for a,b in((-43,-9),(9,43)): caja('piedra',a,b,-1.1,.2,27,30); caja('piedra',a,b,-1.1,.2,5.2,6.5)
    caja('piedra',-7,7,.05,3,35,38); add('piedra',[(-7,.05,38),(7,.05,38),(7,3,38),(-7,3,38),(0,1.5,45.5)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])   # el grupo de Mercurio
    n=12; add('faro',[(0,.05-E_,39.6)]+[(2*math.cos(2*math.pi*i/n),.05-E_,39.6+2*math.sin(2*math.pi*i/n)) for i in range(n)],[(0,1+i,1+(i+1)%n) for i in range(n)])   # el reloj
    for x,sg in((X0,-1),(X1,1)):
        for c in(34,53,72): vx('vidrio',x+sg*E_,c-5.5,c+5.5,8,22,5)
    fila(vy,Y1+E_,-40,40,9,5,6,24,0,.5)

elif cual=='trinity':
    # Neogotico de piedra arenisca: torre al frente con aguja hasta 84 m (dato oficial), nave con techo a dos aguas.
    prisma('sillar',RING,0,15)
    caja('sillar',-8.5,9.5,10,60,15,22); techo2('techo',-9,10,10,60,22,30)
    caja('sillar',-5.6,5.7,.4,9.4,15,42); talud('sillar',0,4.9,4.9,4.2,42,3.6,3.6,48); aguja('sillar',0,4.9,4,48,84)
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): aguja('sillar',a*4.8,4.9+b*3.9,.8,42,52,4)
    vy('hueco',.1-E_,-2.2,2.2,0,8,2.6); vy('vidrio',.4-E_,-1.8,1.8,12,24,2.5); vy('ventana',.4-E_,-1.3,1.3,30,39,2)
    fila(vx,-11.3-E_,17,41,5,2.3,4,12,1.8,.6); fila(vx,12.5+E_,17,41,5,2.3,4,12,1.8,.6)
    fila(vx,-8.5-E_,13,58,8,1.8,16.5,20.5,1.2,.6); fila(vx,9.5+E_,13,58,8,1.8,16.5,20.5,1.2,.6)
    vy('vidrio',60+E_,-3,4,6,20,3)
    # cementerio: lapidas a los dos lados (posicion inventada)
    for x0,x1,y0,y1 in((23,90,3,68),(-38,-15,3,34)):
        for _ in range(70 if x0>0 else 24):
            x,y=random.uniform(x0,x1),random.uniform(y0,y1); h=random.uniform(.8,1.5); caja('muralla',x-.45,x+.45,y-.12,y+.12,0,h)
        add('hoja',[(x0-2,y0-2,.12),(x1+2,y0-2,.12),(x1+2,y1+2,.12),(x0-2,y1+2,.12)],[(0,1,2,3)])

elif cual=='washington':
    # Arco de marmol: vano de 9,1 m, pilares, cornisa y atico. Se modela el perfil del frente y se le da el fondo del contorno.
    ZT=H['alto']+.4; W=9.75; a=4.55; zs=8.2; D=6.95; n=12
    arco=[(a*math.cos(math.pi*i/n),zs+a*math.sin(math.pi*i/n)) for i in range(n+1)]          # de derecha a izquierda
    perfil=[(-W,0),(-a,0)]+arco[::-1]+[(a,0),(W,0),(W,ZT),(-W,ZT)]
    perfil=[(-W,0),(-a,0)]+[(x,z) for x,z in arco[::-1]][1:-1]+[(a,0),(W,0),(W,ZT),(-W,ZT)]
    perfil=[(-W,0),(-a,0),(-a,zs)]+[(x,z) for x,z in arco[::-1]][1:-1]+[(a,zs),(a,0),(W,0),(W,ZT),(-W,ZT)]
    prisma('marmol',perfil,.05,D,lambda x,z,y:(x,y,z))
    caja('cornisa',-W-.15,W+.15,-.12,D+.12,15.2,16.1); caja('cornisa',-W-.1,W+.1,-.1,D+.1,ZT-.5,ZT)
    for s in(-1,1): caja('marmol',s*7.1-1.1,s*7.1+1.1,-1.5,.05,0,2.6); caja('marmol',s*7.1-.6,s*7.1+.6,-1.2,.05,2.6,7)     # las dos estatuas de Washington, en bloques

if LITE: exportar(sys.argv[3])
else:
    c=dict(marmol=((.86,.84,.8),.7),piedra=((.8,.74,.62),.8),sillar=((.5,.36,.27),.9),techo=((.33,.38,.42),.6),cobre2=((.45,.66,.58),.6),cornisa=((.7,.66,.58),.8),grada=((.66,.64,.6),.9),
           vidrio=((.95,.8,.5),.3,1.5),hueco=((.2,.17,.15),.9),ventana=((.2,.24,.28),.4),encendida=((.95,.8,.5),.3,1.2),faro=((1,.95,.8),.3,2),muralla=((.5,.48,.45),.9),hoja=((.3,.45,.25),.9))
    w=max(X1-X0,Y1); cy=Y1/2; zt=max(v[2] for V,_ in G.values() for v in V)
    cam=dict(frente=(w*.55,-w*1.7-zt*.9,zt*.55),lado=(-w*1.9-zt,cy-w*.5,zt*.7),arriba=(0,cy-.01,zt+w*2.2))[view]
    fondo=[('suelo',([(-400,-400,-.05),(400,-400,-.05),(400,400,-.05),(-400,400,-.05)],[(0,1,2,3)]))]
    imagen(c,cam,(0,cy*(.6 if view!='arriba' else 1),zt*.42 if view!='arriba' else 0),35,int(sys.argv[3]),int(int(sys.argv[3])*.8),int(sys.argv[4]),sys.argv[5],fondo=fondo)
