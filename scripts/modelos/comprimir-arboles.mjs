// Comprime el .glb de un parque, con los árboles repetidos (EXT_mesh_gpu_instancing). El comando de gltf-transform lo agranda.
// Uso, en una carpeta con `npm i @gltf-transform/core @gltf-transform/extensions meshoptimizer`: node comprimir-arboles.mjs crudo.glb central-park.glb
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'; import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'; import fs from 'fs';
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const d=await io.read(process.argv[2]); d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE}); await io.write(process.argv[3],d); console.log(fs.statSync(process.argv[3]).size);
