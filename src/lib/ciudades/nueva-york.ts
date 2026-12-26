// Nueva York: una sola fuente para el mapa 3D, el recorrido guiado y el relato.
// El orden de `lugares` es el orden en que se cuentan en el blog, y es el que sigue el recorrido.
//
// EJEMPLO: las fotos son de otros viajes y las frases son datos generales. Cuando esté el rincón,
// `frase` sale del texto de Roberto y `fotos` de su carpeta.
//
// Las distancias (nueva-york-rutas.json) son a pie y por las calles: metros, segundos y trazado de cada
// par de lugares, sacados del servicio de rutas de OpenStreetMap (routing.openstreetmap.de, perfil a pie)
// el 25 dic 2026. Quedan guardadas para no depender de ese servicio al leer la página. Si se agrega o
// mueve un lugar, hay que volver a pedir sus tramos.
import type { Ciudad, Lugar } from './tipos';
import { bloque, contorno, haz, COLORES, type Punto } from './figuras';
import rutas from './nueva-york-rutas.json';
import parque from './nueva-york-parque.json';
import metGlb from '../../assets/modelos/met.glb?url';
import libertadGlb from '../../assets/modelos/libertad.glb?url';
import momaGlb from '../../assets/modelos/moma.glb?url';
import chelseaGlb from '../../assets/modelos/chelsea-market.glb?url';
import empireGlb from '../../assets/modelos/empire-state.glb?url';
import rockefellerGlb from '../../assets/modelos/rockefeller.glb?url';
import puenteGlb from '../../assets/modelos/puente-brooklyn.glb?url';
import parqueGlb from '../../assets/modelos/central-park.glb?url';
import barclaysGlb from '../../assets/modelos/barclays.glb?url';
import highlineGlb from '../../assets/modelos/highline.glb?url';
import memorialGlb from '../../assets/modelos/memorial.glb?url';

const sky = 'inglaterra-y-escocia/isla-de-skye';
const nz = 'nueva-zelanda/queenstown-y-glenorchy';
const esp = 'espana-y-portugal/malaga-ronda-y-granada';

const ejemplos = (...rutas: string[]) => rutas.map((src) => ({ src, alt: 'Foto de ejemplo' }));

const lugares: Lugar[] = [
  { id: 'parque', nombre: 'Central Park', tipo: 'Parque', lat: 40.7765, lon: -73.9708, zoom: 13.8, alto: 25,
    frase: 'Son 341 hectáreas de prados, bosque y lagos en medio de Manhattan, con el diseño de Frederick Law Olmsted y Calvert Vaux.',
    fotos: ejemplos(`${sky}/09-dunvegan-jardines.jpg`, `${nz}/07-glenorchy-laguna.jpg`, `${sky}/16-fairy-glen.jpg`) },
  { id: 'met', nombre: 'The Met', tipo: 'Museo', lat: 40.77945, lon: -73.9633, zoom: 15.95, alto: 40, dentroDe: 'parque', mira: 328,
    edificio: { puntos: [[-73.9633, 40.77945], [-73.9638, 40.7788], [-73.9628, 40.7801]], radio: 25 },
    frase: 'Se fundó en 1870. El edificio está dentro de Central Park, al borde de la Quinta Avenida.',
    fotos: ejemplos(`${esp}/13-alhambra-leones.jpg`, `${esp}/15-alhambra-cupula.jpg`) },
  { id: 'moma', nombre: 'MoMA', tipo: 'Museo', lat: 40.7614, lon: -73.9776, zoom: 16.2, alto: 88, mira: 222,
    edificio: { puntos: [[-73.9776, 40.7614]], radio: 4 },
    frase: 'El museo de arte moderno abrió en 1929. En su colección está La noche estrellada, de Van Gogh.',
    fotos: ejemplos(`${sky}/08-dunvegan-biblioteca.jpg`, `${esp}/14-alhambra-techo-reyes.jpg`) },
  { id: 'rockefeller', nombre: 'Top of the Rock', tipo: 'Mirador', lat: 40.759, lon: -73.97927, zoom: 15.5, alto: 275, mira: 338,
    edificio: { puntos: [[-73.97927, 40.759]], radio: 12 },
    frase: 'Es el mirador del 30 Rockefeller Plaza, terminado en 1933. Las terrazas están en los pisos 67, 69 y 70, y miran hacia Central Park y el Empire State.',
    fotos: ejemplos(`${sky}/13-kilt-rock.jpg`, `${nz}/04-bennetts-bluff.jpg`) },
  { id: 'empire', nombre: 'Empire State', tipo: 'Mirador', lat: 40.74844, lon: -73.98566, zoom: 15, alto: 450, mira: 346,
    edificio: { puntos: [[-73.98566, 40.74844]], radio: 12 },
    frase: 'Se terminó en 1931 y mide 443 metros con la antena. Tiene miradores en los pisos 86 y 102.',
    fotos: ejemplos(`${esp}/19-alhambra-vista-granada.jpg`, `${sky}/15-quiraing.jpg`) },
  { id: 'highline', nombre: 'High Line', tipo: 'Parque', lat: 40.745315, lon: -74.006585, zoom: 16.3, alto: 30, mira: 209,
    frase: 'Un parque de 2,3 kilómetros sobre un viaducto de trenes de 1934, a unos nueve metros de la calle. Abrió en 2009 y pasa por dentro de Chelsea Market.',
    fotos: ejemplos(`${esp}/06-caminito-pasarela.jpg`, `${sky}/11-fairy-pools-sendero.jpg`) },
  { id: 'chelsea', nombre: 'Chelsea Market', tipo: 'Mercado', lat: 40.7424, lon: -74.006, zoom: 16.1, alto: 52, mira: 66,
    edificio: { puntos: [[-74.006, 40.7424], [-74.0054, 40.74214], [-74.0067, 40.7427]], radio: 3 },
    frase: 'Un mercado de comida en la antigua fábrica de Nabisco, donde se inventó la galleta Oreo en 1912.',
    fotos: ejemplos(`${nz}/13-fergburger.jpg`, `${nz}/15-pub-cordero.jpg`, `${nz}/14-skyline-torta.jpg`) },
  { id: 'memorial', nombre: 'Memorial del 11 de septiembre', tipo: 'Memorial', lat: 40.711585, lon: -74.013129, zoom: 16.35, alto: 34, mira: 29,
    frase: 'Dos grandes piletas ocupan el lugar donde estaban las Torres Gemelas. En el mapa, un haz de luz marca cada una.',
    fotos: ejemplos(`${esp}/16-alhambra-partal.jpg`, `${esp}/portada.jpg`) },
  { id: 'libertad', nombre: 'Estatua de la Libertad', tipo: 'Monumento', lat: 40.68925, lon: -74.0445, zoom: 16.7, alto: 100, mira: 5,
    // Se llega en ferry: el tramo a pie termina en el embarcadero de Battery Park.
    embarque: { punto: [-74.016775, 40.703463], nombre: 'el embarcadero de Battery Park' },
    frase: 'Fue un regalo de Francia y se inauguró en 1886. Mide 93 metros desde el suelo hasta la antorcha.',
    fotos: ejemplos(`${esp}/02-catamaran.jpg`, `${sky}/10-neist-point.jpg`) },
  { id: 'brooklyn', nombre: 'Puente de Brooklyn', tipo: 'Puente', lat: 40.705692, lon: -73.996346, zoom: 14.8, alto: 95, mira: 20,
    frase: 'Se inauguró en 1883 y fue el puente colgante más largo del mundo. Entre sus dos torres hay 486 metros.',
    fotos: ejemplos(`${esp}/07-caminito-puente.jpg`, `${esp}/08-ronda-puente-nuevo.jpg`, `${sky}/02-sligachan-puente.jpg`) },
  { id: 'barclays', nombre: 'Barclays Center', tipo: 'Estadio', lat: 40.68266, lon: -73.97523, zoom: 16.5, alto: 78, mira: 130,
    edificio: { puntos: [[-73.97523, 40.68266]], radio: 4 },
    frase: 'Es el estadio de los Brooklyn Nets, de la NBA. Abrió en 2012, en el cruce de las avenidas Atlantic y Flatbush.',
    fotos: ejemplos(`${esp}/09-ronda-plaza-de-toros.jpg`, `${nz}/10-earnslaw-noche.jpg`) },

  { id: 'chrysler', nombre: 'Chrysler', tipo: 'Para ubicarse', lat: 40.75162, lon: -73.9755, zoom: 15.2, alto: 325, referencia: true,
    edificio: { puntos: [[-73.9755, 40.75162]], radio: 10 },
    frase: 'Se terminó en 1930 y mide 319 metros. Es el de la punta art déco.' },
  { id: 'wtc', nombre: 'One World Trade Center', tipo: 'Para ubicarse', lat: 40.71298, lon: -74.01318, zoom: 14.6, alto: 545, referencia: true,
    edificio: { puntos: [[-74.01318, 40.71298]], radio: 18 },
    frase: 'Abrió en 2014, al lado del memorial. Con sus 541 metros es el más alto de la ciudad.' },
];

// La Estatua, hecha a mano con bloques. Alturas aproximadas: 47 m de base y 46 m de estatua.
const { piedra, cobre, oro } = COLORES;
const L: Punto = [-74.0445, 40.68925];
const Q = Math.PI / 4;
const estatua = [
  bloque(contorno(L, 45, 11), 0, 8, piedra),
  bloque(contorno(L, 24, 4, Q), 8, 16, piedra),
  bloque(contorno(L, 15, 4, Q), 16, 40, piedra),
  bloque(contorno(L, 17, 4, Q), 40, 43, piedra),
  bloque(contorno(L, 12, 4, Q), 43, 47, piedra),
  // Túnica, cabeza, corona, brazo y antorcha
  ...[6.6, 6, 5.5, 5.1, 4.8, 4.6, 4.1].map((r, i) => bloque(contorno(L, r, 14), 47 + i * 4, 51 + i * 4, cobre)),
  bloque(contorno(L, 2.2, 12), 75, 82, cobre),
  bloque(contorno(L, 2.9, 14), 81, 82.4, cobre),
  ...Array.from({ length: 7 }, (_, i) => (i / 6) * Math.PI).map((a) =>
    bloque(contorno(L, 0.7, 4, 0, Math.cos(a) * 3, Math.sin(a) - 0.5), 82, 86.5, cobre)
  ),
  ...Array.from({ length: 5 }, (_, i) => bloque(contorno(L, 1.25, 8, 0, 3.9 + i * 0.45, 0.8), 71 + i * 3.5, 74.8 + i * 3.5, cobre)),
  bloque(contorno(L, 2.3, 10, 0, 5.8, 0.8), 88, 89.2, cobre),
  bloque(contorno(L, 1.6, 10, 0, 5.8, 0.8), 89.2, 93, oro),
];

export const nuevaYork: Ciudad = {
  id: 'nueva-york',
  nombre: 'Nueva York',
  ejemplo: true,
  mapa: 'prueba/nueva-york',
  relato: 'prueba/nueva-york/relato',
  lugares,
  caminos: rutas,
  notaRecorrido: 'más el ferry a la Estatua',
  notaDistancias: 'Central Park se mide desde el lago; el Puente de Brooklyn, hasta la mitad; el High Line, en la calle 19.',
  escena: {
    rumbo: 29, // Las avenidas de Manhattan quedan verticales
    zona: [-74.06, 40.675, -73.915, 40.825], // Manhattan y Brooklyn hasta el estadio de los Nets
    // Manhattan con sus islas, y Brooklyn desde el puente hasta unas cuadras detrás del Barclays Center.
    recorte: [
      [-74.049, 40.687], [-74.02, 40.682], [-74.0085, 40.6875], [-74.0015, 40.684], [-73.99, 40.6785], [-73.978, 40.6755],
      [-73.9685, 40.6755], [-73.9655, 40.684], [-73.9665, 40.697], [-73.971, 40.7045], [-73.9745, 40.709], [-73.969, 40.72], [-73.9665, 40.73], [-73.9675, 40.74], [-73.958, 40.75], [-73.9485, 40.76],
      [-73.938, 40.77], [-73.94, 40.78], [-73.934, 40.79], [-73.9278, 40.8], [-73.9334, 40.81], [-73.9335, 40.826],
      [-73.964, 40.826], [-73.975, 40.805], [-74.013, 40.75], [-74.022, 40.703], [-74.0455, 40.7015],
    ],
    entrada: { centro: [-73.9805, 40.7565], zoom: 14.25 }, // Midtown, con el parque al fondo
    // Contorno, prados y paseos según OpenStreetMap (scripts/modelos/parque.py).
    areas: [{ lugar: 'parque', ...parque }],
    // The Met, modelado en Blender con las fotos de Roberto y con el contorno oficial de la
    // ciudad (NYC Building Footprints). Alturas y techos, aproximados.
    // El origen es la entrada, frente a la calle 82, a 39 m del eje de la Quinta Avenida.
    modelos: [
      // Los árboles: una sola forma repetida. No hay registro público de dónde está cada uno, así que la posición es inventada.
      { lugar: 'parque', archivo: parqueGlb, punto: [-73.9655, 40.7825], rumbo: 29, alto: 20 },
      { lugar: 'met', archivo: metGlb, punto: [-73.962704, 40.779128], rumbo: 29.1, alto: 26,
        planta: [[-152.6, -14.6], [-154.5, 32], [-147.8, 32], [-147.8, 94.9], [-154.8, 94.8], [-154.8, 103.4], [-142.9, 103.4], [-142.4, 157.4], [-89.3, 157.4], [-89.3, 135], [-17.3, 134.6], [-20.8, 143.5], [-29.8, 143.5], [-29.8, 153.6], [-6.5, 177.6], [4.7, 177.6], [28.6, 154.5], [28.7, 143.6], [19.1, 143.6], [16.2, 134.6], [87.1, 134.5], [87.7, 158.5], [141, 158.5], [141.1, 102.3], [155.2, 102.3], [155.2, 93.8], [147.8, 93.8], [147.8, 32], [154.5, 32], [152.5, -13.5], [88.4, -13.5], [87.8, -2.2], [32.6, -2.3], [27.4, -6], [-27.4, -6], [-33.7, -2], [-87.8, -2], [-88.1, -14.6]] },
      // La figura parte de un escaneo de una réplica en bronce del siglo XIX, llevado a las medidas del Servicio de
      // Parques. El fuerte sigue su contorno oficial (NYC Building Footprints). Pedestal y detalles, aproximados.
      { lugar: 'libertad', archivo: libertadGlb, punto: [-74.04453, 40.689235], rumbo: 57.1, alto: 93,
        planta: [[0.2, -50], [-18, -32.1], [-33.9, -34.7], [-34, -15.2], [-47, -8], [-35.9, 2.5], [-46.3, 14.5], [-33.9, 20], [-33.8, 36.2], [-17.4, 36.3], [-10.5, 49.5], [0, 41.6], [10.6, 49.5], [17.4, 36.3], [33.8, 36.2], [33.9, 20], [46.3, 14.5], [35.9, 2.5], [47, -8], [34, -15.2], [33.9, -34.6], [18, -32.1]],
        credito: {
          texto: 'Bronze replica Statue of Liberty, de jerryfisher', enlace: 'https://sketchfab.com/models/8200b4562e494d0b8aed7e316303e0b8',
          licencia: 'CC BY 4.0', enlaceLicencia: 'https://creativecommons.org/licenses/by/4.0/deed.es',
        } },
      // Los dos rascacielos: contorno y altura de cada retranqueo según OpenStreetMap; fachadas y remates, aproximados.
      { lugar: 'empire', archivo: empireGlb, punto: [-73.985659, 40.748442], rumbo: 29, alto: 443,
        planta: [[-28.3, -63.5], [28.8, -63.5], [28.8, 63.5], [-28.3, 63.5]] },
      { lugar: 'rockefeller', archivo: rockefellerGlb, punto: [-73.97965, 40.759163], rumbo: 29.4, alto: 262,
        planta: [[-27.4, 60.0], [-27.6, -78.7], [-15.1, -78.4], [-15.1, -80.2], [-8.6, -80.3], [8.2, -80.2], [14.8, -80.1], [14.8, -78.3], [27.6, -78.2], [27.6, 59.3], [22.5, 59.4], [20.9, 59.4], [20.8, 80.3], [-18.4, 80.0], [-23.1, 80.0], [-23.0, 60.2]] },
      // Contornos y alturas: datos abiertos de la ciudad (NYC Building Footprints). Fachadas y divisiones, aproximadas.
      { lugar: 'moma', archivo: momaGlb, punto: [-73.977053, 40.761345], rumbo: 119, alto: 182,
        planta: [[-85.3, -28.8], [43.5, -28.8], [43.5, 2.2], [85.7, 2.2], [85.7, 28.8], [-85.3, 28.8]] },
      { lugar: 'chelsea', archivo: chelseaGlb, punto: [-74.006054, 40.742563], rumbo: 29, alto: 40,
        planta: [[-30, -120.2], [30, -120.2], [30, 120.2], [-30, 120.2]] },
      // Origen en la entrada, frente a Atlantic con Flatbush. Contorno y altura: NYC Building Footprints; marquesina: OpenStreetMap.
      { lugar: 'barclays', archivo: barclaysGlb, punto: [-73.97606, 40.68302], rumbo: 220, alto: 42,
        planta: [[-44.8, 142.8], [-40.0, 145.9], [-47.5, 162.5], [-31.7, 169.7], [-23.5, 151.2], [-13.2, 153.3], [25.7, 171.5], [42.7, 135.0], [35.1, 131.4], [60.8, 76.3], [26.6, -5.0], [12.1, -0.1], [-5.2, 1.1], [-20.5, 0.6], [-33.9, -3.0], [-35.1, -0.6], [-39.2, -2.6], [-86.3, 98.8], [-84.5, 99.5], [-81.3, 108.4], [-72.9, 120.2]],
        toque: { borde: [[14, -34], [-24, -29], [-33, -22], [-89, 100], [-86, 102], [-83, 110], [-74, 123], [-61, 135], [-43, 147], [-50, 164], [-29, 173], [-21, 156], [-13, 156], [27, 175], [34, 161], [44, 166], [50, 154], [39, 149], [46, 134], [39, 131], [64, 77], [23, -28]], alto: 42 } },
      // Origen en el cruce con la calle 23. Eje completo: calles oficiales de la ciudad; borde hasta la calle 30: NYC Parks.
      // La planta es un pedacito sobre la calle 22, donde no hay nada que esconder: el parque pasa por encima y por dentro de edificios.
      { lugar: 'highline', archivo: highlineGlb, punto: [-74.00474, 40.74793], rumbo: 29, alto: 15,
        planta: [[-87, -2], [-81, -2], [-81, 2], [-87, 2]],
        toque: { borde: [[644, -152], [644, -170], [571, -169], [562, -160], [547, -54], [564, -16], [565, 52], [528, 14], [480, -7], [-237, -11], [-411, -20], [-514, -87], [-661, -87], [-972, -210], [-980, -193], [-665, -69], [-519, -69], [-439, -13], [-414, -2], [-238, 7], [242, 7], [494, 16], [538, 46], [566, 90], [566, 379], [585, 435], [620, 469], [656, 482], [753, 485], [797, 480], [824, 465], [851, 437], [869, 373], [851, 372], [843, 413], [820, 445], [792, 462], [761, 466], [671, 466], [637, 458], [605, 432], [586, 395], [582, -18], [566, -63], [577, -71], [580, -151]], alto: 12 } },
      // Origen en la torre de Manhattan. Eje, torres y vanos: calles oficiales de la ciudad, carta náutica de NOAA y medidas
      // publicadas. La planta es una franja angosta por el eje: basta para esconder lo que quede debajo.
      { lugar: 'brooklyn', archivo: puenteGlb, punto: [-73.998336, 40.707273], rumbo: 136.24, alto: 85,
        planta: [[-685, -2], [1055, -2], [1055, 2], [-685, 2]], puente: true,
        toque: { borde: [[-322, -14], [809, -14], [809, 14], [-322, 14]], alto: 85 } },
      // Origen entre las dos piletas. Piletas: OpenStreetMap; pabellón: NYC Building Footprints. Árboles, aproximados.
      { lugar: 'memorial', archivo: memorialGlb, punto: [-74.013129, 40.711585], rumbo: 119.12, alto: 24,
        planta: [[63.8, -2], [56.4, 31.4], [25.4, 15], [7.2, 9.9], [5.1, -3.4], [28.7, -4]],
        toque: { borde: [[-55.5, -104], [98.5, -104], [82.5, -38], [62.8, 36], [49.7, 90], [-121, 90], [-107.5, 45], [-71.5, -55]], alto: 4 } },
    ],
    figuras: [
      { lugar: 'libertad', opacidad: 1, bloques: estatua },
      // Un haz por torre. Es un símbolo: sale del vacío que hay al centro de cada pileta.
      ...haz('memorial', [[-74.013176, 40.712141], [-74.013082, 40.711029]], { radio: 7.6, giro: 0.277, acompana: true }),
    ],
  },
};
