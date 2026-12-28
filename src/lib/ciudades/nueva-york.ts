// Nueva York: una sola fuente para el mapa 3D, el recorrido guiado y el relato.
// El orden de `lugares` es el orden en que se cuentan en el blog, y es el que sigue el recorrido.
//
// `frase` sale del texto del rincón de Roberto (estados-unidos/nueva-york). Las `fotos` son, sobre todo, las que no entraron al
// rincón (src/assets/ciudades/nueva-york), para que no se repitan; del rincón y de las páginas de museo solo donde no había otra.
// Primero va la que identifica el lugar por fuera y después el interior o el detalle. En ninguna aparece Roberto: él lo pidió.
// El recorrido va por días, igual que el relato, y no dice qué tramo se hizo a pie, en metro o en bus: Roberto no lo recuerda.
//
// Las distancias (nueva-york-rutas.json) son a pie y por las calles: metros, segundos y trazado de cada
// par de lugares, sacados del servicio de rutas de OpenStreetMap (routing.openstreetmap.de, perfil a pie)
// el 25 y el 27 dic 2026. Quedan guardadas para no depender de ese servicio al leer la página. Si se agrega o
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
import catedralGlb from '../../assets/modelos/catedral.glb?url';
import bibliotecaGlb from '../../assets/modelos/biblioteca.glb?url';
import grandCentralGlb from '../../assets/modelos/grandcentral.glb?url';
import trinityGlb from '../../assets/modelos/trinity.glb?url';
import arcoGlb from '../../assets/modelos/washington.glb?url';

const ny = 'estados-unidos/nueva-york';
// Tres orígenes: el rincón (sin prefijo), las páginas de museo (`museos/`) y las fotos propias del recorrido (`ciudades/`).
const f = (archivo: string, alt: string, encuadre?: 'arriba' | 'abajo') => ({ src: `${/^(museos|ciudades)\//.test(archivo) ? '' : `${ny}/`}${archivo}.jpg`, alt, encuadre });

// El crucero: sale del muelle de la calle 42, baja por el Hudson, pasa frente a la Estatua, llega hasta el Puente de Brooklyn y
// vuelve. Pasa por los seis puntos donde las fotos de Roberto guardaron la ubicación (19:06 a 20:35); entre ellos es aproximado.
// Se comprobó que no toca tierra con el contorno oficial de la ciudad (salvo el muelle mismo).
const CRUCERO: number[][] = [[-74.001,40.7629],[-74.00509,40.7631],[-74.01,40.76],[-74.01323,40.75513],[-74.017,40.74],[-74.0215,40.722],[-74.0255,40.708],[-74.031,40.699],[-74.0385,40.6915],[-74.041,40.6885],[-74.04241,40.68763],[-74.0396,40.6889],[-74.03,40.6935],[-74.02,40.6968],[-74.012,40.6985],[-74.001,40.7023],[-73.9975,40.7047],[-73.9965,40.7055],[-73.9975,40.7047],[-74.001,40.7023],[-74.012,40.6985],[-74.02,40.6968],[-74.0222,40.701],[-74.02216,40.70792],[-74.0195,40.722],[-74.015,40.74],[-74.011,40.7551],[-74.008,40.7605],[-74.00509,40.7631],[-74.001,40.7629]];

const lugares: Lugar[] = [
  // Día 1
  { id: 'moma', nombre: 'MoMA', tipo: 'Museo', dia: 1, hora: 'dia', lat: 40.7614, lon: -73.9776, zoom: 16.2, alto: 88, mira: 222,
    edificio: { puntos: [[-73.9776, 40.7614]], radio: 4 },
    frase: 'Fue lo primero que hicimos, porque nos quedaba cerca del hotel. Yo quería ver sobre todo a Van Gogh y el cuadro de Dalí.',
    fotos: [f('ciudades/nueva-york/moma-jardin', 'El jardín de esculturas del MoMA, entre los edificios'), f('museos/moma-nueva-york/01-van-gogh-noche-estrellada', 'La noche estrellada, de Vincent van Gogh'), f('museos/moma-nueva-york/13-sala-de-diseno', 'Una sala del MoMA con la muestra de diseño')] },
  { id: 'times', nombre: 'Times Square', tipo: 'Plaza', dia: 1, hora: 'noche', lat: 40.758, lon: -73.9855, zoom: 16, alto: 60,
    edificio: { puntos: [[-73.9865, 40.75622]], radio: 6 },
    frase: 'Me gustó más de noche, por el ambiente: las pantallas, la gente, el ruido y ese caos.',
    fotos: [f('ciudades/nueva-york/times-square-noche', 'Times Square de noche, con las pantallas encendidas y la plaza llena de gente'), f('ciudades/nueva-york/times-square-tienda', 'Una figura gigante de M&M azul dentro de la tienda de Times Square', 'arriba')] },
  { id: 'empire', nombre: 'Empire State', tipo: 'Mirador', dia: 1, hora: 'noche', lat: 40.74844, lon: -73.98566, zoom: 15, alto: 450, mira: 346,
    edificio: { puntos: [[-73.98566, 40.74844]], radio: 12 },
    frase: 'Subimos de noche y casi no había fila. Desde arriba se ve toda la ciudad, hermosa con todas esas luces.',
    fotos: [f('ciudades/nueva-york/empire-state-calle', 'El Empire State iluminado de noche, visto desde la calle', 'arriba'), f('ciudades/nueva-york/empire-state-vestibulo', 'El mural dorado del vestíbulo del Empire State, con el edificio en relieve'), f('ciudades/nueva-york/empire-state-vista', 'Las luces de Manhattan de noche desde el mirador del Empire State')] },
  // Día 2
  { id: 'met', nombre: 'The Met', tipo: 'Museo', dia: 2, hora: 'dia', lat: 40.77945, lon: -73.9633, zoom: 15.95, alto: 40, dentroDe: 'parque', mira: 328,
    edificio: { puntos: [[-73.9633, 40.77945], [-73.9638, 40.7788], [-73.9628, 40.7801]], radio: 25 },
    frase: 'Le dedicamos cuatro horas y no bastan. Lo que más nos gustó fue Egipto, con el Templo de Dendur y la tumba de Perneb.',
    fotos: [f('museos/met-nueva-york/01-fachada', 'La fachada del Met, con sus columnas y la fuente en la entrada'), f('museos/met-nueva-york/08-templo-de-dendur', 'El Templo de Dendur dentro del Met, rodeado de agua')] },
  { id: 'crucero', nombre: 'Crucero al atardecer', tipo: 'Paseo en barco', dia: 2, hora: 'noche', lat: 40.7629, lon: -74.001, zoom: 15.6, alto: 22, paseo: CRUCERO,
    frase: 'Sale del muelle de la calle 42, pasa frente a la Estatua y llega hasta el Puente de Brooklyn. Fuimos en cubierta, con algo de viento, mientras se encendían las luces.',
    fotos: [f('ciudades/nueva-york/crucero-zarpe', 'La orilla de Manhattan vista desde el barco al zarpar, al atardecer'), f('ciudades/nueva-york/crucero-estatua', 'La Estatua de la Libertad iluminada al anochecer, vista desde el barco'), f('ciudades/nueva-york/crucero-puente-de-brooklyn', 'El Puente de Brooklyn con las luces encendidas, visto desde el agua al anochecer'), f('ciudades/nueva-york/crucero-manhattan-de-noche', 'Los rascacielos del sur de Manhattan iluminados de noche, vistos desde el barco')] },
  // Día 3
  { id: 'parque', nombre: 'Central Park', tipo: 'Parque', dia: 3, hora: 'dia', lat: 40.7765, lon: -73.9708, zoom: 13.8, alto: 25,
    frase: 'Lo recorrimos de punta a punta en una mañana. Lo que más disfrutamos fue el agua: el lago con el Bow Bridge y la fuente Bethesda, la pileta de tantas películas.',
    fotos: [f('12-fuente-bethesda', 'La Fuente Bethesda y su terraza en Central Park, con el lago al fondo'), f('ciudades/nueva-york/central-park-lago', 'Un lago de Central Park entre árboles, con un pequeño mirador de madera en la orilla'), f('ciudades/nueva-york/central-park-estanque', 'El estanque grande de Central Park con su chorro de agua y edificios al fondo')] },
  { id: 'biblioteca', nombre: 'Biblioteca Pública', tipo: 'Biblioteca', dia: 3, hora: 'dia', lat: 40.75318, lon: -73.98225, zoom: 16.1, alto: 46, mira: 299,
    edificio: { puntos: [[-73.98225, 40.75318]], radio: 12 },
    frase: 'La entrada es gratuita, y el salón de lectura fue de los interiores que más nos gustaron. Al lado, en Bryant Park, nos tomamos un café.',
    fotos: [f('ciudades/nueva-york/biblioteca-fachada', 'La fachada de mármol de la Biblioteca Pública de Nueva York, con uno de los leones de piedra de la entrada'), f('ciudades/nueva-york/biblioteca-sala', 'Una sala de la Biblioteca Pública con estantes de libros, lámparas de bronce y techo decorado'), f('ciudades/nueva-york/bryant-park', 'Bryant Park con sus mesas y sillas entre los árboles, rodeado de edificios')] },
  { id: 'grandcentral', nombre: 'Grand Central', tipo: 'Estación', dia: 3, hora: 'dia', lat: 40.75275, lon: -73.97725, zoom: 16.1, alto: 55, mira: 29,
    edificio: { puntos: [[-73.97725, 40.75275]], radio: 10 },
    frase: 'Entramos a fotografiar el interior y es como estar en un set de filmación.',
    fotos: [f('15-grand-central', 'El hall principal de la estación Grand Central visto desde arriba, lleno de gente')] },
  // Día 4
  { id: 'catedral', nombre: 'Catedral de San Patricio', tipo: 'Iglesia', dia: 4, hora: 'dia', lat: 40.7585, lon: -73.976, zoom: 16, alto: 108, mira: 119,
    edificio: { puntos: [[-73.976, 40.7585]], radio: 10 },
    frase: 'No entramos. Una iglesia así entre rascacielos no pasa inadvertida: es ese contraste lo que la hace destacar.',
    fotos: [f('17-san-patricio', 'La Catedral de San Patricio con la escultura de Atlas del Rockefeller Center en primer plano'), f('ciudades/nueva-york/atlas', 'La escultura de bronce de Atlas vista desde abajo, con un rascacielos del Rockefeller Center detrás')] },
  { id: 'washington', nombre: 'Washington Square', tipo: 'Plaza', dia: 4, hora: 'dia', lat: 40.73119, lon: -73.99712, zoom: 16.4, alto: 30, mira: 209,
    edificio: { puntos: [[-73.99712, 40.73119]], radio: 4 },
    frase: 'Había música, ajedrecistas, mucha vida, y nos quedamos un rato a contemplar. De ahí caminamos Greenwich Village.',
    fotos: [f('ciudades/nueva-york/washington-square-arco', 'El arco de Washington Square en un día despejado, con gente sentada alrededor de la fuente'), f('ciudades/nueva-york/greenwich-village', 'Una calle de Greenwich Village con casas de ladrillo rojo y escaleras de entrada')] },
  { id: 'chelsea', nombre: 'Chelsea Market', tipo: 'Mercado', dia: 4, hora: 'dia', lat: 40.7424, lon: -74.006, zoom: 16.1, alto: 52, mira: 66,
    edificio: { puntos: [[-74.006, 40.7424], [-74.0054, 40.74214], [-74.0067, 40.7427]], radio: 3 },
    frase: 'Almorzamos aquí, comida mexicana, y lo recomendamos por la variedad.',
    fotos: [f('21-chelsea-market', 'El pasillo interior de Chelsea Market, con un reloj colgante y un arco de ladrillo')] },
  { id: 'highline', nombre: 'High Line', tipo: 'Parque', dia: 4, hora: 'dia', lat: 40.745315, lon: -74.006585, zoom: 16.3, alto: 30, mira: 209,
    frase: 'Lo hicimos completo. Es un paseo elevado, entre edificios, y se nota que lo aprovecha mucha gente de la ciudad.',
    fotos: [f('ciudades/nueva-york/high-line-mural', 'El paseo del High Line con un mural de colores en la pared de un edificio'), f('22-high-line', 'El paseo del High Line entre edificios de vidrio, con gente caminando')] },
  { id: 'barclays', nombre: 'Barclays Center', tipo: 'Estadio', dia: 4, hora: 'noche', lat: 40.68266, lon: -73.97523, zoom: 16.5, alto: 78, mira: 130,
    edificio: { puntos: [[-73.97523, 40.68266]], radio: 4 },
    frase: 'Vinimos a ver a los Nets contra Miami y resultó ser el último partido de Dwyane Wade. Fue un regalo.',
    fotos: [f('23-barclays-center', 'La entrada del Barclays Center en Brooklyn, con hinchas llegando al partido'), f('ciudades/nueva-york/barclays-partido', 'La cancha del Barclays Center vista desde la galería durante el partido de los Nets')] },
  // Día 5
  { id: 'rockefeller', nombre: 'Top of the Rock', tipo: 'Mirador', dia: 5, hora: 'dia', lat: 40.759, lon: -73.97927, zoom: 15.5, alto: 275, mira: 338,
    edificio: { puntos: [[-73.97927, 40.759]], radio: 12 },
    frase: 'Subimos de día. De los dos miradores me gustó más este, con el Empire State imponente al medio.',
    fotos: [f('ciudades/nueva-york/top-of-the-rock-vista', 'Manhattan de día desde el Top of the Rock, con el Empire State al centro'), f('ciudades/nueva-york/rockefeller-prometeo', 'La escultura dorada de Prometeo en la plaza del Rockefeller Center, bajo una fila de banderas', 'abajo')] },
  { id: 'libertad', nombre: 'Estatua de la Libertad', tipo: 'Monumento', dia: 5, hora: 'dia', lat: 40.68925, lon: -74.0445, zoom: 16.7, alto: 100, mira: 5,
    // Se llega en ferry: el tramo a pie termina en el embarcadero de Battery Park.
    embarque: { punto: [-74.016775, 40.703463], nombre: 'el embarcadero de Battery Park' },
    frase: 'La fila para el ferry es larga. No subimos, solo recorrimos la isla, que tiene postales maravillosas de la bahía y de la ciudad.',
    fotos: [f('ciudades/nueva-york/estatua-desde-el-ferry', 'La Estatua de la Libertad y su isla vistas desde el ferry'), f('ciudades/nueva-york/estatua-desde-abajo', 'La Estatua de la Libertad vista desde abajo, sobre su pedestal y el fuerte de piedra')] },
  { id: 'trinity', nombre: 'Trinity Church', tipo: 'Iglesia', dia: 5, hora: 'dia', lat: 40.70805, lon: -74.01215, zoom: 16.3, alto: 90, mira: 299,
    edificio: { puntos: [[-74.01215, 40.70805]], radio: 8 },
    frase: 'Los cementerios nos llamaron la atención por lo céntricos que son: se nota que ahí empezó Nueva York.',
    fotos: [f('26-trinity-church', 'Las lápidas antiguas del cementerio de Trinity Church, rodeadas de edificios')] },
  { id: 'memorial', nombre: 'Memorial del 11 de septiembre', tipo: 'Memorial', dia: 5, hora: 'dia', lat: 40.711585, lon: -74.013129, zoom: 16.35, alto: 34, mira: 29,
    frase: 'Es impactante, y sobre todo la exhibición del museo.',
    fotos: [f('27-memorial', 'Una de las piletas del Memorial del 11 de septiembre, con los edificios nuevos alrededor'), f('ciudades/nueva-york/memorial-columna', 'Una columna de acero cubierta de mensajes y recuerdos, dentro del museo del 11 de septiembre')] },
  { id: 'brooklyn', nombre: 'Puente de Brooklyn', tipo: 'Puente', dia: 5, hora: 'dia', lat: 40.705692, lon: -73.996346, zoom: 14.8, alto: 95, mira: 20,
    frase: 'Lo cruzamos al atardecer, lento y con calma, con el cielo en naranjas y celestes.',
    fotos: [f('ciudades/nueva-york/puente-de-brooklyn-torre', 'Una de las torres de piedra del Puente de Brooklyn entre sus cables, con el cielo del atardecer')] },
  { id: 'dumbo', nombre: 'Dumbo', tipo: 'Barrio', dia: 5, hora: 'noche', lat: 40.7045, lon: -73.9905, zoom: 15.2, alto: 30, mira: 330,
    frase: 'Descansamos y nos quedamos contemplando la ciudad hasta que oscureció.',
    fotos: [f('ciudades/nueva-york/dumbo-puente-de-manhattan', 'El Puente de Manhattan con las luces encendidas al anochecer, visto desde la orilla de Dumbo'), f('portada', 'El Puente de Brooklyn y los edificios de Manhattan vistos desde la orilla de Dumbo')] },

  // El hotel se marca porque Roberto lo pidió y ya lo recomienda en el rincón. Ocupa parte del edificio del Park Central.
  { id: 'hotel', nombre: 'Nuestro hotel', tipo: 'The Manhattan Club', lat: 40.76472, lon: -73.98119, zoom: 15.8, alto: 118, referencia: true,
    edificio: { puntos: [[-73.98119, 40.76472]], radio: 6 },
    frase: 'Nos alojamos aquí, entre Times Square y Central Park. Esa ubicación ordenó todo el viaje: lo primero que hicimos al llegar quedaba a pasos.' },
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
  mapa: 'ciudades/nueva-york',
  relato: 'estados-unidos/nueva-york',
  lugares,
  dias: ['Cerca del hotel', 'El Met y el barco', 'Central Park y la calle 42', 'Del Rockefeller a Brooklyn', 'El último día'],
  caminos: rutas,
  notaRecorrido: 'sin contar el crucero ni el ferry a la Estatua',
  notaDistancias: 'Central Park se mide desde el lago; el Puente de Brooklyn, hasta la mitad; el High Line, en la calle 19; la Estatua, hasta el embarcadero.',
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
      // Cinco hitos más (scripts/modelos/hitos.py). Contorno y altura: NYC Building Footprints; el origen es el centro del frente.
      // Agujas, techos, pórticos y ventanas, aproximados. Las lápidas de Trinity tienen posición inventada.
      { lugar: 'catedral', archivo: catedralGlb, punto: [-73.976738, 40.758756], rumbo: 208.17, alto: 100,
        planta: [[-17.9, 1.2], [-17.6, 44.8], [-21.2, 44.4], [-21.2, 72.8], [-16.1, 72.7], [-16.3, 93.7], [-10.1, 93.6], [-9.2, 96.4], [-9.7, 97.5], [-9.3, 99.6], [-7.1, 101.0], [-2.7, 100.3], [-2.5, 113.7], [-0.1, 116.0], [3.4, 115.9], [5.7, 113.6], [5.4, 100.2], [9.8, 100.8], [11.4, 99.5], [11.4, 95.6], [13.5, 93.3], [18.4, 93.3], [18.5, 72.3], [22.5, 72.2], [22.5, 44.1], [18.0, 44.2], [17.8, 1.2]] },
      { lugar: 'biblioteca', archivo: bibliotecaGlb, punto: [-73.98176, 40.753], rumbo: 28.93, alto: 39,
        planta: [[46.9, 87.2], [46.9, 86.8], [57.9, 86.8], [57.8, 51.8], [58.3, 51.8], [57.6, 7.7], [13.6, 7.7], [13.5, 1.2], [-13.6, 1.2], [-13.6, 7.7], [-58.1, 7.7], [-57.9, 86.7], [-47.4, 86.7], [-47.4, 87.2]] },
      { lugar: 'grandcentral', archivo: grandCentralGlb, punto: [-73.977487, 40.752384], rumbo: 119.11, alto: 47,
        planta: [[-44.8, 85.9], [44.3, 85.9], [44.0, 21.2], [42.0, 21.2], [41.6, 1.2], [-41.5, 1.2], [-41.6, 21.2], [-44.6, 21.2]] },
      { lugar: 'trinity', archivo: trinityGlb, punto: [-74.011842, 40.70787], rumbo: 31.48, alto: 84,
        planta: [[18.0, 67.27], [18.09, 64.78], [15.12, 64.63], [15.27, 60.15], [19.23, 60.37], [18.81, 42.63], [12.3, 42.79], [12.24, 15.35], [16.67, 15.51], [16.94, 10.03], [6.06, 10.1], [5.98, 0.59], [-5.9, 0.55], [-5.77, 10.06], [-15.7, 11.06], [-15.35, 15.56], [-11.4, 15.77], [-10.77, 42.26], [-14.78, 42.11], [-14.64, 39.2], [-24.17, 39.27], [-24.24, 61.97], [-14.81, 61.82], [-15.19, 59.81], [6.91, 59.72], [6.81, 62.7], [12.23, 62.49], [12.57, 67.0]] },
      { lugar: 'washington', archivo: arcoGlb, punto: [-73.997077, 40.731266], rumbo: 303.51, alto: 21,
        planta: [[9.55, 0.1], [-9.54, 0.11], [-9.6, 6.96], [9.0, 6.92]] },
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
