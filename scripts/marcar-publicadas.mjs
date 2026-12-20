// Pone la marca de autor a fotos que ya están en el repo (las que se publicaron antes
// de que existiera la marca). Las nuevas la reciben solas en preparar-fotos.mjs.
//
// Uso: node scripts/marcar-publicadas.mjs <foto1.jpg> [foto2.jpg ...]
// Anota cada foto marcada en scripts/marca/marcadas.json y no la vuelve a marcar.

import sharp from 'sharp';
import { readFile, writeFile } from 'node:fs/promises';
import { ponerMarca } from './marca.mjs';

const REGISTRO = new URL('./marca/marcadas.json', import.meta.url);
const hechas = new Set(JSON.parse(await readFile(REGISTRO, 'utf8').catch(() => '[]')));

for (const foto of process.argv.slice(2)) {
  if (hechas.has(foto)) {
    console.log(`${foto}  ya tenía marca`);
    continue;
  }
  const original = await readFile(foto);
  await sharp(await ponerMarca(original)).jpeg({ quality: 90, mozjpeg: true }).toFile(foto);
  hechas.add(foto);
  console.log(`${foto}  marcada`);
}
await writeFile(REGISTRO, JSON.stringify([...hechas].sort(), null, 2) + '\n');
