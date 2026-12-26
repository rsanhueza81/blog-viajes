// Monumentos modelados en Blender (.glb livianos) puestos dentro del mapa de una gran ciudad.
// Se carga aparte y solo si la ciudad tiene modelos, para no hacer más pesadas a las otras.
// El archivo trae solo formas: el color de cada pieza sale de aquí, según su nombre y la versión del mapa.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import type { CustomLayerInterface, Map as Mapa } from 'maplibre-gl';
import type { Modelo, Modo } from './ciudad3d';

// `luz: true`: la pieza brilla con luz propia (ventanas de noche). `foco`: cuánto la aclaran los focos, de 0 a 1.
type Color = { color: string; luz?: boolean; foco?: number };
const COLORES: Record<string, Record<Modo, Color>> = {
  piedra: { noche: { color: '#f0c98e' }, dia: { color: '#efe5d2' } },
  cornisa: { noche: { color: '#b08f63' }, dia: { color: '#cdc1ab' } },
  grada: { noche: { color: '#a98f6d' }, dia: { color: '#cfc8bb' } },
  vidrio: { noche: { color: '#ffd98f', luz: true }, dia: { color: '#53626e' } },
  vidrio2: { noche: { color: '#5f5a4e', luz: true }, dia: { color: '#8fb3c2' } },
  techo: { noche: { color: '#4a5866' }, dia: { color: '#cbc3b4' } },
  muro: { noche: { color: '#5b6671' }, dia: { color: '#ddd3c1' } },
  rojo: { noche: { color: '#d8382f', luz: true }, dia: { color: '#c9302a' } },
  lona: { noche: { color: '#3f5a68' }, dia: { color: '#4d7484' } },
  pileta: { noche: { color: '#3a444e' }, dia: { color: '#5a5f63' } },
  agua: { noche: { color: '#5f8ea6', luz: true }, dia: { color: '#9cc3d3' } },
  // Estatua de la Libertad. `cobre` va suavizado: los pliegues se ven redondos y no en facetas.
  cobre: { noche: { color: '#9fe8d2', foco: 0.3 }, dia: { color: '#7fb9a2' } },
  oro: { noche: { color: '#ffc94d', luz: true }, dia: { color: '#e2a33a' } },
  sillar: { noche: { color: '#c79f78' }, dia: { color: '#d9c3ab' } },
  muralla: { noche: { color: '#8b8076' }, dia: { color: '#bfb3a3' } },
  terraza: { noche: { color: '#6f7780' }, dia: { color: '#d3cabb' } },
  hueco: { noche: { color: '#ffd98f', luz: true }, dia: { color: '#5a4f47' } },
  // Rascacielos. De noche los focos van en la corona, como en los reales.
  fuste: { noche: { color: '#dcc49a', foco: 0.14 }, dia: { color: '#e8decb' } },
  corona: { noche: { color: '#ffedc9', foco: 0.4 }, dia: { color: '#f0e8d8' } },
  ventana: { noche: { color: '#3a424c' }, dia: { color: '#56636e' } },
  encendida: { noche: { color: '#ffd98f', luz: true }, dia: { color: '#6f7d88' } },
  metal: { noche: { color: '#d5dde6', foco: 0.35 }, dia: { color: '#b9c1c8' } },
  faro: { noche: { color: '#fff0cc', luz: true }, dia: { color: '#a9c4d0' } },
  antena: { noche: { color: '#c9d2dc', foco: 0.25 }, dia: { color: '#9aa1a8' } },
  baranda: { noche: { color: '#86a9ba' }, dia: { color: '#a5c3cf' } },
  // MoMA: granito negro, vidrio, aluminio y el mármol blanco de 1939.
  granito: { noche: { color: '#565f69', foco: 0.12 }, dia: { color: '#4b5056' } },
  vidrio_c: { noche: { color: '#ffe2ab', luz: true }, dia: { color: '#a9c6cf' } },
  vidrio_g: { noche: { color: '#7d765f', luz: true }, dia: { color: '#6d7c86' } },
  vidrio_b: { noche: { color: '#fff0d2', luz: true }, dia: { color: '#dfe8e8' } },
  marmol: { noche: { color: '#f4ead8', foco: 0.3 }, dia: { color: '#fbf8f2' } },
  torre: { noche: { color: '#66727f', foco: 0.1 }, dia: { color: '#8c98a2' } },
  losa: { noche: { color: '#59636e' }, dia: { color: '#c3bfb6' } },
  aluminio: { noche: { color: '#c3ccd4', foco: 0.2 }, dia: { color: '#d5d9dc' } },
  jardin: { noche: { color: '#c4b38f', foco: 0.2 }, dia: { color: '#e2ded5' } },
  hoja: { noche: { color: '#5f9a5c', foco: 0.2 }, dia: { color: '#7fa35c' } },
  // Chelsea Market: ladrillos de varios tonos, según la época de cada edificio.
  ladrillo: { noche: { color: '#c0694a', foco: 0.26 }, dia: { color: '#b9694e' } },
  ladrillo2: { noche: { color: '#d68a55', foco: 0.26 }, dia: { color: '#cf8f62' } },
  ladrillo3: { noche: { color: '#a55a45', foco: 0.26 }, dia: { color: '#a05c48' } },
  ladrillo4: { noche: { color: '#c87e59', foco: 0.26 }, dia: { color: '#c18264' } },
  remate: { noche: { color: '#d3ad85', foco: 0.12 }, dia: { color: '#d9bfa3' } },
  acero_o: { noche: { color: '#4c5661' }, dia: { color: '#565c61' } },
  claraboya: { noche: { color: '#ffdc98', luz: true }, dia: { color: '#a9c6cf' } },
  cobre2: { noche: { color: '#7fb8a4', foco: 0.2 }, dia: { color: '#86b3a2' } },
  madera: { noche: { color: '#a5794f', foco: 0.1 }, dia: { color: '#a47c57' } },
  // Puente de Brooklyn. De noche, las torres iluminadas y el collar de luces en los cables.
  sillar_b: { noche: { color: '#dfb784', foco: 0.2 }, dia: { color: '#cbb798' } },
  moldura: { noche: { color: '#f0cb96', foco: 0.24 }, dia: { color: '#d9c8ac' } },
  arco_b: { noche: { color: '#4a4238' }, dia: { color: '#8f8371' } },
  acero_p: { noche: { color: '#a8967a', foco: 0.12 }, dia: { color: '#a59a83' } },
  reja: { noche: { color: '#94846c' }, dia: { color: '#a59a83' } },
  asfalto_p: { noche: { color: '#3d4751' }, dia: { color: '#87898a' } },
  tablas: { noche: { color: '#b98f60', foco: 0.2 }, dia: { color: '#b18e67' } },
  cable: { noche: { color: '#cfd6dd', foco: 0.3 }, dia: { color: '#857d6e' } },
  tirante: { noche: { color: '#8d9aa7', foco: 0.2 }, dia: { color: '#938c7f' } },
  perla: { noche: { color: '#fff3d2', luz: true }, dia: { color: '#d9d2c2' } },
  // Los árboles de un parque, en tres verdes.
  arbol1: { noche: { color: '#4f8a5f', foco: 0.12 }, dia: { color: '#6f9a55' } },
  arbol2: { noche: { color: '#5f9a68', foco: 0.12 }, dia: { color: '#83aa60' } },
  arbol3: { noche: { color: '#437a59', foco: 0.12 }, dia: { color: '#5f8b50' } },
  // Barclays Center: láminas de acero oxidado en tres tonos, vidrio encendido y techo de plantas con sus costillas.
  oxido: { noche: { color: '#a2583b', foco: 0.2 }, dia: { color: '#8b5340' } },
  oxido2: { noche: { color: '#b56845', foco: 0.22 }, dia: { color: '#9b614a' } },
  oxido3: { noche: { color: '#86462f', foco: 0.18 }, dia: { color: '#744233' } },
  vidrio_ba: { noche: { color: '#ffd593', luz: true }, dia: { color: '#8fa9b3' } },
  montante: { noche: { color: '#5b4630' }, dia: { color: '#5d666b' } },
  cielo: { noche: { color: '#7a4a30', foco: 0.2 }, dia: { color: '#8a5a41' } },
  pantalla: { noche: { color: '#d5ecff', luz: true }, dia: { color: '#dfeaf0' } },
  sedum: { noche: { color: '#5b8450', foco: 0.16 }, dia: { color: '#87a04e' } },
  sedum2: { noche: { color: '#6d9154', foco: 0.16 }, dia: { color: '#98aa5a' } },
  costilla: { noche: { color: '#2d4a35' }, dia: { color: '#5e7844' } },
  // High Line: el viaducto oscuro, el paseo iluminado y las plantas.
  viga: { noche: { color: '#5a6874', foco: 0.12 }, dia: { color: '#5d666b' } },
  lecho: { noche: { color: '#4f7a4e', foco: 0.2 }, dia: { color: '#93a566' } },
  paseo_h: { noche: { color: '#ffdfa6', luz: true }, dia: { color: '#e6dfd0' } },
  pasto_h: { noche: { color: '#6fb562', foco: 0.25 }, dia: { color: '#86b25a' } },
  riel: { noche: { color: '#c59a6a', foco: 0.2 }, dia: { color: '#7a5640' } },
  tablon: { noche: { color: '#d09a5e', foco: 0.25 }, dia: { color: '#b07c4c' } },
  hoja_a: { noche: { color: '#5fa267', foco: 0.18 }, dia: { color: '#6f9a4e' } },
  hoja_b: { noche: { color: '#77b06a', foco: 0.18 }, dia: { color: '#88a955' } },
  mata_a: { noche: { color: '#8fa860', foco: 0.18 }, dia: { color: '#a8ab62' } },
  mata_b: { noche: { color: '#b0a468', foco: 0.18 }, dia: { color: '#c3ad72' } },
  // Memorial del 11 de septiembre: agua que cae, bronce con los nombres y los robles de la plaza.
  plaza: { noche: { color: '#5b646d' }, dia: { color: '#cfc9bd' } },
  bronce_m: { noche: { color: '#8a6540', foco: 0.2 }, dia: { color: '#6d543b' } },
  nombres: { noche: { color: '#ffd08a', luz: true }, dia: { color: '#8a6c4b' } },
  granito_m: { noche: { color: '#22303c' }, dia: { color: '#6f7a80' } },
  cascada: { noche: { color: '#a9cfe6', luz: true }, dia: { color: '#dbe8ec' } },
  espuma: { noche: { color: '#dcefff', luz: true }, dia: { color: '#f1f6f7' } },
  estanque: { noche: { color: '#2f5f7c', luz: true }, dia: { color: '#6d98a8' } },
  vacio: { noche: { color: '#070b10', luz: true }, dia: { color: '#26333a', luz: true } },
  acero_m: { noche: { color: '#b4c0cb', foco: 0.22 }, dia: { color: '#dcdfe0' } },
  acero_n: { noche: { color: '#94a1ad', foco: 0.18 }, dia: { color: '#c6cbcd' } },
  cesped: { noche: { color: '#3f6a48' }, dia: { color: '#9ab37b' } },
  roble: { noche: { color: '#5d8c5a', foco: 0.12 }, dia: { color: '#86a566' } },
  tronco: { noche: { color: '#5a4a3a' }, dia: { color: '#84705a' } },
  junta: { noche: { color: '#8a6e4b' }, dia: { color: '#b3a68f' } },
};
const SUAVES = new Set(['cobre', 'oro']);
// Piezas finas y repetidas: de lejos parpadean, así que aparecen de a poco al acercarse.
const FINAS = new Set(['ventana', 'encendida', 'baranda', 'reja', 'tirante', 'perla', 'riel', 'montante', 'costilla']);
const finura = (zoom: number) => Math.min(1, Math.max(0, (zoom - 13.5) / 0.9));
// Un solo dibujante para todos los modelos del mapa: cada uno ocupa memoria del celular.
const pintores = new WeakMap<object, THREE.WebGLRenderer>();
const LUZ = {
  noche: { cielo: '#7d9cc4', suelo: '#8a6a3c', ambiente: 1.1, sol: '#ffe0b0', fuerza: 3.4 },
  dia: { cielo: '#ffffff', suelo: '#d8c9ae', ambiente: 1.9, sol: '#fff3df', fuerza: 1.7 },
} as const;

const RADIO = 6378137;
const VUELTA = 2 * Math.PI * RADIO;

/** Capa del mapa con un modelo. `x` corre a lo largo del frente, `y` hacia el fondo y `z` hacia arriba, en metros. */
export async function capaModelo(modelo: Modelo, id: string, desdeZoom: number, modo: () => Modo) {
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(modelo.archivo);
  const escena = new THREE.Scene();
  escena.add(gltf.scene);
  const ambiente = new THREE.HemisphereLight();
  ambiente.position.set(0, 0, 1);
  // La luz principal viene del frente y de un costado, para que se marque el relieve de la fachada.
  const sol = new THREE.DirectionalLight();
  sol.position.set(0.55, -1, 0.6);
  escena.add(ambiente, sol);

  const piezas: { malla: THREE.Mesh; nombre: string }[] = [];
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => {
    if (o instanceof THREE.Mesh) piezas.push({ malla: o, nombre: o.name });
  });
  // Más claro abajo y más apagado arriba, como un edificio iluminado desde el suelo. Los rascacielos, al revés.
  const v = new THREE.Vector3();
  piezas.forEach(({ malla, nombre }) => {
    if (SUAVES.has(nombre)) malla.geometry.computeVertexNormals();
    const pos = malla.geometry.getAttribute('position');
    const tono = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      const z = SUAVES.has(nombre) ? 0 : v.fromBufferAttribute(pos, i).applyMatrix4(malla.matrixWorld).z;
      const h = Math.min(1, Math.max(0, z / modelo.alto));
      // Un árbol repetido mide 1 m de alto y se estira al ponerlo: la copa va más clara que la base.
      if (malla instanceof THREE.InstancedMesh) tono.fill(0.55 + 0.55 * z, i * 3, i * 3 + 3);
      else tono.fill(modelo.alto > 200 ? 0.6 + 0.4 * h : 1.12 - 0.42 * h, i * 3, i * 3 + 3);
    }
    malla.geometry.setAttribute('color', new THREE.BufferAttribute(tono, 3));
    malla.frustumCulled = false;
  });
  let pintado: Modo | undefined;
  const pintar = (m: Modo) => {
    pintado = m;
    const l = LUZ[m];
    ambiente.color.set(l.cielo);
    ambiente.groundColor.set(l.suelo);
    ambiente.intensity = l.ambiente;
    sol.color.set(l.sol);
    sol.intensity = l.fuerza;
    piezas.forEach(({ malla, nombre }) => {
      const c = (COLORES[nombre] ?? COLORES.piedra)[m];
      (malla.material as THREE.Material).dispose();
      malla.material = c.luz
        ? new THREE.MeshBasicMaterial({ color: c.color, side: THREE.DoubleSide, transparent: FINAS.has(nombre) })
        : new THREE.MeshLambertMaterial({ color: c.color, emissive: c.color, emissiveIntensity: c.foco ?? 0, vertexColors: m === 'noche' || malla instanceof THREE.InstancedMesh, flatShading: !SUAVES.has(nombre), transparent: FINAS.has(nombre), side: THREE.DoubleSide });
    });
  };

  // Del modelo (metros, según su rumbo) a las coordenadas del mapa.
  const [lon, lat] = modelo.punto;
  const r = Math.PI / 180;
  const s = 1 / (VUELTA * Math.cos(lat * r));
  const base = new THREE.Matrix4()
    .makeTranslation((180 + lon) / 360, 0.5 - Math.log(Math.tan(Math.PI / 4 + (lat * r) / 2)) / (2 * Math.PI), 0)
    .scale(new THREE.Vector3(s, -s, s))
    .multiply(new THREE.Matrix4().makeRotationZ((90 - modelo.rumbo) * r));
  const camara = new THREE.Camera();
  let pintor: THREE.WebGLRenderer | undefined;
  let mapa: Mapa;

  return {
    id,
    type: 'custom',
    renderingMode: '3d',
    onAdd(m, gl) {
      mapa = m;
      pintor = pintores.get(gl) ?? new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl as WebGL2RenderingContext, antialias: true });
      pintor.autoClear = false;
      pintores.set(gl, pintor);
    },
    render(_gl, args) {
      if (!pintor || mapa.getZoom() < desdeZoom) return;
      if (pintado !== modo()) pintar(modo());
      const f = finura(mapa.getZoom());
      piezas.forEach(({ malla, nombre }) => {
        if (!FINAS.has(nombre)) return;
        malla.visible = f > 0;
        (malla.material as THREE.Material).opacity = f;
      });
      camara.projectionMatrix.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]).multiply(base);
      pintor.resetState();
      pintor.render(escena, camara);
      pintor.resetState();
    },
  } satisfies CustomLayerInterface;
}
