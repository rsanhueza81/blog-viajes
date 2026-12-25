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
  junta: { noche: { color: '#8a6e4b' }, dia: { color: '#b3a68f' } },
};
const SUAVES = new Set(['cobre', 'oro']);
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
  // Más claro abajo y más apagado arriba, como un edificio iluminado desde el suelo.
  const v = new THREE.Vector3();
  piezas.forEach(({ malla, nombre }) => {
    if (SUAVES.has(nombre)) malla.geometry.computeVertexNormals();
    const pos = malla.geometry.getAttribute('position');
    const tono = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      const z = SUAVES.has(nombre) ? 0 : v.fromBufferAttribute(pos, i).applyMatrix4(malla.matrixWorld).z;
      tono.fill(1.12 - 0.42 * Math.min(1, Math.max(0, z / modelo.alto)), i * 3, i * 3 + 3);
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
        ? new THREE.MeshBasicMaterial({ color: c.color, side: THREE.DoubleSide })
        : new THREE.MeshLambertMaterial({ color: c.color, emissive: c.color, emissiveIntensity: c.foco ?? 0, vertexColors: m === 'noche', flatShading: !SUAVES.has(nombre), side: THREE.DoubleSide });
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
      pintor = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl as WebGL2RenderingContext, antialias: true });
      pintor.autoClear = false;
    },
    onRemove() {
      pintor?.dispose();
    },
    render(_gl, args) {
      if (!pintor || mapa.getZoom() < desdeZoom) return;
      if (pintado !== modo()) pintar(modo());
      camara.projectionMatrix.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]).multiply(base);
      pintor.resetState();
      pintor.render(escena, camara);
      pintor.resetState();
    },
  } satisfies CustomLayerInterface;
}
