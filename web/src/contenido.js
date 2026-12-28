// Lo propio de Irapuato: vista inicial, salidas para manejar y recorrido. Cada frase lleva su fuente.
const WIKI = 'https://es.wikipedia.org/wiki/Irapuato';
export const TEXTO = {
  lema: 'La capital de la fresa, al pie del cerro de Arandas',
  inicio: [-101.34720, 20.67330, 16.9, 76, 311], inicioMovil: [-101.34725, 20.67310, 15.9, 60, 40],
  salidas: {
    auto: [['Centro', 'Avenida Revolución, junto al Hospitalito', -101.34904, 20.67352, 192], ['San Francisco', 'Avenida Álvaro Obregón', -101.34627, 20.67218, 88], ['Estadio', 'Avenida Vicente Guerrero', -101.35541, 20.68508, 148], ['Parque Irekua', 'Avenida de la Reforma', -101.35907, 20.68694, 88], ['Bulevar Arandas', 'Hacia el cerro', -101.36689, 20.71060, 332]],
    lancha: [],
  },
  paradas: [
    { titulo: 'Fuentes Danzarinas', vista: [-101.34612, 20.67442, 19.5, 66, 335], hora: 'noche', id: 'fuentes-danzarinas', texto: 'Funcionan desde 2004. Al caer el sol, los chorros forman abanicos, molinetes y torres al ritmo de la música. Están entre la Catedral y el Mercado Hidalgo.', fuente: 'https://www.zonaturistica.com/que-hacer-en/guanajuato/irapuato/fuente-de-aguas-danzarinas', nombre: 'ZonaTurística' },
    { titulo: 'Templo de San Francisco', vista: [-101.34592, 20.67268, 17.5, 64, 85], hora: 16.5, id: 'templo-san-francisco', texto: 'Data de 1779, pero su torre es mucho más joven: se completó en 1975. En su convento funcionó la primera escuela para niños de Irapuato.', fuente: 'https://www.hmdb.org/m.asp?m=127339', nombre: 'HMDB (placa histórica)' },
    { titulo: 'Santuario de la Soledad', vista: [-101.34820, 20.67221, 17.7, 62, 163], hora: 10.5, id: 'templo-la-soledad', texto: 'Guarda a la patrona de Irapuato. La eligieron en 1812, después de que el pueblo se salvó del saqueo de Albino García.', fuente: 'https://www.irapuato.gob.mx/centrohistorico/en/?p=635', nombre: 'Gobierno de Irapuato' },
    { titulo: 'Templo del Hospitalito', vista: [-101.34868, 20.67346, 18.2, 60, 354], hora: 14, id: 'templo-hospitalito', texto: 'Su fachada lleva la fecha de 1733. En lo alto, la Virgen está entre el sol y la luna, y san Miguel vence a un demonio. La torre es posterior.', fuente: 'https://colonialmexico.blogspot.com/2020/01/irapuato-el-templo-del-hospitalito.html', nombre: 'Colonial Mexico (inglés)' },
    { titulo: 'Estadio Sergio León Chávez', vista: [-101.35638, 20.68448, 16.8, 56, 330], hora: 16, id: 'estadio-sergio-leon-chavez', texto: 'Fue sede del Mundial de 1986. El 2 de junio, la Unión Soviética goleó aquí 6 a 0 a Hungría.', fuente: 'https://es.wikipedia.org/wiki/Estadio_Sergio_Le%C3%B3n_Ch%C3%A1vez', nombre: 'Wikipedia' },
    { titulo: 'Parque Irekua', vista: [-101.35896, 20.68503, 16.6, 62, 20], hora: 9.5, texto: 'En octubre de 2026 recibió por primera vez el Green Flag Award, un reconocimiento internacional a la buena gestión de parques y áreas verdes.', fuente: 'https://periodicocorreo.com.mx/irapuato/2026/oct/27/parque-irekua-de-irapuato-obtiene-el-green-flag-award-2026-2027-170200.html', nombre: 'Periódico Correo' },
    { titulo: 'Río Silao', vista: [-101.37066, 20.71507, 15.6, 66, 200], hora: 11, texto: 'El 18 de agosto de 1973 se rompieron tres presas río arriba: La Llave, La Gavia y El Conejo. La inundación derribó cientos de casas y murieron muchas personas.', fuente: WIKI, nombre: 'Wikipedia' },
    { titulo: 'La fresa', vista: [-101.40200, 20.66600, 14.6, 68, 60], hora: 15.5, texto: 'La trajo Nicolás de Tejeda desde la Ciudad de México y se sembró por simple curiosidad. Desde la segunda mitad del siglo XX, Irapuato se conoce como la Capital Mundial de la Fresa.', fuente: 'https://periodicocorreo.com.mx/irapuato/2025/sep/16/por-que-irapuato-es-la-capital-de-la-fresa-asi-fue-como-se-hizo-famosa-138225.html', nombre: 'Periódico Correo' },
    { titulo: 'Cerro de Arandas', vista: [-101.38200, 20.69900, 13.9, 68, 310], hora: 'ocaso', texto: 'La ciudad creció al pie de este cerro. En él se han registrado terrazas, plataformas y estructuras ceremoniales prehispánicas.', fuente: WIKI, nombre: 'Wikipedia' },
  ],
};
