// Mapa simulado, para probar una ciudad cuando no se puede descargar el real (sesiones de Claude).
// Entrega una ciudad cuadriculada inventada, en el mismo formato de OpenFreeMap. Como en el real, en el
// nivel 13 los edificios vienen fundidos y sin altura.
// Uso: node scripts/probar-ciudad/teselas.mjs <lat> <lon> <rumbo> [datos.json]   (escucha en el puerto 4555)
// OJO: las cuadras inventadas no calzan con las reales, asi que un modelo 3D puede verse cruzando una calle.
// Con [datos.json] usa calles y edificios de verdad: { edificios: [[alto, poligonos]], calles: [[clase, nombre, linea, 'bridge' si es puente]],
// agua: poligonos (opcional) }.
import fs from 'node:fs';
import http from 'node:http';
import { GeoJSONVT } from '@maplibre/geojson-vt';
import { fromGeojsonVt } from '@maplibre/vt-pbf';

const [lat, lon, rumbo = 0] = process.argv.slice(2).map(Number);
const giro = (rumbo * Math.PI) / 180;
const mLon = 111320 * Math.cos((lat * Math.PI) / 180);
const punto = (x, y) => [lon + (x * Math.cos(giro) + y * Math.sin(giro)) / mLon, lat + (-x * Math.sin(giro) + y * Math.cos(giro)) / 111320];
let semilla = 1;
const azar = () => (semilla = (semilla * 16807) % 2147483647) / 2147483647;

const edificios = [];
const calles = [];
const agua = [];
for (let j = -90; j < 90; j++)
  for (let i = -12; i < 12; i++)
    for (let k = 0; k < 5; k++) {
      const x = i * 270 - 20 + k * 46;
      const y = j * 80 - 30;
      const centro = Math.exp(-(((x * x + y * y) / 1200 ** 2)));
      edificios.push({
        type: 'Feature',
        properties: { render_height: Math.round(10 + azar() * 25 + centro * azar() * azar() * 230), render_min_height: 0 },
        geometry: { type: 'Polygon', coordinates: [[punto(x, y), punto(x + 42, y), punto(x + 42, y + 60), punto(x, y + 60), punto(x, y)]] },
      });
    }
const linea = (a, b, clase, name) => calles.push({ type: 'Feature', properties: { class: clase, name }, geometry: { type: 'LineString', coordinates: [a, b] } });
for (let i = -12; i <= 12; i++) linea(punto(i * 270 - 32, -7200), punto(i * 270 - 32, 7200), 'primary', `Avenida ${i}`);
for (let j = -90; j <= 90; j++) linea(punto(-3300, j * 80 - 38), punto(3300, j * 80 - 38), j % 9 ? 'minor' : 'secondary', `Calle ${j}`);

const datos = process.argv[5] && JSON.parse(fs.readFileSync(process.argv[5], 'utf8'));
if (datos) {
  edificios.length = calles.length = 0;
  for (const [alto, coordinates] of datos.edificios)
    edificios.push({ type: 'Feature', properties: { render_height: alto, render_min_height: 0 }, geometry: { type: 'MultiPolygon', coordinates } });
  if (datos.agua) agua.push({ type: 'Feature', properties: { class: 'river' }, geometry: { type: 'MultiPolygon', coordinates: datos.agua } });
  for (const [clase, name, coordinates, brunnel] of datos.calles) calles.push({ type: 'Feature', properties: { class: clase, name, ...(brunnel && { brunnel }) }, geometry: { type: 'LineString', coordinates } });
}

const capa = (features) => new GeoJSONVT({ type: 'FeatureCollection', features }, { maxZoom: 14 });
const capas = { building: capa(edificios), transportation: capa(calles), ...(agua.length && { water: capa(agua) }) };
capas.transportation_name = capas.transportation;

http
  .createServer((q, r) => {
    r.setHeader('Access-Control-Allow-Origin', '*');
    const [, z, x, y] = q.url.match(/(\d+)\/(\d+)\/(\d+)\.pbf/) ?? [];
    const salida = {};
    for (const [nombre, c] of Object.entries(capas)) {
      if (nombre === 'building' && +z < 13) continue;
      const t = c.getTile(+z, +x, +y);
      if (!t?.features.length) continue;
      salida[nombre] = nombre === 'building' && +z === 13 ? { ...t, features: [{ type: 3, tags: {}, geometry: t.features.flatMap((f) => f.geometry) }] } : t;
    }
    r.end(Buffer.from(fromGeojsonVt(salida, { version: 2 })));
  })
  .listen(4555, () => console.log('Mapa simulado en http://localhost:4555'));
