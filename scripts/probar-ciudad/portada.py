# Saca la portada de una ciudad: una captura de su propio mapa, de noche, sin puntos, etiquetas ni botones (1065 x 745).
# Uso: python3 scripts/probar-ciudad/portada.py <ciudad> <lon> <lat> <zoom> <inclinacion> <giro>
# Ej.:  python3 scripts/probar-ciudad/portada.py nueva-york -73.9848 40.7503 15.55 63 29     (el Empire State desde el sur)
# Antes: npm run build, `npx astro preview --port 4321` y teselas.mjs con calles y edificios reales, como capturas.py.
# Deja la imagen en src/assets/ciudades/<ciudad>.jpg. Mostrársela a Roberto antes de publicar.
import re, sys, time
import urllib.request
from playwright.sync_api import sync_playwright
from PIL import Image
OFM = "https://tiles.openfreemap.org"
src = open(__file__.replace('portada.py', 'capturas.py')).read(); exec(src[src.index('def mapa(r)'):src.index('VISIBLES')])
def js(r):   # deja el mapa a mano para moverlo
    t = r.fetch(); x = t.text(); y = re.sub(r"(\w+)\.on\(([`'\"])style\.load\2,\(\)=>\{", r"\1.on(\2style.load\2,()=>{window.__m=\1;", x)
    if x == y: print('REVISAR: cambio ciudad3d.ts y esta captura ya no encuentra el mapa')
    r.fulfill(response=t, body=y)
ciudad = sys.argv[1]; lon, lat, zoom, inclinacion, giro = map(float, sys.argv[2:7])
ANCHO, ALTO = 1065, 745
OCULTAR = (".punto,.ref,.espera,.ficha,.estado,[data-partir],.maplibregl-control-container{display:none!important}"
           f".marco{{position:fixed!important;left:0;top:0;width:{ANCHO}px!important;height:{ALTO}px!important;max-width:none!important;z-index:9999;margin:0!important}}")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    g = b.new_context(viewport={"width": 1200, "height": 900}, device_scale_factor=2).new_page()
    g.route("**/tiles.openfreemap.org/**", mapa); g.route("**/cloudflareinsights**", lambda r: r.abort()); g.route("**/_astro/ciudad3d*.js", js)
    g.goto(f"http://localhost:4321/ciudades/{ciudad}/")
    g.wait_for_function("()=>window.__m && window.__m.loaded()", timeout=90000); g.wait_for_timeout(9000)   # deja llegar los modelos 3D
    g.add_style_tag(content=OCULTAR)
    g.evaluate("""v=>{const m=window.__m; m.stop(); m.resize();
      for (const l of m.getStyle().layers) if (l.type==='symbol') m.setLayoutProperty(l.id,'visibility','none');
      m.jumpTo(v)}""", dict(center=[lon, lat], zoom=zoom, pitch=inclinacion, bearing=giro))
    t = time.time()
    while time.time() - t < 45 and not (time.time() - t > 6 and g.evaluate("()=>window.__m.areTilesLoaded() && !window.__m.isMoving()")): g.wait_for_timeout(300)
    g.wait_for_timeout(2500); g.screenshot(path="/tmp/portada-ciudad.png", clip={"x": 0, "y": 0, "width": ANCHO, "height": ALTO}); b.close()
Image.open("/tmp/portada-ciudad.png").convert("RGB").resize((ANCHO, ALTO), Image.LANCZOS).save(f"src/assets/ciudades/{ciudad}.jpg", quality=88)
print(f"Portada en src/assets/ciudades/{ciudad}.jpg")
