import type { Escena, LugarCiudad } from '../ciudad3d';

/** `fotos`: rutas dentro de src/content/rincones/, en orden; la primera es la del punto en el mapa. */
export type Lugar = LugarCiudad & { fotos?: { src: string; alt: string }[] };

export type Ciudad = {
  id: string;
  nombre: string;
  // Mientras sea una prueba: marca las fotos como "Foto de ejemplo".
  ejemplo?: boolean;
  // Rutas de las dos páginas que se enlazan entre sí.
  mapa: string;
  relato: string;
  // En el orden en que se cuentan en el rincón: es el orden del recorrido guiado.
  // Los de `referencia` van al final y no entran en el recorrido.
  lugares: Lugar[];
  // Optativo: título de cada día del viaje. Con esto el recorrido va por capítulos (cada lugar dice su `dia`),
  // y el tramo entre el último lugar de un día y el primero del siguiente no se camina ni se suma.
  dias?: string[];
  // Tramos a pie por las calles, "desde-hasta" (scripts/rutas-ciudad.mjs).
  caminos: Record<string, { metros: number; segundos: number; camino: number[][] }>;
  notaRecorrido?: string;
  notaDistancias?: string;
  escena: Escena;
};

export const recorridoDe = (c: Ciudad) => c.lugares.filter((l) => !l.referencia);
