// Marca de autor en las fotos del blog: un cerro con sol y las iniciales RST,
// chica, en la esquina inferior derecha. El color se elige solo según la zona
// donde cae: blanca con una sombra suave sobre fondos medios u oscuros, y gris
// oscuro cuando esa esquina de la foto es muy clara.
//
// El dibujo está en scripts/marca/rst.png (blanco sobre negro; se usa como máscara).

import sharp from 'sharp';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const MASCARA = path.join(path.dirname(fileURLToPath(import.meta.url)), 'marca', 'rst.png');
const ALTO = 0.045; // alto de la marca, como parte del lado más largo de la foto
const MARGEN = 0.018; // distancia a los bordes, igual
const CLARO = 150; // sobre este brillo promedio (0 a 255) de la esquina, la marca va oscura
const BLANCO = { r: 255, g: 255, b: 255 };
const OSCURO = { r: 35, g: 31, b: 26 };

/** Recibe una imagen (ruta o buffer) ya enderezada y devuelve un buffer PNG con la marca puesta. */
export async function ponerMarca(entrada) {
  const base = sharp(entrada);
  const { width: W, height: H } = await base.metadata();
  const lado = Math.max(W, H);
  const alto = Math.max(24, Math.round(lado * ALTO));
  const margen = Math.round(lado * MARGEN);

  const mascara = await sharp(MASCARA).resize({ height: alto }).greyscale().raw().toBuffer({ resolveWithObject: true });
  const ancho = mascara.info.width;
  const left = W - margen - ancho;
  const top = H - margen - alto;
  if (left < 0 || top < 0) return base.png().toBuffer(); // foto demasiado chica: sin marca

  // Brillo promedio de la zona donde va la marca.
  // (stats() mide la imagen de entrada, no el resultado de extract: por eso se recorta primero.)
  const recorte = await sharp(entrada).extract({ left, top, width: ancho, height: alto }).greyscale().raw().toBuffer();
  const brillo = recorte.reduce((suma, v) => suma + v, 0) / recorte.length;
  const clara = brillo > CLARO;
  const color = clara ? OSCURO : BLANCO;

  const capa = (rgb, alfa) =>
    sharp({ create: { width: ancho, height: alto, channels: 3, background: rgb } })
      .joinChannel(alfa, { raw: { width: ancho, height: alto, channels: 1 } })
      .png()
      .toBuffer();

  const opacidad = (buf, f) => Buffer.from(buf.map((v) => Math.round(v * f)));
  const capas = [];
  if (!clara) {
    // Sombra suave para que el blanco se lea sobre cualquier fondo.
    const difusa = await sharp(mascara.data, { raw: { width: ancho, height: alto, channels: 1 } })
      .blur(Math.max(1, alto * 0.03))
      .raw()
      .toBuffer();
    capas.push({
      input: await capa({ r: 0, g: 0, b: 0 }, opacidad(difusa, 0.45)),
      left,
      top: top + Math.max(1, Math.round(alto / 60)),
    });
  }
  capas.push({ input: await capa(color, opacidad(mascara.data, 0.88)), left, top });
  return base.composite(capas).png().toBuffer();
}
