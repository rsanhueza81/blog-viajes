// Un canal RSS por viaje (/viajes/<viaje>/rss.xml), para que cada viaje tenga su tablero en Pinterest.
// No se ve en el blog.
import type { APIRoute, GetStaticPaths } from 'astro';
import { viajesConRincones, type RinconConViaje, type Viaje } from '../../../lib/datos';
import { canalRss } from '../../../lib/rss';

export const getStaticPaths: GetStaticPaths = async () => {
  const viajes = await viajesConRincones();
  return viajes.map(({ viaje, rincones }) => ({ params: { viaje: viaje.id }, props: { viaje, rincones } }));
};

export const GET: APIRoute = async ({ site, url, props }) => {
  const { viaje, rincones } = props as { viaje: Viaje; rincones: RinconConViaje[] };
  const cuerpo = await canalRss({
    sitio: site!,
    ruta: url.pathname,
    titulo: `Rincones de Roberto: ${viaje.data.titulo}`,
    descripcion: viaje.data.descripcionBuscadores ?? viaje.data.descripcion ?? `Rincones de ${viaje.data.titulo}`,
    rincones,
  });
  return new Response(cuerpo, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
};
