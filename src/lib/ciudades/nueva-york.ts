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
import type { LugarCiudad } from '../ciudad3d';
import rutas from './nueva-york-rutas.json';

const sky = 'inglaterra-y-escocia/isla-de-skye';
const nz = 'nueva-zelanda/queenstown-y-glenorchy';
const esp = 'espana-y-portugal/malaga-ronda-y-granada';

export type Lugar = LugarCiudad & { fotos?: string[] };

export const lugares: Lugar[] = [
  { id: 'parque', nombre: 'Central Park', tipo: 'Parque', lat: 40.7765, lon: -73.9708, zoom: 13.8, alto: 25, capas: ['parque'],
    frase: 'Son 341 hectáreas de prados, bosque y lagos en medio de Manhattan, con el diseño de Frederick Law Olmsted y Calvert Vaux.',
    fotos: [`${sky}/09-dunvegan-jardines.jpg`, `${nz}/07-glenorchy-laguna.jpg`, `${sky}/16-fairy-glen.jpg`] },
  { id: 'met', nombre: 'The Met', tipo: 'Museo', lat: 40.77945, lon: -73.9633, zoom: 15.7, alto: 40, dentroDe: 'parque',
    edificio: { puntos: [[-73.9633, 40.77945], [-73.9638, 40.7788], [-73.9628, 40.7801]], radio: 25 },
    frase: 'Se fundó en 1870. El edificio está dentro de Central Park, al borde de la Quinta Avenida.',
    fotos: [`${esp}/13-alhambra-leones.jpg`, `${esp}/15-alhambra-cupula.jpg`] },
  { id: 'moma', nombre: 'MoMA', tipo: 'Museo', lat: 40.7614, lon: -73.9776, zoom: 16, alto: 60,
    edificio: { puntos: [[-73.9776, 40.7614]], radio: 4 },
    frase: 'El museo de arte moderno abrió en 1929. En su colección está La noche estrellada, de Van Gogh.',
    fotos: [`${sky}/08-dunvegan-biblioteca.jpg`, `${esp}/14-alhambra-techo-reyes.jpg`] },
  { id: 'chelsea', nombre: 'Chelsea Market', tipo: 'Mercado', lat: 40.7424, lon: -74.006, zoom: 16, alto: 45,
    edificio: { puntos: [[-74.006, 40.7424], [-74.0054, 40.74214], [-74.0067, 40.7427]], radio: 3 },
    frase: 'Un mercado de comida en la antigua fábrica de Nabisco, donde se inventó la galleta Oreo en 1912.',
    fotos: [`${nz}/13-fergburger.jpg`, `${nz}/15-pub-cordero.jpg`, `${nz}/14-skyline-torta.jpg`] },
  { id: 'memorial', nombre: 'Memorial del 11 de septiembre', tipo: 'Memorial', lat: 40.71155, lon: -74.01325, zoom: 15.2, alto: 30, capas: ['haz-0', 'haz-1', 'haz-2', 'haz-3', 'haz-4'],
    frase: 'Dos grandes piletas ocupan el lugar donde estaban las Torres Gemelas. En el mapa, un haz de luz marca cada una.',
    fotos: [`${esp}/16-alhambra-partal.jpg`, `${esp}/portada.jpg`] },
  { id: 'libertad', nombre: 'Estatua de la Libertad', tipo: 'Monumento', lat: 40.68925, lon: -74.0445, zoom: 16.7, alto: 100, capas: ['figuras'],
    // Se llega en ferry: el tramo a pie termina en el embarcadero de Battery Park.
    embarque: [-74.016775, 40.703463],
    frase: 'Fue un regalo de Francia y se inauguró en 1886. Mide 93 metros desde el suelo hasta la antorcha.',
    fotos: [`${esp}/02-catamaran.jpg`, `${sky}/10-neist-point.jpg`] },

  { id: 'empire', nombre: 'Empire State', tipo: 'Para ubicarse', lat: 40.74844, lon: -73.98566, zoom: 14.9, alto: 450, referencia: true,
    edificio: { puntos: [[-73.98566, 40.74844]], radio: 12 },
    frase: 'Se terminó en 1931 y mide 443 metros con la antena.' },
  { id: 'chrysler', nombre: 'Chrysler', tipo: 'Para ubicarse', lat: 40.75162, lon: -73.9755, zoom: 15.2, alto: 325, referencia: true,
    edificio: { puntos: [[-73.9755, 40.75162]], radio: 10 },
    frase: 'Se terminó en 1930 y mide 319 metros. Es el de la punta art déco.' },
  { id: 'wtc', nombre: 'One World Trade Center', tipo: 'Para ubicarse', lat: 40.71298, lon: -74.01318, zoom: 14.6, alto: 545, referencia: true,
    edificio: { puntos: [[-74.01318, 40.71298]], radio: 18 },
    frase: 'Abrió en 2014, al lado del memorial. Con sus 541 metros es el más alto de la ciudad.' },
];

export const recorrido = lugares.filter((l) => !l.referencia);
export type Rutas = Record<string, { metros: number; segundos: number; camino: number[][] }>;
export const caminos = rutas as Rutas;
export const RUTA_MAPA = 'prueba/nueva-york';
export const RUTA_RELATO = 'prueba/nueva-york/relato';
