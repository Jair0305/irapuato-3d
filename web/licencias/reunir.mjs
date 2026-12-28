// Junta en web/public/licencias.txt los avisos de todo lo que viaja con el sitio. Uso: npm run licencias
import fs from 'node:fs';
const lee = f => fs.readFileSync(new URL(f, import.meta.url), 'utf8').replace(/\r\n/g, '\n').trim(), N = '../../node_modules/';
// Paquetes que entran al sitio y, después, los que maplibre-gl ya trae dentro
const PAQUETES = ['maplibre-gl', 'three', 'meshoptimizer', 'pmtiles', 'fflate', 'pbf', 'earcut', '@mapbox/vector-tile', '@mapbox/point-geometry',
  '@mapbox/tiny-sdf', '@mapbox/unitbezier', '@maplibre/geojson-vt', '@maplibre/maplibre-gl-style-spec', '@maplibre/mlt', '@maplibre/vt-pbf', 'bidi-js', 'gl-matrix', 'kdbush', 'murmurhash-js', 'potpack', 'tinyqueue', 'zustand'];
// Sin archivo de licencia en su paquete: pmtiles la publica en su repositorio y murmurhash-js en su README
const APARTE = { pmtiles: () => lee('pmtiles.txt'), 'murmurhash-js': () => lee(N + 'murmurhash-js/README.md').split('## License (MIT)')[1].trim() };
const licencia = p => { const a = fs.readdirSync(new URL(N + p, import.meta.url)).find(f => /^licen[cs]e/i.test(f)); if (!a && !APARTE[p]) throw new Error(`${p} no trae licencia`); return a ? lee(`${N}${p}/${a}`) : APARTE[p](); };
const raya = '='.repeat(78), parte = (t, x) => `${raya}\n${t}\n${raya}\n\n${x}`;
const partes = [
  `Irapuato 3D: avisos y licencias\n\nCódigo del sitio: MIT. Modelos de los monumentos: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/\nTeselas derivadas de OpenStreetMap y Overture: ODbL 1.0, https://opendatacommons.org/licenses/odbl/1-0/\nEl crédito de cada fuente de datos está en "Acerca de", dentro del mapa.`,
  parte('Irapuato 3D, con código de Veracruz 3D y Tampico 3D', lee('../../LICENSE')),
  ...PAQUETES.map(p => { const j = JSON.parse(lee(`${N}${p}/package.json`)); return parte(`${p} ${j.version} (${j.license})`, licencia(p)); }),
  parte('Tipografía Figtree (OFL 1.1)', lee('../src/fuentes/LICENCIA-Figtree.txt')),
  parte('Tipografía Bricolage Grotesque (OFL 1.1)', lee('../src/fuentes/LICENCIA-Bricolage.txt')),
  parte('Lugares de Overture Maps: Meta, Microsoft, Uberall, PinMeTo y OpenTravel (CDLA Permissive 2.0)', lee('CDLA-Permissive-2.0.txt')),
  parte('Lugares de Foursquare en Overture Maps (Apache 2.0)', 'Copyright 2024 Foursquare Labs, Inc. All rights reserved.\nFoursquare data was transformed to the Overture schema.\n\n' + lee('Apache-2.0.txt')),
];
fs.writeFileSync(new URL('../public/licencias.txt', import.meta.url), partes.join('\n\n\n') + '\n');
console.log('web/public/licencias.txt', PAQUETES.length, 'paquetes');
