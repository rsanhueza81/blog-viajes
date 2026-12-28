// Mapa 3D de una gran ciudad: edificios como bloques, de noche o de día, con los lugares visitados
// destacados y unos pocos edificios de referencia. Sirve para cualquier ciudad: lo propio de cada una
// (límites, giro, figuras, lugares) está en src/lib/ciudades/<ciudad>.ts.
// Fondo en línea: OpenFreeMap, con datos de OpenStreetMap. Gratis y sin clave.
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';
import type { Figura } from './ciudades/figuras';

export type LugarCiudad = {
  id: string;
  nombre: string;
  tipo: string;
  frase: string;
  lat: number;
  lon: number;
  // Día del viaje (1, 2, 3...), si el recorrido de la ciudad va por días.
  dia?: number;
  // Cómo estaba la ciudad cuando se visitó. Al abrir el lugar, el mapa se pone de noche o de día.
  hora?: Modo;
  // Paseo en barco que parte de aquí: trazado [lon, lat] por el agua. Se dibuja punteado, y al abrir el lugar se ve entero.
  paseo?: number[][];
  zoom: number;
  // Metros sobre el suelo a los que flota el punto, para que quede sobre el techo.
  alto: number;
  // Edificio de referencia: ayuda a ubicarse, pero no es parte del recorrido.
  referencia?: boolean;
  // Se llega en ferry (o en un transporte que no es a pie): dónde se toma y cómo se nombra.
  embarque?: { punto: [number, number]; nombre: string };
  // Está dentro de otro lugar: no se ofrecen uno al otro como "lo más cerca".
  dentroDe?: string;
  // Hacia dónde mirar al abrirlo, en grados, si su fachada no se ve con el giro de la ciudad.
  mira?: number;
  // Puntos dentro del edificio: los bloques que quedan a menos de `radio` metros se destacan.
  edificio?: { puntos: [number, number][]; radio: number };
};

/** Un monumento modelado en Blender que reemplaza a los bloques simples del mapa. */
export type Modelo = {
  lugar: string;
  archivo: string;
  // Dónde va el origen del modelo (el centro de su frente) y hacia dónde corre ese frente, en grados.
  punto: [number, number];
  rumbo: number;
  // Contorno del edificio, en metros desde el origen: [a lo largo del frente, hacia el fondo].
  // Ahí se esconden los bloques del mapa, y tocarlo abre la ficha. Sin planta no esconde nada (los árboles de un parque).
  planta?: [number, number][];
  // Zona que abre la ficha al tocarla, si es más grande que la planta (una plaza, un puente).
  toque?: { borde: [number, number][]; alto: number };
  alto: number;
  // El modelo es un puente: se dejan de pintar sus calles, que en el mapa van planas sobre el agua.
  puente?: boolean;
  // Reconocimiento al autor, si el modelo parte de un trabajo ajeno con licencia que lo pide.
  credito?: { texto: string; enlace: string; licencia: string; enlaceLicencia: string };
};

/** Lo propio de cada ciudad para dibujar el mapa. */
export type Escena = {
  // Giro del mapa en grados, para que las calles principales queden verticales. 0 = norte arriba.
  rumbo: number;
  // [oeste, sur, este, norte]: hasta dónde se bajan edificios. Más grande = más pesado.
  zona: [number, number, number, number];
  // Contorno a mano, [lon, lat], de la parte de la zona que lleva edificios (una isla, un centro). El resto queda con su
  // suelo, agua y calles. Trazarlo por el agua o por una avenida: el edificio que lo toca, queda.
  recorte?: [number, number][];
  // Vista con que termina la entrada animada.
  entrada: { centro: [number, number]; zoom: number };
  // Parques o plazas que se pintan enteros. Tocarlos abre la ficha de `lugar`.
  // `claros`: prados, en un tono más claro. `senderos`: paseos que el mapa de fondo no dibuja.
  areas: { lugar: string; borde: number[][]; claros?: number[][][]; senderos?: number[][][] }[];
  figuras: Figura[];
  modelos?: Modelo[];
};

export type Modo = 'noche' | 'dia';

const PALETA = {
  noche: {
    fondo: '#18222c', verde: '#1f3a30', parque: '#24493a', claro: '#3a6b4b', sendero: '#9a8a63', agua: '#0c141c',
    calle: '#8a6a3c', avenida: '#f0b560', halo: '#e08a2e', haloOp: 0.35,
    edificios: ['#26333f', '#364655', '#76808a', '#d3c9b8'],
    lugar: '#f5b04a', referencia: '#b7c9d8', sombra: '#060b10', sombraOp: 0.55,
    linea: '#fff1cf', texto: '#e8dcc6', bordeTexto: '#18222c', brillo: '#f0a640', brilloOp: 0.55,
    luz: { color: '#f3f1ff', intensity: 0.45 }, cielo: '#1d2b3a', horizonte: '#5b5148',
  },
  dia: {
    fondo: '#d5ccbd', verde: '#a9b98a', parque: '#84a26c', claro: '#adc585', sendero: '#ece3cd', agua: '#7ba4b8',
    calle: '#eee7da', avenida: '#fbf6ec', halo: '#ffffff', haloOp: 0,
    edificios: ['#e2d8c7', '#ece4d6', '#f5f0e6', '#ffffff'],
    lugar: '#cf4a1f', referencia: '#7f9bb0', sombra: '#5d5140', sombraOp: 0.3,
    linea: '#231f1a', texto: '#4a4237', bordeTexto: '#f5f0e6', brillo: '#cf4a1f', brilloOp: 0.18,
    luz: { color: '#fff3df', intensity: 0.5 }, cielo: '#a9c6d6', horizonte: '#efe6d6',
  },
} as const;

// Desde qué acercamiento se ven los edificios.
const CERCA = 12.3;
// Los edificios se piden dos niveles más finos que el resto del mapa (512 / 4 = 128 px por tesela),
// para que lo lejano también tenga volumen y no solo lo que está en primer plano.
const FINO = 4;
const coleccion = (features: unknown[]) => ({ type: 'FeatureCollection' as const, features });

/** Trazado de un tramo: por las calles y, si corresponde, en ferry. */
export type Tramo = { calle: number[][]; ferry: number[][] };

// `listos`: modelos ya cargados. Mientras no llegan (o si fallan) se ven los bloques de siempre.
type Estado = { modo: Modo; aclarar: boolean; tramo: Tramo[]; listos: Set<Modelo> };

/** Contorno de un modelo en [lon, lat]. */
function enMapa({ punto: [lon, lat], rumbo }: Modelo, planta: [number, number][]) {
  const a = (rumbo * Math.PI) / 180;
  const mLat = 111320;
  const mLon = mLat * Math.cos((lat * Math.PI) / 180);
  return [...planta, planta[0]].map(([x, y]) => [lon + (x * Math.sin(a) - y * Math.cos(a)) / mLon, lat + (x * Math.cos(a) + y * Math.sin(a)) / mLat]);
}

function estilo(escena: Escena, lugares: LugarCiudad[], e: Estado) {
  const p = PALETA[e.modo];
  const mapa = 'openmaptiles';
  const modelos = [...e.listos].filter((x) => x.planta);
  const conEdificio = lugares.filter((l) => l.edificio && !modelos.some((x) => x.lugar === l.id));
  const plantas = modelos.map((x) => ({ type: 'Polygon', coordinates: [enMapa(x, x.planta!)] }));
  const toques = modelos.map((x) => ({ type: 'Polygon', coordinates: [enMapa(x, x.toque?.borde ?? x.planta!)] }));
  // Un bloque pertenece a un lugar si está pegado a alguno de sus puntos.
  const cerca = (l: LugarCiudad) => ['<', ['distance', { type: 'MultiPoint', coordinates: l.edificio!.puntos }], l.edificio!.radio];
  const visible = ['all', ['!=', ['coalesce', ['get', 'hide_3d'], false], true], ...plantas.map((g) => ['>', ['distance', g], 0])];
  const r = escena.recorte;
  const dentro = r ? ['==', ['distance', { type: 'Polygon', coordinates: [[...r, r[0]]] }], 0] : true;
  // De lejos (bajo 14) el mapa trae varios puentes unidos en una sola línea, así que ahí no se toca nada.
  const puentes = modelos.map((x, i) => (x.puente ? ['>', ['distance', plantas[i]], 14] : true)).filter((x) => x !== true);
  const enSuelo = puentes.length ? ['any', ['!=', ['get', 'brunnel'], 'bridge'], ['<', ['zoom'], 14], ['all', ...puentes]] : true;
  const alto = ['coalesce', ['get', 'render_height'], 8];
  const piso = ['coalesce', ['get', 'render_min_height'], 0];
  // Los edificios aparecen de a poco al acercarse. En vista plana quedan como siluetas.
  const aparecer = (hasta: number) => ['interpolate', ['linear'], ['zoom'], CERCA, 0, CERCA + 0.6, hasta];
  const bloques = (id: string, filtro: unknown, color: unknown, opacidad = 1) => ({
    id,
    type: 'fill-extrusion',
    source: 'bloques',
    'source-layer': 'building',
    minzoom: CERCA,
    // Primero lo propio de la capa: descarta casi todo y evita medir de más.
    filter: ['all', filtro, visible, dentro],
    paint: {
      'fill-extrusion-color': color,
      'fill-extrusion-base': piso,
      'fill-extrusion-height': alto,
      'fill-extrusion-opacity': aparecer(opacidad),
    },
  });
  const via = (id: string, clases: string[], minzoom: number, color: string, ancho: [number, number], extra = {}) => ({
    id,
    type: 'line',
    source: mapa,
    'source-layer': 'transportation',
    minzoom,
    filter: ['all', ['!=', ['get', 'brunnel'], 'tunnel'], ['in', ['get', 'class'], ['literal', clases]], enSuelo],
    layout: { 'line-cap': 'round', 'line-join': 'round' },
    paint: { 'line-color': color, 'line-width': ['interpolate', ['exponential', 1.6], ['zoom'], 10, ancho[0], 18, ancho[1]], ...extra },
  });
  const grandes = ['primary', 'trunk', 'motorway'];

  return {
    version: 8,
    glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    light: { anchor: 'map', position: [1.3, 235, 48], ...p.luz },
    sky: { 'sky-color': p.cielo, 'horizon-color': p.horizonte, 'sky-horizon-blend': 0.7 },
    transition: { duration: 500, delay: 0 },
    sources: {
      [mapa]: {
        type: 'vector',
        url: 'https://tiles.openfreemap.org/planet',
        attribution:
          '<a href="https://openfreemap.org">OpenFreeMap</a> &copy; <a href="https://openmaptiles.org">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      },
      // Los edificios van en una fuente aparte, solo con el nivel de detalle 14. En el 13 vienen fundidos
      // por manzana y sin altura: se veían planos y pintados como si fueran un edificio de referencia.
      bloques: { type: 'vector', url: 'https://tiles.openfreemap.org/planet', minzoom: 14, maxzoom: 14, bounds: escena.zona },
      ...Object.fromEntries(
        escena.areas.map((a) => [`a-${a.lugar}`, { type: 'geojson', data: { type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [a.borde] } } }])
      ),
      claros: { type: 'geojson', data: coleccion(escena.areas.flatMap((a) => (a.claros ?? []).map((c) => ({ type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: [c] } })))) },
      senderos: { type: 'geojson', data: coleccion(escena.areas.flatMap((a) => (a.senderos ?? []).map((c) => ({ type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: c } })))) },
      ...Object.fromEntries(escena.figuras.map((f, i) => [`f-${i}`, { type: 'geojson', data: coleccion(f.bloques) }])),
      ...Object.fromEntries(modelos.map((x, i) => [`m-${x.lugar}`, { type: 'geojson', data: { type: 'Feature', properties: {}, geometry: toques[i] } }])),
      puntos: {
        type: 'geojson',
        data: coleccion(
          lugares.filter((l) => !l.referencia).map((l) => ({ type: 'Feature', properties: {}, geometry: { type: 'Point', coordinates: [l.lon, l.lat] } }))
        ),
      },
      tramo: {
        type: 'geojson',
        data: coleccion(
          e.tramo.flatMap((t) =>
            [['calle', t.calle], ['ferry', t.ferry]]
              .filter(([, c]) => c.length > 1)
              .map(([modo, coordinates]) => ({ type: 'Feature', properties: { modo }, geometry: { type: 'LineString', coordinates } }))
          )
        ),
      },
    },
    layers: [
      { id: 'fondo', type: 'background', paint: { 'background-color': p.fondo } },
      { id: 'verde', type: 'fill', source: mapa, 'source-layer': 'landcover', filter: ['in', ['get', 'class'], ['literal', ['grass', 'wood']]], paint: { 'fill-color': p.verde, 'fill-opacity': 0.7 } },
      ...escena.areas.map((a) => ({ id: `a-${a.lugar}`, type: 'fill', source: `a-${a.lugar}`, paint: { 'fill-color': p.parque } })),
      { id: 'claros', type: 'fill', source: 'claros', paint: { 'fill-color': p.claro } },
      { id: 'agua', type: 'fill', source: mapa, 'source-layer': 'water', filter: ['!=', ['get', 'brunnel'], 'tunnel'], paint: { 'fill-color': p.agua } },
      { id: 'senderos', type: 'line', source: 'senderos', minzoom: 12.5, layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': p.sendero, 'line-opacity': 0.8, 'line-width': ['interpolate', ['exponential', 1.6], ['zoom'], 12.5, 0.6, 18, 12] } },
      via('calles', ['minor', 'tertiary', 'secondary'], 12, p.calle, [0.4, 7], { 'line-opacity': 0.75 }),
      via('halo', [...grandes, 'secondary'], 9, p.halo, [4, 46], { 'line-blur': ['interpolate', ['exponential', 1.6], ['zoom'], 10, 3, 18, 34], 'line-opacity': p.haloOp }),
      via('avenidas', grandes, 9, p.avenida, [0.7, 9], { 'line-opacity': 0.9 }),
      // Los nombres de calles van bajo los edificios, como pintados en el suelo.
      { id: 'nombres', type: 'symbol', source: mapa, 'source-layer': 'transportation_name', minzoom: 14.8, filter: ['all', enSuelo], layout: { 'symbol-placement': 'line', 'text-field': ['get', 'name'], 'text-font': ['Noto Sans Regular'], 'text-size': 12 }, paint: { 'text-color': p.texto, 'text-halo-color': p.bordeTexto, 'text-halo-width': 1.4 } },
      { id: 'sombra', type: 'fill', source: 'bloques', 'source-layer': 'building', minzoom: 13.4, filter: ['all', dentro], paint: { 'fill-color': p.sombra, 'fill-opacity': p.sombraOp, 'fill-antialias': false, 'fill-translate-anchor': 'map', 'fill-translate': ['interpolate', ['exponential', 1.7], ['zoom'], 13, ['literal', [1.5 / FINO, -1 / FINO]], 17, ['literal', [16 / FINO, -10 / FINO]]] } },
      { id: 'brillo', type: 'circle', source: 'puntos', paint: { 'circle-color': p.brillo, 'circle-blur': 1, 'circle-opacity': p.brilloOp, 'circle-pitch-alignment': 'map', 'circle-pitch-scale': 'map', 'circle-radius': ['interpolate', ['exponential', 1.8], ['zoom'], 11, 16, 17, 230] } },
      // Los destacados van antes que el resto, para que se vean a través de los vecinos cuando estos se aclaran.
      ...conEdificio.map((l) => bloques(`b-${l.id}`, cerca(l), l.referencia ? p.referencia : p.lugar)),
      bloques(
        'edificios',
        ['!', ['any', ...conEdificio.map(cerca)]],
        ['interpolate', ['linear'], alto, 5, p.edificios[0], 40, p.edificios[1], 120, p.edificios[2], 280, p.edificios[3]],
        e.aclarar ? 0.3 : 1
      ),
      // La figura de bloques de un lugar se saca cuando llega su modelo, salvo que lo acompañe (los haces del memorial).
      ...escena.figuras.map((f, i) => ({
        id: `f-${i}`,
        layout: { visibility: !f.acompana && modelos.some((x) => x.lugar === f.lugar) ? 'none' : 'visible' },
        type: 'fill-extrusion',
        source: `f-${i}`,
        paint: {
          'fill-extrusion-color': ['get', e.modo],
          'fill-extrusion-vertical-gradient': f.opacidad === 1,
          'fill-extrusion-base': ['get', 'base'],
          'fill-extrusion-height': ['get', 'alto'],
          'fill-extrusion-opacity': f.opacidad,
        },
      })),
      // Invisible: sirve para que tocar el modelo abra su ficha.
      ...modelos.map((x) => ({ id: `m-${x.lugar}`, type: 'fill-extrusion', source: `m-${x.lugar}`, minzoom: CERCA, paint: { 'fill-extrusion-height': x.toque?.alto ?? x.alto, 'fill-extrusion-opacity': 0 } })),
      { id: 'tramo-borde', type: 'line', source: 'tramo', filter: ['==', ['get', 'modo'], 'calle'], layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': p.bordeTexto, 'line-width': 8, 'line-opacity': 0.85 } },
      { id: 'tramo', type: 'line', source: 'tramo', filter: ['==', ['get', 'modo'], 'calle'], layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': p.linea, 'line-width': 4 } },
      { id: 'ferry', type: 'line', source: 'tramo', filter: ['==', ['get', 'modo'], 'ferry'], layout: { 'line-cap': 'round' }, paint: { 'line-color': p.linea, 'line-width': 3.5, 'line-dasharray': [0.4, 2] } },
      { id: 'zonas', type: 'symbol', source: mapa, 'source-layer': 'place', maxzoom: 12.8, filter: ['in', ['get', 'class'], ['literal', ['suburb', 'borough']]], layout: { 'text-field': ['coalesce', ['get', 'name:es'], ['get', 'name']], 'text-font': ['Noto Sans Regular'], 'text-size': 13, 'text-letter-spacing': 0.12, 'text-transform': 'uppercase' }, paint: { 'text-color': p.texto, 'text-opacity': 0.75, 'text-halo-color': p.bordeTexto, 'text-halo-width': 1.4 } },
    ],
  } as unknown as maplibregl.StyleSpecification;
}

export function crearCiudad(
  caja: HTMLElement,
  escena: Escena,
  lugares: LugarCiudad[],
  miniaturas: Record<string, string>,
  alTocar: (l: LugarCiudad) => void
) {
  maplibregl.setWorkerUrl(workerUrl);
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dur = (ms: number) => (quieto ? 0 : ms);
  // En celular (y con "reducir movimiento") el mapa parte directo en la vista de entrada, sin el vuelo desde arriba:
  // pide cerca de la mitad de piezas al servidor del mapa y la ciudad se ve antes. En computador se mantiene el vuelo.
  const directo = quieto || matchMedia('(max-width: 48rem)').matches;
  const e: Estado = { modo: 'noche', aclarar: false, tramo: [], listos: new Set() };
  const propios = lugares.filter((l) => !l.referencia);

  const limites = new maplibregl.LngLatBounds();
  propios.forEach((l) => limites.extend([l.lon, l.lat]));
  const [oeste, sur, este, norte] = escena.zona;
  const MARGEN = { top: 90, bottom: 135, left: 50, right: 50 };

  const m = new maplibregl.Map({
    container: caja,
    style: estilo(escena, lugares, e),
    ...(directo
      ? { center: escena.entrada.centro, zoom: escena.entrada.zoom, pitch: 66 }
      : { bounds: limites, fitBoundsOptions: { padding: MARGEN } }),
    bearing: escena.rumbo,
    minZoom: 9.5,
    maxZoom: 18,
    maxPitch: 78,
    maxBounds: [[oeste - 0.35, sur - 0.25], [este + 0.35, norte + 0.25]],
    pixelRatio: Math.min(window.devicePixelRatio || 1, 2),
    canvasContextAttributes: { antialias: true },
    attributionControl: { compact: true },
    // En el celular, un dedo baja por la página y dos mueven el mapa.
    cooperativeGestures: true,
    locale: {
      'CooperativeGesturesHandler.WindowsHelpText': 'Usa Ctrl + rueda para acercar el mapa',
      'CooperativeGesturesHandler.MacHelpText': 'Usa ⌘ + rueda para acercar el mapa',
      'CooperativeGesturesHandler.MobileHelpText': 'Usa dos dedos para mover el mapa',
      'FullscreenControl.Enter': 'Pantalla completa',
      'FullscreenControl.Exit': 'Salir de pantalla completa',
      'NavigationControl.ZoomIn': 'Acercar',
      'NavigationControl.ZoomOut': 'Alejar',
      'NavigationControl.ResetBearing': 'Arrastra para girar; toca para volver al norte',
    },
  });
  m.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');
  // Pantalla completa con la ficha incluida, por eso es el marco y no solo el mapa.
  m.addControl(new maplibregl.FullscreenControl({ container: caja.parentElement! }), 'top-right');

  // El mapa viene en cuadros de casi 2 km: los que no tocan el recorte ni se cargan. Se prueban 100 puntos de cada uno.
  const enRecorte = ({ x, y }: { x: number; y: number }) => {
    const r = escena.recorte;
    if (!r) return true;
    return Array.from({ length: 100 }, (_, i) => {
      const lon = ((x + ((i % 10) + 0.5) / 10) / 2 ** 14) * 360 - 180;
      const lat = (Math.atan(Math.sinh(Math.PI * (1 - (2 * (y + (Math.floor(i / 10) + 0.5) / 10)) / 2 ** 14))) * 180) / Math.PI;
      return r.reduce((d, [a, b], j) => {
        const [c, f] = r[(j + 1) % r.length];
        return b > lat !== f > lat && lon < a + ((c - a) * (lat - b)) / (f - b) ? !d : d;
      }, false);
    }).some(Boolean);
  };

  m.on('style.load', () => {
    ponerModelos().catch((error) => console.error('No se pudo cargar un modelo 3D', error));
    const f = m.getSource('bloques');
    if (!f) return;
    const enZona = f.hasTile!.bind(f);
    Object.assign(f, {
      tileSize: 512 / FINO,
      hasTile: (t: Parameters<typeof enZona>[0]) => enZona(t) && enRecorte(t.canonical),
      // Con el mapa inclinado: detalle completo hasta 3,6 veces la distancia al centro; más allá lo tapa la bruma.
      calculateTileZoom: (_zoom: number, plano: number, alto: number, centro: number) => (Math.hypot(plano, alto) < centro * 3.6 ? 14 : 0),
    });
  });

  // Los modelos se bajan cuando el mapa ya está andando, todos a la vez, y reemplazan a sus bloques en un solo paso:
  // cada cambio obliga a recalcular los edificios. Si uno falla, los demás aparecen igual y ese queda con sus bloques.
  const capa = (x: Modelo) => `modelo-${x.lugar}`;
  // El mapa avisa más de una vez que su estilo está listo: se bajan y arman solo la primera.
  // Primero el mapa: los modelos esperan a que termine de dibujarse, para no competir con él por la conexión. El tope es por
  // si algo queda pegado; en computador es corto, porque el vuelo de entrada no deja al mapa quieto hasta que termina.
  const mapaDibujado = new Promise<void>((listo) => {
    m.once('idle', () => listo());
    setTimeout(listo, directo ? 8000 : 2500);
  });
  const bajarModelos = async () => {
    await mapaDibujado;
    const { capaModelo } = await import('./modelos3d');
    const llegadas = await Promise.allSettled(escena.modelos!.map((x) => capaModelo(x, capa(x), CERCA + 0.2, () => e.modo)));
    return llegadas.flatMap((r, i) => {
      if (r.status === 'fulfilled') return [{ x: escena.modelos![i], capa: r.value }];
      console.error('No se pudo cargar un modelo 3D', r.reason);
      return [];
    });
  };
  let bajados: ReturnType<typeof bajarModelos> | undefined;
  const ponerModelos = async () => {
    if (!escena.modelos?.length) return;
    const nuevos = (await (bajados ??= bajarModelos())).filter(({ x, capa }) => {
      // Antes que los edificios, para que se vea a través de los vecinos cuando estos se aclaran.
      if (!m.getLayer(capa.id)) m.addLayer(capa, 'edificios');
      return !e.listos.has(x) && e.listos.add(x);
    });
    if (nuevos.length) pintar();
  };

  // Bruma: un velo del color del cielo sobre lo lejano. Va sobre el dibujo y bajo los puntos.
  const bruma = document.createElement('div');
  bruma.className = 'bruma';
  m.getCanvas().after(bruma);

  // Puntos que flotan sobre los techos: se calcula cuánto sube en pantalla cada metro de altura.
  const marcas = lugares.map((l) => {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = l.referencia ? 'ref' : 'punto';
    if (l.referencia) el.textContent = l.nombre;
    else el.innerHTML = `<span class="punto__c"><img src="${miniaturas[l.id]}" alt="" width="46" height="46" /></span>`;
    el.setAttribute('aria-label', l.nombre);
    el.addEventListener('click', (ev) => {
      ev.stopPropagation();
      alTocar(l);
    });
    const marca = new maplibregl.Marker({ element: el, anchor: 'bottom' }).setLngLat([l.lon, l.lat]).addTo(m);
    return { l, el, marca };
  });
  const r = Math.PI / 180;
  const mercY = (lat: number) => 0.5 - Math.log(Math.tan(Math.PI / 4 + (lat * r) / 2)) / (2 * Math.PI);
  const acomodar = () => {
    const c = m.getCenter();
    const mundo = 512 * 2 ** m.getZoom();
    const b = m.getBearing() * r;
    const pi = m.getPitch() * r;
    const d = (0.5 * m.getContainer().clientHeight) / Math.tan((m.getVerticalFieldOfView() * r) / 2);
    marcas.forEach(({ l, el, marca }) => {
      const dx = ((l.lon - c.lng) / 360) * mundo;
      const dy = (mercY(l.lat) - mercY(c.lat)) * mundo;
      const der = dx * Math.cos(b) + dy * Math.sin(b);
      const ade = dx * Math.sin(b) - dy * Math.cos(b);
      const z = (l.alto * mundo) / (40075016.7 * Math.cos(c.lat * r));
      // Qué tan lejos queda de la cámara. Si es casi cero o negativo, el lugar quedó detrás de quien
      // mira: se esconde, porque si no aparece reflejado en medio del mapa.
      const fondo = (h: number) => d + ade * Math.sin(pi) - h * Math.cos(pi);
      const detras = Math.min(fondo(0), fondo(z)) < d * 0.12;
      el.style.display = detras ? 'none' : '';
      if (detras) return;
      const ver = (h: number) => {
        const k = d / fondo(h);
        return [der * k, -(ade * Math.cos(pi) + h * Math.sin(pi)) * k];
      };
      const [x0, y0] = ver(0);
      const [x1, y1] = ver(z);
      marca.setOffset([x1 - x0, y1 - y0]);
    });
    bruma.style.opacity = String(Math.min(1, Math.max(0, (m.getPitch() - 30) / 30)));
    caja.classList.toggle('cerca', m.getZoom() > CERCA + 0.5);
    caja.classList.toggle('lejos', m.getZoom() < 12); // Con muchas paradas, de lejos los puntos se tapan: van más chicos.
  };
  m.on('move', acomodar);
  m.on('resize', acomodar);
  acomodar();

  const pintar = () => m.setStyle(estilo(escena, lugares, e), { diff: true });
  const activar = (...ids: string[]) => marcas.forEach(({ l, el }) => el.classList.toggle('activo', ids.includes(l.id)));

  // Tocar el edificio mismo también abre su ficha.
  const capas = new Map<string, LugarCiudad>();
  lugares.forEach((l) => {
    if (l.edificio) capas.set(`b-${l.id}`, l);
  });
  escena.areas.forEach((a) => capas.set(`a-${a.lugar}`, lugares.find((l) => l.id === a.lugar)!));
  escena.modelos?.forEach((x) => capas.set(`m-${x.lugar}`, lugares.find((l) => l.id === x.lugar)!));
  escena.figuras.forEach((f, i) => capas.set(`f-${i}`, lugares.find((l) => l.id === f.lugar)!));
  const enPunto = (punto: maplibregl.PointLike) => {
    const f = m.queryRenderedFeatures(punto, { layers: [...capas.keys()].filter((c) => m.getLayer(c)) })[0];
    return f && capas.get(f.layer.id);
  };
  m.on('click', (ev) => {
    const l = enPunto(ev.point);
    if (l) alTocar(l);
  });
  m.on('mousemove', (ev) => {
    m.getCanvas().style.cursor = enPunto(ev.point) ? 'pointer' : '';
  });

  return {
    mapa: m,
    /** Entrada: de la ciudad completa desde arriba, a la vista elegida para esa ciudad. En celular ya partió ahí. */
    entrada() {
      if (directo) return;
      m.flyTo({ center: escena.entrada.centro, zoom: escena.entrada.zoom, pitch: 66, bearing: escena.rumbo, duration: dur(4500), curve: 1.2 });
    },
    /** `tapado` y `lado`: píxeles de abajo y de la izquierda que cubre la ficha; el lugar se centra en lo que queda libre. */
    ir(l: LugarCiudad, tapado = 0, lado = 0, tramo?: Tramo | Tramo[], ms = 2400) {
      activar(l.id);
      e.tramo = tramo ? [tramo].flat() : [];
      if (l.hora) e.modo = l.hora;
      e.aclarar = (Boolean(l.edificio) && !l.referencia) || Boolean(escena.modelos?.some((x) => x.planta && x.lugar === l.id));
      pintar();
      if (l.paseo) {
        // Un paseo en barco se mira completo, no solo el muelle.
        const zona = new maplibregl.LngLatBounds();
        l.paseo.forEach((c) => zona.extend(c as [number, number]));
        m.fitBounds(zona, { padding: { top: 56, bottom: tapado + 28, left: lado + 32, right: 32 }, pitch: 20, bearing: escena.rumbo, duration: dur(ms) });
        return;
      }
      const alto = m.getContainer().clientHeight;
      const libre = alto - tapado;
      // Con poco espacio libre se mira de un poco más lejos, para que el lugar quepa.
      const zoom = l.zoom + Math.max(-1, Math.min(0, Math.log2(libre / 330)));
      const pie = libre * (l.alto > 90 ? 0.86 : 0.68);
      m.flyTo({ center: [l.lon, l.lat], zoom, pitch: 58, bearing: l.mira ?? escena.rumbo, offset: [Math.round(lado / 2), Math.round(pie - alto / 2)], duration: dur(ms) });
    },
    soltar() {
      activar();
      e.aclarar = false;
      pintar();
    },
    todos(tramos: Tramo[] = []) {
      activar();
      e.tramo = tramos;
      e.aclarar = false;
      pintar();
      m.fitBounds(limites, { padding: MARGEN, pitch: 35, bearing: escena.rumbo, duration: dur(2000) });
    },
    /** Varios lugares a la vez, con sus tramos: la portada de un día del recorrido. */
    varios(ls: LugarCiudad[], tramos: Tramo[], tapado = 0, lado = 0, hora?: Modo) {
      activar(...ls.map((l) => l.id));
      e.tramo = tramos;
      e.aclarar = false;
      if (hora) e.modo = hora;
      pintar();
      const zona = new maplibregl.LngLatBounds();
      ls.forEach((l) => zona.extend([l.lon, l.lat]));
      tramos.forEach((t) => [...t.calle, ...t.ferry].forEach((c) => zona.extend(c as [number, number])));
      // Casi desde arriba, como un plano: así caben todas las paradas, y el contraste con la vista en 3D de cada lugar se nota.
      m.fitBounds(zona, { padding: { top: 76, bottom: tapado + 36, left: lado + 44, right: 44 }, pitch: 20, bearing: escena.rumbo, maxZoom: 15, duration: dur(2000) });
    },
    entre(a: LugarCiudad, b: LugarCiudad, t: Tramo) {
      activar(a.id, b.id);
      e.tramo = [t];
      e.aclarar = false;
      pintar();
      const zona = new maplibregl.LngLatBounds();
      [...t.calle, ...t.ferry, [a.lon, a.lat], [b.lon, b.lat]].forEach((c) => zona.extend(c as [number, number]));
      m.fitBounds(zona, { padding: { ...MARGEN, top: 110 }, pitch: 40, bearing: escena.rumbo, maxZoom: 15.5, duration: dur(1800) });
    },
    modo(modo: Modo) {
      e.modo = modo;
      pintar();
    },
  };
}
