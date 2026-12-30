# Rincones: blog de viajes de Roberto

Sitio estático en Astro, publicado en GitHub Pages con GitHub Actions
(`.github/workflows/deploy.yml`). Cada push a `main` publica el sitio en
https://rinconesderoberto.cl en un par de minutos.

Todo el contenido y la interfaz están en español de Chile.

## Cómo está armado

Diseño "Galería": fotos grandes, títulos en Archivo ancho y texto de lectura en Newsreader.
Dos temas de color (variables en `src/styles/global.css`, prop `tema` de `Base.astro`):
**Pizarra** (azul grisáceo oscuro, acento ámbar) en la portada y Sobre mí; **Arena** (beige
tostado, texto oscuro, acento rojizo) en las páginas de rincones y de viajes. El mosaico se adapta
a la cantidad de rincones para no dejar huecos (`src/components/Mosaico.astro`). En la portada,
bajo el título, van los años del primer al último viaje.

- Un **viaje** agrupa varios rincones (ej. el viaje "Islandia" tiene los rincones
  "Sur de Islandia" y "Triángulo Dorado"). Es un archivo en `src/content/viajes/<id-viaje>.md`.
- Un **rincón** es una entrada del blog y vive en su propia carpeta junto a sus fotos:
  `src/content/rincones/<id-viaje>/<id-rincon>/index.md`. La URL queda `/<id-viaje>/<id-rincon>/`.
- La portada muestra todos los rincones en un mosaico (grande, el último que se publicó en el blog,
  según `publicado`; no el del viaje más reciente) y abajo los viajes.
  En "Por viaje", cada viaje muestra las portadas de sus 4 rincones más recientes (el más nuevo
  primero). Si tiene menos de 4, quedan huecos: Roberto no quiere rellenarlos con otras fotos.
- Dentro de un viaje, el orden de los rincones sale de la `fecha` de cada uno.
- En cada rincón, la portada va arriba (dentro de los márgenes, no de borde a borde) y las `fotos`
  se reparten solas a lo largo del texto (`src/lib/relato.ts`): dos verticales seguidas van de a
  par, una vertical sola va al lado del texto, y las horizontales rotan entre ancha (más que el
  texto, sin llegar a los bordes), al lado del texto y del ancho de la columna. El orden de la
  lista `fotos` es el orden en que aparecen.
- Cada rincón puede tener `lugares`: los puntos específicos del recorrido (ej. Seljalandsfoss,
  Vík). Con ellos se arma la sección "El recorrido": un mapa con puntos numerados en ese orden,
  unidos por la ruta, al final del rincón, y una lista al lado con link "Ver en Google Maps" por lugar
  (`src/components/Mapa.astro`). El mapa es de OpenStreetMap, gratis y sin cuentas, teñido con CSS
  según el tema; se carga recién cuando el lector llega a él. Las fotos (y la portada, con `portadaLugar`)
  pueden decir en qué `lugar` se sacaron: el pie muestra el número y el nombre, y al tocar el punto
  en el mapa aparece esa foto. Si un rincón no tiene `lugares`, no hay mapa.
- Un rincón puede llevar un **video corto** dentro del texto (primer caso: el Shotover Jet en
  Queenstown y Glenorchy). El archivo va en `public/videos/<id-rincon>/`, en MP4 de 720 px de ancho,
  sin sonido y sin metadatos (`ffmpeg -an -map_metadata -1`), con una imagen fija al lado para
  mostrar antes del play. En el `index.md` se escribe como HTML:
  `<figure class="video"><video controls muted loop playsinline preload="metadata" poster="...jpg">
  <source src="...mp4" type="video/mp4" /></video><figcaption>Pie</figcaption></figure>`.
  No parte solo: el lector le pone play. Uno o dos clips de 10 a 20 segundos por rincón, no más.
- El texto de los rincones va justificado y corta las palabras largas con guion según las reglas
  del español (`.prosa > p` en `src/styles/global.css`). Los nombres con enlace no se cortan, porque
  suelen estar en otro idioma.
- Si el nombre del rincón tiene una palabra de 10 letras o más (ej. "Queenstown"), el título se
  achica un poco en celular para que no se salga de la pantalla (`titulo--largo` en la página del rincón).
- Para buscadores (nada de esto se ve en las páginas): el mapa del sitio se arma solo en
  `/sitemap.xml` (`src/pages/sitemap.xml.ts`) y `public/robots.txt` apunta a él; cada rincón lleva
  una ficha JSON-LD de schema.org (`BlogPosting`) armada en la página del rincón, y la portada una
  de `Blog`. Cada rincón tiene `publicado` (el día en que salió en el blog) y cada foto un `alt`
  que describe lo que muestra; si falta el `alt`, se usa el `pie`.
  `descripcionBuscadores` (prop de `Base.astro`, y campo optativo en rincones y viajes) es la descripción que
  muestra Google bajo el resultado, de hasta unos 155 caracteres, con los nombres de lugares y obras que la gente
  busca, sacados del texto de Roberto. No se ve en el blog ni al compartir: la vista previa de WhatsApp sigue
  usando `resumen` o `descripcion`. Los títulos no se tocaron, porque el título de Google es el mismo de la
  pestaña del navegador y Roberto no quiso cambiar nada visible (28 dic 2026).
  Google Search Console: propiedad de dominio verificada el 28 dic 2026 con un registro TXT en Cloudflare
  (no borrarlo), con el mapa del sitio enviado. Se ve con la cuenta personal de Roberto.
  Otras fichas invisibles (`src/lib/fichas.ts`, 28 dic 2026): ruta de navegación (`migas` en `Base.astro`) en todas
  las páginas menos la portada; ficha de artículo en las páginas de museo (con el museo como tema) y de viaje; ficha
  de perfil en Sobre mí. Una página nueva de museo o sección lleva sus `migas`. No se agregaron TouristAttraction,
  TouristTrip ni Museum como ficha principal: Google no los usa para resultados enriquecidos.
- Pinterest (28 dic 2026): cuenta de empresa "Rincones de Roberto" (la cuenta personal de Roberto, convertida), con
  rinconesderoberto.cl reclamado por la etiqueta `p:domain_verify` de `Base.astro` (no sacarla). Pinterest crea los pines
  solo desde los canales RSS (`src/lib/rss.ts`): uno general en `/rss.xml` y uno por viaje en `/viajes/<viaje>/rss.xml`,
  cada uno conectado a un tablero con el nombre del viaje (Configuración › Crear Pines en lote). Cada rincón entra con su
  portada y todas sus fotos, en JPEG de 1400 px, con el nombre, `descripcionBuscadores` y el enlace al rincón. Las fotos de
  obras de otros autores (cuadros) llevan `obra: true` en `fotos` y quedan fuera del canal; en el blog no cambia nada.
  Un rincón nuevo de un viaje que ya existe entra solo. Un viaje nuevo necesita su tablero y conectar su canal en
  Pinterest: ofrecérselo a Roberto al publicar.
- Vista previa al compartir links (WhatsApp, etc.): cada página lleva una imagen JPEG de 1200x630
  generada con `src/lib/compartir.ts` (en un rincón, su portada). Estadísticas de visitas: Cloudflare
  Web Analytics, con el token en `src/config.ts`.
- Suscripción por correo: al final de todas las páginas hay un formulario
  (`src/components/Suscribir.astro`) que manda el correo a Buttondown (usuario en `src/config.ts`,
  plan gratis hasta 100 suscriptores). El blog no guarda correos. El aviso de cada rincón nuevo lo
  envía Roberto a mano desde Buttondown, con el texto que se le entrega al publicar. No hay envío
  automático: Roberto no lo quiere por ahora.
  Roberto lo encontró muy escondido (28 dic 2026: en celular había que bajar hasta 28 pantallas), así que
  ahora va en una banda de color (`--fondo-2`) con el botón lleno, y arriba de todas las páginas hay una
  franja fina, "Un correo por cada rincón nuevo · Suscribirme →" (`.aviso` en `Base.astro`), que baja al
  formulario (`#suscribir`). La franja cabe en una línea desde 320 px: si se cambia el texto, medirlo en
  320, 360 y 390 px. En la franja y la banda el texto va en `--texto-cuerpo` y `--texto`, no en
  `--texto-suave` ni `--acento`: sobre `--fondo-2`, en Arena, esos dos no alcanzan el contraste mínimo.
- **Privacidad y contacto** (`src/pages/privacidad.astro`, 30 dic 2026): enlazada en el pie y junto al formulario. Si se agrega
  o cambia un servicio que reciba datos de los lectores (correo, estadísticas, mapas), actualizar su texto y su fecha.
- Logo "Rincones de Roberto": en `public/marca/`, en WebP. En la cabecera va solo el dibujo, sin
  círculo ni letras, al lado del nombre (`cabecera-pizarra.webp` y `cabecera-arena.webp`); en el pie
  va el logo completo, grande y al centro (`logo-pizarra.webp` y `logo-arena.webp`). Todo en
  `src/layouts/Base.astro`. Cambia según el tema: crema con naranjo en Pizarra y verde petróleo con
  naranjo en Arena.
  El ícono de la pestaña es el dibujo sin letras dentro de un círculo azul Pizarra con borde crema,
  como el logo: `public/favicon.ico` (16, 32 y 48 px, el que buscan los navegadores por defecto) y
  `favicon-32.png` y `favicon-64.png`. Si se cambia, subir `versionIcono` en `Base.astro` para que
  los navegadores no sigan mostrando el guardado. El de la pantalla del celular (`apple-touch-icon.png`) es el dibujo
  sin letras sobre un cuadrado azul Pizarra.
- Sección **Museos** (en el menú, entre Viajes y Sobre mí): una página por museo para quien quiere
  profundizar más que en el rincón. La lista está en `src/pages/museos/index.astro` y cada museo es
  una página propia en esa carpeta (primer caso: `museo-picasso-malaga.astro`), con una descripción,
  cómo llegar con coordenadas, unas pocas obras destacadas con texto y una grilla con el resto. Sus
  fotos van en `src/assets/museos/<id>/`. Los cuadros van recortados al interior (sin marco) y preparados
  con `--sin-marca`, porque son obras de otros; las esculturas, los objetos en su sala y las vistas llevan
  la marca de Roberto. Para agregar un museo: crear su página, sumarlo a la
  lista del índice y a `src/pages/sitemap.xml.ts`. Los nombres y fechas de las obras salen de las
  cartelas fotografiadas o de la web del museo, nunca de memoria.
- Sección **Ciudades en 3D** (así se llama en el menú y en el título de su página; va entre Museos y Sobre mí; publicada el 27 dic
  2026 con Nueva York; antes se llamaba "Grandes Ciudades", y así puede aparecer en notas antiguas): el recorrido virtual de cada ciudad, en un mapa 3D con fotos
  al tocar cada lugar, recorrido guiado y distancias por las calles. La descripción va en el rincón; aquí solo una
  frase por lugar. Los dos se enlazan: `.../<ciudad>/#<lugar>` abre ese lugar en el mapa (`#recorrer` parte el
  recorrido) y "Leer en el relato" lleva al subtítulo con ese mismo id en el rincón.
  - Lo general, que no se toca al agregar una ciudad: `src/components/CiudadMapa.astro` y `src/lib/ciudad3d.ts`
    (MapLibre, con fondo en línea de OpenFreeMap).
  - Lo propio de cada ciudad: `src/lib/ciudades/<ciudad>.ts` (lugares en el orden del rincón, límites, giro, figuras) y
    `<ciudad>-rutas.json` (tramos a pie, los arma `scripts/rutas-ciudad.mjs`). Formato en `tipos.ts`; piezas para
    figuras hechas a mano en `figuras.ts`. Si falta un tramo o una foto, el build falla y dice cuál.
  - Monumentos en 3D hechos en Blender (`modelos` en la escena de la ciudad): archivo `.glb` en `src/assets/modelos/`,
    en metros y solo con formas; los colores de noche y de día salen de `src/lib/modelos3d.ts` según el nombre de cada
    pieza. Se bajan después del mapa y esconden los bloques de su `planta`; si fallan, quedan los bloques de siempre.
    `mira` en el lugar es el giro para que se vea la fachada. El primero es The Met (127 KB): alturas y techos son
    aproximados. Se arma con `scripts/modelos/met.py` (Blender como módulo de Python). Meta: menos de 300 KB.
    La Estatua de la Libertad (102 KB) parte de un escaneo de una réplica con licencia CC BY 4.0: el `credito` del modelo
    se muestra bajo las distancias y no se puede sacar. Pedestal y fuerte se hicieron aparte (`scripts/modelos/libertad.py`).
    El Empire State (26 KB) y el Top of the Rock (35 KB) salen de `scripts/modelos/torres.py`, con el contorno y la altura
    de cada retranqueo según OpenStreetMap.
    El MoMA (27 KB) y Chelsea Market (74 KB) salen de `scripts/modelos/barrio.py`, con contornos y alturas de los datos
    abiertos de la ciudad (`edificios.py`). El MoMA se mira desde el jardín, porque desde la calle lo tapa el Rockefeller.
    El Puente de Brooklyn (62 KB, `brooklyn.py`) sigue el eje oficial de sus calzadas, la torre según la carta náutica de
    NOAA y las medidas publicadas. Lleva `puente: true`, que deja de pintar sus calles sobre el agua. El Memorial (85 KB, `memorial.py`) tiene las piletas hundidas bajo el
    suelo del mapa y los haces de luz saliendo del vacío (`acompana: true`). Las piezas comunes están en `piezas.py`.
    El High Line (45 KB, `highline.py`) sigue el eje oficial completo, de Gansevoort a la calle 34, con el borde real hasta la 30; la altura
    (9 m), las columnas y las plantas son aproximadas. Pasa por el túnel de Chelsea Market, que es otro modelo: si cambia uno, revisar el
    otro. Su `planta` es un pedacito sobre la calle 22, porque no hay nada que esconder. El Barclays Center (55 KB, `barclays.py`) tiene
    exactos el contorno, la altura y la marquesina; las alturas de las franjas de acero salieron de comparar el modelo con fotos reales,
    con la cámara puesta en el mismo lugar. Por Dean y la Sexta no hubo foto, y va sin el letrero, que es una marca.
    Todos los lugares con modelo son parte del recorrido (lo pidió Roberto); solo el Chrysler y el One World Trade Center quedan como `referencia`.
    Los modelos se bajan todos a la vez y se ponen en un solo paso: agregarlos de a uno recalcula los edificios cada vez. El
    estilo del mapa avisa varias veces que está listo: se bajan una sola vez (`bajados`).
  - `recorte` en la escena (optativo): contorno que dice qué parte de la `zona` lleva edificios; el resto queda con suelo,
    agua y calles. En Nueva York, Manhattan y Brooklyn hasta el
    Barclays Center, porque Roberto llegó hasta ahí: antes de recortar, preguntarle hasta dónde llegó. Alivia las vistas que miran hacia afuera, no la de
    entrada. Para medirlo hacen falta edificios también fuera del recorte: `manhattan.json` solo trae los de la isla.
  - Un parque (Central Park): el contorno, los prados (`claros`) y los paseos (`senderos`) van pintados en el suelo, en `areas`,
    desde `nueva-york-parque.json`. Los 5.169 árboles son un modelo sin `planta` (`central-park.glb`, 40 KB): una sola forma
    repetida. Todo lo arma `scripts/modelos/parque.py` y lo comprime `comprimir-arboles.mjs`. La posición de cada árbol es
    inventada, porque la ciudad no publica los del parque; el validador revisa que ninguno caiga en agua, prados, paseos ni
    edificios. Falta sumar los hitos en 3D (fuente Bethesda, Belvedere y obelisco ya tienen su espacio despejado).
  - Recorrido por días (optativo): `dias` en la ciudad (el título de cada día) y `dia` en cada lugar. Cada día se recorre por
    separado desde su título (`#dia-3` en el enlace), y el tramo entre un día y el siguiente no se dibuja ni se suma. Nueva York va
    así, con 19 paradas en cinco días, las frases del rincón real y los 171 tramos por las calles entre todas.
    El recorrido no dice qué se hizo a pie, en metro o en bus (Roberto no lo recuerda y pidió que no importe): muestra la
    distancia por las calles entre paradas, sin más. No volver a poner "a pie" ni "en metro" en lo que cuenta su viaje; sí se
    puede en la herramienta para medir entre dos lugares, que es un dato para el lector.
    Cada día parte con su portada: una ficha sin fotos con el título y las paradas, y el mapa casi desde arriba con la ruta del día.
  - Optativos de cada lugar (`ciudad3d.ts`): `hora` ('noche' o 'dia': al abrirlo el mapa se pone como estaba en la visita; en Nueva
    York cada día parte de día y termina de noche), y `paseo` (trazado de un paseo en barco, punteado; al abrir el lugar
    se ve entero). El crucero de Nueva York pasa por los seis puntos donde las fotos de Roberto guardaron la ubicación.
  - El hotel va como `referencia` ("Nuestro hotel") porque Roberto lo pidió.
  - Fotos del recorrido: Roberto quiere que no repitan las del rincón. Se buscan primero entre las que no entraron (en Nueva
    York, la carpeta `04 Reserva` de su computador) y van en `src/assets/ciudades/<ciudad>/`, preparadas con el mismo script.
    En cada parada, primero la que identifica el lugar por fuera y después el interior o el detalle; ninguna se repite entre
    paradas, y las del rincón o de las páginas de museo se usan solo donde no hay otra. En ninguna puede aparecer Roberto
    (lo pidió): si una foto tiene a alguien en primer plano, se recorta o se cambia.
  - Catedral de San Patricio, Biblioteca Pública, Grand Central, Trinity Church y el arco de Washington Square salen de
    `scripts/modelos/hitos.py` (45 KB entre los cinco). `contorno.py` deja en `hitos.json` el contorno oficial de cada uno en metros
    y anota contorno, vecinos y calles para el validador. Son siluetas: agujas, techos, pórticos y ventanas son aproximados, y las
    lápidas de Trinity tienen posición inventada. Faltan el Puente de Manhattan (Dumbo), la fuente Bethesda y el Bow Bridge.
  - Para probar sin el mapa real: `scripts/probar-ciudad/`. Las cuadras que trae son inventadas: antes de mostrarle a
    Roberto un modelo 3D, probarlo con calles y edificios reales (`datos-nueva-york.py` arma los de Manhattan) y revisar que
    no pise calzadas ni vecinos. Partir siempre del contorno oficial del edificio, nunca de una estimación.
  - Carga del mapa: `python3 scripts/probar-ciudad/carga.py ciudades/nueva-york` dice cuánto demora y cuánto pesan los modelos.
    Medir antes y después de agregar uno o de tocar `ciudad3d.ts`.
  - Para que cargue antes en el celular (Roberto avisó que no cargaba muy rápido, 28 dic 2026): en celular el mapa parte
    directo en la vista de entrada, sin el vuelo desde arriba (`directo` en `ciudad3d.ts`; en computador el vuelo sigue), con
    lo que pide 28 piezas al servidor del mapa en vez de 54. Los modelos se piden cuando el mapa ya se dibujó
    (`mapaDibujado`), para no competir con él por la conexión: por eso `carga.py`, que espera hasta el último modelo, subió de
    12 a 14,6 s; es lo esperado. La página empieza a bajar la librería del mapa apenas abre (`adelantarMapa` en
    `astro.config.mjs`) y abre antes la conexión con el servidor del mapa (`preconnect` en `[ciudad].astro`). Mientras tanto
    se ve la portada de la ciudad (`espera` en `CiudadMapa.astro`). Nada de esto se pudo medir en un teléfono real desde la
    sesión: lo confirma Roberto. Si sigue lento, lo siguiente es cargar los árboles y los modelos lejanos solo al acercarse.
  - Validación de los modelos 3D: `node scripts/modelos/validar.mjs <ciudad>` los compara con el contorno, la altura, las
    calles y los vecinos reales, anotados en `scripts/modelos/contornos/<ciudad>.json` (formato en el mismo script). Si uno
    no pasa, no se muestra ni se publica.
  - La portada de cada ciudad es siempre una captura de su propio mapa, de noche, sin puntos ni botones, y en la misma
    proporción (`src/assets/ciudades/<ciudad>.jpg`). Nunca una foto: Roberto quiere que todas se vean parejas. La saca
    `scripts/probar-ciudad/portada.py <ciudad> <lon> <lat> <zoom> <inclinación> <giro>`, con un monumento modelado que se
    reconozca al centro (Nueva York: el Empire State desde el sur, `-73.9848 40.7503 15.55 63 29`). Esa misma imagen se ve
    en el recuadro del mapa mientras carga.
  - Páginas: `src/pages/ciudades/index.astro` (portada de la sección) y `[ciudad].astro` (una por ciudad, en
    `/ciudades/<ciudad>/`). Las ciudades publicadas están en `src/lib/ciudades/publicadas.ts`: al sumar una ahí, aparece en la
    portada, tiene su página y entra al mapa del sitio. El `mapa` de la ciudad tiene que ser `ciudades/<id>`, y una con
    `ejemplo: true` no se deja publicar.
  - En el rincón de esa ciudad va `ciudad: <id>` en el encabezado del `index.md`: muestra la invitación "Recorre la ciudad en
    el mapa" antes del texto (`src/pages/[viaje]/[rincon].astro`). Rincón y recorrido se publican el mismo día.
  - Londres (`londres.ts`, `londres-rutas.json` y su portada) es un ejemplo inventado que quedó guardado, sin publicar: cuando
    llegue el rincón real de Londres, rehacerlo desde cero con el texto y las fotos de Roberto.
  - Para probar una ciudad antes de publicarla: una página aparte con la prop `oculta` de `Base.astro` (pide a los buscadores
    que no la muestren), fuera de `publicadas.ts`, y solo si Roberto lo aprueba. Oculta no es privada.
  - Con cinco secciones, el menú en celular se reparte a todo el ancho y la letra baja un poco en pantallas de 360 px o menos
    (`nav` en `Base.astro`). Con "Ciudades en 3D" cabe en una línea desde 320 px, con unos 10 px entre secciones: no queda
    espacio para nombres más largos. Si se suma una sexta o se alarga un nombre, medirlo en 320, 360 y 390 px.
- Nombre, bajada y autor del blog: `src/config.ts`.
- Dominio y ruta base: `astro.config.mjs` (`SITE` y `BASE`).

## Agregar un viaje nuevo

```md
---
titulo: Islandia
pais: Islandia            # opcional; se muestra en cada rincón
inicio: 2025-07-01
fin: 2025-07-15           # opcional
descripcion: Una línea sobre el viaje.   # opcional
descripcionBuscadores: "Versión corta para Google, hasta unos 155 caracteres."   # opcional; no se ve en el blog
---
```

## Agregar un rincón

1. Preparar las fotos SIEMPRE con el script, nunca subir las originales del celular:
   `node scripts/preparar-fotos.mjs src/content/rincones/<viaje>/<rincon> foto1.jpg foto2.jpg ...`
   Endereza, achica a 2400 px y borra los metadatos, incluida la ubicación GPS.
   También les pone la marca de autor: un cerro con sol y las iniciales RST, chica, en la esquina
   inferior derecha (`scripts/marca.mjs`). El color sale solo: blanca con sombra, o gris oscuro si esa
   esquina de la foto es muy clara. Con `--sin-marca` no la pone: usarlo solo en cuadros y otras obras
   planas recortadas al interior (ej. los cuadros del Museo Picasso), donde la marca caería sobre la obra y
   se leería como firmarla. Las esculturas y los objetos fotografiados en su sala (ej. la tumba de Perneb, el
   Fiat 500 del MoMA) y las vistas de salas, fachadas y jardines sí llevan la marca: el encuadre es de
   Roberto (acordado el 28 dic 2026; él notó que en museos casi ninguna foto la tenía). Las fotos publicadas antes de la marca se marcaron con
   `scripts/marcar-publicadas.mjs`, que anota las ya marcadas en `scripts/marca/marcadas.json`.
   El repo es público, así que esto no es opcional.
   Si vienen en HEIC (iPhone), sharp no las lee: convertirlas antes a JPEG con
   `pip install pillow-heif` y Pillow, y después pasarlas por el script.
2. Crear `index.md` en esa carpeta:

```md
---
nombre: Sur de Islandia           # va en letras grandes
fecha: 2025-07-03
publicado: 2026-12-06             # día en que se publica en el blog
viaje: islandia              # id del archivo en src/content/viajes
pais: Islandia                    # opcional, solo si es distinto al del viaje
resumen: Una o dos frases para buscadores y redes.
descripcionBuscadores: "Hasta unos 155 caracteres, con los lugares que la gente busca"   # opcional; solo para Google
portada: ./portada.jpg
portadaAlt: Descripción breve de la foto principal
portadaLugar: Seljalandsfoss      # opcional, uno de los nombres de `lugares`
portadaRecorte: top               # opcional (center, top o bottom): qué parte de la portada queda en la imagen al compartir y en el mosaico de la portada del blog; útil si es vertical
lugares:                          # opcional; en el orden del recorrido, arman el mapa
  - nombre: Seljalandsfoss
    coordenadas: [63.6156, -19.9886]   # [latitud, longitud]
  - nombre: Skógafoss
    coordenadas: [63.5321, -19.5114]
fotos:                            # se intercalan solas en el texto (ver arriba)
  - src: ./02-skogafoss.jpg
    lugar: Skógafoss              # opcional, uno de los nombres de `lugares`
    pie: Pie de foto opcional
    alt: Qué muestra la foto, en una frase (no se ve; es para buscadores y lectores de pantalla)
borrador: false                   # true = no se publica
---

El primer párrafo sale más grande: que diga qué es el rincón y por qué vale la pena.
Después, el texto en markdown. Se pueden usar ## subtítulos, > citas y listas.
```

3. Revisar con `npm run build` que compile sin errores. Si una foto dice un `lugar` que no está en
   `lugares`, el build falla y dice cuál.
4. Mostrarle a Roberto la maqueta (ver "Cómo trabaja Roberto un rincón") y esperar su ok.
5. Commit en español describiendo la entrada (ej. "Agrega rincón Sur de Islandia al viaje Islandia")
   y push a `main`.
6. Entregarle a Roberto el aviso para los suscriptores, listo para pegar en Buttondown: asunto
   "Nuevo rincón: <nombre>" y un cuerpo corto con sus palabras y el link al rincón.

## Cómo trabaja Roberto un rincón (acordado)

Sus viajes ya los hizo: trae fotos y recuerdos, no escribe en vivo.

1. Entrega las fotos de cada rincón numeradas y con el lugar en el nombre del archivo, con dos
   dígitos para que se ordenen bien: `01 Seljalandsfoss.jpg`, `02 Skógafoss.jpg`. Idealmente desde
   una carpeta del computador (calidad completa y con ubicación GPS).
2. Con eso se arman los `lugares` y el mapa. Coordenadas: primero las de la foto original
   (`python3 scripts/leer-ubicacion.py fotos...`), si no las tiene, las del lugar conocido. Solo
   lugares públicos (atracciones, pueblos, miradores), nunca casas. Un alojamiento va solo si
   Roberto lo pide para recomendarlo (ej. Riverside Apartments en Isla de Skye). Se le muestra
   el mapa para que confirme que cada punto está bien antes de seguir.
3. Se le hacen dos o tres preguntas cortas por foto (qué hacía ahí, qué recuerda, algún dato útil).
   Conviene pedir de entrada algún dato práctico, contado como experiencia suya: cómo llegaron, cuánto
   demoraron, qué hubo que reservar. Es lo que la gente busca en Google, y no convierte el texto en guía.
4. Al final, después de las preguntas por foto, se le pregunta por cuatro secciones optativas.
   Cada una se incluye solo si tiene contenido; si responde "no" o "nada", esa sección no va
   (nunca se rellena ni se inventa):
   - **Una anécdota**: ¿pasó algo divertido o alguna anécdota?
   - **Para comer y tomar**: ¿algún plato o licor típico que valga la pena comentar? ¿Tiene foto?
     (si la hay, se agrega a `fotos`).
   - **Lo que quedó pendiente**: ¿algo que faltó hacer?
   - **¿Volvería?**: una reflexión corta de si volvería a este lugar y por qué.
   Van al final del texto del rincón, en ese orden, cada una como subtítulo `##`.
5. Con sus respuestas se arma un texto preliminar con sus palabras; él lo corrige y complementa.
6. Revisión final con maqueta, SIEMPRE antes de publicar: se le manda la vista previa del rincón
   completo en formato celular (390 px de ancho, página entera, con las fotos cargadas), más la de
   computador y la portada. Se publica solo cuando él da el ok explícito ("publica"). Si pide
   cambios, se corrige y se le muestra la maqueta de nuevo. Nunca publicar directo.

## Redacción de los rincones (acordado, 28 dic 2026)

Roberto encontró que el texto salía básico y vago. Aprobó el estilo de la corrección de Nueva York: al armar o corregir un
rincón se escribe así.

- Nada de adjetivos comodín solos: "muy lindo", "hermoso", "impresionante", "muy buen lugar", "buena energía", "un buen juego
  de colores". Decir qué se veía, qué había o qué pasó. Si queda alguno, que sea porque él lo dijo y no hay más detalle.
- Nombres en vez de genéricos: la obra, la sala, la escultura, el plato. "La persistencia de la memoria", no "el cuadro de
  Dalí"; "el lago con el Bow Bridge", no "las zonas con agua".
- Verbos con contenido en vez de "es", "hay" y "tiene" uno tras otro.
- No repetir la misma comparación o muletilla más de dos veces por rincón (en Nueva York era "de película", cuatro veces), y
  variar los arranques de frase.
- Primera persona, no instrucciones al lector como en una guía ("estacionas, caminas y llegas"). Los consejos van como
  experiencia propia.
- Un mirador o un paisaje siempre dice qué se veía.
- De dónde sale el detalle, en este orden: sus palabras, lo que se ve en sus fotos y sus páginas de museo. Nunca de memoria
  ni de guías. Lo que salga de las fotos y no de sus palabras se le lista al mostrarle el texto, para que lo quite si no le
  suena.
- Si una frase solo dice que algo era lindo y no hay de dónde sacar más, se le pregunta qué veía, qué había o por qué le
  gustó. En las preguntas por foto conviene pedirlo de entrada.
- Antes de mostrarle el texto, contar los comodines ("muy", "buen/buena", "lindo/hermoso/bonito/bello", "hay") y bajarlos.
  Referencia: Nueva York quedó con 2 "muy" y 1 "buen" en 1.400 palabras; antes tenía 7 y 8.
- Las frases de las fichas de Ciudades en 3D salen del rincón: si cambia el texto del rincón, se actualizan también.
- Queenstown y Glenorchy se corrigió igual el 28 dic 2026 (de 15 "muy", 11 "buen" y 15 "hay" a 0, 2 y 3), y Costa Sur de
  Islandia también: salió el tono de guía ("estacionas", "lleva", "no te acerques") y los párrafos de una línea se juntaron
  (de 30 a 16). Ojo con eso: sin marcas, las fotos se reparten según la cantidad de párrafos, así que al juntar párrafos
  hay que poner las marcas `<!-- foto -->` (una por grupo de fotos, en el orden de `fotos`) y revisar la maqueta.
  Faltan dos: Málaga, Ronda y Granada, e Isla de Skye. Se corrigen cuando Roberto lo pida, de a uno y mostrándole el antes
  y el después.

## Reglas

- El texto de los rincones es de Roberto: ordenar y corregir está bien, inventar experiencias no.
  Si falta algo (fecha, lugar), preguntar.
- No agregar dependencias ni cambiar el diseño sin que lo pida.
- El viaje y los rincones de ejemplo (`ejemplo-costa-central`) se borran cuando llegue el primer
  viaje real.
