// Canal RSS de los rincones: lo lee Pinterest para crear un pin por cada foto, y sirve para lectores de RSS.
// No se ve en el blog. Formato RSS 2.0 con las fotos en <media:content>, que es donde Pinterest las busca.
import { getImage } from 'astro:assets';
import { SITIO } from '../config';
import { urlRincon, type RinconConViaje } from './datos';

const esc = (t: string) =>
  t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// Mediodía de Chile del día de publicación, como en la ficha de cada rincón.
const fechaRss = (d: Date) => new Date(`${d.toISOString().slice(0, 10)}T12:00:00-03:00`).toUTCString();

/**
 * Arma el canal con los rincones dados. Cada rincón es una entrada con su portada y todas sus fotos,
 * menos las marcadas `obra: true` (cuadros y otras obras de otros autores).
 */
export async function canalRss(o: {
  sitio: URL;
  ruta: string;
  titulo: string;
  descripcion: string;
  rincones: RinconConViaje[];
}): Promise<string> {
  const entradas = await Promise.all(
    o.rincones.map(async ({ rincon }) => {
      const d = rincon.data;
      const enlace = new URL(urlRincon(rincon), o.sitio).href;
      const fotos = [
        { src: d.portada, alt: d.portadaAlt },
        ...d.fotos.filter((f) => !f.obra).map((f) => ({ src: f.src, alt: f.alt ?? f.pie ?? '' })),
      ];
      const imagenes = await Promise.all(
        fotos.map(async (f) => {
          const img = await getImage({ src: f.src, format: 'jpeg', width: Math.min(1400, f.src.width), quality: 82 });
          const { width, height } = img.attributes as { width: number; height: number };
          return `      <media:content url="${esc(new URL(img.src, o.sitio).href)}" medium="image" type="image/jpeg" width="${width}" height="${height}">${
            f.alt ? `<media:description>${esc(f.alt)}</media:description>` : ''
          }</media:content>`;
        })
      );
      return [
        '    <item>',
        `      <title>${esc(d.nombre)}</title>`,
        `      <link>${esc(enlace)}</link>`,
        `      <guid isPermaLink="true">${esc(enlace)}</guid>`,
        `      <description>${esc(d.descripcionBuscadores ?? d.resumen)}</description>`,
        ...(d.publicado ? [`      <pubDate>${fechaRss(d.publicado)}</pubDate>`] : []),
        `      <dc:creator>${esc(SITIO.autor)}</dc:creator>`,
        ...imagenes,
        '    </item>',
      ].join('\n');
    })
  );
  const propio = new URL(o.ruta, o.sitio).href;
  return `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>${esc(o.titulo)}</title>
    <link>${esc(new URL('/', o.sitio).href)}</link>
    <description>${esc(o.descripcion)}</description>
    <language>es-cl</language>
    <atom:link href="${esc(propio)}" rel="self" type="application/rss+xml" />
${entradas.join('\n')}
  </channel>
</rss>
`;
}
