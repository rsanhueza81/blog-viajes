// Mapa 3D de una gran ciudad (prototipo): edificios como bloques, de noche o de día,
// con los lugares visitados destacados y unos pocos edificios de referencia.
// Fondo en línea: OpenFreeMap, con datos de OpenStreetMap. Gratis y sin clave.
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';

export type LugarCiudad = {
  id: string;
  nombre: string;
  tipo: string;
  frase: string;
  lat: number;
  lon: number;
  zoom: number;
  // Metros sobre el suelo a los que flota el punto, para que quede sobre el techo.
  alto: number;
  // Edificio de referencia: ayuda a ubicarse, pero no es parte del recorrido.
  referencia?: boolean;
  // Se llega en ferry: [lon, lat] del embarcadero, donde termina el tramo a pie.
  embarque?: [number, number];
  // Está dentro de otro lugar: no se ofrecen uno al otro como "lo más cerca".
  dentroDe?: string;
  // Puntos dentro del edificio: los bloques que quedan a menos de `radio` metros se destacan.
  edificio?: { puntos: [number, number][]; radio: number };
  // Capas propias que también abren la ficha al tocarlas.
  capas?: string[];
};

export type Modo = 'noche' | 'dia';

const PALETA = {
  noche: {
    fondo: '#18222c', verde: '#1f3a30', parque: '#24493a', agua: '#0c141c',
    calle: '#8a6a3c', avenida: '#f0b560', halo: '#e08a2e', haloOp: 0.35,
    edificios: ['#26333f', '#364655', '#76808a', '#d3c9b8'],
    lugar: '#f5b04a', referencia: '#b7c9d8', sombra: '#060b10', sombraOp: 0.55,
    piedra: '#75808a', cobre: '#68b8a0', llama: '#ffc94d', haz: '#a9d4ff', hazOp: 1,
    linea: '#fff1cf', texto: '#e8dcc6', bordeTexto: '#18222c', brillo: '#f0a640', brilloOp: 0.55,
    luz: { color: '#f3f1ff', intensity: 0.45 }, cielo: '#1d2b3a', horizonte: '#5b5148',
  },
  dia: {
    fondo: '#d5ccbd', verde: '#a9b98a', parque: '#84a26c', agua: '#7ba4b8',
    calle: '#eee7da', avenida: '#fbf6ec', halo: '#ffffff', haloOp: 0,
    edificios: ['#e2d8c7', '#ece4d6', '#f5f0e6', '#ffffff'],
    lugar: '#cf4a1f', referencia: '#7f9bb0', sombra: '#5d5140', sombraOp: 0.3,
    piedra: '#d9c8aa', cobre: '#5f9a86', llama: '#e2a33a', haz: '#2f6fae', hazOp: 1,
    linea: '#231f1a', texto: '#4a4237', bordeTexto: '#f5f0e6', brillo: '#cf4a1f', brilloOp: 0.18,
    luz: { color: '#fff3df', intensity: 0.5 }, cielo: '#a9c6d6', horizonte: '#efe6d6',
  },
} as const;

// Desde qué acercamiento se ven los edificios.
const CERCA = 12.3;
// Los edificios se piden dos niveles más finos que el resto del mapa (512 / 4 = 128 px por tesela),
// para que lo lejano también tenga volumen y no solo lo que está en primer plano.
const FINO = 4;
// Manhattan y sus orillas: tope para no bajar edificios que casi no se ven.
const ZONA = [-74.06, 40.68, -73.915, 40.825];
const RUMBO = 29; // Las avenidas de Manhattan quedan verticales
const M_LAT = 111320;

/** Polígono regular de `lados` lados y `r` metros de radio, corrido `dx`, `dy` metros. */
function figura([lon, lat]: [number, number], r: number, lados: number, giro = 0, dx = 0, dy = 0) {
  const mLon = M_LAT * Math.cos((lat * Math.PI) / 180);
  return [
    Array.from({ length: lados + 1 }, (_, i) => {
      const a = giro + ((i % lados) * 2 * Math.PI) / lados;
      return [lon + (dx + r * Math.cos(a)) / mLon, lat + (dy + r * Math.sin(a)) / M_LAT];
    }),
  ];
}
const bloque = (coordinates: number[][][], base: number, alto: number, props: Record<string, unknown>) => ({
  type: 'Feature' as const,
  properties: { base, alto, ...props },
  geometry: { type: 'Polygon' as const, coordinates },
});
const coleccion = (features: unknown[]) => ({ type: 'FeatureCollection' as const, features });

// La Estatua, hecha a mano con bloques. Alturas reales aproximadas: 47 m de base y 46 m de estatua.
const L: [number, number] = [-74.0445, 40.68925];
const Q = Math.PI / 4;
const tunica = [6.6, 6, 5.5, 5.1, 4.8, 4.6, 4.1].map((r, i) => bloque(figura(L, r, 14), 47 + i * 4, 51 + i * 4, { c: 'cobre' }));
const brazo = Array.from({ length: 5 }, (_, i) =>
  bloque(figura(L, 1.25, 8, 0, 3.9 + i * 0.45, 0.8), 71 + i * 3.5, 74.8 + i * 3.5, { c: 'cobre' })
);
const corona = Array.from({ length: 7 }, (_, i) => {
  const a = (i / 6) * Math.PI;
  return bloque(figura(L, 0.7, 4, 0, Math.cos(a) * 3, Math.sin(a) * 1 - 0.5), 82, 86.5, { c: 'cobre' });
});
const figuras = coleccion([
  bloque(figura(L, 45, 11), 0, 8, { c: 'piedra' }),
  bloque(figura(L, 24, 4, Q), 8, 16, { c: 'piedra' }),
  bloque(figura(L, 15, 4, Q), 16, 40, { c: 'piedra' }),
  bloque(figura(L, 17, 4, Q), 40, 43, { c: 'piedra' }),
  bloque(figura(L, 12, 4, Q), 43, 47, { c: 'piedra' }),
  ...tunica,
  bloque(figura(L, 2.2, 12), 75, 82, { c: 'cobre' }),
  bloque(figura(L, 2.9, 14), 81, 82.4, { c: 'cobre' }),
  ...corona,
  ...brazo,
  bloque(figura(L, 2.3, 10, 0, 5.8, 0.8), 88, 89.2, { c: 'cobre' }),
  bloque(figura(L, 1.6, 10, 0, 5.8, 0.8), 89.2, 93, { c: 'llama' }),
]);

// Dos haces de luz, uno por torre, que se apagan hacia arriba. Es un símbolo: posición aproximada.
const TRAMOS_HAZ = [0.62, 0.52, 0.42, 0.32, 0.23, 0.15, 0.09, 0.04];
const haces = coleccion(
  TRAMOS_HAZ.flatMap((_, i) => [
    bloque(figura([-74.0132, 40.71205], 17, 4, 0.6), i * 110, (i + 1) * 110, { i }),
    bloque(figura([-74.0131, 40.711], 17, 4, 0.6), i * 110, (i + 1) * 110, { i }),
  ])
);
const parque = {
  type: 'Feature' as const,
  properties: {},
  geometry: {
    type: 'Polygon' as const,
    coordinates: [[[-73.9816, 40.7682], [-73.973, 40.7645], [-73.9494, 40.7969], [-73.9581, 40.8005], [-73.9816, 40.7682]]],
  },
};

/** Trazado de un tramo: por las calles y, si corresponde, en ferry. */
export type Tramo = { calle: number[][]; ferry: number[][] };

type Estado = { modo: Modo; volumen: boolean; aclarar: boolean; tramo: Tramo[] };

function estilo(lugares: LugarCiudad[], e: Estado) {
  const p = PALETA[e.modo];
  const mapa = 'openmaptiles';
  const conEdificio = lugares.filter((l) => l.edificio);
  // Un bloque pertenece a un lugar si está pegado a alguno de sus puntos.
  const cerca = (l: LugarCiudad) => ['<', ['distance', { type: 'MultiPoint', coordinates: l.edificio!.puntos }], l.edificio!.radio];
  const visible = ['!=', ['coalesce', ['get', 'hide_3d'], false], true];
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
    filter: ['all', visible, filtro],
    paint: {
      'fill-extrusion-color': color,
      'fill-extrusion-base': e.volumen ? piso : 0,
      'fill-extrusion-height': e.volumen ? alto : 0.5,
      'fill-extrusion-opacity': aparecer(opacidad),
    },
  });
  const via = (id: string, clases: string[], minzoom: number, color: string, ancho: [number, number], extra = {}) => ({
    id,
    type: 'line',
    source: mapa,
    'source-layer': 'transportation',
    minzoom,
    filter: ['all', ['!=', ['get', 'brunnel'], 'tunnel'], ['in', ['get', 'class'], ['literal', clases]]],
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
      bloques: { type: 'vector', url: 'https://tiles.openfreemap.org/planet', minzoom: 14, maxzoom: 14, bounds: ZONA },
      parque: { type: 'geojson', data: parque },
      figuras: { type: 'geojson', data: figuras },
      haces: { type: 'geojson', data: haces },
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
      { id: 'parque', type: 'fill', source: 'parque', paint: { 'fill-color': p.parque } },
      { id: 'agua', type: 'fill', source: mapa, 'source-layer': 'water', filter: ['!=', ['get', 'brunnel'], 'tunnel'], paint: { 'fill-color': p.agua } },
      via('calles', ['minor', 'tertiary', 'secondary'], 12, p.calle, [0.4, 7], { 'line-opacity': 0.75 }),
      via('halo', [...grandes, 'secondary'], 9, p.halo, [4, 46], { 'line-blur': ['interpolate', ['exponential', 1.6], ['zoom'], 10, 3, 18, 34], 'line-opacity': p.haloOp }),
      via('avenidas', grandes, 9, p.avenida, [0.7, 9], { 'line-opacity': 0.9 }),
      // Los nombres de calles van bajo los edificios, como pintados en el suelo.
      { id: 'nombres', type: 'symbol', source: mapa, 'source-layer': 'transportation_name', minzoom: 14.8, layout: { 'symbol-placement': 'line', 'text-field': ['get', 'name'], 'text-font': ['Noto Sans Regular'], 'text-size': 12 }, paint: { 'text-color': p.texto, 'text-halo-color': p.bordeTexto, 'text-halo-width': 1.4 } },
      { id: 'sombra', type: 'fill', source: 'bloques', 'source-layer': 'building', minzoom: 13.4, paint: { 'fill-color': p.sombra, 'fill-opacity': e.volumen ? p.sombraOp : 0, 'fill-antialias': false, 'fill-translate-anchor': 'map', 'fill-translate': ['interpolate', ['exponential', 1.7], ['zoom'], 13, ['literal', [1.5 / FINO, -1 / FINO]], 17, ['literal', [16 / FINO, -10 / FINO]]] } },
      { id: 'brillo', type: 'circle', source: 'puntos', paint: { 'circle-color': p.brillo, 'circle-blur': 1, 'circle-opacity': p.brilloOp, 'circle-pitch-alignment': 'map', 'circle-pitch-scale': 'map', 'circle-radius': ['interpolate', ['exponential', 1.8], ['zoom'], 11, 16, 17, 230] } },
      // Los destacados van antes que el resto, para que se vean a través de los vecinos cuando estos se aclaran.
      ...conEdificio.map((l) => bloques(`b-${l.id}`, cerca(l), l.referencia ? p.referencia : p.lugar)),
      bloques(
        'edificios',
        ['!', ['any', ...conEdificio.map(cerca)]],
        ['interpolate', ['linear'], alto, 5, p.edificios[0], 40, p.edificios[1], 120, p.edificios[2], 280, p.edificios[3]],
        e.aclarar ? 0.3 : 1
      ),
      {
        id: 'figuras',
        type: 'fill-extrusion',
        source: 'figuras',
        paint: {
          'fill-extrusion-color': ['match', ['get', 'c'], 'cobre', p.cobre, 'llama', p.llama, p.piedra],
          'fill-extrusion-base': e.volumen ? ['get', 'base'] : 0,
          'fill-extrusion-height': e.volumen ? ['get', 'alto'] : 0.5,
        },
      },
      ...TRAMOS_HAZ.map((op, i) => ({
        id: `haz-${i}`,
        type: 'fill-extrusion',
        source: 'haces',
        filter: ['==', ['get', 'i'], i],
        layout: { visibility: e.volumen || i === 0 ? 'visible' : 'none' },
        paint: {
          'fill-extrusion-color': p.haz,
          'fill-extrusion-vertical-gradient': false,
          'fill-extrusion-base': e.volumen ? ['get', 'base'] : 0,
          'fill-extrusion-height': e.volumen ? ['get', 'alto'] : 0.5,
          'fill-extrusion-opacity': op * p.hazOp,
        },
      })),
      { id: 'tramo-borde', type: 'line', source: 'tramo', filter: ['==', ['get', 'modo'], 'calle'], layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': p.bordeTexto, 'line-width': 8, 'line-opacity': 0.85 } },
      { id: 'tramo', type: 'line', source: 'tramo', filter: ['==', ['get', 'modo'], 'calle'], layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': p.linea, 'line-width': 4 } },
      { id: 'ferry', type: 'line', source: 'tramo', filter: ['==', ['get', 'modo'], 'ferry'], layout: { 'line-cap': 'round' }, paint: { 'line-color': p.linea, 'line-width': 3.5, 'line-dasharray': [0.4, 2] } },
      { id: 'zonas', type: 'symbol', source: mapa, 'source-layer': 'place', maxzoom: 12.8, filter: ['in', ['get', 'class'], ['literal', ['suburb', 'borough']]], layout: { 'text-field': ['coalesce', ['get', 'name:es'], ['get', 'name']], 'text-font': ['Noto Sans Regular'], 'text-size': 13, 'text-letter-spacing': 0.12, 'text-transform': 'uppercase' }, paint: { 'text-color': p.texto, 'text-opacity': 0.75, 'text-halo-color': p.bordeTexto, 'text-halo-width': 1.4 } },
    ],
  } as unknown as maplibregl.StyleSpecification;
}

export function crearCiudad(
  caja: HTMLElement,
  lugares: LugarCiudad[],
  miniaturas: Record<string, string>,
  alTocar: (l: LugarCiudad) => void
) {
  maplibregl.setWorkerUrl(workerUrl);
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dur = (ms: number) => (quieto ? 0 : ms);
  const e: Estado = { modo: 'noche', volumen: true, aclarar: false, tramo: [] };
  const propios = lugares.filter((l) => !l.referencia);

  const limites = new maplibregl.LngLatBounds();
  propios.forEach((l) => limites.extend([l.lon, l.lat]));
  const MARGEN = { top: 90, bottom: 135, left: 50, right: 50 };

  const m = new maplibregl.Map({
    container: caja,
    style: estilo(lugares, e),
    bounds: limites,
    fitBoundsOptions: { padding: MARGEN },
    bearing: RUMBO,
    minZoom: 9.5,
    maxZoom: 18,
    maxPitch: 78,
    maxBounds: [[-74.4, 40.45], [-73.6, 41.05]],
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

  m.on('style.load', () => {
    const f = m.getSource('bloques');
    if (!f) return;
    Object.assign(f, {
      tileSize: 512 / FINO,
      // Con el mapa inclinado: detalle completo hasta 3,6 veces la distancia al centro; más allá lo tapa la bruma.
      calculateTileZoom: (_zoom: number, plano: number, alto: number, centro: number) => (Math.hypot(plano, alto) < centro * 3.6 ? 14 : 0),
    });
  });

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
      const z = e.volumen ? (l.alto * mundo) / (40075016.7 * Math.cos(c.lat * r)) : 0;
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
  };
  m.on('move', acomodar);
  m.on('resize', acomodar);
  acomodar();

  const pintar = () => m.setStyle(estilo(lugares, e), { diff: true });
  const activar = (...ids: string[]) => marcas.forEach(({ l, el }) => el.classList.toggle('activo', ids.includes(l.id)));

  // Tocar el edificio mismo también abre su ficha.
  const capas = new Map<string, LugarCiudad>();
  lugares.forEach((l) => {
    if (l.edificio) capas.set(`b-${l.id}`, l);
    l.capas?.forEach((c) => capas.set(c, l));
  });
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
    /** Entrada: de la ciudad completa desde arriba, a Midtown con el parque al fondo. */
    entrada() {
      m.flyTo({ center: [-73.9805, 40.7565], zoom: 14.25, pitch: 66, bearing: RUMBO, duration: dur(4500), curve: 1.2 });
    },
    /** `tapado` y `lado`: píxeles de abajo y de la izquierda que cubre la ficha; el lugar se centra en lo que queda libre. */
    ir(l: LugarCiudad, tapado = 0, lado = 0, tramo?: Tramo) {
      activar(l.id);
      e.tramo = tramo ? [tramo] : [];
      e.aclarar = Boolean(l.edificio) && !l.referencia;
      pintar();
      const alto = m.getContainer().clientHeight;
      const libre = alto - tapado;
      // Con poco espacio libre se mira de un poco más lejos, para que el lugar quepa.
      const zoom = l.zoom + Math.max(-1, Math.min(0, Math.log2(libre / 330)));
      const pie = libre * (!e.volumen ? 0.55 : l.alto > 90 ? 0.86 : 0.68);
      m.flyTo({ center: [l.lon, l.lat], zoom, pitch: e.volumen ? 58 : 0, bearing: RUMBO, offset: [Math.round(lado / 2), Math.round(pie - alto / 2)], duration: dur(2400) });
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
      m.fitBounds(limites, { padding: MARGEN, pitch: e.volumen ? 35 : 0, bearing: RUMBO, duration: dur(2000) });
    },
    entre(a: LugarCiudad, b: LugarCiudad, t: Tramo) {
      activar(a.id, b.id);
      e.tramo = [t];
      e.aclarar = false;
      pintar();
      const zona = new maplibregl.LngLatBounds();
      [...t.calle, ...t.ferry, [a.lon, a.lat], [b.lon, b.lat]].forEach((c) => zona.extend(c as [number, number]));
      m.fitBounds(zona, { padding: { ...MARGEN, top: 110 }, pitch: e.volumen ? 40 : 0, bearing: RUMBO, maxZoom: 15.5, duration: dur(1800) });
    },
    volumen(si: boolean) {
      e.volumen = si;
      pintar();
      m.easeTo({ pitch: si ? 60 : 0, duration: dur(900) });
    },
    modo(modo: Modo) {
      e.modo = modo;
      pintar();
    },
  };
}
