# The Met para el mapa de Nueva York y para imágenes de prueba. Necesita: pip install bpy
#   python3 scripts/modelos/met.py glb 1 1 crudo.glb
#   npx gltf-transform weld crudo.glb w.glb && npx gltf-transform meshopt w.glb src/assets/modelos/met.glb --level high
#   python3 scripts/modelos/met.py foto|frente|mapa 1600 48 salida.png     (imágenes)
import bpy,math,random,sys,time
from mathutils import Vector,Matrix
random.seed(4)
A=sys.argv[1:]; view=A[0]; RX=int(A[1]); SPP=int(A[2]); out=A[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
G={}
def add(m,vs,fs):
    V,F=G.setdefault(m,([],[])); o=len(V); V+=vs; F+=[tuple(i+o for i in f) for f in fs]
LITE=view=='glb'
def box(m,x0,x1,y0,y1,z0,z1):
    if LITE and (sorted((abs(x1-x0),y1-y0,z1-z0))[1]<.35 or m in('junta','seto','deck')): return
    if x0>x1:x0,x1=x1,x0
    add(m,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],
     [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def lathe(m,cx,cy,prof,n=20,flute=0):
    if LITE:
        R=max(p[0] for p in prof)
        if R<.3 and m!='piedra_s' or R<.25: return
        n=32 if R>2 else 10 if R>.6 else 7; flute=0
        if len(prof)>5 and R<2: prof=[prof[0],prof[len(prof)//2],prof[-1]]
    vs=[];fs=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; rr=r*(1-(flute if i%2 else 0)); vs.append((cx+rr*math.cos(a),cy+rr*math.sin(a),z))
    for k in range(len(prof)-1):
        for i in range(n):
            j=(i+1)%n; fs.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    fs.append(tuple(range((len(prof)-1)*n,len(prof)*n)))
    add(m,vs,fs)
def archwall(m,x0,x1,z0,z1,cx,r,sill,spring,y,dep,n=20):
    """muro frontal con vano de medio punto y su espesor"""
    q=lambda a,b,c,d:add(m,[a,b,c,d],[(0,1,2,3)])
    R=lambda a,b,c,d:q((a,y,c),(b,y,c),(b,y,d),(a,y,d)) if b-a>1e-4 and d-c>1e-4 else None
    R(x0,cx-r,z0,z1);R(cx+r,x1,z0,z1);R(cx-r,cx+r,z0,sill)
    P=[(cx-r*math.cos(math.pi*i/n),spring+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    for (a,b),(c,d) in zip(P,P[1:]):
        q((a,y,b),(c,y,d),(c,y,z1),(a,y,z1)); q((a,y,b),(a,y+dep,b),(c,y+dep,d),(c,y,d))
    q((cx-r,y,sill),(cx-r,y+dep,sill),(cx-r,y+dep,spring),(cx-r,y,spring))
    q((cx+r,y,sill),(cx+r,y,spring),(cx+r,y+dep,spring),(cx+r,y+dep,sill))
    q((cx-r,y,sill),(cx+r,y,sill),(cx+r,y+dep,sill),(cx-r,y+dep,sill))
def archivolt(m,cx,r,w,spring,y,t,n=20):
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n
        p=lambda a,rr,yy:(cx-rr*math.cos(a),yy,spring+rr*math.sin(a))
        add(m,[p(a,r,y-t),p(b,r,y-t),p(b,r+w,y-t),p(a,r+w,y-t),p(a,r,y),p(b,r,y),p(b,r+w,y),p(a,r+w,y)],[(0,1,2,3),(3,2,6,7),(0,4,5,1)])
def cornice(m,x0,x1,y,z,s=1,back=3,dent=True):
    for dz0,dz1,p in((0,.45,.25),(.45,.8,.5),(.8,1.25,1.15),(1.25,1.6,1.45)):
        box(m,x0-p*s,x1+p*s,y-p*s,y+back,z+dz0*s,z+dz1*s)
    if dent and not LITE:
        n=int((x1-x0)/(.75*s))
        for i in range(n):
            x=x0+(i+.25)*(x1-x0)/n; box(m,x,x+.38*s,y-.95*s,y,z+.45*s,z+.8*s)
def pediment(m,cx,w,y,z,h,t):
    add(m,[(cx-w,y-t,z),(cx+w,y-t,z),(cx,y-t,z+h),(cx-w,y,z),(cx+w,y,z),(cx,y,z+h)],[(0,1,2),(1,4,5,2),(0,2,5,3),(0,3,4,1)])
def addm(m,v,f):
    if not LITE: add(m,v,f)
S='piedra'
def column(cx,cy,z0,z1,r):
    box(S,cx-r*1.4,cx+r*1.4,cy-r*1.4,cy+r*1.4,z0,z0+.35)
    lathe('piedra_s',cx,cy,[(r*1.35,z0+.35),(r*1.38,z0+.5),(r*1.1,z0+.65),(r*1.22,z0+.8),(r*1.02,z0+.95)],24)
    cap=2.3*r; zt=z1-cap
    lathe('fuste',cx,cy,[(r,z0+.95),(r,z0+(zt-z0)*.4),(r*.86,zt)],48,.09)
    lathe('piedra_s',cx,cy,[(r*.98,zt),(r*.9,zt+.1),(r*.92,zt+cap*.3),(r*1.15,zt+cap*.42),(r*.98,zt+cap*.46),(r*1.05,zt+cap*.7),(r*1.4,zt+cap*.85)],24)
    for ring,(zz,rr,n) in enumerate(() if LITE else ((zt+.05,r*.97,8),(zt+cap*.38,r*1.02,8))):   # hojas de acanto
        for i in range(n):
            a=2*math.pi*(i+ring*.5)/n; c,s=math.cos(a),math.sin(a); w=r*.3;h=cap*.45
            pt=lambda d,t,z:(cx+c*(rr+d)-s*t,cy+s*(rr+d)+c*t,zz+z)
            add(S,[pt(0,-w,0),pt(0,w,0),pt(.08,w,h*.7),pt(.08,-w,h*.7),pt(.26,w*.6,h),pt(.26,-w*.6,h),pt(.3,0,h*.8)],[(0,1,2,3),(3,2,4,5),(5,4,6)])
    for sx in(-1,1):
        for sy in(-1,1):
            lathe('piedra_s',cx+sx*r*1.12,cy+sy*r*1.12,[(.12,zt+cap*.62),(.24,zt+cap*.72),(.24,zt+cap*.84),(.1,zt+cap*.9)],8)
    box(S,cx-r*1.45,cx+r*1.45,cy-r*1.45,cy+r*1.45,z1-cap*.14,z1)
# ---------- pabellon central (Hunt)
FL=4.4; ZP=6.4; ZC=20.2; W=27.6; AT=29.4
cs=[-15.6,0,15.6]; ps=[-23.4,-7.8,7.8,23.4]
edges=[-W,-23.4+0,-7.8,7.8,23.4,W]
for c in cs:
    archwall(S,c-7.8+1.0,c+7.8-1.0,0,ZC+2.8,c,4.9,FL,13.2,0,2.2,32)
    archivolt(S,c,4.9,.95,13.2,0,.35,32); archivolt(S,c,5.55,.3,13.2,-.3,.2,32)
    box(S,c-.65,c+.65,-.95,0,17.7,19.7); lathe('piedra_s',c,-.95,[(.3,18.2),(.5,18.6),(.45,19.1),(.2,19.4)],10)
    for s in(-1,1):
        box(S,c+s*4.9,c+s*5.95,-.4,0,12.6,13.2)                 # imposta
        # medallones
        n=24;x=c+s*5.55;z=18.55
        for rr,t in((.95,.18),(.7,.32)):
            add(S,[(x+rr*math.cos(2*math.pi*i/n),-t,z+rr*math.sin(2*math.pi*i/n)) for i in range(n)]+[(x+rr*math.cos(2*math.pi*i/n),0,z+rr*math.sin(2*math.pi*i/n)) for i in range(n)],[tuple(range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    add('vidrio',[(c-4.9,2,FL),(c+4.9,2,FL),(c+4.9,2,18.2),(c-4.9,2,18.2)],[(0,1,2,3)])
    def L_(xa,za,xb,zb,w=.045):
        if LITE: return
        dx,dz=xb-xa,zb-za; l=math.hypot(dx,dz); nx,nz=-dz/l*w,dx/l*w; add('bronce',[(xa-nx,1.8,za-nz),(xb-nx,1.8,zb-nz),(xb+nx,1.8,zb+nz),(xa+nx,1.8,za+nz)],[(0,1,2,3)])
    for s in(-1,1): box(S,c+s*1.75-.38,c+s*1.75+.38,1.15,2,FL,17.65)
    archivolt(S,c,3.95,.95,13.2,1.6,.5,32)
    box(S,c-4.9,c+4.9,.95,2,12.2,13.1); box(S,c-4.9,c+4.9,.75,2,13.1,13.35)
    st=.72
    for i in range(-7,7):
        for j in range(0,7):
            xa,za=c+i*st,13.4+j*st
            ins=lambda x,z:(x-c)**2+(z-13.2)**2<4.0**2
            if ins(xa,za) and ins(xa+st,za+st): L_(xa,za,xa+st,za+st)
            if ins(xa+st,za) and ins(xa,za+st): L_(xa+st,za,xa,za+st)
            if ins(xa,za) and ins(xa,za+st): L_(xa,za,xa,za+st,.03)
    if c==0:
        box(S,-4.9,4.9,1.4,2,9.6,12.2); box(S,-4.4,4.4,.9,2,8.6,9.2); box(S,-4.7,4.7,.6,2,9.2,9.6)
        box(S,-4.6,4.6,1.25,1.4,10.1,11.7)
        for x in(-4.3,-1.6,1.6,4.3): lathe('piedra_s',x,1.0,[(.42,FL),(.34,FL+.3),(.29,8.2),(.44,8.6)],16)
    else:
        add('lona1' if c<0 else 'lona2',[(c-4.5,.7,FL+.9),(c+4.5,.7,FL+.9),(c+4.5,.7,12.7),(c-4.5,.7,12.7)],[(0,1,2,3)])
        x0,x1=c-4.8,c+4.8; box('bronce',x0,x1,-4.35,-4.27,FL+1.15,FL+1.25); box('bronce',x0,x1,-4.35,-4.27,FL+.1,FL+.18)
        for k in range(17):
            x=x0+(x1-x0)*k/16; box('bronce',x-.03,x+.03,-4.34,-4.28,FL,FL+1.2)
            if k<16:
                for (za,zb) in((FL+.18,FL+1.15),(FL+1.15,FL+.18)):
                    e=(x1-x0)/16; add('bronce',[(x,-4.31,za-.03),(x+e,-4.31,zb-.03),(x+e,-4.31,zb+.03),(x,-4.31,za+.03)],[(0,1,2,3)])
# pendones rojos entre las columnas centrales
for p in(-7.8,7.8): add('rojo',[(p-.62,-2.75,7.6),(p+.62,-2.75,7.6),(p+.62,-2.75,17.6),(p-.62,-2.75,17.6)],[(0,1,2,3)])
# zocalo almohadillado
def rustic(a,b,y,z0,z1,back):
    n=max(1,round((z1-z0)/.72)); h=(z1-z0)/n
    for i in range(n): box(S,a,b,y,back,z0+h*i+.09,z0+h*(i+1)); box(S,a+.1,b-.1,y+.12,back,z0+h*i,z0+h*i+.09)
rustic(-W-.2,W+.2,-4.5,.7,FL-.45,.3); box(S,-W-.5,W+.5,-4.8,.3,0,.7); box(S,-W-.4,W+.4,-4.7,.3,FL-.45,FL)
for s in(-1,1): # cadenas de esquina
    for k in range(18):
        z=FL+.3+k*.86; box(S,s*(W+.02),s*(W-1.3),-.32,4,z,z+.76)
for i,p in enumerate(ps):
    a=p-1.0 if i else -W; b=p+1.0 if i<3 else W
    archwall(S,a,b,0,ZC+2.8,p,.72,8.9,11.6,0,.9,12); box(S,p-.8,p+.8,.85,1,8.8,12.5)
    box(S,p-.75,p+.75,-.15,0,14.2,16.6); box(S,p-.6,p+.6,-.22,0,14.35,16.45)
    # pedestal
    box(S,p-3,p+3,-4.5,0,FL,FL+.35); box(S,p-2.85,p+2.85,-4.3,0,FL+.35,ZP-.6)
    box(S,p-3.05,p+3.05,-4.5,0,ZP-.6,ZP-.25); box(S,p-2.9,p+2.9,-4.35,0,ZP-.25,ZP)
    for s in(-1,1):
        column(p+s*1.7,-2.75,ZP,ZC,.82)
        box(S,p+s*1.7-.7,p+s*1.7+.7,-.4,0,ZP,ZC); [box(S,p+s*1.7+o-.07,p+s*1.7+o+.07,-.5,-.4,ZP+1,ZC-2) for o in(-.55,-.28,0,.28,.55)]; box(S,p+s*1.7-.85,p+s*1.7+.85,-.7,0,ZC-.5,ZC); [box(S,p+s*1.7+o-.16,p+s*1.7+o+.16,-.62,-.4,ZC-1.9,ZC-.5) for o in(-.5,0,.5)]
    box(S,p-2.65,p+2.65,-3.65,0,ZC,ZC+.75); box(S,p-2.75,p+2.75,-3.75,0,ZC+.75,ZC+.9); box(S,p-2.6,p+2.6,-3.6,0,ZC+.9,ZC+1.7)
    cornice('cornisa',p-2.6,p+2.6,-3.6,ZC+1.7,.95,3.5); [lathe('cornisa',p+o,-5.0,[(.1,ZC+2.75),(.26,ZC+2.95),(.24,ZC+3.2),(.05,ZC+3.45)],8) for o in(-2.9,0,2.9)]
    # bloques sin tallar
    zb=ZC+3.2
    for l,(w,d,h) in enumerate(((2.75,1.8,.95),(2.7,1.75,.95),(2.15,1.45,.9),(2.05,1.4,.9),(1.4,1.05,.9),(.8,.75,.9))):
        n=max(1,4-l//2); 
        for k in range(n):
            j=lambda:random.uniform(-.09,.09); x0=p-w+2*w*k/n; box('tosca',x0+.05,x0+2*w/n-.05,-1.9-d+j(),-1.9+d+j(),zb,zb+h+j()*.6)
        zb+=h
box(S,-W,W,-.25,0,ZC,ZC+.9); cornice('cornisa',-W,W,0,ZC+1.7,.9,1); [lathe('cornisa',c+o,-1.35,[(.1,ZC+2.7),(.24,ZC+2.9),(.22,ZC+3.15),(.05,ZC+3.4)],8) for c in cs for o in(-3.6,-1.2,1.2,3.6)]
box(S,-W+.6,W-.6,.6,30,ZC+2.5,AT-1.3); cornice('cornisa',-W+.6,W-.6,.6,AT-1.3,.9,29.4)
for i in range(23):
    x=-W+1.0+i*(2*W-2)/22; d=(2*W-2)/22
    n=10; add('cornisa',[(x+math.cos(math.pi*k/n)*.85*(1+.12*(k%2)),yy,AT+.3+math.sin(math.pi*k/n)*1.25*(1+.08*(k%2))) for yy in(-1.05,-.45) for k in range(n+1)],[tuple(range(n+1))]+[(k,k+1,k+n+2,k+n+1) for k in range(n)]+[tuple(range(2*n+1,n,-1))])
    lathe('cornisa',x,-1.05,[(.3,AT+.3),(.36,AT+.5),(.42,AT+.75),(.36,AT+1.1),(.1,AT+1.3)],10)
    if i<22:
        for k in range(8): box('cornisa',x+d*k/8,x+d*(k+1)/8,-.75,-.5,AT+.35,AT+.95-.4*math.sin(math.pi*(k+.5)/8))
box(S,-W+.6,W-.6,-.4,30,AT,AT+.35)
for s in(-1,1): box(S,s*(W-.02),s*W,0,8,0,ZC+2.8)
box(S,-W,W,.95,30,0,FL); box('techo',-W+.8,W-.8,3,30,ZC,AT+.2)
for c in cs: lathe('cupula',c,16,[(6.6,AT+.2),(6.6,AT+.8),(5.8,AT+1.6),(4,AT+2.5),(1.5,AT+3),(.1,AT+3.05)],40)
# ---------- cuerpos retranqueados
LX=48; LH=25.2
def console(x,y,z0,z1):
    for k in range(6):
        t=k/6; box(S,x-.17,x+.17,y-.15-.55*t*t,y,z0+(z1-z0)*t,z0+(z1-z0)*(t+1/6))
for s in(-1,1):
    y=1.2; a,b=(W,LX) if s>0 else(-LX,-W)
    box(S,a,b,y,32,0,22); rustic(a,b,y-.35,.6,FL-.4,y); box(S,a,b,y-.6,y,0,.6); box(S,a,b,y-.65,y,FL-.4,FL+.1); box(S,a,b,y-.35,y,5.2,5.7)
    d=(b-a)/3
    for k in range(3):
        x=a+d*(k+.5)
        box('vidrio',x-1.05,x+1.05,y-.05,y,5.9,10.9); box('bronce',x-1.05,x+1.05,y-.12,y,8.3,8.45); box('bronce',x-1.05,x+1.05,y-.12,y,9.9,10)
        for q in(-1,1): box(S,x+q*1.05,x+q*1.5,y-.3,y,5.7,11.3); box(S,x+q*1.5,x+q*1.95,y-.14,y,5.7,11.3); console(x+q*1.85,y-.1,10,12)
        box(S,x-1.52,x+1.52,y-.33,y,10.9,11.4); box(S,x-1.6,x+1.6,y-.2,y,11.4,12); box(S,x-2.25,x+2.25,y-.95,y,12,12.35)
        pediment('junta',x,2.0,y,12.35,1.0,.35)
        for q in(-1,1): add(S,[(x+q*2.35,y-1,12.35),(x+q*2.35,y-1,12.65),(x,y-1,13.95),(x,y-1,13.6),(x+q*2.35,y,12.35),(x+q*2.35,y,12.65),(x,y,13.95),(x,y,13.6)],[(0,1,2,3),(1,5,6,2),(0,3,7,4),(0,4,5,1)])
        w=d/2-1.15; box(S,x-w,x+w,y-.12,y,16.1,19.3); box(S,x-w+.3,x+w-.3,y-.2,y,16.4,19)
        for q in(-.75,.75): box('vidrio',x+q-.45,x+q+.45,y-.4,y-.36,1.7,3.6)
    for k in(1,2):
        x=a+d*k
        box(S,x-.75,x+.75,y-.15,y,15.4,20); box(S,x-.6,x+.6,y-1,y,15.2,15.6)
        lathe('piedra_s',x,y-.55,[(.62,15.6),(.5,16.5),(.42,17.4),(.5,18),(.52,18.4),(.18,18.75),(.2,18.85),(.29,19.1),(.27,19.4),(.1,19.65)],14)
        lathe('piedra_s',x+.38,y-.75,[(.14,17.3),(.17,17.9),(.13,18.4)],8); box(S,x-.75,x+.75,y-.9,y,19.7,20.1)
    box(S,a,b,y-.55,y,14.6,14.95); box(S,a,b,y-.75,y,14.95,15.2); box(S,a,b,y-.3,y,14.3,14.6)
    box(S,a,b,y-.2,y,20.1,21); cornice('cornisa',a,b,y,ZC+1.5,.85,4); box(S,a,b,y+1.6,32,22,LH-.8); box('cornisa',a,b,y+1.2,32,LH-.8,LH)
# ---------- alas (McKim, Mead & White): ventanas de arco entre pilastras
def wing(a,b,y,n,H,dep):
    box(S,a,b,y+1.2,dep,0,H-.4); box(S,a-.3,b+.3,y-.45,y+1.3,0,.9)
    for sx in(a,b): box(S,sx-.01,sx+.01,y,y+1.3,0,H)
    d=(b-a)/n
    for z in(1.7,2.5,3.3,4.1,4.9): box('junta',a,b,y-.02,y,z,z+.07)
    box(S,a-.2,b+.2,y-.3,y,5.7,6.3)
    for i in range(n):
        x=a+d*(i+.5); r=1.55
        archwall(S,a+d*i,a+d*(i+1),0,H-3.4,x,r,7.6,12.6,y,1.0,16)
        add('vidrio',[(x-r,y+.9,7.6),(x+r,y+.9,7.6),(x+r,y+.9,14.3),(x-r,y+.9,14.3)],[(0,1,2,3)])
        for g in(-.55,.55): box('bronce',x+g-.05,x+g+.05,y+.75,y+.9,7.6,14)
        for g in(9.2,10.9,12.6): box('bronce',x-r,x+r,y+.75,y+.9,g-.05,g+.05)
        archivolt(S,x,r,.42,12.6,y,.18,16); box(S,x-.25,x+.25,y-.4,y,13.95,15)
        for q in(-1,1): box(S,x+q*r,x+q*(r+.42),y-.18,y,7.6,12.6)
        box(S,x-2.1,x+2.1,y-.4,y,7.1,7.6)
        box('vidrio',x-.8,x+.8,y-.04,y,2.2,4.3); box(S,x-1,x+1,y-.15,y,4.3,4.7)
    for i in range(n+1):
        for o in((0,) if 0<i<n else (.75,) if i==0 else (-.75,)):
            x=a+d*i+o; box(S,x-.72,x+.72,y-.5,y,6.3,7.1); box(S,x-.6,x+.6,y-.38,y,7.1,H-4.5); box(S,x-.75,x+.75,y-.5,y,H-4.5,H-3.9); box(S,x-.66,x+.66,y-.44,y,H-5,H-4.75)
    box(S,a,b,y-.42,y+1.3,H-3.9,H-3.1); box(S,a,b,y-.3,y+1.3,H-3.1,H-2.3); cornice(S,a,b,y,H-2.3,1,1.5)
    for i in range(n*2+1):
        x=a+.4+i*(b-a-.8)/(n*2); lathe('piedra_s',x,y-.9,[(.12,H-.7),(.32,H-.45),(.1,H+.05)],8)
    box(S,a+.3,b-.3,y+.6,y+1.4,H-.7,H+.9); box('techo',a+.6,b-.6,y+1.4,dep,H-.5,H)
def arcade(a,b,y,n):
    d=(b-a)/n; box(S,a,b,y+1.2,45,0,17); rustic(a,b,y-.35,.6,FL-.5,y+1.2); box(S,a,b,y-.6,y+1.2,0,.6); box(S,a,b,y-.6,y+1.2,FL-.5,FL)
    for i in range(n):
        x=a+d*(i+.5); r=d*.29
        archwall(S,a+d*i,a+d*(i+1),FL,14.6,x,r,5.3,9.9,y,.9,16); archivolt(S,x,r,.4,9.9,y,.22,16); box(S,x-.22,x+.22,y-.45,y,9.9+r-.1,9.9+r+.75)
        add('vidrio',[(x-r,y+.85,5.3),(x+r,y+.85,5.3),(x+r,y+.85,9.9+r),(x-r,y+.85,9.9+r)],[(0,1,2,3)])
        for g in(-.45,.45): box('bronce',x+g-.04,x+g+.04,y+.7,y+.85,5.3,9.9+r*.9)
        for g in(7,8.5,9.9): box('bronce',x-r,x+r,y+.7,y+.85,g-.04,g+.04)
        box(S,x-d*.36,x+d*.36,y-.12,y,13.2,14.2); box('vidrio',x-.6,x+.6,y-.4,y-.36,1.8,3.4)
    for i in range(n+1):
        x=min(max(a+d*i,a+.45),b-.45)
        for q in(-.38,.38): lathe('piedra_s',x+q,y-.3,[(.36,FL),(.3,FL+.4),(.27,10.8),(.4,11.3)],12)
        box(S,x-.85,x+.85,y-.65,y,11.3,11.5)
    box(S,a,b,y-.5,y+1.2,11.8,12.5); box(S,a,b,y-.75,y+1.2,12.5,12.8); box(S,a,b,y+.01,y+1.3,14.6,15.2); cornice('cornisa',a,b,y,15.2,.9,1.5)
    for i in range(n*3+1): lathe('cornisa',a+.3+i*(b-a-.6)/(n*3),y-.8,[(.1,16.6),(.34,16.9),(.28,17.3),(.05,17.7)],8)
    box('techo',a,b,y+1.4,45,16.6,17.2)
def pavilion(a,b,y,H,n):
    box(S,a+.02,b-.02,y+1.2,PD,0,H-.3); rustic(a,b,y-.35,.6,FL-.5,PD); box(S,a-.35,b+.35,y-.6,PD,0,.6); box(S,a-.3,b+.3,y-.6,PD,FL-.5,FL)
    d=(b-a)/n
    for i in range(n):
        x=a+d*(i+.5); r=1.45
        archwall(S,a+d*i,a+d*(i+1),FL,H-3.6,x,r,6,10.8,y,1,16); archivolt(S,x,r,.45,10.8,y,.22,16); box(S,x-.25,x+.25,y-.45,y,12.2,13.1)
        add('vidrio',[(x-r,y+.9,6),(x+r,y+.9,6),(x+r,y+.9,12.3),(x-r,y+.9,12.3)],[(0,1,2,3)])
        for g in(-.5,.5): box('bronce',x+g-.05,x+g+.05,y+.75,y+.9,6,12)
        for g in(7.6,9.2,10.8): box('bronce',x-r,x+r,y+.75,y+.9,g-.05,g+.05)
    for i in range(n+1):
        for q in(-.75,.75):
            x=a+d*i+q
            if a+.4<x<b-.4: column(x,y-.55,FL,H-3.6,.52)
    box(S,a,b,y-1.25,y+1.3,H-3.6,H-2.9); box(S,a,b,y-1.2,y+1.3,H-2.9,H-2.1); cornice('cornisa',a,b,y-1.1,H-2.1,1,2.4)
    for sx,q in((a,-1),(b,1)):
        for z0,z1,p in((H-3.6,H-2.9,.2),(H-2.1,H-1.4,.5),(H-1.4,H-.6,1.2)): box('cornisa' if p>.4 else S,sx+q*p,sx-q*.1,y-1,PD,z0,z1)
        ym=y+(3-y)/2+.5; yy=[]   # ventana unica del costado
        n_=16; P=[(ym+1.35*math.cos(math.pi*k/n_),9.8+1.35*math.sin(math.pi*k/n_)) for k in range(n_+1)]
        add('vidrio',[(sx+q*.03,ym-1.35,6),(sx+q*.03,ym+1.35,6)]+[(sx+q*.03,u,v) for u,v in P],[tuple(range(n_+3))])
        for o in(-1.6,1.6): box(S,sx,sx+q*.25,ym+o-.25,ym+o+.25,5.6,9.8)
        for k in range(n_):
            t0,t1=math.pi*k/n_,math.pi*(k+1)/n_; pt=lambda t,rr,o:(sx+q*o,ym+rr*math.cos(t),9.8+rr*math.sin(t))
            add(S,[pt(t0,1.35,.25),pt(t1,1.35,.25),pt(t1,1.85,.25),pt(t0,1.85,.25),pt(t0,1.35,0),pt(t1,1.35,0),pt(t1,1.85,0),pt(t0,1.85,0)],[(0,1,2,3),(3,2,6,7),(0,4,5,1)])
        for g in(7.4,8.8): box('bronce',sx,sx+q*.08,ym-1.35,ym+1.35,g-.04,g+.04)
        box('bronce',sx,sx+q*.08,ym-.04,ym+.04,6,11.1)
    box(S,a+2.2,b-2.2,y+2,PD-1,H-1,H+3); box('cornisa',a+1.7,b-1.7,y+1.5,PD-.6,H+3,H+3.5)
    x0,x1,y0,y1=a+3,b-3,y+3,PD-2; k=9; z=H+3.5; h=4
    add('vidrio2',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0+k,y0+k,z+h),(x1-k,y0+k,z+h),(x1-k,y1-k,z+h),(x0+k,y1-k,z+h)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    for i in range(1,18):
        x=x0+(x1-x0)*i/18; xt=min(max(x,x0+k),x1-k); (LITE or 1) and addm('metal',[(x-.07,y0,z+.05),(x+.07,y0,z+.05),(xt+.07,y0+k,z+h+.05),(xt-.07,y0+k,z+h+.05)],[(0,1,2,3)])
        v=y0+(y1-y0)*i/18; vt=min(max(v,y0+k),y1-k)
        for xa,xb in((x0,x0+k),(x1,x1-k)): (LITE or 1) and addm('metal',[(xa,v-.07,z+.05),(xa,v+.07,z+.05),(xb,vt+.07,z+h+.05),(xb,vt-.07,z+h+.05)],[(0,1,2,3)])
PY=-10; PX,PF=90,150.6; PD=31    # pabellon: borde interior, exterior y fondo
for s in(-1,1):
    f=lambda a,b:(a,b) if s>0 else(-b,-a)
    arcade(*f(LX,PX),1.2,10); pavilion(*f(PX,PF),PY,20,9)
# ---------- cuerpo posterior y vidrios de Roche
def glassroof(x0,x1,y0,y1,z,h):
    xm=(x0+x1)/2; add('vidrio2',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(xm,y0,z+h),(xm,y1,z+h)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)])
    n=int((y1-y0)/2.5)
    for i in range(n+1):
        y=y0+(y1-y0)*i/n
        for xa in(x0,x1): (LITE or 1) and addm('metal',[(xa,y-.08,z+.05),(xa,y+.08,z+.05),(xm,y+.08,z+h+.05),(xm,y-.08,z+h+.05)],[(0,1,2,3)])
box('concreto',-118,118,30,133.5,0,17); box('techo',-117,117,45,132.5,17,17.4)
for sx in(-1,1):
    for k in range(4): 
        x=sx*(30+k*21); glassroof(x-6.5,x+6.5,50,118,17.4,3)
    for k in range(2): glassroof(sx*(62+k*24)-6,sx*(62+k*24)+6,10,42,17,3)
glassroof(-9,9,50,112,17.4,3.5); box('ladrillo',-22,22,42,122,0,19.5)
def slanted(x0,x1,y0,y1,h,s):   # invernadero inclinado hacia afuera (norte s=1 / sur s=-1)
    xo=x1 if s>0 else x0; xi=xo-s*17
    box('concreto',x0,x1,y0-1.5,y0,0,h) ; box('concreto',x0,x1,y1,y1+1.5,0,h)
    add('vidrio2',[(xo,y0,.5),(xo,y1,.5),(xi,y1,h),(xi,y0,h)],[(0,1,2,3)])
    box('concreto',xi,xi-s*30,y0,y1,0,h); L=math.hypot(17,h); n=int((y1-y0)/2.2)
    for i in range(n+1):
        y=y0+(y1-y0)*i/n; (LITE or 1) and addm('metal',[(xo+s*.1,y-.09,.6),(xo+s*.1,y+.09,.6),(xi+s*.1,y+.09,h+.1),(xi+s*.1,y-.09,h+.1)],[(0,1,2,3)])
    for k in range(1,9):
        t=k/9; x=xo+(xi-xo)*t+s*.1; z=.5+(h-.5)*t; (LITE or 1) and addm('metal',[(x,y0,z),(x,y1,z),(x-s*.12,y1,z+.14),(x-s*.12,y0,z+.14)],[(0,1,2,3)])
slanted(96.8,146.8,32.6,92,21,1); slanted(-146.8,-96.8,32.6,92,21,-1)
# Lehman: piramide de vidrio sobre una base en punta
c=(-.6,152); PL=[(-15.9,133),(15.1,133),(15.1,140),(18.6,144.6),(27.6,144.6),(27.6,154),(4.6,176.6),(-5.9,176.6),(-28.9,153.2),(-28.9,144.6),(-20.4,144.6),(-15.9,140)]; n=len(PL)
add('concreto',[(x,y,z) for z in(0,7.5) for x,y in PL],[tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
ap=Vector((c[0],c[1],7.5+10)); B=[Vector((c[0]+13*x,c[1]+13*y,7.6)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
for i in range(4):
    p,q=B[i],B[(i+1)%4]; add('vidrio2',[tuple(p),tuple(q),tuple(ap)],[(0,1,2)])
    for k in range(13):
        u=p.lerp(q,k/12); e=(q-p).normalized()*.09; up=Vector((0,0,.1)); t=u.lerp(ap,1); (LITE or 1) and addm('metal',[tuple(u-e+up),tuple(u+e+up),tuple(t+up)],[(0,1,2)])
box('concreto',88.1,140.1,92,157.6,0,15); glassroof(97,131,104,150,15,6)     # patio del Ala Americana
box('concreto',-141.9,-90.4,92,156.4,0,17); box('deck',-134,-98,112,150,17,17.3)  # terraza
for x in range(-134,-100,6): box('seto',x,x+5,112,113.2,17.3,18.6)
# ---------- escalinata y plaza
N=28
for k in range(N):
    e=(N-k)*.42; z=FL*(k+1)/N; box('granito',-11-e,11+e,-4.6-e,-4.4,z-FL/N,z)
for x0,x1 in((-10.5,-21.5),(-3.6,-4.6),(3.6,4.6),(10.5,21.5)):
    y0=-4.7; y1=-4.6-N*.42
    for o in(-.4,.4):
        q=lambda t,z,w:(x0+(x1-x0)*t+o+w,y0+(y1-y0)*t,FL*(1-t)+z)
        add('bronce',[q(0,1,-.05),q(0,1,.05),q(1,1,.05),q(1,1,-.05),q(0,.9,-.05),q(0,.9,.05),q(1,.9,.05),q(1,.9,-.05)],[(0,1,2,3),(0,3,7,4),(1,5,6,2),(4,5,6,7)])
        for t in(0,.2,.4,.6,.8,1): X,Y,Z=q(t,0,0); box('bronce',X-.035,X+.035,Y-.035,Y+.035,Z-.1,Z+1)
box('pavimento',-160,160,-31,5,-.15,0)
box('vereda',-400,400,-34,-31,-.15,0); box('asfalto',-400,400,-52,-34,-.4,-.15); box('vereda',-400,400,-58,-52,-.4,0)
for x in range(-390,390,9):
    for y in(-40,-46): box('blanco',x,x+3.2,y-.07,y+.07,-.15,-.14)
for s in(-1,1):
    x0,x1=sorted((s*31,s*55)); y0,y1=-27,-9
    box('granito_o',x0,x1,y0,y1,0,.62); box('agua',x0+.7,x1-.7,y0+.7,y1-.7,.62,.66)
    cx,cy=(x0+x1)/2,(y0+y1)/2
    for i in range(48):
        a=2*math.pi*i/48; X0,Y0=cx+8.6*math.cos(a),cy+8.6*math.sin(a); pr=None; h=3.4
        for k in range(15):
            t=k/14; rr=8.6*(1-t*.82); X,Y,Z=cx+rr*math.cos(a),cy+rr*math.sin(a),.66+4*h*t*(1-t)+.02
            if pr and not LITE and (k<5 or random.random()<.8): 
                w=.014+.03*t; tx,ty=-math.sin(a)*w,math.cos(a)*w; p=pr
                add('chorro',[(p[0]-tx,p[1]-ty,p[2]),(p[0]+tx,p[1]+ty,p[2]),(X+tx,Y+ty,Z),(X-tx,Y-ty,Z),(p[0],p[1],p[2]+w),(X,Y,Z+w)],[(0,1,2,3),(0,3,5,4),(1,4,5,2)])
            pr=(X,Y,Z)
    for i in range(0 if LITE else 2600):
        rr=abs(random.gauss(0,1.4)); a=random.uniform(0,6.28); X,Y,Z=cx+rr*math.cos(a),cy+rr*math.sin(a),.66+abs(random.gauss(0,.7)); w=random.uniform(.012,.035); box('chorro',X-w,X+w,Y-w,Y+w,Z,Z+2*w)
    for x in range(62,100,4): box('seto',s*x,s*(x+3.6),1.2,2.6,0,random.uniform(.6,1))
# ---------- entorno
sect=False; night=view=='mapa'
box('pasto',-2500,2500,.2,2800,-.3,-.05)
for xo in (-420,420): pass
if night:
    x=-420
    while x<420:
        w=random.uniform(22,40)
        if int((x+420)//80)!=int((x+w+420)//80): x+=14
        for r in range(3): h=random.choice((22,40,48,52,60)) if r==0 else random.uniform(14,45); (x+w>-190 and x<400) or box('ciudad',x,x+w-.6,-58-34*(r+1)-r*4,-58-34*r-r*4-.6,-.2,h)
        x+=w
night and box('camino',-2500,2500,-900,.2,-.6,-.45)
box('camino',-900,900,185,195,-.05,0)
if LITE:
    fuera={'pasto','asfalto','vereda','pavimento','camino','blanco','ciudad','chorro','metal','bronce'}
    junta={'piedra_s':'piedra','fuste':'piedra','tosca':'piedra','cornisa':'cornisa','concreto':'muro','ladrillo':'muro','granito':'grada','granito_o':'pileta','lona1':'lona','lona2':'lona','cupula':'vidrio2'}
    H={}
    for k,(V,F) in G.items():
        if k in fuera: continue
        A_=H.setdefault(junta.get(k,k),([],[])); o=len(A_[0]); A_[0].extend(V); A_[1].extend(tuple(i+o for i in f) for f in F)
    t=0
    for k,(V,F) in H.items():
        me=bpy.data.meshes.new(k); me.from_pydata(V,[],F); me.materials.append(bpy.data.materials.new(k)); o=bpy.data.objects.new(k,me); sc.collection.objects.link(o); n=sum(len(f)-2 for f in F); t+=n; print(k,n)
    print('triangulos',t)
    bpy.ops.export_scene.gltf(filepath=out,export_yup=False,export_normals=False,export_texcoords=False,export_apply=True)
    raise SystemExit
# ---------- mallas
smooth={'piedra_s','cupula','chorro'}
def mat(n,col,rough=.8,metal=0,kind=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if kind in('stone','brick'):
        N_=nt.nodes.new;L_=nt.links.new
        g=N_('ShaderNodeNewGeometry'); sp=N_('ShaderNodeSeparateXYZ'); L_(g.outputs['Position'],sp.inputs[0]); ad=N_('ShaderNodeMath'); L_(sp.outputs[0],ad.inputs[0]); L_(sp.outputs[1],ad.inputs[1])
        co=N_('ShaderNodeCombineXYZ'); L_(ad.outputs[0],co.inputs[0]); L_(sp.outputs[2],co.inputs[1])
        br=N_('ShaderNodeTexBrick'); L_(co.outputs[0],br.inputs['Vector']); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=1.7; br.inputs['Row Height'].default_value=.72; br.inputs['Mortar Size'].default_value=.012
        br.inputs['Color1'].default_value=(*col,1); br.inputs['Color2'].default_value=(*[c*.9 for c in col],1); br.inputs['Mortar'].default_value=(*[c*.55 for c in col],1)
        no=N_('ShaderNodeTexNoise'); L_(g.outputs['Position'],no.inputs['Vector']); no.inputs['Scale'].default_value=.35; no.inputs['Detail'].default_value=8
        ra=N_('ShaderNodeValToRGB'); L_(no.outputs[0],ra.inputs[0]); ra.color_ramp.elements[0].position=.3; ra.color_ramp.elements[0].color=(.72,.68,.62,1); ra.color_ramp.elements[1].position=.62; ra.color_ramp.elements[1].color=(1,1,1,1)
        mx=N_('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8; L_(br.outputs[0],mx.inputs[6]); L_(ra.outputs[0],mx.inputs[7]); L_(mx.outputs[2],b.inputs['Base Color'])
        n2=N_('ShaderNodeTexNoise'); L_(g.outputs['Position'],n2.inputs['Vector']); n2.inputs['Scale'].default_value=5; n2.inputs['Detail'].default_value=6
        bu=N_('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.05; L_(n2.outputs[0],bu.inputs['Height']); L_(bu.outputs[0],b.inputs['Normal'])
    if kind=='noise':
        g=nt.nodes.new('ShaderNodeNewGeometry'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.6; no.inputs['Detail'].default_value=9; nt.links.new(g.outputs['Position'],no.inputs['Vector']); ra=nt.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.3; ra.color_ramp.elements[1].position=.7
        ra.color_ramp.elements[0].color=(*[c*.7 for c in col],1); ra.color_ramp.elements[1].color=(*[min(1,c*1.2) for c in col],1); nt.links.new(no.outputs[0],ra.inputs[0]); nt.links.new(ra.outputs[0],b.inputs['Base Color'])
    if kind=='leaf':
        o=nt.nodes.new('ShaderNodeObjectInfo'); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*col,1); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.7; mr.inputs[4].default_value=1.35; nt.links.new(o.outputs['Random'],mr.inputs[0]); nt.links.new(mr.outputs[0],h.inputs['Value']); nt.links.new(h.outputs[0],b.inputs['Base Color'])
        b.inputs['Transmission Weight'].default_value=0; b.inputs['Subsurface Weight'].default_value=0
    return m
lime=(.60,.545,.455)
M={'piedra':(lime,.85,0,'stone'),'piedra_s':(lime,.85,0,'noise'),'fuste':(lime,.85,0,'noise'),'tosca':((.40,.365,.29),.95,0,'noise'),'cornisa':((.34,.31,.26),.95,0,'noise'),'rojo':((.55,.035,.04),.75),'lona1':((.045,.045,.05),.8),'lona2':((.07,.14,.18),.8),'junta':((.3,.25,.19),.9),'vidrio':((.025,.032,.04),.06),'vidrio2':((.09,.15,.18),.08),'bronce':((.06,.045,.035),.45,.6),'metal':((.4,.42,.44),.4,.7),
'techo':((.3,.3,.29),.9,0,'noise'),'cupula':((.42,.44,.44),.6),'concreto':((.5,.45,.37),.85,0,'noise'),'ladrillo':((.3,.13,.09),.9,0,'noise'),'deck':((.35,.3,.24),.8),'seto':((.05,.11,.03),.9),'granito':((.3,.285,.265),.7,0,'noise'),'granito_o':((.06,.06,.065),.3),'agua':((.03,.05,.06),.05),'chorro':((.85,.9,.95),.3),
'pavimento':((.27,.275,.28),.7,0,'stone'),'vereda':((.24,.235,.225),.85,0,'noise'),'asfalto':((.055,.055,.06),.8,0,'noise'),'blanco':((.8,.8,.78),.7),'pasto':((.07,.13,.035),.95,0,'noise'),'camino':((.2,.2,.2),.9),'ciudad':((.42,.36,.3),.85,0,'noise')}
def mk(n,V,F,m,sm=False):
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(m); me.update()
    if sm: me.polygons.foreach_set('use_smooth',[len(p.vertices)<5 for p in me.polygons])
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
MM={k:mat(k,*v) for k,v in M.items()}
tot=0
for k,(V,F) in G.items(): mk(k,V,F,MM[k],k in smooth); tot+=sum(len(f)-2 for f in F)
print('triangulos',tot); G0=set(G)-{'pasto','asfalto','vereda','pavimento','camino','blanco','ciudad','chorro'}
# arboles: hojas sueltas, instanciados
leaf=mat('hoja',(.075,.15,.03),.6,0,'leaf'); bark=mat('tronco',(.1,.075,.055),.95)
def treemesh(i,R,H,nl):
    V=[];F=[]; bl=[(random.gauss(0,R*.42),random.gauss(0,R*.42),H*random.uniform(.45,.92),random.uniform(.35,.55)*R) for _ in range(14)]
    for _ in range(nl):
        x,y,z,r=random.choice(bl); d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*r*random.uniform(.75,1.05); p=Vector((x,y,z))+d
        u=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,.5))).normalized(); v=u.orthogonal().normalized(); s=random.uniform(.16,.3)
        o=len(V); V+=[tuple(p-u*s),tuple(p+v*s*.6),tuple(p+u*s),tuple(p-v*s*.6)]; F.append((o,o+1,o+2,o+3))
    nleaf=len(F); o=len(V)
    for z,r in((0,.22),(H*.5,.14),(H*.8,.05)): V+=[(r*math.cos(a*math.pi/4),r*math.sin(a*math.pi/4),z) for a in range(8)]
    for k in(0,1):
        for a in range(8): F.append((o+k*8+a,o+k*8+(a+1)%8,o+k*8+8+(a+1)%8,o+k*8+8+a))
    me=bpy.data.meshes.new(f'arbol{i}'); me.from_pydata(V,[],F); me.materials.append(leaf); me.materials.append(bark); me.polygons.foreach_set('material_index',[0]*nleaf+[1]*16); me.update(); return me
T=[treemesh(i,2.6,8,9000) for i in range(3)]; TB=[treemesh(i+9,6,17,14000) for i in range(3)]
MG=[]
def inst(me,x,y,s): 
    o=bpy.data.objects.new('a',me); o.location=(x,y,0); o.rotation_euler=(0,0,random.uniform(0,6.28)); o.scale=(s,s,s*random.uniform(.9,1.1)); sc.collection.objects.link(o)
for s in(() if night else (-1,1)):
    for x in range(64,150,8):
        for y in(-19.5,-26): inst(random.choice(T),s*x,y,random.uniform(.85,1.05))
for _ in range(0 if night else 420):
    x=random.uniform(-520,520); y=random.uniform(5,560)
    if (abs(x)<160 and y<190) or 180<y<200 or (abs(x)<90 and 205<y<300): continue
    inst(random.choice(TB),x,y,random.uniform(.7,1.15))
for s in(-1,1): inst(treemesh(30+s,1.9,8.2,16000),s*30.2,-1.2,1)
# personas simples, para escala
cl=[mat(f'ropa{i}',c,.9) for i,c in enumerate(((.03,.04,.08),(.4,.38,.35),(.2,.05,.045),(.03,.03,.033),(.08,.12,.18),(.22,.17,.11),(.04,.09,.25),(.3,.2,.06),(.42,.42,.43),(.05,.05,.055),(.1,.1,.12),(.16,.14,.12)))]; hair=[mat(f'pelo{i}',c,.7) for i,c in enumerate(((.02,.015,.012),(.09,.05,.025),(.35,.25,.13),(.3,.29,.28)))]; skin=mat('piel',(.42,.27,.19),.7)
def person(x,y,z,sit):
    global G; G={}
    h=0 if sit else .82; 
    if not sit:
        for q in(-.1,.1): lathe('l',x+q,y,[(.07,z),(.1,z+.85)],8)
    else: box('l',x-.17,x+.17,y-.5,y,z,z+.16); box('l',x-.17,x+.17,y-.55,y-.4,z-.32,z+.1)
    lathe('t',x,y,[(.17,z+h),(.2,z+h+.3),(.23,z+h+.5),(.08,z+h+.6)],10); lathe('h',x,y,[(.05,z+h+.6),(.11,z+h+.7),(.11,z+h+.82),(.04,z+h+.9)],10)
    lathe('c',x,y+.02,[(.1,z+h+.72),(.135,z+h+.78),(.125,z+h+.88),(.05,z+h+.95)],10); hr=random.choice(hair)
    for t in(-1,1): lathe('t',x+t*.25,y,[(.05,z+h+.02),(.065,z+h+.3),(.05,z+h+.52)],6)
    a,b=random.choice(cl),random.choice(cl)
    for k,m in(('l',a),('t',b),('h',skin),('c',hr)): mk('p',*G[k],m,True)
if not night:
    for _ in range(175):
        k=random.randint(2,N-3); x=random.uniform(-10-(N-k)*.4,10+(N-k)*.4); person(x,-4.6-(N-k)*.42+.36,FL*(k+1)/N,True)
    for _ in range(60): person(random.uniform(-27,27) if random.random()<.5 else random.uniform(-120,20),random.uniform(-33,-29) if random.random()<.5 else random.uniform(-27,-17.5),0,False)
    for _ in range(14): person(random.uniform(-9,9),random.uniform(-3.5,-1),FL,False)
# luz: manana de verano, sol desde el este-sureste
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; sk=w.node_tree.nodes.new('ShaderNodeTexSky')
print([e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items])
sk.sun_disc=False; sk.sun_elevation=math.radians(38); sk.sun_rotation=math.radians(215); w.node_tree.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
if not night:
    nn=w.node_tree.nodes; ll=w.node_tree.links; ll.clear(); tc=nn.new('ShaderNodeTexCoord'); mp=nn.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,3.2); no=nn.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.5; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.55; no.inputs['Distortion'].default_value=.4; ra=nn.new('ShaderNodeValToRGB'); e=ra.color_ramp.elements; e[0].position=.36; e[0].color=(.36,.48,.66,1); e[1].position=.58; e[1].color=(.80,.81,.82,1)
    ll.new(tc.outputs['Generated'],mp.inputs[0]); ll.new(mp.outputs[0],no.inputs['Vector']); ll.new(no.outputs[0],ra.inputs[0]); ll.new(ra.outputs[0],bg.inputs[0]); ll.new(bg.outputs[0],nn['World Output'].inputs[0])
sd=bpy.data.lights.new('sol','SUN'); sd.energy=.35 if night else 2.1; sd.angle=.25; sd.color=(.6,.75,1) if night else (1,.95,.88); so=bpy.data.objects.new('sol',sd); so.rotation_euler=Vector((.75,.62,-.5)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)
if night:
    w.node_tree.links.clear(); w.node_tree.links.new(bg.outputs[0],w.node_tree.nodes['World Output'].inputs[0]); bg.inputs[0].default_value=(.05,.075,.115,1); bg.inputs[1].default_value=2.1
    for k,c in dict(pasto=(.02,.055,.04),asfalto=(.02,.028,.045),vereda=(.02,.03,.045),pavimento=(.03,.04,.055),ciudad=(.05,.075,.12),camino=(.03,.045,.06),blanco=(.03,.04,.06),techo=(.13,.14,.16),concreto=(.2,.18,.16)).items():
        n=MM[k].node_tree; p=n.nodes['Principled BSDF']
        for l in list(p.inputs['Base Color'].links): n.links.remove(l)
        p.inputs['Base Color'].default_value=(*c,1)
    for k,e in(('vidrio',2.2),('vidrio2',.16)):
        p=MM[k].node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(1,.68,.32,1); p.inputs['Emission Strength'].default_value=e
    def lamp(x,y,z,tx,ty,tz,e,sx):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=(1,.74,.46); l.shape='RECTANGLE'; l.size=sx; l.size_y=1.5; o=bpy.data.objects.new('l',l); o.location=(x,y,z); o.rotation_euler=(Vector((tx,ty,tz))-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; sc.collection.objects.link(o)
    lamp(0,-24,1.5,0,0,17,15000,54)
    for s in(-1,1): lamp(s*126,-26,1,s*126,-13,13,8500,48); lamp(s*75,-7,1,s*75,4,11,7000,52); lamp(s*37,-9,1,s*37,5,13,3500,20)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=3000
P={'foto':((60,-38,1.9),(19.5,-3,11.4),27),'frente':((-46,-62,5),(6,0,11),24),'detalle':((-19,-34,5),(1,0,14),27),'mapa':((120,-190,120),(6,38,0),29)}.get(view,((0,-9,9),(0,0,0),30))
co.location=P[0]; co.rotation_euler=(Vector(P[1])-Vector(P[0])).to_track_quat('-Z','Y').to_euler(); cam.lens=P[2]
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03
r.resolution_x=RX; r.resolution_y=int(RX*(3/4 if view=='foto' else 9/16)); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0 if night else .3
r.image_settings.file_format='PNG'; r.filepath=out
t=time.time(); None if view!='glb' else ([o.select_set(o.type=='MESH' and o.name in G0) for o in sc.objects],bpy.ops.export_scene.gltf(filepath=out,use_selection=True,export_draco_mesh_compression_enable=True)) ; view=='glb' or bpy.ops.render.render(write_still=True); print('segundos',time.time()-t)
