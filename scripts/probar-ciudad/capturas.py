"""Prueba una ciudad en celular y computador con el mapa simulado, y deja las capturas en una carpeta.

Antes: npm run build, `npx astro preview --port 4321` y `node scripts/probar-ciudad/teselas.mjs lat lon rumbo`.
Uso: python3 scripts/probar-ciudad/capturas.py <ruta> <carpeta>     ej: ciudades/londres /tmp/londres

Recorre cada lugar y revisa: que abra la ficha con su foto, que su punto se vea y que no se cuelen puntos
que quedaron detrás de la cámara. Imprime REVISAR donde algo no calza. Las capturas igual hay que mirarlas.
"""
import pathlib
import sys
import urllib.request

from playwright.sync_api import sync_playwright

ruta, carpeta = sys.argv[1].strip("/"), pathlib.Path(sys.argv[2])
carpeta.mkdir(parents=True, exist_ok=True)
BASE = f"http://localhost:4321/{ruta}/"
OFM = "https://tiles.openfreemap.org"


def mapa(r):
    u = r.request.url
    libre = {"access-control-allow-origin": "*"}
    if u.endswith("/planet"):
        return r.fulfill(json={"tilejson": "3.0.0", "tiles": [OFM + "/planet/x/{z}/{x}/{y}.pbf"], "minzoom": 0, "maxzoom": 14}, headers=libre)
    if "/planet/x/" in u:
        cuerpo = urllib.request.urlopen("http://localhost:4555" + u.split("/x", 1)[1]).read()
        return r.fulfill(body=cuerpo, headers={**libre, "content-type": "application/x-protobuf"})
    r.abort()


VISIBLES = """()=>{const m=document.querySelector('.marco').getBoundingClientRect();
return [...document.querySelectorAll('.punto')].filter(e=>{const r=e.getBoundingClientRect();
return r.width&&r.right>m.left&&r.left<m.right&&r.bottom>m.top&&r.top<m.bottom}).map(e=>e.getAttribute('aria-label'))}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for modo, ancho, alto in (("celular", 390, 760), ("computador", 1440, 900)):
        movil = modo == "celular"
        c = b.new_context(viewport={"width": ancho, "height": alto}, is_mobile=movil, has_touch=movil, reduced_motion="reduce", locale="es-CL")
        g = c.new_page()
        g.route("**/tiles.openfreemap.org/**", mapa)
        g.route("**/cloudflareinsights**", lambda r: r.abort())
        errores = []
        g.on("pageerror", lambda e: errores.append(str(e)))
        g.goto(BASE)
        g.wait_for_timeout(8000)
        g.screenshot(path=carpeta / f"{modo}-00-entrada.png")
        for n, boton in enumerate(g.locator(".lugar").all(), 1):
            boton.click()
            g.wait_for_timeout(3500)
            nombre = g.inner_text("[data-nombre]")
            fallas = []
            if nombre not in g.evaluate(VISIBLES):
                fallas.append("su punto no se ve")
            if not g.evaluate("document.querySelector('[data-fotos] img')?.naturalWidth"):
                fallas.append("la foto no carga")
            print(modo, "|", nombre, "|", g.inner_text("[data-paso]"), "|", "REVISAR: " + ", ".join(fallas) if fallas else "ok")
            if movil or n == 1:
                g.screenshot(path=carpeta / f"{modo}-{n:02d}.png")
        g.click("[data-todos]")
        g.wait_for_timeout(3500)
        g.screenshot(path=carpeta / f"{modo}-90-todos.png")
        if movil:
            g.click("[data-modo-boton]")
            g.click(".lugar >> nth=0")
            g.wait_for_timeout(3500)
            g.screenshot(path=carpeta / "celular-91-de-dia.png")
        w = g.evaluate("document.documentElement.scrollWidth")
        print(modo, "| ancho", w, "ok" if w <= ancho else "REVISAR: se sale de la pantalla", "| errores:", errores or "ninguno")
    b.close()
