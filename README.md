# Irapuato 3D

Atlas abierto en 3D de la zona urbana de Irapuato, Guanajuato, hecho para [México 3D](https://github.com/CoyStan/mexico-3d).

**[Abrir el mapa](https://jair0305.github.io/irapuato-3d/)** (necesita un navegador con WebGL 2)

- 179,654 edificios, cada uno con su altura y el origen de ese dato
- 5 lugares modelados a mano, con giro de 360 grados, vista de cerca y datos con fuente: Templo de San Francisco, Santuario de la Soledad, Templo del Hospitalito, Estadio Sergio León Chávez y las Fuentes Danzarinas, que bailan de noche
- Modo Manejar, recorrido guiado de nueve paradas, buscador, y sol por hora y fecha
- 10 capas: altura, crecimiento de 2016 a 2023, uso, población, relieve, agua, cobertura del suelo, servicios, industria y la ciudad con luz natural
- El cerro de Arandas y la sierra de Guanajuato al fondo, con relieve real hasta 62 km

## Correrlo

Necesita Node 22.

```
npm ci --ignore-scripts
npm run dev
npm run build        # sale en web/dist, sitio estático
npm run monumentos   # vuelve a generar los modelos
npm run licencias    # vuelve a juntar los avisos de terceros
```

`--ignore-scripts` evita compilar `gl`, que solo usan las pruebas de `pruebas/`. No hay claves ni servicios externos: los datos están en `web/public/datos/irapuato/`.

## Rehacer los datos

`pipeline/todo.sh irapuato` descarga y procesa todo a partir de `ciudades/irapuato.json`. Necesita tippecanoe, osmium-tool, gdal y pmtiles, y un entorno de Python en `.venv`. Tarda unos 10 minutos, más la primera descarga.

Si un nombre del mapa está mal, se corrige en `ciudades/irapuato.nombres.json` y se vuelve a correr `pipeline/p2_07_base.py`.

## Qué es dato y qué es estimación

La huella de los edificios, el relieve, los ríos, las calles y los nombres son datos. Casi todas las alturas son estimaciones:

| Origen de la altura | Edificios |
|---|---|
| Estimación de satélite, Google Open Buildings 2.5D, 2023 | 96,107 |
| Cálculo propio con el modelo de superficie del INEGI, imágenes de marzo de 2018 | 75,283 |
| Supuesta por el tamaño de la huella | 8,239 |
| OpenStreetMap | 25 |

El modelo del INEGI cubre el centro y el sur. Registra bien los techos, pero no trae torres delgadas ni lo construido después de 2018.

Tampoco hay una altura publicada para los cinco lugares modelados. [ALTURAS.md](ALTURAS.md) explica cómo se calculó cada una, qué incluye y cuánto puede variar.

A Overture le faltaba casi la mitad de las casas. 78,884 huellas vienen directo de Google Open Buildings v3, y 7,412 hileras que venían como una sola pieza se partieron en casas.

Colores, ventanas, especies de árbol, chorros de la fuente y nubes son dibujo. De lejos, las casas chicas se dibujan planas para que el mapa siga ligero. Los monumentos se modelaron con su planta y fotos públicas, y su detalle es aproximado. No sirve para calcular inundaciones ni para construir.

## Créditos

Se basa en [Veracruz 3D](https://github.com/elimorals/veracruz-3d), de elimorals, que viene de [Tampico 3D](https://github.com/manuelrdz16/tampico-3d), de manuelrdz16 (ambos MIT): de ahí salen el visor y el proceso de datos.

| Fuente | Para qué | Licencia |
|---|---|---|
| [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | Calles, nombres, usos, agua, parques y parte de los edificios | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| [Overture Maps Foundation](https://docs.overturemaps.org/attribution/), 2026-12-16.0 | Edificios, calles, lugares y límites | ODbL 1.0, CDLA Permissive 2.0, Apache 2.0, CC0 y CC BY 4.0, según el tema |
| [Google Open Buildings v3](https://sites.research.google/gr/open-buildings/) y [2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/) | Huellas que faltaban, alturas y año en que aparecen | CC BY 4.0 |
| INEGI, modelos digitales de elevación de 1.5 m, [superficie](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551171806) y [terreno](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551180501), clave F14C62C4 | Altura de los edificios del centro y el sur | [Términos de libre uso](https://www.inegi.org.mx/inegi/terminos.html) |
| Copernicus DEM GLO-30 | Relieve | © DLR e.V. 2010-2014 y © Airbus Defence and Space GmbH 2014-2018, provisto bajo COPERNICUS por la Unión Europea y la ESA |
| Copernicus Sentinel-2 | Imagen de satélite | Contiene datos modificados de Copernicus Sentinel 2024 y 2025 |
| [Global Surface Water](https://global-surface-water.appspot.com/), EC JRC/Google | Agua de 1984 a 2021 | Libre con crédito |
| [ESA WorldCover 2021](https://esa-worldcover.org/) | Cobertura del suelo | CC BY 4.0 |
| Meta y CIESIN, High Resolution Settlement Layer | Población | CC BY 4.0 |
| Meta y WRI, High Resolution Canopy Height Maps | Árboles | CC BY 4.0 |

Los datos se recortaron, limpiaron y combinaron para el mapa. Ninguna de estas instituciones participó en él ni lo avala. La redacción completa de cada crédito y los autores de las fotos consultadas están en "Acerca de", dentro del mapa.

## Licencias

- **Código:** [MIT](LICENSE).
- **Modelos de los monumentos:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es), Jair0305 (Irapuato 3D).
- **Teselas y archivos derivados de OpenStreetMap y Overture**, en `web/public/datos/irapuato/`: [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- **Lo demás** conserva los términos de su fuente.
- **Programas y tipografías de terceros:** sus avisos completos están en [web/public/licencias.txt](web/public/licencias.txt).
