// Fichas para buscadores (JSON-LD de schema.org). No se ven en las páginas ni al compartir.
import { SITIO } from '../config';
import { url } from './datos';

/** Una miga de la ruta de navegación: nombre y ruta dentro del sitio (con `url()`). */
export type Miga = { nombre: string; ruta: string };

/** El autor del blog, con su página Sobre mí. */
export const autor = (sitio: URL) => ({
  '@type': 'Person',
  name: SITIO.autor,
  url: new URL(url('sobre-mi'), sitio).href,
});

/**
 * Ruta de navegación para Google: Rincones › … › página actual. Google la puede mostrar en el
 * resultado en vez de la dirección. La portada no lleva, porque es el comienzo de la ruta.
 */
export function fichaMigas(sitio: URL, migas: Miga[]) {
  const todas = [{ nombre: SITIO.titulo, ruta: url() }, ...migas];
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: todas.map((m, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: m.nombre,
      item: new URL(m.ruta, sitio).href,
    })),
  };
}

/**
 * Ficha de artículo para las páginas de museo y de viaje (los rincones tienen la suya, BlogPosting).
 * `sobre` dice de qué trata, por ejemplo el museo.
 */
export function fichaArticulo(o: {
  sitio: URL;
  ruta: string;
  titulo: string;
  descripcion: string;
  imagen?: { src: string };
  sobre?: Record<string, unknown>;
}) {
  const direccion = new URL(o.ruta, o.sitio).href;
  return {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: o.titulo,
    description: o.descripcion,
    inLanguage: SITIO.idioma,
    url: direccion,
    mainEntityOfPage: direccion,
    ...(o.imagen && { image: new URL(o.imagen.src, o.sitio).href }),
    author: autor(o.sitio),
    publisher: { '@type': 'Person', name: SITIO.autor },
    isPartOf: { '@type': 'Blog', name: SITIO.titulo, url: new URL(url(), o.sitio).href },
    ...(o.sobre && { about: o.sobre }),
  };
}

/** Museo como tema de una página de museo. */
export const museo = (nombre: string, ciudad: string, pais: string) => ({
  '@type': 'Museum',
  name: nombre,
  address: { '@type': 'PostalAddress', addressLocality: ciudad, addressCountry: pais },
});
