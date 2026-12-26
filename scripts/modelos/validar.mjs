// Revisa que cada modelo 3D de una ciudad calce con el edificio real: escala, ubicación, giro y altura.
// Uso: node scripts/modelos/validar.mjs <ciudad>      Sale con error si alguno no pasa. No publicar un modelo que no pase.
//
// Compara el .glb, puesto en el mapa como dice src/lib/ciudades/<ciudad>.ts, con los datos oficiales anotados en
// scripts/modelos/contornos/<ciudad>.json:
//   calles:  [[nombre, ancho de calzada en metros, [[lon, lat], ...]], ...]       las que estén a menos de 70 m
//   modelos: { <lugar>: { fuente, alto, medida, contorno, vecinos, extras } }
//     contorno, vecinos: anillos [[lon, lat], ...] del edificio y de los que tiene al lado
//     alto: metros oficiales; medida: 'techo' (lo que supera el 3% de la planta: sin antenas ni estanques) o 'punta' (todo)
//     extras: [{ que, caja: [x0, y0, x1, y1], encima }] en metros del modelo: lo que existe y sale del contorno a propósito
//             (puentes, aleros, escalinatas, una plaza). Cada uno tiene que existir de verdad: no usarlos para tapar un error.
//             `borde: [[x, y], ...]` en vez de `caja` si no es un rectángulo. Sigue sin poder pisar la calzada, salvo que
//             lleve `encima: true` porque pasa por arriba.
//     bloque: anillos de lo que el mapa dibuja como edificio y hay que esconder, si no es todo el contorno (el memorial:
//             las piletas son planas y solo el pabellón es un bloque).
//     apoyos: solo para puentes, cajas de lo que toca el suelo (torres, anclajes, accesos). La calzada y los vecinos se
//             revisan ahí, porque el resto pasa por encima. En un puente la planta es una franja y no tiene que cubrirlo.
//     plantas: piezas del modelo que son vegetación y no se miden (los arbustos del High Line).
//     arboles: true en un parque. Se revisa árbol por árbol: dentro del `contorno`, y fuera de todo lo `despejado`
//             ({ nombre: anillos }) y de los `paseos` ([[ancho, línea], ...]) y calles.
import fs from 'node:fs';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const ciudad = process.argv[2];
if (!ciudad) throw new Error('Falta la ciudad. Ej.: node scripts/modelos/validar.mjs nueva-york');
const raiz = new URL('../../', import.meta.url);
const leer = (r) => fs.readFileSync(new URL(r, raiz));
const ts = String(leer(`src/lib/ciudades/${ciudad}.ts`));
const datos = JSON.parse(leer(`scripts/modelos/contornos/${ciudad}.json`));
const LIMITE = { cubre: 95, sobra: 5, corrido: 2, giro: 1.5, alto: 12, calzada: 2, vecinos: 1, planta: 85 };
const PASO = 0.5; // metros por celda

globalThis.self ??= globalThis;
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function triangulos(archivo, plantas = []) {
  const b = leer(archivo);
  const { scene } = await cargador.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '');
  const salida = [];
  scene.updateMatrixWorld(true);
  scene.traverse((o) => {
    if (!o.isMesh || plantas.includes(o.name)) return;
    const p = o.geometry.attributes.position;
    const v = Array.from({ length: p.count }, (_, i) => o.localToWorld(o.position.clone().fromBufferAttribute(p, i)));
    const n = o.geometry.index?.count ?? p.count;
    for (let i = 0; i < n; i += 3) salida.push([0, 1, 2].map((k) => v[o.geometry.index ? o.geometry.index.getX(i + k) : i + k]));
  });
  return salida;
}

// De lon, lat a los metros del modelo: x según el rumbo, y hacia el fondo. En una esfera, como los mide el mapa: en algo de
// 2 km, medir con la forma real de la Tierra corre las puntas 3 m.
function marco([lon, lat], rumbo) {
  const r = (rumbo * Math.PI) / 180, ky = 111319.49, kx = ky * Math.cos((lat * Math.PI) / 180);
  return ([x, y]) => { const e = (x - lon) * kx, n = (y - lat) * ky; return [e * Math.sin(r) + n * Math.cos(r), -e * Math.cos(r) + n * Math.sin(r)]; };
}

// Celdas: 600 m por lado con el origen al medio, o más si el contorno oficial es más largo (un puente).
let LADO = 1200;
const vacia = () => new Uint8Array(LADO * LADO);
const celda = (v) => Math.floor(v / PASO) + LADO / 2;
const metro = (c) => (c - LADO / 2 + 0.5) * PASO;
function pintar(capa, anillo, alturas, z) { // relleno par-impar de un anillo, por filas; z(x, y) da la altura
  let y0 = Infinity, y1 = -Infinity;
  for (const p of anillo) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
  for (let j = Math.max(0, celda(y0)); j <= Math.min(LADO - 1, celda(y1)); j++) {
    const y = metro(j), xs = [];
    anillo.forEach((p, i) => { const q = anillo[(i + 1) % anillo.length]; if (p[1] > y !== q[1] > y) xs.push(p[0] + ((y - p[1]) * (q[0] - p[0])) / (q[1] - p[1])); });
    xs.sort((a, b) => a - b);
    for (let k = 0; k + 1 < xs.length; k += 2)
      for (let i = Math.max(0, Math.ceil(xs[k] / PASO - 0.5) + LADO / 2); i < LADO && metro(i) <= xs[k + 1]; i++) { capa[j * LADO + i] = 1; if (alturas) alturas[j * LADO + i] = Math.max(alturas[j * LADO + i], z(metro(i), y)); }
  }
}
const area = (f) => { let n = 0; for (let i = 0; i < LADO * LADO; i++) if (f(i)) n++; return n * PASO * PASO; };
function medir(f) { // centro y dirección del eje largo
  let n = 0, x = 0, y = 0, xx = 0, yy = 0, xy = 0;
  for (let i = 0; i < LADO * LADO; i++) if (f(i)) { const a = metro(i % LADO), b = metro(Math.floor(i / LADO)); n++; x += a; y += b; xx += a * a; yy += b * b; xy += a * b; }
  x /= n; y /= n; xx = xx / n - x * x; yy = yy / n - y * y; xy = xy / n - x * y;
  return { x, y, eje: (Math.atan2(2 * xy, xx - yy) * 90) / Math.PI, alargado: Math.hypot(xx - yy, 2 * xy) / (xx + yy) };
}

let malos = 0;
const todos = [...ts.matchAll(/lugar: '([\w-]+)', archivo: (\w+), punto: \[([-\d.]+), ([-\d.]+)\], rumbo: ([\d.]+)/g)];
const glb = (variable) => ts.match(new RegExp(`import ${variable} from '.*?assets/modelos/([\\w-]+\\.glb)`))[1];
for (const [, lugar, variable, lon, lat, rumbo] of todos.filter((m) => datos.modelos[m[1]]?.arboles)) {
  const o = datos.modelos[lugar], b = leer(`src/assets/modelos/${glb(variable)}`), puntos = [];
  const { scene } = await cargador.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), '');
  scene.traverse((m) => { if (m.isInstancedMesh) for (let i = 0; i < m.count; i++) puntos.push([m.instanceMatrix.array[i * 16 + 12], m.instanceMatrix.array[i * 16 + 13], m.instanceMatrix.array[i * 16]]); });
  // Metros tal como los mide el mapa (esfera): en un parque de 4 km la diferencia se nota.
  const r = (rumbo * Math.PI) / 180, ky = 111319.49, kx = ky * Math.cos((lat * Math.PI) / 180);
  const f = ([x, y]) => { const e = (x - lon) * kx, n = (y - lat) * ky; return [e * Math.sin(r) + n * Math.cos(r), -e * Math.cos(r) + n * Math.sin(r)]; };
  const caja = (a) => { const p = a.map(f), xs = p.map((q) => q[0]), ys = p.map((q) => q[1]); return { p, c: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] }; };
  const en = ([x, y], { p, c }) => { if (x < c[0] || x > c[2] || y < c[1] || y > c[3]) return false; let s = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > y !== p[j][1] > y && x < ((p[j][0] - p[i][0]) * (y - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) s = !s; return s; };
  const lejos = ([x, y], p) => { let m = Infinity; for (let i = 0; i + 1 < p.length; i++) { const [a, b2] = [p[i], p[i + 1]], dx = b2[0] - a[0], dy = b2[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1))); m = Math.min(m, Math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)); } return m; };
  const borde = o.contorno.map(caja);
  const pruebas = [['fuera del parque', puntos.filter((p) => !borde.some((a) => en(p, a))).length]];
  for (const [que, anillos] of Object.entries(o.despejado)) { const A = anillos.map(caja); pruebas.push([`sobre ${que}`, puntos.filter((p) => A.filter((a) => en(p, a)).length % 2).length]); } // una isla es un anillo dentro de otro
  const vias = [...o.paseos, ...datos.calles.map(([, w, l]) => [w, l])].map(([w, l]) => { const q = caja(l); return { w, ...q }; });
  pruebas.push(['sobre un paseo o una calle', puntos.filter((p) => vias.some((v) => p[0] > v.c[0] - 9 && p[0] < v.c[2] + 9 && p[1] > v.c[1] - 9 && p[1] < v.c[3] + 9 && lejos(p, v.p) < v.w / 2)).length]);
  const bien = puntos.length > 0 && pruebas.every(([, n]) => n === 0);
  if (!bien) malos++;
  console.log(`\n${lugar}: ${bien ? 'ok' : 'MALO'}   ${puntos.length} árboles (contorno: ${o.fuente})`);
  for (const [n, v] of pruebas) console.log(`  ${v === 0 ? 'ok  ' : 'MALO'} ${n}: ${v}`);
}
const modelos = [...ts.matchAll(/\{\s*lugar: '([\w-]+)', archivo: (\w+), punto: \[([-\d.]+), ([-\d.]+)\], rumbo: ([\d.]+), alto: ([\d.]+),\s*planta: (\[\[.*?\]\])/gs)];
if (!modelos.length) throw new Error('No encontré modelos en el archivo de la ciudad.');
// Ninguno se salta en silencio.
for (const [, lugar] of todos) if (!datos.modelos[lugar]?.arboles && !modelos.some((m) => m[1] === lugar)) { console.log(`\n${lugar}: MALO, no se pudo revisar (falta su planta)`); malos++; }
for (const [, lugar, variable, lon, lat, rumbo, , planta] of modelos) {
  const oficial = datos.modelos[lugar];
  if (!oficial?.contorno?.length) { console.log(`\n${lugar}: MALO, sin contorno oficial en contornos/${ciudad}.json`); malos++; continue; }
  const archivo = glb(variable);
  const T = await triangulos(`src/assets/modelos/${archivo}`, oficial.plantas);
  const f = marco([+lon, +lat], +rumbo);
  LADO = Math.max(1200, ...oficial.contorno.flat().map(f).flat().map((v) => 4 * (Math.ceil(Math.abs(v)) + 20)));
  const modelo = vacia(), real = vacia(), vecinos = vacia(), calzada = vacia(), extra = vacia(), encima = vacia(), apoyo = vacia(), cubierta = vacia(), viejo = vacia(), alturas = new Float32Array(LADO * LADO);
  let punta = 0;
  for (const [a, b, c] of T) {
    const d = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y);
    const z = (x, y) => { const u = ((b.y - c.y) * (x - c.x) + (c.x - b.x) * (y - c.y)) / d, v = ((c.y - a.y) * (x - c.x) + (a.x - c.x) * (y - c.y)) / d; return u * a.z + v * b.z + (1 - u - v) * c.z; };
    if (Math.abs(d) > 1e-6) pintar(modelo, [a, b, c].map((v) => [v.x, v.y]), alturas, z);
    punta = Math.max(punta, a.z, b.z, c.z);
  }
  for (const a of oficial.contorno) pintar(real, a.map(f));
  for (const a of oficial.bloque ?? oficial.contorno) pintar(viejo, a.map(f));
  for (const a of oficial.vecinos ?? []) pintar(vecinos, a.map(f));
  pintar(cubierta, JSON.parse(planta));
  const anillo = ([a, b, c, d]) => [[a, b], [c, b], [c, d], [a, d]];
  for (const e of oficial.extras ?? []) { pintar(extra, e.borde ?? anillo(e.caja)); if (e.encima) pintar(encima, e.borde ?? anillo(e.caja)); }
  for (const a of oficial.apoyos ?? []) pintar(apoyo, anillo(a));
  const suelo = oficial.apoyos ? (i) => modelo[i] && apoyo[i] : (i) => modelo[i] && !(encima[i] && !real[i]);
  for (const [, ancho, linea] of datos.calles) {
    const p = linea.map(f);
    for (let i = 0; i + 1 < p.length; i++) {
      const [a, b] = [p[i], p[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, x = (-(b[1] - a[1]) / l) * (ancho / 2), y = ((b[0] - a[0]) / l) * (ancho / 2);
      pintar(calzada, [[a[0] + x, a[1] + y], [b[0] + x, b[1] + y], [b[0] - x, b[1] - y], [a[0] - x, a[1] - y]]);
    }
  }
  // Las piezas del modelo se tocan: se tapan rendijas de una celda.
  for (let i = LADO + 1; i < LADO * (LADO - 1) - 1; i++) if (!modelo[i] && ((modelo[i - 1] && modelo[i + 1]) || (modelo[i - LADO] && modelo[i + LADO]))) modelo[i] = 1;
  const cuerpo = (i) => modelo[i] && !(extra[i] && !real[i]);
  const total = area((i) => real[i]);
  const A = medir(cuerpo), B = medir((i) => real[i]);
  const orden = [...alturas].filter((z) => z > 0).sort((a, b) => b - a);
  const alto = oficial.medida === 'punta' ? punta : orden[Math.min(orden.length - 1, Math.round((0.03 * total) / PASO ** 2))];
  const giro = B.alargado > 0.15 ? Math.abs(((A.eje - B.eje + 270) % 180) - 90) : 0;
  const pruebas = [
    ['cubre el contorno', (100 * area((i) => modelo[i] && real[i])) / total, '%', (v) => v >= LIMITE.cubre],
    ['sobra fuera del contorno', (100 * area((i) => cuerpo(i) && !real[i])) / total, '%', (v) => v <= LIMITE.sobra],
    ['centro corrido', Math.hypot(A.x - B.x, A.y - B.y), ' m', (v) => v <= LIMITE.corrido],
    ['giro distinto', giro, '°', (v) => v <= LIMITE.giro],
    ['pisa la calzada', area((i) => suelo(i) && calzada[i]), ' m²', (v) => v <= LIMITE.calzada],
    ['pisa vecinos', (100 * area((i) => suelo(i) && vecinos[i] && !real[i])) / total, '%', (v) => v <= LIMITE.vecinos],
    [`alto (${oficial.medida}, oficial ${oficial.alto} m)`, alto, ' m', (v) => Math.abs(v / oficial.alto - 1) * 100 <= LIMITE.alto],
    // El mapa esconde entero todo edificio que toque la planta: tiene que tocar el antiguo y a ningún vecino.
    ...(oficial.apoyos ? [] : [['la planta cubre el bloque antiguo', (100 * area((i) => viejo[i] && cubierta[i])) / area((i) => viejo[i]), '%', (v) => v >= LIMITE.planta]]),
    ['la planta toca vecinos', area((i) => vecinos[i] && !real[i] && cubierta[i]), ' m²', (v) => v === 0],
  ];
  const bien = pruebas.every(([, v, , p]) => p(v));
  if (!bien) malos++;
  console.log(`\n${lugar}: ${bien ? 'ok' : 'MALO'}   (contorno: ${oficial.fuente})`);
  for (const [n, v, u, p] of pruebas) console.log(`  ${p(v) ? 'ok  ' : 'MALO'} ${n}: ${v.toFixed(1)}${u}`);
  if (oficial.extras?.length) console.log(`  sale del contorno a propósito: ${oficial.extras.map((e) => e.que).join('; ')}`);
}
console.log(malos ? `\n${malos} con problemas. No publicar.` : '\nTodos calzan.');
process.exit(malos ? 1 : 0);
