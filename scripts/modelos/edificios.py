# Edificios de Manhattan (contorno, altura y decada), de NYC Open Data. No esta en el repo el archivo de datos:
# bajar js/building-geodata.bin.gz de github.com/mrdoob/slop-newyork y dejarlo aqui como edificios.bin.gz
import gzip,struct,math,json
b=gzip.open(__file__.replace('edificios.py','edificios.bin.gz')).read(); tag,m,xl=struct.unpack('<4sII',b[:12])
class S:
    def __init__(s,a,e): s.c=a
    def u(s):
        v=sh=0
        while True:
            y=b[s.c]; s.c+=1; v|=(y&127)<<sh; sh+=7
            if y<128: return v
    def d(s): v=s.u(); return (v>>1)^-(v&1)
M,X,Z=S(12,0),S(12+m,0),S(12+m+xl,0); n=M.u(); x=z=0; B=[]
for _ in range(n):
    h=M.u(); y=M.u(); P=[]
    for _ in range(M.u()):
        R=[]
        for _ in range(M.u()):
            r=[]
            for _ in range(M.u()): x+=X.d(); z+=Z.d(); r.append((x*.5,z*.5))
            R.append(r)
        P.append(R)
    xs=[p[0] for q in P for p in q[0]]; zs=[p[1] for q in P for p in q[0]]
    B.append(dict(h=h,y=(y+159)*10 if y else 0,P=P,c=((min(xs)+max(xs))/2,(min(zs)+max(zs))/2),w=(max(xs)-min(xs),max(zs)-min(zs))))
# De la grilla de ese archivo a lon,lat: la proyeccion exacta con que se hizo (tools/geo-base.mjs del mismo repo).
# No anclarla en un edificio: el contorno del Empire State trae un anexo y corre todo 10 m al oriente.
OX,OZ,EX,EZ,NX,NZ=-54.351009602,69.423688613,73845.537120056,-40967.609648285,-53872.251423,-97106.601446
def uv(lon,lat): a,b=lon+73.98185,lat-40.75318; return OX+a*EX+b*NX,OZ+a*EZ+b*NZ
def inv(x,z): x-=OX; z-=OZ; D=EX*NZ-NX*EZ; return -73.98185+(x*NZ-NX*z)/D,40.75318+(EX*z-x*EZ)/D
def cerca(lon,lat,r):
    q=uv(lon,lat); return q,[g for g in B if math.dist(g['c'],q)<r]
