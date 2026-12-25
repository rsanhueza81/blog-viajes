# Calles y edificios reales de Manhattan para teselas.mjs, para ver si un modelo 3D calza con su cuadra.
# Datos de NYC Open Data, desde github.com/mrdoob/slop-newyork: tools/data/cscl_manhattan.json (calles) y
# js/building-geodata.bin.gz, que va como scripts/modelos/edificios.bin.gz.
# Uso: python3 scripts/probar-ciudad/datos-nueva-york.py cscl_manhattan.json salida.json [dcp_boroughs.json]
# Con el tercero (tools/data/dcp_boroughs.json del mismo repositorio, necesita shapely) dibuja tambien el agua.
import sys, json
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/modelos')
import edificios as ED
Z = (-74.055, 40.68, -73.94, 40.81)
dentro = lambda p: Z[0] < p[0] < Z[2] and Z[1] < p[1] < Z[3]
E = []
for g in ED.B:
    P = [[[[round(v, 6) for v in ED.inv(*q)] for q in R + [R[0]]] for R in p] for p in g['P']]
    if dentro(P[0][0][0]): E.append([g['h'], P])
S = []
for s in json.load(open(sys.argv[1])):
    if not s.get('the_geom') or s['rw_type'] not in ('1', '2', '3', '6'): continue
    w = float(s.get('streetwidth') or 0)
    clase = 'path' if s['rw_type'] == '6' else 'primary' if w >= 50 else 'secondary' if w >= 40 else 'minor'
    for l in s['the_geom']['coordinates']:
        if dentro(l[0]): S.append([clase, ' '.join(s['full_street_name'].split()).title(), l] + (['bridge'] if s['rw_type'] == '3' else []))
D = dict(edificios=E, calles=S)
if len(sys.argv) > 3:
    from shapely.geometry import shape, box, mapping
    from shapely.ops import unary_union
    def formas(o):
        if isinstance(o, dict) and o.get('type') in ('Polygon', 'MultiPolygon'): yield shape(o).buffer(0)
        elif isinstance(o, (dict, list)):
            for v in (o.values() if isinstance(o, dict) else o): yield from formas(v)
    a = box(Z[0], Z[1], Z[2], Z[3]).difference(unary_union(list(formas(json.load(open(sys.argv[3])))))).simplify(1e-5)
    D['agua'] = [mapping(g)['coordinates'] for g in getattr(a, 'geoms', [a])]
json.dump(D, open(sys.argv[2], 'w'))
print(len(E), 'edificios,', len(S), 'calles')
