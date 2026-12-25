// Mapa 3D de una gran ciudad (prototipo): edificios como bloques y los lugares visitados destacados.
// Fondo en línea: OpenFreeMap, con datos de OpenStreetMap. Gratis y sin clave.
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';

export type LugarCiudad = {
  n: number;
  nombre: string;
  tipo: string;
  lat: number;
  lon: number;
  zoom: number;
  // Se llega cruzando en ferry: no tiene sentido dar un tiempo a pie.
  isla?: boolean;
  // Puntos dentro del edificio: los bloques que quedan a menos de `radio` metros se destacan.
  edificio?: { puntos: [number, number][]; radio: number };
};

const FONDO = '#cabfad';
const EDIFICIOS = '#efe7da';
const DESTACADO = '#a8431f';
const RUMBO = 29; // Las avenidas de Manhattan quedan verticales

const M_LAT = 111320;
/** Polígono regular de `lados` lados y `r` metros de radio, alrededor de un punto. */
function figura(lon: number, lat: number, r: number, lados: number, giro = 0) {
  const mLon = M_LAT * Math.cos((lat * Math.PI) / 180);
  const p = Array.from({ length: lados + 1 }, (_, i) => {
    const a = giro + ((i % lados) * 2 * Math.PI) / lados;
    return [lon + (r * Math.cos(a)) / mLon, lat + (r * Math.sin(a)) / M_LAT];
  });
  return [p];
}
const bloque = (coordinates: number[][][], base: number, alto: number, color: string) => ({
  type: 'Feature' as const,
  properties: { base, alto, color },
  geometry: { type: 'Polygon' as const, coordinates },
});

// Figuras simples hechas a mano para lo que no funciona como bloque.
const LIBERTAD: [number, number] = [-74.0445, 40.68925];
const figuras = {
  type: 'FeatureCollection' as const,
  features: [
    bloque(figura(...LIBERTAD, 38, 11), 0, 10, '#cdbb9d'),
    bloque(figura(...LIBERTAD, 17, 4, Math.PI / 4), 10, 27, '#d9c8aa'),
    bloque(figura(...LIBERTAD, 12, 4, Math.PI / 4), 27, 47, '#d9c8aa'),
    bloque(figura(...LIBERTAD, 8, 12), 47, 66, '#5f9a86'),
    bloque(figura(...LIBERTAD, 6, 12), 66, 76, '#5f9a86'),
    bloque(figura(...LIBERTAD, 3.2, 12), 76, 83, '#5f9a86'),
    bloque(figura(LIBERTAD[0] - 0.00006, LIBERTAD[1], 1.8, 8), 70, 90, '#5f9a86'),
    bloque(figura(LIBERTAD[0] - 0.00006, LIBERTAD[1], 2.8, 8), 90, 94, '#e2a33a'),
  ],
};
// Dos haces de luz, uno por cada torre. Es un símbolo: la posición es aproximada.
const haces = {
  type: 'FeatureCollection' as const,
  features: [
    bloque(figura(-74.0132, 40.71205, 20, 4, 0.6), 0, 420, '#4f7fa8'),
    bloque(figura(-74.0131, 40.711, 20, 4, 0.6), 0, 420, '#4f7fa8'),
  ],
};
const parque = {
  type: 'Feature' as const,
  properties: {},
  geometry: {
    type: 'Polygon' as const,
    coordinates: [[[-73.9816, 40.7682], [-73.973, 40.7645], [-73.9494, 40.7969], [-73.9581, 40.8005], [-73.9816, 40.7682]]],
  },
};

/** Distancia en línea recta, en metros. */
export function metros(a: LugarCiudad, b: LugarCiudad) {
  const r = Math.PI / 180;
  const h =
    Math.sin(((b.lat - a.lat) * r) / 2) ** 2 +
    Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(((b.lon - a.lon) * r) / 2) ** 2;
  return 2 * 6371000 * Math.asin(Math.sqrt(h));
}

export function crearCiudad(caja: HTMLElement, lugares: LugarCiudad[], alElegir: (l: LugarCiudad) => void) {
  maplibregl.setWorkerUrl(workerUrl);
  const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Un bloque es "destacado" si está pegado a los puntos de alguno de los lugares.
  const cerca = [
    'any',
    ...lugares
      .filter((l) => l.edificio)
      .map((l) => ['<', ['distance', { type: 'MultiPoint', coordinates: l.edificio!.puntos }], l.edificio!.radio]),
  ];
  const visible = ['!=', ['coalesce', ['get', 'hide_3d'], false], true];
  const extrusion = (color: unknown, opacidad: number) => ({
    'fill-extrusion-color': color,
    'fill-extrusion-base': ['coalesce', ['get', 'render_min_height'], 0],
    'fill-extrusion-height': ['coalesce', ['get', 'render_height'], 8],
    'fill-extrusion-opacity': opacidad,
  });
  const propia = (id: string, opacidad: number) => ({
    id,
    type: 'fill-extrusion',
    source: id,
    paint: {
      'fill-extrusion-color': ['get', 'color'],
      'fill-extrusion-base': ['get', 'base'],
      'fill-extrusion-height': ['get', 'alto'],
      'fill-extrusion-opacity': opacidad,
    },
  });
  const mapa = 'openmaptiles';
  const estilo = {
    version: 8,
    glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    light: { anchor: 'viewport', color: '#fff6e8', intensity: 0.4, position: [1.2, 210, 40] },
    sources: {
      [mapa]: {
        type: 'vector',
        url: 'https://tiles.openfreemap.org/planet',
        attribution:
          '<a href="https://openfreemap.org">OpenFreeMap</a> &copy; <a href="https://openmaptiles.org">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      },
      parque: { type: 'geojson', data: parque },
      figuras: { type: 'geojson', data: figuras },
      haces: { type: 'geojson', data: haces },
      tramo: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } },
    },
    layers: [
      { id: 'fondo', type: 'background', paint: { 'background-color': FONDO } },
      { id: 'verde', type: 'fill', source: mapa, 'source-layer': 'landcover', filter: ['in', ['get', 'class'], ['literal', ['grass', 'wood']]], paint: { 'fill-color': '#b3bb93', 'fill-opacity': 0.6 } },
      { id: 'parque', type: 'fill', source: 'parque', paint: { 'fill-color': '#9aa97c' } },
      { id: 'agua', type: 'fill', source: mapa, 'source-layer': 'water', filter: ['!=', ['get', 'brunnel'], 'tunnel'], paint: { 'fill-color': '#93abb8' } },
      { id: 'calles', type: 'line', source: mapa, 'source-layer': 'transportation', minzoom: 12, filter: ['all', ['!=', ['get', 'brunnel'], 'tunnel'], ['in', ['get', 'class'], ['literal', ['minor', 'tertiary', 'secondary']]]], paint: { 'line-color': '#dcd2c2', 'line-width': ['interpolate', ['exponential', 1.6], ['zoom'], 12, 0.5, 18, 12] } },
      { id: 'avenidas', type: 'line', source: mapa, 'source-layer': 'transportation', filter: ['all', ['!=', ['get', 'brunnel'], 'tunnel'], ['in', ['get', 'class'], ['literal', ['primary', 'trunk', 'motorway']]]], paint: { 'line-color': '#e6ddcf', 'line-width': ['interpolate', ['exponential', 1.6], ['zoom'], 9, 0.6, 18, 18] } },
      // Los destacados van antes que el resto, para que se vean a través de los vecinos cuando estos se aclaran.
      { id: 'destacados', type: 'fill-extrusion', source: mapa, 'source-layer': 'building', minzoom: 13, filter: ['all', visible, cerca], paint: extrusion(DESTACADO, 1) },
      { id: 'edificios', type: 'fill-extrusion', source: mapa, 'source-layer': 'building', minzoom: 13, filter: ['all', visible, ['!', cerca]], paint: extrusion(EDIFICIOS, 0.92) },
      propia('figuras', 1),
      propia('haces', 0.45),
      { id: 'tramo', type: 'line', source: 'tramo', layout: { 'line-cap': 'round' }, paint: { 'line-color': '#231f1a', 'line-width': 3, 'line-dasharray': [1, 2] } },
      { id: 'nombres', type: 'symbol', source: mapa, 'source-layer': 'transportation_name', minzoom: 15, layout: { 'symbol-placement': 'line', 'text-field': ['get', 'name'], 'text-font': ['Noto Sans Regular'], 'text-size': 12 }, paint: { 'text-color': '#4a4237', 'text-halo-color': '#efe7da', 'text-halo-width': 1.4 } },
    ],
  };

  const limites = new maplibregl.LngLatBounds();
  lugares.forEach((l) => limites.extend([l.lon, l.lat]));

  let volumen = true;
  const inclinacion = () => (volumen ? 60 : 0);

  const m = new maplibregl.Map({
    container: caja,
    style: estilo as unknown as maplibregl.StyleSpecification,
    center: [-73.9765, 40.7625],
    zoom: 14.1,
    pitch: 60,
    bearing: RUMBO,
    minZoom: 9.5,
    maxZoom: 18,
    maxPitch: 70,
    maxBounds: [[-74.35, 40.5], [-73.65, 41]],
    attributionControl: { compact: true },
    // En el celular, un dedo baja por la página y dos mueven el mapa.
    cooperativeGestures: true,
    locale: {
      'CooperativeGesturesHandler.WindowsHelpText': 'Usa Ctrl + rueda para acercar el mapa',
      'CooperativeGesturesHandler.MacHelpText': 'Usa ⌘ + rueda para acercar el mapa',
      'CooperativeGesturesHandler.MobileHelpText': 'Usa dos dedos para mover el mapa',
      'NavigationControl.ZoomIn': 'Acercar',
      'NavigationControl.ZoomOut': 'Alejar',
      'NavigationControl.ResetBearing': 'Arrastra para girar; toca para volver al norte',
    },
  });
  m.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');

  const marcas = new Map<number, HTMLElement>();
  lugares.forEach((l) => {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = l.isla ? 'punto punto--figura' : 'punto';
    el.innerHTML = `<span class="punto__n">${l.n}</span>`;
    el.setAttribute('aria-label', l.nombre);
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      alElegir(l);
    });
    new maplibregl.Marker({ element: el, anchor: 'bottom' }).setLngLat([l.lon, l.lat]).addTo(m);
    marcas.set(l.n, el);
  });

  const dur = (ms: number) => (quieto ? 0 : ms);
  // Al mirar un edificio de cerca, los vecinos se aclaran para que no lo tapen.
  const aclarar = (si: boolean) => {
    const poner = () => m.setPaintProperty('edificios', 'fill-extrusion-opacity', si ? 0.45 : 0.92);
    if (m.getLayer('edificios')) poner();
    else m.once('load', poner);
  };
  const tramo = (a?: LugarCiudad, b?: LugarCiudad) => {
    const poner = () =>
      (m.getSource('tramo') as maplibregl.GeoJSONSource | undefined)?.setData({
        type: 'FeatureCollection',
        features:
          a && b
            ? [{ type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: [[a.lon, a.lat], [b.lon, b.lat]] } }]
            : [],
      });
    if (m.getSource('tramo')) poner();
    else m.once('load', poner);
  };

  return {
    mapa: m,
    ir(l: LugarCiudad) {
      marcas.forEach((el, n) => {
        el.classList.remove('punto--extremo');
        el.classList.toggle('punto--activo', n === l.n);
      });
      tramo();
      aclarar(Boolean(l.edificio));
      m.flyTo({ center: [l.lon, l.lat], zoom: l.zoom, pitch: volumen && l.edificio ? 50 : inclinacion(), bearing: RUMBO, duration: dur(2200) });
    },
    todos() {
      marcas.forEach((el) => el.classList.remove('punto--activo', 'punto--extremo'));
      tramo();
      aclarar(false);
      m.fitBounds(limites, { padding: { top: 70, bottom: 40, left: 45, right: 45 }, pitch: 0, bearing: RUMBO, duration: dur(1500) });
    },
    entre(a: LugarCiudad, b: LugarCiudad) {
      marcas.forEach((el, n) => {
        el.classList.remove('punto--activo');
        el.classList.toggle('punto--extremo', n === a.n || n === b.n);
      });
      tramo(a, b);
      aclarar(false);
      const caja2 = new maplibregl.LngLatBounds([a.lon, a.lat], [a.lon, a.lat]).extend([b.lon, b.lat]);
      m.fitBounds(caja2, { padding: { top: 80, bottom: 50, left: 55, right: 55 }, pitch: volumen ? 30 : 0, bearing: RUMBO, maxZoom: 15.5, duration: dur(1500) });
    },
    volumen(si: boolean) {
      volumen = si;
      ['edificios', 'destacados', 'figuras', 'haces'].forEach((id) => {
        if (!m.getLayer(id)) return;
        // En plano, los bloques quedan como siluetas en el suelo.
        const alto = si ? (id === 'edificios' || id === 'destacados' ? ['coalesce', ['get', 'render_height'], 8] : ['get', 'alto']) : 0.5;
        const base = si ? (id === 'edificios' || id === 'destacados' ? ['coalesce', ['get', 'render_min_height'], 0] : ['get', 'base']) : 0;
        m.setPaintProperty(id, 'fill-extrusion-base', base);
        m.setPaintProperty(id, 'fill-extrusion-height', alto);
      });
      m.easeTo({ pitch: inclinacion(), duration: dur(800) });
    },
  };
}
