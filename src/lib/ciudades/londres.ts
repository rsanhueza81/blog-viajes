// Londres. EJEMPLO INVENTADO para ver cómo queda la sección con otra ciudad: el recorrido no es el de
// Roberto, las fotos son de otros viajes y las frases son datos generales. No publicar así.
import type { Ciudad, Lugar } from './tipos';
import { aro, bloque, contorno, rectangulo, COLORES, type Punto } from './figuras';
import rutas from './londres-rutas.json';

const sky = 'inglaterra-y-escocia/isla-de-skye';
const nz = 'nueva-zelanda/queenstown-y-glenorchy';
const esp = 'espana-y-portugal/malaga-ronda-y-granada';
const ejemplos = (...rutas: string[]) => rutas.map((src) => ({ src, alt: 'Foto de ejemplo' }));

const lugares: Lugar[] = [
  { id: 'big-ben', nombre: 'Big Ben', tipo: 'Monumento', lat: 51.5007, lon: -0.1246, zoom: 16.4, alto: 102,
    frase: 'Es el apodo de la campana, aunque todos le dicen así a la torre. Mide 96 metros y se terminó en 1859.',
    fotos: ejemplos(`${esp}/11-ronda-plaza-del-socorro.jpg`, `${sky}/04-portree.jpg`) },
  { id: 'london-eye', nombre: 'London Eye', tipo: 'Mirador', lat: 51.5033, lon: -0.1195, zoom: 16.2, alto: 142,
    frase: 'Una rueda de 135 metros a la orilla del Támesis, con 32 cápsulas. Abrió al público en 2000.',
    fotos: ejemplos(`${nz}/portada.jpg`, `${sky}/10-neist-point.jpg`) },
  { id: 'tate-modern', nombre: 'Tate Modern', tipo: 'Museo', lat: 51.5076, lon: -0.0994, zoom: 15.9, alto: 65,
    edificio: { puntos: [[-0.0994, 51.5076]], radio: 8 },
    frase: 'Museo de arte moderno dentro de una antigua central eléctrica, abierto desde el año 2000.',
    fotos: ejemplos(`${sky}/08-dunvegan-biblioteca.jpg`, `${esp}/14-alhambra-techo-reyes.jpg`) },
  { id: 'san-pablo', nombre: 'Catedral de San Pablo', tipo: 'Catedral', lat: 51.5138, lon: -0.0984, zoom: 16.1, alto: 118,
    edificio: { puntos: [[-0.0984, 51.5138], [-0.0990, 51.51377], [-0.0977, 51.51384]], radio: 4 },
    frase: 'La cúpula de Christopher Wren llega a los 111 metros. Desde la Tate se cruza el río a pie por el Millennium Bridge.',
    fotos: ejemplos(`${esp}/15-alhambra-cupula.jpg`, `${esp}/13-alhambra-leones.jpg`) },
  { id: 'torre-de-londres', nombre: 'Torre de Londres', tipo: 'Castillo', lat: 51.5081, lon: -0.0759, zoom: 16, alto: 40,
    edificio: { puntos: [[-0.0759, 51.5081]], radio: 14 },
    frase: 'Más que una torre es un castillo del siglo XI, al lado del río y a pasos del Tower Bridge.',
    fotos: ejemplos(`${sky}/01-eilean-donan.jpg`, `${sky}/07-dunvegan.jpg`) },
  { id: 'tower-bridge', nombre: 'Tower Bridge', tipo: 'Puente', lat: 51.5055, lon: -0.0754, zoom: 16.2, alto: 72,
    frase: 'Se inauguró en 1894 y todavía se levanta para dejar pasar los barcos. Sus torres miden 65 metros.',
    fotos: ejemplos(`${sky}/02-sligachan-puente.jpg`, `${esp}/08-ronda-puente-nuevo.jpg`) },

  { id: 'shard', nombre: 'The Shard', tipo: 'Para ubicarse', lat: 51.5045, lon: -0.0865, zoom: 15.2, alto: 318, referencia: true,
    edificio: { puntos: [[-0.0865, 51.5045]], radio: 12 },
    frase: 'El rascacielos en punta, al sur del río.' },
  { id: 'gherkin', nombre: 'The Gherkin', tipo: 'Para ubicarse', lat: 51.5145, lon: -0.0803, zoom: 15.4, alto: 190, referencia: true,
    edificio: { puntos: [[-0.0803, 51.5145]], radio: 10 },
    frase: 'El edificio con forma de pepinillo, en pleno centro financiero.' },
];

const { iluminada, blanca, celeste, oro } = COLORES;
const Q = Math.PI / 4;

// Big Ben: fuste, los cuatro relojes encendidos, campanario y punta
const B: Punto = [-0.1246, 51.5007];
const bigBen = [
  bloque(contorno(B, 10, 4, Q), 0, 54, iluminada),
  bloque(contorno(B, 11, 4, Q), 54, 56, iluminada),
  bloque(contorno(B, 10.8, 4, Q), 55.5, 63.5, blanca),
  bloque(contorno(B, 11, 4, Q), 63, 65, iluminada),
  bloque(contorno(B, 9, 4, Q), 65, 72, iluminada),
  ...[8.4, 7, 5.6, 4.2, 2.8, 1.4].map((r, i) => bloque(contorno(B, r, 4, Q), 72 + i * 4, 76 + i * 4, iluminada)),
];

// London Eye: el aro mira hacia el río; radios, eje y las dos patas
const E: Punto = [-0.1196, 51.5033];
const PLANO = 12;
const eje = 75;
const rueda = [
  ...aro(E, 59, eje, PLANO, 2.6, blanca),
  bloque(rectangulo(E, 5, 9, PLANO), eje - 2.5, eje + 2.5, blanca),
  // Cápsulas
  ...Array.from({ length: 32 }, (_, i) => (i * 2 * Math.PI) / 32).map((a) =>
    bloque(rectangulo(E, 4, 4, PLANO, 62 * Math.cos(a)), eje + 62 * Math.sin(a) - 2, eje + 62 * Math.sin(a) + 2, oro)
  ),
  // Patas, inclinadas hacia el centro
  ...[-1, 1].flatMap((lado) =>
    Array.from({ length: 10 }, (_, i) => bloque(rectangulo(E, 2.4, 2.4, PLANO, lado * (24 - i * 2.4)), i * 7.4, (i + 1) * 7.4 + 0.5, blanca))
  ),
];

// San Pablo: tambor, cúpula y linterna, sobre el edificio real
const S: Punto = [-0.0984, 51.5138];
const cupula = [
  bloque(contorno(S, 18, 20), 30, 60, iluminada),
  ...[17.5, 16.6, 15, 12.6, 9.4, 5.5].map((r, i) => bloque(contorno(S, r, 20), 60 + i * 4.2, 64.2 + i * 4.2, blanca)),
  bloque(contorno(S, 3, 8), 85, 104, iluminada),
  bloque(contorno(S, 1, 6), 104, 111, oro),
];

// Tower Bridge: dos torres, pasarelas arriba, tablero y los cables hacia las orillas
const T: Punto = [-0.0754, 51.5055];
const CRUCE = 25;
const torres = [-40, 40];
const puente = [
  bloque(rectangulo(T, 250, 14, CRUCE), 7, 10, celeste),
  ...torres.flatMap((a) => [
    bloque(rectangulo(T, 22, 30, CRUCE, a), 0, 8, iluminada),
    bloque(rectangulo(T, 17, 19, CRUCE, a), 8, 48, iluminada),
    ...[14, 9.5, 5].map((l, i) => bloque(rectangulo(T, l, l, CRUCE, a), 48 + i * 5, 53 + i * 5, iluminada)),
    bloque(rectangulo(T, 1.6, 1.6, CRUCE, a), 63, 66, oro),
  ]),
  ...[-5, 5].map((x) => {
    const m = 111320 * Math.cos((T[1] * Math.PI) / 180);
    const r = (CRUCE * Math.PI) / 180;
    const corrido: Punto = [T[0] + (x * Math.cos(r)) / m, T[1] - (x * Math.sin(r)) / 111320];
    return bloque(rectangulo(corrido, 64, 3, CRUCE), 41, 45, celeste);
  }),
  ...[-1, 1].flatMap((lado) =>
    Array.from({ length: 9 }, (_, i) => {
      const h = 11 + 30 * (1 - (i + 0.5) / 9) ** 2;
      return bloque(rectangulo(T, 8.5, 12, CRUCE, lado * (53 + i * 8.2)), h, h + 2.4, celeste);
    })
  ),
];

export const londres: Ciudad = {
  id: 'londres',
  nombre: 'Londres',
  ejemplo: true,
  mapa: 'prueba/londres',
  relato: 'prueba/londres/relato',
  lugares,
  caminos: rutas as unknown as Ciudad['caminos'],
  escena: {
    rumbo: 75, // Mirando al este, a lo largo del Támesis: el recorrido queda vertical en el celular
    zona: [-0.15, 51.49, -0.055, 51.525],
    entrada: { centro: [-0.1125, 51.5058], zoom: 14.1 }, // Westminster y el London Eye adelante, la City al fondo
    areas: [],
    figuras: [
      { lugar: 'big-ben', opacidad: 1, bloques: bigBen },
      { lugar: 'london-eye', opacidad: 1, bloques: rueda },
      { lugar: 'san-pablo', opacidad: 1, bloques: cupula },
      { lugar: 'tower-bridge', opacidad: 1, bloques: puente },
    ],
  },
};
