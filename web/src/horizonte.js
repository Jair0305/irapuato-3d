// Llanura y cerros de los alrededores, hasta 62 km. El mapa solo trae la ciudad y, a ras de suelo, corta la vista a pocos kilómetros: sin esto no se vería ni el cerro de Arandas desde el centro.
import * as THREE from 'three';
import { hay, urlDato } from './datos.js';
import { LIMITES, aLocal } from './marco.js';
import { UNIFORMES, PARS, FUNCION_CIELO, OJO } from './cielo.js';
// Color medio de la llanura y del cerro en el mapa y en la imagen de satélite, medido sin luz ni bruma
const TONO = { dia: [[.909, .873, .79], [.83, .842, .738]], noche: [[.516, .501, .469], [.53, .545, .49]], satelite: [[.606, .524, .434], [.475, .425, .355]] };
const NO = aLocal(LIMITES[0], LIMITES[3]), SE = aLocal(LIMITES[2], LIMITES[1]);
const COMUN = /* glsl */`uniform vec4 uCaja; uniform float uLejos, uVer; uniform vec3 uLlano, uCerro; varying vec3 vP, vN; varying float vW; bool dentro( vec2 p ) { return all( greaterThan( p, uCaja.xy ) ) && all( lessThan( p, uCaja.zw ) ); }`;
// Lo que el mapa ya no alcanza a dibujar va al fondo de la profundidad, ordenado: tapa el cielo y nada más. Fuera de la ciudad se adelanta un 6 % para ganarle al suelo liso del mapa
const VERTICE = COMUN + /* glsl */`void main() { vP = position; vN = normal; gl_Position = projectionMatrix * viewMatrix * vec4( position, 1. ); vW = gl_Position.w; float fondo = vW * .9999995 - uLejos * 3.5e-6; gl_Position.z = dentro( position.xz ) ? fondo : min( gl_Position.z + projectionMatrix[3][2] * .06, fondo ); }`;
const FRAGMENTO = COMUN + PARS.replace('varying vec3 vDir;', '') + FUNCION_CIELO + /* glsl */`void main() {
  vec3 r = vP - uOjo, d = normalize( r ); bool corte = vW > uLejos * .985; if ( ! corte && dentro( vP.xz ) ) discard; // aquí el suelo es el del mapa
  float a = uVer * ( corte ? 1. : smoothstep( 2500., 4500., length( r ) ) ) * ( 1. - smoothstep( 5e4, 6.1e4, length( vP.xz ) ) ); if ( a < .004 ) discard;
  float sol = uSolDir.y > 0. ? clamp( 1. + .55 * ( dot( normalize( vN ), uSolDir ) - uSolDir.y ), .72, 1.2 ) : 1.;
  vec3 c = mix( uLlano, uCerro, smoothstep( 45., 110., vP.y ) ) * mix( vec3( 1. ), vec3( .86, .93, .84 ), smoothstep( 250., 800., vP.y ) ) * uSuelo * sol;
  // La misma bruma que el suelo, y de lejos más, sin borrar del todo la sierra
  float t = min( uTope, max( 1., uOjo.y - uPiso ) / max( - d.y, 1e-5 ) ), z = max( t * dot( d, uFrente ), dot( r, uFrente ) ), f = min( .86, 1. - exp( - uNiebla * uNiebla * z * z ) );
  gl_FragColor = vec4( mix( c, aSRGB( min( cielo( normalize( vec3( d.x, .0001, d.z ) ) ), vec3( 1. ) ) ), f ), a ); }`;
export class Horizonte {
  constructor() {
    this.u = { ...UNIFORMES, uCaja: { value: new THREE.Vector4(NO.x, NO.z, SE.x, SE.z) }, uLejos: { value: 1 }, uVer: { value: 1 }, uLlano: { value: new THREE.Vector3(...TONO.dia[0]) }, uCerro: { value: new THREE.Vector3(...TONO.dia[1]) } }; this.alCambiar = () => { };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: VERTICE, fragmentShader: FRAGMENTO, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
    this.malla = new THREE.Mesh(new THREE.BufferGeometry(), m); this.malla.renderOrder = -75; this.malla.frustumCulled = false; this.malla.matrixAutoUpdate = false; this.malla.visible = false; if (hay('horizonte.bin')) this.cargar().catch(e => console.warn('horizonte', e));
  }
  async cargar() { // rumbos, radios, cada radio en decámetros y las alturas en metros, radio por radio
    const r = await fetch(urlDato('horizonte.bin')); if (!r.ok) return; const d = new Int16Array(await r.arrayBuffer()), [A, K] = d, P = new Float32Array(A * K * 3), I = [];
    for (let k = 0; k < K; k++) for (let i = 0; i < A; i++) { const n = k * A + i, g = i / A * Math.PI * 2, m = d[2 + k] * 10; P[n * 3] = m * Math.sin(g); P[n * 3 + 1] = d[2 + K + n]; P[n * 3 + 2] = -m * Math.cos(g); }
    for (let k = 0; k < K - 1; k++) for (let i = 0; i < A; i++) { const a = k * A + i, b = k * A + (i + 1) % A, c = a + A, e = b + A; I.push(a, b, c, b, e, c); }
    const g = this.malla.geometry; g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); this.listo = true; this.alCambiar();
  }
  tono(k) { const [l, c] = TONO[k]; this.u.uLlano.value.set(...l); this.u.uCerro.value.set(...c); }
  /** Antes de cada cuadro: dónde corta el mapa la vista. Desde muy arriba se vería la orilla de los datos, y se desvanece. */
  mirar(camara) { const e = camara.projectionMatrix.elements; this.u.uLejos.value = e[14] / (e[10] + 1); this.u.uVer.value = 1 - THREE.MathUtils.smoothstep(OJO.y, 2000, 5000); this.malla.visible = !!this.listo && this.u.uVer.value > 0; }
}
