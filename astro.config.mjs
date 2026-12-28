// @ts-check
import { defineConfig } from 'astro/config';

// Dónde vive el sitio publicado.
// Con GitHub Pages: https://<usuario>.github.io/<repo>/
// Con dominio propio: SITE es el dominio y BASE es '/'.
const SITE = 'https://rinconesderoberto.cl';
const BASE = '/';

// Ciudades en 3D: la librería del mapa pesa cerca de 1 MB y la página la pide recién cuando termina de leerse.
// Con esto el navegador la empieza a bajar apenas abre la página (un <link rel="modulepreload"> en el encabezado).
// Se hace al final de la compilación porque el nombre del archivo cambia en cada versión.
const adelantarMapa = {
  name: 'adelantar-mapa',
  hooks: {
    'astro:build:done': async ({ dir }) => {
      const { readdir, readFile, writeFile } = await import('node:fs/promises');
      const libreria = (await readdir(new URL('_astro/', dir))).find((f) => /^ciudad3d\..*\.js$/.test(f));
      if (!libreria) return;
      const enlace = `<link rel="modulepreload" href="${BASE}_astro/${libreria}">`;
      const carpeta = new URL('ciudades/', dir);
      for (const ciudad of await readdir(carpeta, { withFileTypes: true })) {
        if (!ciudad.isDirectory()) continue;
        const pagina = new URL(`${ciudad.name}/index.html`, carpeta);
        const html = await readFile(pagina, 'utf8');
        if (!html.includes(enlace)) await writeFile(pagina, html.replace('</head>', `${enlace}</head>`));
      }
    },
  },
};

export default defineConfig({
  site: SITE,
  base: BASE,
  trailingSlash: 'always',
  // El CSS es chico: va dentro de cada página para que no bloquee la primera pintura.
  build: { inlineStylesheets: 'always' },
  integrations: [adelantarMapa],
});
