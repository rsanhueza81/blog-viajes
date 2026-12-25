// Piezas para armar a mano, con bloques, lo que no funciona como edificio (una estatua, una torre, un arco).
// Medidas en metros. Se usan al compilar, desde el archivo de cada ciudad.
const M_LAT = 111320;
export type Punto = [number, number]; // [lon, lat]

/** Color en cada versión del mapa. */
export type Color = { noche: string; dia: string };
export const COLORES = {
  piedra: { noche: '#75808a', dia: '#d9c8aa' },
  cobre: { noche: '#68b8a0', dia: '#5f9a86' },
  oro: { noche: '#ffc94d', dia: '#e2a33a' },
  metal: { noche: '#8d99a6', dia: '#8a8f94' },
  // Para monumentos en medio de edificios: de noche van iluminados, si no se pierden.
  iluminada: { noche: '#ecc27e', dia: '#c8704a' },
  blanca: { noche: '#d6e6f5', dia: '#4f6b82' },
  celeste: { noche: '#86bfe8', dia: '#3f7fb5' },
  luz: { noche: '#a9d4ff', dia: '#2f6fae' },
} satisfies Record<string, Color>;

/** Contorno: polígono regular de `lados` lados y `r` metros de radio, corrido `dx` al este y `dy` al norte. */
export function contorno([lon, lat]: Punto, r: number, lados: number, giro = 0, dx = 0, dy = 0): number[][] {
  const mLon = M_LAT * Math.cos((lat * Math.PI) / 180);
  return Array.from({ length: lados + 1 }, (_, i) => {
    const a = giro + ((i % lados) * 2 * Math.PI) / lados;
    return [+(lon + (dx + r * Math.cos(a)) / mLon).toFixed(7), +(lat + (dy + r * Math.sin(a)) / M_LAT).toFixed(7)];
  });
}

/** Un bloque desde `base` hasta `alto` metros. */
export const bloque = (borde: number[][], base: number, alto: number, color: Color) => ({
  type: 'Feature' as const,
  properties: { base: +base.toFixed(1), alto: +alto.toFixed(1), ...color },
  geometry: { type: 'Polygon' as const, coordinates: [borde] },
});

/** Grupo de bloques con la misma opacidad. Tocarlo abre la ficha de `lugar`. `acompana`: sigue ahí cuando llega el modelo. */
export type Figura = { lugar: string; opacidad: number; acompana?: boolean; bloques: ReturnType<typeof bloque>[] };

/** Haz de luz que se apaga hacia arriba, para marcar algo que ya no está o que es plano. */
export function haz(lugar: string, bases: Punto[], { alto = 880, radio = 17, giro = 0.6, acompana = false } = {}): Figura[] {
  const tramos = [0.62, 0.52, 0.42, 0.32, 0.23, 0.15, 0.09, 0.04];
  const t = alto / tramos.length;
  return tramos.map((opacidad, i) => ({
    lugar,
    opacidad,
    acompana,
    bloques: bases.map((b) => bloque(contorno(b, radio, 4, giro), i * t, (i + 1) * t, COLORES.luz)),
  }));
}

/** Rectángulo de `largo` por `ancho` metros, con el lado largo hacia `rumbo` (grados, 0 = norte), corrido
 *  `avance` metros en esa dirección. Para puentes, muros y todo lo que tiene una orientación. */
export function rectangulo([lon, lat]: Punto, largo: number, ancho: number, rumbo: number, avance = 0): number[][] {
  const mLon = M_LAT * Math.cos((lat * Math.PI) / 180);
  const r = (rumbo * Math.PI) / 180;
  const p = (a: number, l: number) => [
    +(lon + (a * Math.sin(r) + l * Math.cos(r)) / mLon).toFixed(7),
    +(lat + (a * Math.cos(r) - l * Math.sin(r)) / M_LAT).toFixed(7),
  ];
  const [a, b] = [avance - largo / 2, avance + largo / 2];
  const l = ancho / 2;
  return [p(a, -l), p(b, -l), p(b, l), p(a, l), p(a, -l)];
}

/** Aro vertical (una rueda, un arco): `rumbo` es hacia dónde mira el plano del aro. */
export function aro(centro: Punto, radio: number, altoCentro: number, rumbo: number, grosor: number, color: Color, partes = 56) {
  return Array.from({ length: partes }, (_, i) => {
    const [a, b] = [(i * 2 * Math.PI) / partes, ((i + 1) * 2 * Math.PI) / partes];
    const [x0, x1] = [radio * Math.cos(a), radio * Math.cos(b)];
    const [z0, z1] = [altoCentro + radio * Math.sin(a), altoCentro + radio * Math.sin(b)];
    return bloque(
      rectangulo(centro, Math.abs(x1 - x0) + grosor, grosor, rumbo, (x0 + x1) / 2),
      Math.max(0, Math.min(z0, z1) - grosor / 2),
      Math.max(z0, z1) + grosor / 2,
      color
    );
  });
}
