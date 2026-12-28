// Genera lod0.glb, lod1.glb y manifest.json de cada monumento, y comprueba el estándar en el archivo ya comprimido.
// Uso: node monumentos/construir.mjs [id ...]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { Document, Logger, NodeIO } from '@gltf-transform/core'; import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions'; import { quantize, reorder } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import Ajv from 'ajv/dist/2020.js'; import { Modelo } from './kit.mjs';
import { Color } from 'three';
const AQUI = path.dirname(fileURLToPath(import.meta.url)), SAL = path.join(AQUI, '..', 'web', 'public', 'monumentos');
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
export const io = () => new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const S = f => JSON.parse(fs.readFileSync(path.join(AQUI, 'esquemas', f)));
const ajv = new Ajv({ strict: false, validateFormats: false }); ajv.addSchema(S('city.schema.json'), 'city.schema.json'); const valida = ajv.compile(S('landmark.schema.json'));
// Las posiciones van en metros, redondeadas a 2 mm, y nada baja de y=0. Así el nodo queda sin transformaciones y casi no pesa más que cuantizado.
const REJILLA = 512, metros = a => a.map((v, i) => { const r = Math.round(v * REJILLA) / REJILLA; return i % 3 === 1 ? Math.max(0, r) : r; });

/** Lee el GLB terminado: extensiones declaradas, nodo sin transformaciones, normales unitarias, _PANEL entero sin signo y sin normalizar, y el mismo índice por clase. Devuelve base y punto más alto. */
function revisa(id, doc, clases) {
  const falla = t => { throw new Error(`${id}: ${t}`); }; if (!doc.getRoot().listExtensionsRequired().some(e => e.extensionName === 'KHR_mesh_quantization')) falla('no declara KHR_mesh_quantization'); let base = Infinity, alto = -Infinity; const v = [0, 0, 0];
  for (const n of doc.getRoot().listNodes()) if (n.getMatrix().some((q, i) => q !== (i % 5 ? 0 : 1))) falla('el nodo tiene transformaciones');
  for (const p of doc.getRoot().listMeshes()[0].listPrimitives()) {
    const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('_PANEL'), i = clases.indexOf(p.getMaterial().getName()); if (!N || !C || C.getNormalized() || ![5121, 5123, 5125].includes(C.getComponentType())) falla('atributos fuera del estándar');
    for (let k = 0; k < P.getCount(); k++) { P.getElement(k, v); base = Math.min(base, v[1]); alto = Math.max(alto, v[1]); N.getElement(k, v); if (Math.abs(Math.hypot(...v) - 1) > .01) falla('normal que no es unitaria'); if (C.getScalar(k) !== i) falla('índice de clase cambiado'); }
  }
  return { base, alto };
}

export async function construir(id) {
  const dir = path.join(AQUI, id), mod = await import(pathToFileURL(path.join(dir, 'modelo.mjs')) + '?t=' + Date.now()), sal = path.join(SAL, id), clases = Object.keys(mod.paneles), inf = { id };
  fs.mkdirSync(sal, { recursive: true });
  for (const nivel of [0, 1]) {
    const m = new Modelo(mod.paneles); mod.construir(m, nivel); const geo = m.unir(), doc = new Document().setLogger(new Logger(Logger.Verbosity.WARN)), buf = doc.createBuffer(), mesh = doc.createMesh(id); let tri = 0; doc.getRoot().getAsset().copyright = `2026 ${mod.ficha.author} (Irapuato 3D), CC BY 4.0`;
    for (const [i, p] of m.orden.entries()) { const g = geo[p]; if (!g) continue; const d = mod.paneles[p], c = new Color(d.color), mat = doc.createMaterial(p).setBaseColorFactor([c.r, c.g, c.b, 1]).setRoughnessFactor(d.rugosidad ?? .85).setMetallicFactor(d.metal ?? 0); if (d.emisivo) { const e = new Color(d.emisivo); mat.setEmissiveFactor([e.r, e.g, e.b]); }
      const n = g.attributes.position.count, a = (t, arr) => doc.createAccessor().setType(t).setArray(arr).setBuffer(buf); tri += g.index.count / 3;
      mesh.addPrimitive(doc.createPrimitive().setMaterial(mat).setAttribute('POSITION', a('VEC3', metros(g.attributes.position.array))).setAttribute('NORMAL', a('VEC3', g.attributes.normal.array)).setAttribute('_PANEL', a('SCALAR', new Uint8Array(n).fill(i))).setIndices(a('SCALAR', n > 65535 ? new Uint32Array(g.index.array) : new Uint16Array(g.index.array)))); }
    doc.createScene(id).addChild(doc.createNode(id).setMesh(mesh));
    await doc.transform(reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ pattern: /^NORMAL$/, quantizeNormal: 10 })); doc.createExtension(KHRMeshQuantization).setRequired(true); doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    const bin = await io().writeBinary(doc); fs.writeFileSync(path.join(sal, `lod${nivel}.glb`), bin);
    const { base, alto } = revisa(`${id} lod${nivel}`, await io().readBinary(bin), clases); inf['lod' + nivel] = { bytes: bin.length, triangulos: tri, base, alto: +alto.toFixed(3) };
    if (base !== 0) throw new Error(`${id} lod${nivel}: la base está en y=${base}`);
    if (nivel === 0 && bin.length >= 300000) throw new Error(`${id}: lod0 pesa ${bin.length}`);
    if (Math.abs(alto - mod.ficha.height_m) > .05) throw new Error(`${id} lod${nivel}: mide ${alto.toFixed(2)} y la ficha dice ${mod.ficha.height_m}`);
  }
  const { extra, ...f } = mod.ficha, man = { version: 1, id, name: f.name, city_id: 'irapuato-3d', center: f.center, height_m: f.height_m, height_source: f.height_source, author: f.author, license: 'CC-BY-4.0', units: 'm', up: 'Y', base_y: 0, lod0: 'lod0.glb', lod1: 'lod1.glb', attributes: ['NORMAL', '_PANEL'], panels: Object.fromEntries(clases.map((p, i) => [i, p])) };
  if (!valida(man)) throw new Error(id + ': ' + ajv.errorsText(valida.errors));
  fs.writeFileSync(path.join(sal, 'manifest.json'), JSON.stringify(man, null, 2) + '\n'); return { ...inf, extra };
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { const ids = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(AQUI).filter(d => fs.existsSync(path.join(AQUI, d, 'modelo.mjs'))); for (const id of ids) { const r = await construir(id); console.log(id, JSON.stringify(r.lod0), JSON.stringify(r.lod1)); } }
