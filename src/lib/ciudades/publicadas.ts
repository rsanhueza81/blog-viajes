// Las ciudades publicadas en la sección Grandes Ciudades, en el orden en que se muestran.
// Para sumar una: crear su archivo en esta carpeta (ver nueva-york.ts), su portada en src/assets/ciudades/<ciudad>.jpg
// (una captura de su propio mapa, de noche, sin puntos ni botones) y agregarla aquí. Con eso aparece en la portada de la
// sección, tiene su página en /ciudades/<ciudad>/ y entra al mapa del sitio.
import type { ImageMetadata } from 'astro';
import type { Ciudad } from './tipos';
import { nuevaYork } from './nueva-york';
import portadaNuevaYork from '../../assets/ciudades/nueva-york.jpg';

export const ciudades: { ciudad: Ciudad; portada: ImageMetadata }[] = [{ ciudad: nuevaYork, portada: portadaNuevaYork }];

export const ciudadPublicada = (id: string) => ciudades.find((c) => c.ciudad.id === id);
