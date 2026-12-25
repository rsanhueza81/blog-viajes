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

/** Grupo de bloques con la misma opacidad. Tocarlo abre la ficha de `lugar`. */
export type Figura = { lugar: string; opacidad: number; bloques: ReturnType<typeof bloque>[] };

/** Haz de luz que se apaga hacia arriba, para marcar algo que ya no está o que es plano. */
export function haz(lugar: string, bases: Punto[], alto = 880, radio = 17): Figura[] {
  const tramos = [0.62, 0.52, 0.42, 0.32, 0.23, 0.15, 0.09, 0.04];
  const t = alto / tramos.length;
  return tramos.map((opacidad, i) => ({
    lugar,
    opacidad,
    bloques: bases.map((b) => bloque(contorno(b, radio, 4, 0.6), i * t, (i + 1) * t, COLORES.luz)),
  }));
}
