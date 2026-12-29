import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Un viaje agrupa varios rincones. Ej.: el viaje "Islandia" tiene los rincones
// "Sur de Islandia" y "Triángulo Dorado".
const viajes = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/viajes' }),
  schema: z.object({
    titulo: z.string(),
    pais: z.string().optional(),
    inicio: z.coerce.date(),
    fin: z.coerce.date().optional(),
    descripcion: z.string().optional(),
    // Versión corta para el resultado de Google (hasta unos 155 caracteres). No se ve en el blog. Opcional.
    descripcionBuscadores: z.string().optional(),
  }),
});

// Cada rincón vive en su propia carpeta: rincones/<viaje>/<rincon>/index.md
// con sus fotos al lado.
const rincones = defineCollection({
  loader: glob({ pattern: '*/*/index.md', base: './src/content/rincones' }),
  schema: ({ image }) =>
    z.object({
      nombre: z.string(),
      fecha: z.coerce.date(),
      // Día en que se publicó en el blog (para buscadores). Opcional.
      publicado: z.coerce.date().optional(),
      viaje: reference('viajes'),
      // Si el rincón está en otro país que el resto del viaje.
      pais: z.string().optional(),
      resumen: z.string(),
      // Descripción para el resultado de Google (hasta unos 155 caracteres). No se ve en el blog ni al compartir. Opcional.
      descripcionBuscadores: z.string().optional(),
      portada: image(),
      portadaAlt: z.string().default(''),
      // Lugar de la portada (nombre de uno de los `lugares`), opcional.
      portadaLugar: z.string().optional(),
      // Qué parte de la portada conservar en la imagen al compartir (1200x630). Útil si es vertical.
      portadaRecorte: z.enum(['center', 'top', 'bottom']).default('center'),
      // Lugares específicos del rincón, en el orden del recorrido: forman el mapa.
      lugares: z
        .array(
          z.object({
            nombre: z.string(),
            // [latitud, longitud]
            coordenadas: z.tuple([z.number().min(-90).max(90), z.number().min(-180).max(180)]),
          })
        )
        .default([]),
      fotos: z
        .array(
          z.object({
            src: image(),
            pie: z.string().optional(),
            // Descripción de lo que muestra la foto, para buscadores y lectores de pantalla. No se ve.
            alt: z.string().optional(),
            // Nombre de uno de los `lugares`, opcional.
            lugar: z.string().optional(),
            // Foto de una obra de otro autor, como un cuadro: queda fuera del canal RSS y de Pinterest. No cambia nada en el blog.
            obra: z.boolean().default(false),
          })
        )
        .default([]),
      // Si el rincón es de una ciudad con recorrido en Ciudades en 3D: su id (ej. nueva-york). Muestra la invitación al mapa.
      ciudad: z.string().optional(),
      borrador: z.boolean().default(false),
    }),
});

export const collections = { viajes, rincones };
