#!/usr/bin/env python3
"""P2-13. lejos.pmtiles: la ciudad vista de lejos, plana y ligera, para que las colonias no se vean como calles vacías.
z13, capa casas: las casas chicas que el visor no levanta a lo lejos. t es la clase de techo, la misma que escoge web/src/obrero.js.
z10-12, capa manzanas: todas las huellas unidas en manchas construidas."""
from p2_comun import *
import subprocess
from multiprocessing import Pool
PESOS = [14, 11, 9, 7, 5, 2, 4, 1]   # cuántas veces sale cada color de web/src/techos.js, en el mismo orden
def azar(n):   # igual que azar() en obrero.js, con enteros de 32 bits
    n = n.astype(np.uint32); n = (n ^ (n >> 15))*np.uint32(0x2c1b3c6d); n = (n ^ (n >> 12))*np.uint32(0x297a2d39); return (n ^ (n >> 15))/4294967296
def manzanas(w):
    """Engorda las huellas de un cuadro para cerrar patios y pasillos, las une y las regresa casi a su tamaño."""
    m = shapely.union_all(shapely.buffer(shapely.from_wkb(w), 3, join_style='mitre')); m = shapely.simplify(shapely.buffer(m, -2, join_style='mitre'), 2.5)
    return [shapely.to_wkb(p) for p in partes(m) if p.area > 120]
def main():
    t = pq.read_table(TMP+'edificios.parquet', columns=['wkb', 'h', 'area', 'u', 'i']); g = shapely.from_wkb(t['wkb'].to_numpy(zero_copy_only=False)); h, a, u, i = [t[k].to_numpy() for k in ('h', 'area', 'u', 'i')]
    clase = np.repeat(np.arange(len(PESOS)), PESOS)[(azar(i*29+17)*sum(PESOS)).astype(int)]
    chica = np.flatnonzero([z_min(*x) == 0 for x in zip(h, a, u)]); print('casas chicas', len(chica), 'de', len(g), 'por clase', np.bincount(clase[chica]).tolist())
    escribe_geojsonl(TMP+'casas13.geojsonl', ((g[k], {'t': int(clase[k])}) for k in chica))
    com = ['tippecanoe', '-q', '-f', '-P', '-pf', '-pk', '-pt', '-b', '1']
    A = subprocess.Popen(com+['-l', 'casas', '-ps', '--coalesce', '--reorder', '-Z13', '-z13', '-o', TMP+'l13.pmtiles', TMP+'casas13.geojsonl'])
    # Las manzanas se unen por cuadros de 600 m: de una sola pieza tardan minutos
    q = a_utm(g); c = shapely.get_coordinates(shapely.centroid(q))//600; k = c[:, 0]*100000+c[:, 1]; o = np.argsort(k, kind='stable'); w = shapely.to_wkb(q[o]); cortes = np.flatnonzero(np.diff(k[o]))+1
    with Pool(min(6, os.cpu_count())) as p: m = [x for l in p.imap_unordered(manzanas, np.split(w, cortes), chunksize=8) for x in l]
    m = shapely.from_wkb(sorted(m)); print('manzanas', len(m), 'km2', round(shapely.area(m).sum()/1e6, 2)); escribe_geojsonl(TMP+'manzanas.geojsonl', ((x, {}) for x in a_geo(m)), 6)
    B = subprocess.Popen([x for x in com if x != '-pt']+['-l', 'manzanas', '-d', '10', '-D', '10', '-Z10', '-z12', '-o', TMP+'l12.pmtiles', TMP+'manzanas.geojsonl'])
    assert not (A.wait() | B.wait())
    une(SAL+'lejos.pmtiles', [TMP+'l12.pmtiles', TMP+'l13.pmtiles'], f'{CFG["nombre"]} de lejos', HUELLAS)
if __name__ == '__main__': main()
