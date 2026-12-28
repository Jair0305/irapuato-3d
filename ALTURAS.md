# Cómo se calcularon las alturas

No encontramos una altura publicada para ninguno de los cinco lugares modelados. **Las de esta página son estimaciones de este proyecto**, no mediciones oficiales: el INEGI y los autores de las fotos no participaron en el cálculo ni lo avalan. En el mapa aparecen como "aprox.". Si conoces una medición publicada, abre un issue y la cambiamos.

Cada altura va de la base (y = 0) al punto más alto que se modeló.

| Lugar | Altura | Qué incluye | Margen |
|---|---|---|---|
| Templo de San Francisco | 50.4 m | Hasta la punta de la cruz. Sin ella, 48.1 m | Unos 3.5 m |
| Santuario de la Soledad | 43 m | Hasta la punta de la veleta. Sin ella, unos 40.2 m | Unos 3 m |
| Templo del Hospitalito | 24.7 m | Hasta la punta de la veleta. Sin ella, unos 22.7 m | Alrededor de 1 m |
| Estadio Sergio León Chávez | 15.7 m | Hasta el punto más alto del techo. No incluye antenas ni postes de luz | Sin calcular |
| Fuentes Danzarinas | 8 m | El chorro más alto | A ojo |

## Los templos: fotos y planta

El modelo de superficie del INEGI no registra bien las torres delgadas, así que los tres templos se midieron con fotografías de Wikimedia Commons:

1. En cada foto se leyó la posición, en pixeles, de esquinas, cornisas, cúpulas y remates.
2. La planta de OpenStreetMap da la escala. La posición GPS de la cámara y su distancia focal dan el arranque.
3. Un ajuste por mínimos cuadrados busca a la vez dónde estaba cada cámara y a qué altura queda cada punto.

El "±" es el error estadístico del ajuste. El margen de la tabla es más amplio porque también cuenta la escala: si la planta mide un poco más o un poco menos, todas las alturas cambian en la misma proporción.

Los scripts, con los puntos leídos en cada foto, están en [`monumentos/medidas/`](monumentos/medidas/). Usan Python con `numpy` y `scipy`, y tardan unos segundos:

```
cd monumentos/medidas
python san_francisco.py
python soledad.py 0.3
python hospitalito.py
```

## Templo de San Francisco

**50.4 m**, hasta la punta de la cruz de la torre. La cruz ocupa los últimos 2.25 m.

El ajuste da 50.35 ± 0.82 m. La escala puede moverlo cerca de 7 %, unos 3.5 m. Como comprobación, la nave sale de 19.3 m en el ajuste y de 18 m en el modelo del INEGI.

Fotos de Juan Carlos Fonseca Mata, 30 de mayo de 2024, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es):

- [Templo de San Francisco de Asís (Irapuato, Gto.) 05](https://commons.wikimedia.org/wiki/File:Templo_de_San_Francisco_de_As%C3%ADs_%28Irapuato,_Gto.%29_05.jpg)
- [Templo de San Francisco de Asís (Irapuato, Guanajuato)](https://commons.wikimedia.org/wiki/File:Templo_de_San_Francisco_de_As%C3%ADs_%28Irapuato,_Guanajuato%29.jpg)
- [Tercera Orden y San Francisco de Asís (Irapuato, Guanajuato) II](https://commons.wikimedia.org/wiki/File:Tercera_Orden_y_San_Francisco_de_As%C3%ADs_%28Irapuato,_Guanajuato%29_II.jpg)
- [Centro histórico (Irapuato, Guanajuato) III](https://commons.wikimedia.org/wiki/File:Centro_hist%C3%B3rico_%28Irapuato,_Guanajuato%29_III.jpg)

## Santuario de la Soledad

**43 m**, hasta la punta de la veleta de la torre. La veleta ocupa los últimos 2.8 m.

Es la altura menos firme de las tres, porque las fotos y el INEGI no coinciden del todo:

| Cálculo | Comando | Altura |
|---|---|---|
| Solo con las fotos | `python soledad.py 30` | 46.3 ± 1.0 m |
| Fotos y techos del INEGI, con 0.3 m de error supuesto en los techos | `python soledad.py 0.3` | 43.1 ± 1.2 m |
| Fotos, con los techos del INEGI casi fijos | `python soledad.py 0.05` | 41.0 ± 0.8 m |

Se usa el cálculo de en medio, que reparte el peso entre las dos fuentes. Los techos del INEGI que entran son los muros altos del templo (14.3 m) y la Presidencia Municipal, que está junto (8.3 m).

Fotos de Juan Carlos Fonseca Mata, 30 de mayo de 2024, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es):

- [Templo de Nuestra Señora de la Soledad (Irapuato, GTO)](https://commons.wikimedia.org/wiki/File:Templo_de_Nuestra_Se%C3%B1ora_de_la_Soledad_%28Irapuato,_GTO%29.jpg)
- [Templo de la Soledad (Irapuato, Guanajuato)](https://commons.wikimedia.org/wiki/File:Templo_de_la_Soledad_%28Irapuato,_Guanajuato%29.jpg)
- [Plaza de los Fundadores (Irapuato, Guanajuato)](https://commons.wikimedia.org/wiki/File:Plaza_de_los_Fundadores_%28Irapuato,_Guanajuato%29.jpg)
- [Irapuato, Gto. mayo2024 03](https://commons.wikimedia.org/wiki/File:Irapuato,_Gto._mayo2024_03.jpg)
- [Templo de Nuestra Señora de la Soledad (Irapuato)](https://commons.wikimedia.org/wiki/File:Templo_de_Nuestra_Se%C3%B1ora_de_la_Soledad_%28Irapuato%29.jpg)

## Templo del Hospitalito

**24.7 m**, hasta la punta de la veleta de la torre. La veleta ocupa los últimos 2 m.

El ajuste da 24.68 ± 0.39 m, con un margen de alrededor de 1 m.

- [El Hospitalito (Irapuato, Gto.) 04](https://commons.wikimedia.org/wiki/File:El_Hospitalito_%28Irapuato,_Gto.%29_04.jpg), de Juan Carlos Fonseca Mata, 30 de mayo de 2024, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es)
- [TemplodelHospitalito](https://commons.wikimedia.org/wiki/File:TemplodelHospitalito.jpg), de Davelapo555, dominio público. No trae posición de cámara: se calculó en el ajuste

## Estadio Sergio León Chávez

**15.7 m**, del suelo al punto más alto de sus techos en el modelo de superficie del INEGI. El suelo ahí está a 1,719.7 m sobre el nivel del mar.

Las imágenes son de marzo de 2018, así que no muestran lo que cambió después. En el mapa, la base del estadio se levanta 1.4 m para emparejar ese suelo con el relieve de Copernicus.

## Fuentes Danzarinas

**8 m**, el chorro más alto. Se estimó a ojo con fotografías, comparando con las personas y los edificios cercanos. No hay medición detrás de este número. La posición, la altura y el baile de cada chorro son dibujo.

Fotos: [AguasDanzarinas](https://commons.wikimedia.org/wiki/File:AguasDanzarinas.JPG), de Davelapo555, dominio público; [Aguas danzarinas](https://commons.wikimedia.org/wiki/File:Jairo_Miranda_Aguas_danzarinas.JPG), de Jairo Miranda, CC BY-SA 2.5; [Plaza Principal 2](https://commons.wikimedia.org/wiki/File:Irapuato_Plaza_Principal_2.jpg) y [Plaza principal](https://commons.wikimedia.org/wiki/File:Plaza_principal_en_Irapuato.jpg), de Martha Silva, CC BY-SA 2.0.

## Los edificios

| Origen | Edificios | Cómo sale |
|---|---|---|
| Cálculo propio con el modelo del INEGI | 75,283 | Superficie menos terreno dentro de cada huella; se toma el percentil 75 |
| Satélite | 96,107 | [Google Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/), 2023 |
| Supuesta por el tamaño de la huella | 8,239 | De 3.5 m, para las de menos de 20 m², a 8.3 m, para las de más de 2,000 m² |
| OpenStreetMap | 25 | Altura o pisos anotados por voluntarios |

- **INEGI.** Se usa donde la huella tiene al menos 8 pixeles y la altura pasa de 2.2 m. Se descarta si el satélite ve 15 m o más, o si el INEGI lo rebasa por más de 7 m.
- **Satélite.** Google publica un error medio de 1.5 m. Lo midió en otros países, no en México.
- En el mapa, la ficha de cada edificio dice cuál de los cuatro orígenes le tocó.

## El producto del INEGI

- **Superficie:** Modelo Digital de Elevación Tipo Superficie con resolución de 1.5 metros generado a partir de datos de altimetría del relieve, clave F14C62C4 ([UPC 794551171806](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551171806)).
- **Terreno:** el modelo Tipo Terreno de la misma clave ([UPC 794551180501](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551180501)).
- **Metodología:** nubes de puntos fotogramétricas. El INEGI orienta pares estereoscópicos de imágenes de satélite de alta resolución, los correlaciona de forma automática, revisa el resultado en estereoscopía y clasifica los puntos por elemento. No es LiDAR.
- **Fechas:** imágenes del 26 de marzo de 2018; producto del 19 de noviembre de 2024.
- **Sistema de referencia:** ITRF2008, UTM zona 14N.
- **Términos:** [libre uso de la información del INEGI](https://www.inegi.org.mx/inegi/terminos.html).

La resta entre los dos modelos, el percentil y los criterios para usar o descartar cada dato son de este proyecto.
