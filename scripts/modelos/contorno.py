# Contorno oficial de un edificio de Manhattan y lo que tiene alrededor, listo para modelar y para validar.
# Datos: NYC Open Data (Building Footprints y calles CSCL), desde github.com/mrdoob/slop-newyork (ver edificios.py).
# Uso: python3 contorno.py <lugar> <lon> <lat> <hacia donde mira la fachada, en grados> <cscl_manhattan.json> [medida]
#   Imprime el punto y el rumbo para `modelos` en la ciudad, guarda el contorno en metros en hitos.json (lo lee el script
#   del modelo) y agrega contorno, vecinos y calles a contornos/nueva-york.json.
# Marco: origen al centro del frente; x a lo largo del frente, y hacia el fondo. Metros en esfera, como el mapa y validar.mjs.
import sys, json, math, os
aqui = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, aqui)
import edificios as ED
lugar, lon, lat, mira = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
medida = sys.argv[6] if len(sys.argv) > 6 else 'techo'
def dentro(p, r):
    x, y = p; k = False
    for i in range(len(r)):
        (x1, y1), (x2, y2) = r[i], r[(i + 1) % len(r)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: k = not k
    return k
q, cerca = ED.cerca(lon, lat, 260)
yo = [g for g in cerca if any(dentro(q, p[0]) for p in g['P'])] or sorted(cerca, key=lambda g: math.dist(g['c'], q))[:1]
g = yo[0]; anillo = [ED.inv(*p) for p in max(g['P'], key=lambda p: len(p[0]))[0]]
KY = 111319.49; KX = KY * math.cos(math.radians(lat))
E = [((o - lon) * KX, (n - lat) * KY) for o, n in anillo]
# Direccion del fondo: la del lado del contorno que mejor calza con la opuesta a donde mira la fachada.
fondo = (mira + 180) % 360; mejor = None
for i in range(len(E)):
    a, b = E[i], E[(i + 1) % len(E)]; L = math.dist(a, b)
    if L < 6: continue
    rumbo = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
    for r in (rumbo, (rumbo + 180) % 360):
        d = abs(((r - 90) - fondo + 180) % 360 - 180)
        if d < 20 and (mejor is None or L > mejor[0]): mejor = (L, r)
rumbo = round(mejor[1], 2); r = math.radians(rumbo)
loc = lambda e, n: (e * math.sin(r) + n * math.cos(r), -e * math.cos(r) + n * math.sin(r))
P = [loc(*p) for p in E]; y0 = min(p[1] for p in P); xs = [p[0] for p in P if p[1] < y0 + 3]; x0 = (min(xs) + max(xs)) / 2
oe = x0 * math.sin(r) - y0 * math.cos(r); on = x0 * math.cos(r) + y0 * math.sin(r)
punto = [round(lon + oe / KX, 6), round(lat + on / KY, 6)]
KX2 = KY * math.cos(math.radians(punto[1]))
def m(o, n):
    e, nn = (o - punto[0]) * KX2, (n - punto[1]) * KY; return [round(e * math.sin(r) + nn * math.cos(r), 2), round(-e * math.cos(r) + nn * math.sin(r), 2)]
ring = [m(*p) for p in anillo]
vec = []
for v in cerca:
    if v is g: continue
    for p in v['P']:
        R = [ED.inv(*t) for t in p[0]]; Rm = [m(*t) for t in R]
        if min(math.dist(a, b) for a in Rm for b in ring) < 45: vec.append(dict(ll=[[round(a, 6), round(b, 6)] for a, b in R], m=Rm, h=v['h']))
H = json.load(open(aqui + '/hitos.json')) if os.path.exists(aqui + '/hitos.json') else {}
H[lugar] = dict(punto=punto, rumbo=rumbo, alto=g['h'], contorno=ring, vecinos=[[v['h'], v['m']] for v in vec])
json.dump(H, open(aqui + '/hitos.json', 'w'))
C = json.load(open(aqui + '/contornos/nueva-york.json'))
C['modelos'][lugar] = dict(fuente='NYC Building Footprints', alto=g['h'], medida=medida, extras=C['modelos'].get(lugar, {}).get('extras', []),
                           contorno=[[[round(a, 6), round(b, 6)] for a, b in anillo]], vecinos=[v['ll'] for v in vec])
ya = {json.dumps(c[2]) for c in C['calles']}; n = 0
for s in json.load(open(sys.argv[5])):
    if not s.get('the_geom') or s['rw_type'] not in ('1', '2', '3'): continue
    for l in s['the_geom']['coordinates']:
        if min(math.dist(m(*t), (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))) for t in l) > 70 + max(math.dist(a, b) for a in ring for b in ring[:1]): continue
        L = [[round(a, 6), round(b, 6)] for a, b in l]
        if json.dumps(L) in ya: continue
        C['calles'].append([' '.join(s['full_street_name'].split()).title(), round(float(s.get('streetwidth') or 30) * .3048, 1), L]); ya.add(json.dumps(L)); n += 1
json.dump(C, open(aqui + '/contornos/nueva-york.json', 'w'))
xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
print(lugar, 'punto', punto, 'rumbo', rumbo, 'alto', g['h'], 'caja x', round(min(xs), 1), round(max(xs), 1), 'y', round(min(ys), 1), round(max(ys), 1), 'vecinos', len(vec), 'calles nuevas', n)
print('  contorno', json.dumps(ring))
