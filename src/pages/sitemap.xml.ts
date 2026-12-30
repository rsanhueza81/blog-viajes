// Mapa del sitio para buscadores: la lista de todas las páginas publicadas.
// Se arma solo con los rincones y viajes que existan; no hay que mantenerlo a mano.
import type { APIRoute } from 'astro';
import { rinconesPublicados, viajesConRincones, url, urlRincon, urlViaje } from '../lib/datos';
import { ciudades } from '../lib/ciudades/publicadas';

const dia = (d: Date) => d.toISOString().slice(0, 10);

export const GET: APIRoute = async ({ site }) => {
  const [rincones, viajes] = await Promise.all([rinconesPublicados(), viajesConRincones()]);
  const publicados = rincones.map((r) => r.rincon.data.publicado).filter((d): d is Date => Boolean(d));
  const ultimo = publicados.length ? dia(new Date(Math.max(...publicados.map((d) => d.valueOf())))) : undefined;

  const paginas: { ruta: string; fecha?: string }[] = [
    { ruta: url(), fecha: ultimo },
    ...rincones.map(({ rincon }) => ({
      ruta: urlRincon(rincon),
      fecha: rincon.data.publicado ? dia(rincon.data.publicado) : undefined,
    })),
    { ruta: url('viajes'), fecha: ultimo },
    ...viajes.map(({ viaje }) => ({ ruta: urlViaje(viaje) })),
    { ruta: url('museos') },
    { ruta: url('museos/museo-picasso-malaga') },
    { ruta: url('museos/met-nueva-york') },
    { ruta: url('museos/moma-nueva-york') },
    { ruta: url('ciudades') },
    ...ciudades.map(({ ciudad }) => ({ ruta: url(ciudad.mapa) })),
    { ruta: url('sobre-mi') },
    { ruta: url('privacidad') },
  ];

  const cuerpo = paginas
    .map(({ ruta, fecha }) => {
      const loc = new URL(ruta, site).href;
      return `  <url><loc>${loc}</loc>${fecha ? `<lastmod>${fecha}</lastmod>` : ''}</url>`;
    })
    .join('\n');

  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${cuerpo}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } }
  );
};
