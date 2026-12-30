// Monumentos en GLB con dos niveles, y sus rótulos sobre un tallo.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { urlPublica } from './datos.js';
import { aLocal } from './marco.js';
import { CIELO } from './cielo.js';
import { FICHAS } from './fichas.js';

const PRESENTES = new Set(__MONUMENTOS__);
const v = new THREE.Vector3(), v4 = new THREE.Vector4();
/** Compás de las fuentes, en segundos. main.js lo mueve; si se pidió menos movimiento se queda quieto. */
export const BAILE = { value: 4 };
/** Los modelos traen la base en y=0, como pide el estándar de México 3D. Aquí baja metro y medio para que no flote donde el terreno es más bajo que el centro. */
function entierra(g) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) < .01) p.setY(i, -1.5); p.needsUpdate = true; g.computeBoundingBox(); g.computeBoundingSphere(); }

export class Monumentos {
  constructor({ relieve }) {
    this.relieve = relieve; this.grupo = new THREE.Group(); this.grupo.name = 'monumentos'; this.rotulos = new THREE.Group(); this.rotulos.name = 'rotulos'; this.lector = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); this.alCambiar = () => { }; this.elegido = null; this.muestra = true;
    this.l = FICHAS.map(f => { const p = aLocal(...f.centro), e = { ...f, x: p.x, z: p.z, y: 0, corto: f.corto ?? f.nombre, prio: FICHAS.indexOf(f), hay: PRESENTES.has(f.id), nodo: new THREE.Group(), lod: [null, null], uAgua: { value: 0 } }; e.nodo.matrixAutoUpdate = false; this.grupo.add(e.nodo); return e; }).sort((a, b) => a.prio - b.prio);
    this.anclar(); relieve.oyentes.push(() => { this.anclar(); this.alCambiar(); });
  }
  anclar() { for (const e of this.l) { const antes = e.y; e.y = Math.max(0, this.relieve.altura(e.x, e.z)) + (e.base ?? 0); e.uAgua.value = e.y + (e.nivel_agua ?? 0); e.nodo.position.set(e.x, e.y, e.z); e.nodo.updateMatrix(); e.nodo.updateMatrixWorld(true); if (e.y !== antes) { e.casco = null; if (e.caja) { e.caja.min.y += e.y - antes; e.caja.max.y += e.y - antes; } if (e.rotulo) this.colocar(e); } } }
  async cargar(e, n) {
    if (!e.hay || e.lod[n]) return; e.lod[n] = 'pide';
    try { const b = await (await fetch(urlPublica(`monumentos/${e.id}/lod${n}.glb`))).arrayBuffer(), g = await this.lector.parseAsync(b, ''); g.scene.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; o.geometry.deleteAttribute('_PANEL'); o.geometry.deleteAttribute('_panel'); entierra(o.geometry); o.material = o.material.name === 'chorro' ? (o.castShadow = o.receiveShadow = false, this.chorro(e)) : this.material(o.material); });
      e.lod[n] = g.scene; e.nodo.add(g.scene); e.nodo.updateMatrixWorld(true); g.scene.visible = false; const c = new THREE.Box3().setFromObject(g.scene); e.caja = c; e.alto = c.max.y - e.y; if (e.rotulo) this.colocar(e); } catch (x) { console.warn('monumento', e.id, x); e.lod[n] = null; e.hay = n === 1 && !!e.lod[0]; }
    this.alCambiar();
  }
  material(m) { // luz de noche: baña la base, enciende los vidrios y deja a cada foco su color
    m = new THREE.MeshLambertMaterial({ color: m.color, emissive: m.emissive, side: m.side, name: m.name }); const vid = /vidrio|ventan|cristal|vano|luz|lampar/i.test(m.name) ? 1 : 0, foco = /^foco/.test(m.name) ? 2.2 : /^(agua|espuma)$/.test(m.name) ? .42 : 0;
    m.customProgramCacheKey = () => 'monumento' + vid + foco; // sin clave propia, vidrios, focos y muros compartirían el mismo brillo
    m.onBeforeCompile = s => { s.uniforms.uNoche = CIELO.uNoche; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vY;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvY = ( modelMatrix * vec4( position, 1. ) ).y;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vY; uniform float uNoche;').replace('#include <color_fragment>', `#include <color_fragment>\ntotalEmissiveRadiance *= .25 + .9 * uNoche; totalEmissiveRadiance += uNoche * ( ${foco ? `diffuseColor.rgb * ${foco.toFixed(2)}` : vid ? 'vec3( 1., .72, .38 ) * .7' : 'diffuseColor.rgb * vec3( 1., .72, .42 ) * ( .28 + .4 * smoothstep( 32., 4., vY ) )'} );`); }; return m;
  }
  /** Chorros de fuente: cada uno sube y baja con su propio compás sobre el nivel del agua, y de noche toma el color de los focos. El ritmo es dibujo. */
  chorro(e) {
    const m = new THREE.MeshLambertMaterial({ color: '#f2fbff', transparent: true, opacity: .74, depthWrite: false, side: THREE.DoubleSide, name: 'chorro' });
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uBaile: BAILE, uAgua: e.uAgua, uNoche: CIELO.uNoche });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uBaile, uAgua; varying float vFase;').replace('#include <begin_vertex>', `#include <begin_vertex>
        vec4 enMundo = modelMatrix * vec4( position, 1. ); vFase = enMundo.x * .24 + enMundo.z * .17;
        float sube = .3 + .7 * pow( .5 + .5 * sin( uBaile * 1.1 + vFase * 1.9 ), 1.3 ) * ( .72 + .28 * sin( uBaile * .37 + vFase * .5 ) );
        transformed.y = ( uAgua + ( enMundo.y - uAgua ) * sube - modelMatrix[3][1] ) / modelMatrix[1][1];`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uBaile, uNoche; varying float vFase;').replace('#include <color_fragment>', `#include <color_fragment>
        totalEmissiveRadiance += uNoche * ( .28 + .62 * ( .5 + .5 * cos( 6.2832 * ( vec3( .0, .36, .68 ) + vFase * .11 - uBaile * .045 ) ) ) );`);
    };
    e.baila = true; return m;
  }
  rotular(e) {
    const c = document.createElement('canvas'), g = c.getContext('2d'), k = 2, F = `${15 * k}px "Atlas Texto", sans-serif`; g.font = F; const w = Math.ceil(g.measureText(e.corto).width) + 26 * k, h = 30 * k; c.width = w; c.height = h; g.font = F; g.fillStyle = 'rgba(253,250,243,.96)'; g.strokeStyle = 'rgba(14,42,51,.22)'; g.lineWidth = k; g.beginPath(); g.roundRect(k, k, w - 2 * k, h - 2 * k, 9 * k); g.fill(); g.stroke(); g.fillStyle = '#e4572e'; g.beginPath(); g.arc(12 * k, h / 2, 3.6 * k, 0, 7); g.fill(); g.fillStyle = '#0e2a33'; g.textBaseline = 'middle'; g.fillText(e.corto, 20 * k, h / 2 + k);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; const s = e.rotulo = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, sizeAttenuation: false, depthTest: false, depthWrite: false, fog: false, transparent: true })); s.renderOrder = 100 - e.prio; s.center.set(.5, 0); s.matrixAutoUpdate = false; e.w = w / k; e.h = h / k;
    const lin = e.tallo = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(0, 1, 0)]), new THREE.LineBasicMaterial({ color: '#fdfaf3', fog: false })); lin.matrixAutoUpdate = false; lin.renderOrder = 60; this.rotulos.add(s, lin); this.colocar(e);
  }
  colocar(e) { e.punta = e.y + (e.alto ?? e.altura_m ?? 15); }
  /** Elige el nivel de detalle y acomoda los rótulos sin que se encimen */
  actualizar(ojo, camara, vp, ancho, alto) {
    const puestos = this.puestos ??= []; puestos.length = 0; this.baila = false; const esc = 2 * Math.tan(camFov(camara) / 2) / alto;
    for (const e of this.l) {
      const d = Math.hypot(ojo.x - e.x, ojo.y - e.y, ojo.z - e.z), cerca = d < (Math.max(420, (e.altura_m ?? 20) * 11)), rango = Math.max(6000, (e.altura_m ?? 20) * 220), ve = d < rango && e.hay; e.d = d;
      if (ve) { this.cargar(e, 0); if (cerca) this.cargar(e, 1); } const [a, b] = e.lod, l1 = cerca && b?.isObject3D; if (a?.isObject3D) a.visible = ve && !l1; if (b?.isObject3D) b.visible = ve && !!l1;
      if (!e.rotulo) this.rotular(e); const s = e.rotulo, tallo = Math.min(40, Math.max(5, d * .018)); v4.set(e.x, e.punta + tallo, e.z, 1).applyMatrix4(vp); const px = (v4.x / v4.w * .5 + .5) * ancho, py = (.5 - v4.y / v4.w * .5) * alto; if (e.baila && ve && d < 900 && v4.w > 0 && px > -250 && px < ancho + 250 && py > -400 && py < alto + 400) this.baila = true; let si = this.muestra && v4.w > 0 && d < 15000 && px > -60 && px < ancho + 60 && py > 10 && py < alto + 40;
      if (si && e.id !== this.elegido) for (const o of puestos) if (Math.abs(o.x - px) < (o.w + e.w) / 2 + 4 && Math.abs(o.y - py) < e.h + 5) { si = false; break; }
      s.visible = e.tallo.visible = si; e.px = si ? px : -1e4; e.py = py; if (!si) continue; puestos.push({ x: px, y: py, w: e.w }); s.position.set(e.x, e.punta + tallo, e.z); s.scale.set(e.w * esc, e.h * esc, 1); s.updateMatrix(); s.matrixWorld.copy(s.matrix); e.tallo.matrix.makeScale(1, tallo, 1).setPosition(e.x, e.punta, e.z); e.tallo.matrixWorld.copy(e.tallo.matrix);
    }
  }
  /** Monumento bajo un punto de la pantalla: primero el rótulo, luego la caja */
  tocar(px, py, o, d) { for (const e of this.l) if (Math.abs(e.px - px) < e.w / 2 + 6 && py < e.py + 8 && py > e.py - e.h - 8) return { e, t: 0 }; let m = null; const r = new THREE.Ray(o, d); for (const e of this.l) { if (!e.caja) continue; const p = r.intersectBox(e.caja, v); if (p) { const t = p.distanceTo(o); if (!m || t < m.t) m = { e, t }; } } return m; }
  get listos() { return this.l.every(e => !e.lod.includes('pide')); }
}
const camFov = c => 2 * Math.atan(1 / Math.abs(c.projectionMatrix.elements[5]));
