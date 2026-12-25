// Fourth step of the browser version: reorders and compresses the GLB files (EXT_meshopt_compression).
// node scripts/web_compress.mjs SITE/data   (packages: @gltf-transform/core, @gltf-transform/extensions, @gltf-transform/functions, meshoptimizer; found through NODE_PATH_WEB or node_modules)
import { createRequire } from 'node:module'; import { readdirSync, statSync, renameSync } from 'node:fs'; import { join, resolve } from 'node:path'; import { pathToFileURL } from 'node:url';
const need = createRequire(join(resolve(process.env.NODE_PATH_WEB || '.'), 'x.js')), use = async n => import(pathToFileURL(need.resolve(n)).href);
const { NodeIO } = await use('@gltf-transform/core'), { EXTMeshoptCompression, KHRMeshQuantization } = await use('@gltf-transform/extensions'), { reorder } = await use('@gltf-transform/functions'), { MeshoptEncoder } = await use('meshoptimizer');
await MeshoptEncoder.ready; const dir = resolve(process.argv[2]); let a = 0, b = 0;
for (const f of readdirSync(dir).filter(f => f.endsWith('.glb'))) {
  const p = join(dir, f), io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder }), d = await io.read(p), was = statSync(p).size;
  if (d.getRoot().listExtensionsUsed().some(e => e.extensionName === 'EXT_meshopt_compression')) continue;
  await d.transform(reorder({ encoder: MeshoptEncoder, target: 'size' })); d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  await io.write(p + '.tmp.glb', d); renameSync(p + '.tmp.glb', p); a += was; b += statSync(p).size; console.log('MESH', f, Math.round(was / 1024), '->', Math.round(statSync(p).size / 1024), 'KiB');
}
console.log('MESH total', Math.round(a / 1024), '->', Math.round(b / 1024), 'KiB');
