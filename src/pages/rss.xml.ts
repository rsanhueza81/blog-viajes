// Canal RSS con todos los rincones (para Pinterest y lectores de RSS). No se ve en el blog.
import type { APIRoute } from 'astro';
import { SITIO } from '../config';
import { rinconesPublicados } from '../lib/datos';
import { canalRss } from '../lib/rss';

export const GET: APIRoute = async ({ site, url }) => {
  const cuerpo = await canalRss({
    sitio: site!,
    ruta: url.pathname,
    titulo: 'Rincones de Roberto',
    descripcion: `${SITIO.bajada}: lugares a los que volvería, con mis fotos.`,
    rincones: await rinconesPublicados(),
  });
  return new Response(cuerpo, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
};
