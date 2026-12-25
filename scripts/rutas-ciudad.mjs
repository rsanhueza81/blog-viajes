// Distancias a pie por las calles entre todos los lugares de una ciudad.
// Usa el servicio de rutas de OpenStreetMap (routing.openstreetmap.de, perfil a pie): gratis, sin clave,
// máximo una consulta por segundo. El resultado queda guardado, así la página no depende del servicio.
//
// 1. Con acceso a internet, lo hace todo:
//    node scripts/rutas-ciudad.mjs londres torre=51.5081,-0.0759 tate=51.5076,-0.0994 ...
// 2. Sin acceso (como en las sesiones de Claude), agregar --urls: imprime las direcciones que hay que
//    consultar. Con las respuestas se arma un archivo de texto, un tramo por línea:
//      torre-tate | 2100 | 1680 | [[-0.0759,51.5081],[-0.08,51.507],...]
//      (nombre | metros | segundos | trazado en [lon,lat])
//    y se convierte con:  node scripts/rutas-ciudad.mjs londres --desde respuestas.txt
//
// Si a un lugar se llega en ferry, usar aquí la coordenada del embarcadero.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const [ciudad, ...resto] = process.argv.slice(2);
if (!ciudad || !resto.length) {
  console.error('Uso: node scripts/rutas-ciudad.mjs <ciudad> id=lat,lon id=lat,lon ... [--urls]\n     node scripts/rutas-ciudad.mjs <ciudad> --desde respuestas.txt');
  process.exit(1);
}
const salida = `src/lib/ciudades/${ciudad}-rutas.json`;
const rad = Math.PI / 180;
const recta = ([x1, y1], [x2, y2]) => {
  const h = Math.sin(((y2 - y1) * rad) / 2) ** 2 + Math.cos(y1 * rad) * Math.cos(y2 * rad) * Math.sin(((x2 - x1) * rad) / 2) ** 2;
  return 12742000 * Math.asin(Math.sqrt(h));
};

const tramos = {};
let malos = 0;
/** Compara el largo del trazado con la distancia informada: si no calzan, algo se copió mal. */
function agregar(id, metros, segundos, camino) {
  const largo = camino.slice(1).reduce((s, p, i) => s + recta(camino[i], p), 0);
  const razon = largo / metros;
  const ok = razon > 0.93 && razon < 1.03 && segundos > 0;
  if (!ok) malos++;
  console.log(`${ok ? 'ok   ' : 'MALO '} ${id.padEnd(24)} ${(metros / 1000).toFixed(2)} km, ${Math.round(segundos / 60)} min; en línea recta ${(recta(camino[0], camino.at(-1)) / 1000).toFixed(2)} km`);
  tramos[id] = { metros: Math.round(metros), segundos: Math.round(segundos), camino };
}

const i = resto.indexOf('--desde');
if (i >= 0) {
  for (const linea of readFileSync(resto[i + 1], 'utf8').split('\n')) {
    if (!linea.trim()) continue;
    const [id, metros, segundos, camino] = linea.split('|').map((t) => t.trim());
    agregar(id, Number(metros), Number(segundos), JSON.parse(camino));
  }
} else {
  const lugares = resto.filter((r) => r.includes('=')).map((r) => {
    const [id, c] = r.split('=');
    const [lat, lon] = c.split(',').map(Number);
    return { id, lat, lon };
  });
  const pares = lugares.flatMap((a, k) => lugares.slice(k + 1).map((b) => [a, b]));
  const url = ([a, b]) => `https://routing.openstreetmap.de/routed-foot/route/v1/foot/${a.lon},${a.lat};${b.lon},${b.lat}?overview=simplified&geometries=geojson`;
  if (resto.includes('--urls')) {
    pares.forEach((p) => console.log(`${p[0].id}-${p[1].id}  ${url(p)}`));
    process.exit(0);
  }
  for (const p of pares) {
    const r = await fetch(url(p), { headers: { 'User-Agent': 'rinconesderoberto.cl' } });
    if (!r.ok) throw new Error(`${p[0].id}-${p[1].id}: respuesta ${r.status}`);
    const { routes } = await r.json();
    agregar(`${p[0].id}-${p[1].id}`, routes[0].distance, routes[0].duration, routes[0].geometry.coordinates);
    await new Promise((s) => setTimeout(s, 1100));
  }
}
if (malos) {
  console.error(`\n${malos} tramo(s) no calzan: revisar antes de guardar. No se escribió nada.`);
  process.exit(1);
}
mkdirSync('src/lib/ciudades', { recursive: true });
writeFileSync(salida, `{\n${Object.entries(tramos).map(([k, v]) => `  "${k}": ${JSON.stringify(v)}`).join(',\n')}\n}\n`);
console.log(`\n${Object.keys(tramos).length} tramos guardados en ${salida}`);
