// Texto del cuadro "Acerca de". Los avisos de cada fuente siguen la redacción que pide su licencia.
const REPO = 'https://github.com/Jair0305/irapuato-3d', liga = (u, t) => `<a href="${u}" target="_blank" rel="noopener">${t}</a>`;
const ODBL = liga('https://opendatacommons.org/licenses/odbl/1-0/', 'ODbL 1.0'), CCBY = liga('https://creativecommons.org/licenses/by/4.0/deed.es', 'CC BY 4.0');
export const ACERCA = `
<p>Irapuato 3D es un atlas abierto de la zona urbana de Irapuato, Guanajuato. Sigue la idea de ${liga('https://github.com/CoyStan/mexico-3d', 'México 3D')}, donde cada ciudad publica su propio mapa.</p>
<h3>Qué es dato</h3>
<ul><li>La huella de cada edificio, el relieve, los ríos, las calles y los nombres.</li><li>La posición del sol a cada hora y fecha.</li><li>La forma en planta de los monumentos.</li></ul>
<h3>Qué es estimación</h3>
<ul><li>La altura de casi todos los edificios: 42 % se calculó con el modelo del INEGI, 53 % la estima un satélite y 5 % se supone por el tamaño. Toca un edificio para ver su caso.</li><li>La altura de los monumentos. ${liga(REPO + '/blob/main/ALTURAS.md', 'Así se calcularon')}.</li></ul>
<h3>Qué es dibujo</h3>
<ul><li>Colores, ventanas, puertas, toldos, tinacos y luces de noche. No describen al edificio real.</li><li>La especie de los árboles. Su lugar y altura vienen de un mapa satelital.</li><li>El baile, los colores y la posición de cada chorro de las Fuentes Danzarinas. El mapa no sigue su horario ni su música.</li><li>El cielo y las nubes.</li><li>El auto. Las calles por donde pasa son dato, pero faltan los sentidos viales, los semáforos y el tránsito. No sirve para manejar de verdad.</li><li>La altura, las pilas y los barandales de los puentes chicos. Por dónde cruzan sí es dato.</li><li>El detalle de los monumentos. Se modelaron a mano a partir de su planta y de fotos públicas: proporciones, adornos y colores son aproximados.</li></ul>
<h3>Lo que no es</h3>
<p>No sirve para calcular inundaciones ni para construir. El relieve abierto tiene errores de varios metros, y en una ciudad casi plana eso pesa mucho.</p>
<h3>Fuentes y licencias</h3>
<ul>
<li>Calles, nombres, usos, agua, parques y parte de los edificios: ${liga('https://www.openstreetmap.org/copyright', '© OpenStreetMap contributors')}, ${ODBL}.</li>
<li>Edificios, calles, lugares y límites reunidos por ${liga('https://docs.overturemaps.org/attribution/', 'Overture Maps Foundation')}, versión 2026-12-16.0. Edificios de OpenStreetMap, Microsoft ML Buildings y Google Open Buildings, ${ODBL}. Calles de OpenStreetMap y TomTom, ${ODBL}. Lugares de Meta, Microsoft, Uberall, PinMeTo y OpenTravel, CDLA Permissive 2.0; de AllThePlaces, CC0; y de Foursquare, Copyright 2024 Foursquare Labs, Inc. All rights reserved, Apache 2.0, adaptados al esquema de Overture. Límites de OpenStreetMap, ${ODBL}, y Esri Community Maps contributors, ${CCBY}.</li>
<li>Huellas que faltaban, y casas que venían pegadas: ${liga('https://sites.research.google/gr/open-buildings/', 'Google Open Buildings v3')}, ${CCBY}.</li>
<li>Altura de los edificios del centro y el sur: cálculo propio. Fuente: INEGI, Modelo Digital de Elevación ${liga('https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551171806', 'Tipo Superficie')} y ${liga('https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551180501', 'Tipo Terreno')} con resolución de 1.5 metros, clave F14C62C4, con imágenes de marzo de 2018. ${liga('https://www.inegi.org.mx/inegi/terminos.html', 'Términos de libre uso')}.</li>
<li>Altura del resto de los edificios y año en que aparecen: ${liga('https://sites.research.google/gr/open-buildings/temporal/', 'Google Open Buildings 2.5D Temporal')}, ${CCBY}.</li>
<li>Relieve: <span lang="en">produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved</span>. Las organizaciones a cargo del programa Copernicus por ley o por delegación no asumen responsabilidad alguna por el uso de Copernicus WorldDEM-30.</li>
<li>Imagen de satélite: contiene datos modificados de Copernicus Sentinel 2024 y 2025.</li>
<li>Agua de 1984 a 2021: ${liga('https://global-surface-water.appspot.com/', 'Global Surface Water')}. Fuente: EC JRC/Google.</li>
<li>Cobertura del suelo: © ${liga('https://esa-worldcover.org/', 'ESA WorldCover')} project 2021. Contiene datos modificados de Copernicus Sentinel (2021) procesados por el consorcio ESA WorldCover. ${CCBY}.</li>
<li>Población: Meta y CIESIN, Universidad de Columbia, High Resolution Settlement Layer. Imágenes de origen © 2016 Maxar. ${CCBY}.</li>
<li>Lugar y altura de los árboles: Meta y World Resources Institute, High Resolution Canopy Height Maps. Imágenes de origen © Maxar. ${CCBY}.</li>
<li>Fotos consultadas para modelar, en Wikimedia Commons: Juan Carlos Fonseca Mata, Beda Angehrn, Davelapo555, Jairo Miranda, Martha Silva, Marco Antonio Contreras, Raúl Rayol, Radical88, Deportemx y Rico904. No se incluyen en el sitio.</li>
<li>Cifras: INEGI y los sitios citados en cada tarjeta.</li>
</ul>
<p>Estos datos se recortaron, limpiaron y combinaron para el mapa. El resultado es de este proyecto: ninguna de las instituciones citadas participó en él ni lo avala. Las teselas derivadas de OpenStreetMap y Overture se comparten bajo ${ODBL}.</p>
<h3>Programa</h3>
<p>${liga(REPO, 'Código abierto')} de Jair0305 con licencia MIT. Se basa en ${liga('https://github.com/elimorals/veracruz-3d', 'Veracruz 3D')}, de elimorals, que viene de ${liga('https://github.com/manuelrdz16/tampico-3d', 'Tampico 3D')}, de manuelrdz16. Los modelos de los monumentos usan ${CCBY}. Funciona con MapLibre GL JS, Three.js y PMTiles, y con las tipografías Figtree y Bricolage Grotesque. Todo se sirve desde este mismo sitio. Los avisos completos están en ${liga('./licencias.txt', 'licencias.txt')}.</p>`;
