# Cuanto demora el mapa de una ciudad en quedar listo con sus modelos 3D, y cuanto pesan.
# Uso: python3 scripts/probar-ciudad/carga.py ciudades/nueva-york      (con astro preview y teselas.mjs andando, como capturas.py)
# Usar siempre teselas.mjs con calles y edificios reales: con las cuadras inventadas hay menos edificios y mide de menos.
# El numero sirve para comparar antes y despues en la misma maquina, no para saber cuanto demora un celular.
import re, sys, time, glob, os
import urllib.request
from playwright.sync_api import sync_playwright
OFM = "https://tiles.openfreemap.org"
src = open(__file__.replace('carga.py', 'capturas.py')).read(); exec(src[src.index('def mapa(r)'):src.index('VISIBLES')])
def js(r):   # deja el mapa a mano para preguntarle si termino
    t = r.fetch(); x = t.text(); y = re.sub(r"(\w+)\.on\(([`'\"])style\.load\2,\(\)=>\{", r"\1.on(\2style.load\2,()=>{window.__m=\1;", x)
    if x == y: print('REVISAR: cambio ciudad3d.ts y esta prueba ya no encuentra el mapa')
    r.fulfill(response=t, body=y)
veces = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for _ in range(3):
        c = b.new_context(viewport={"width": 390, "height": 760}, is_mobile=True, has_touch=True, reduced_motion="reduce", device_scale_factor=2); g = c.new_page()
        g.route("**/tiles.openfreemap.org/**", mapa); g.route("**/cloudflareinsights**", lambda r: r.abort()); g.route("**/_astro/ciudad3d*.js", js)
        g.goto(f"http://localhost:4321/{sys.argv[1].strip('/')}/"); t0 = time.time(); listo = None; n = 0
        while time.time() - t0 < 60:
            n, ok = g.evaluate("()=>{const m=window.__m;return m&&m.getStyle()?[m.getStyle().layers.filter(l=>l.id.startsWith('m-')).length,m.areTilesLoaded()]:[0,false]}")
            listo = (listo or time.time() - t0) if n and ok else None
            if listo and time.time() - t0 - listo > 2.5: break      # quieto 2,5 s: termino de verdad
            g.wait_for_timeout(150)
        veces.append(listo or 60); c.close()
    b.close()
ts = open(f"src/lib/ciudades/{sys.argv[1].strip('/').split('/')[-1]}.ts").read()
kb = sum(os.path.getsize('src/assets/modelos/' + a) for a in set(re.findall(r"assets/modelos/([\w-]+\.glb)", ts))) / 1000
print(f"{n} modelos, {kb:.0f} KB | listo en {sorted(veces)[1]:.1f} s (tres pasadas: {', '.join(f'{v:.1f}' for v in veces)})")
