#!/usr/bin/env python3
"""P2-12. Altura de los techos en el modelo de superficie del INEGI (1.5 m, libre uso con crédito), donde hay hoja.
Altura = modelo de superficie menos modelo de terreno. Es fotogrametría de imágenes de satélite estereoscópicas, no LiDAR:
mide bien los techos, pero se le van torres delgadas y no trae lo construido después de sus imágenes (hoja F14C62C4: marzo de 2018).
Las hojas van en "inegi" de ciudades/<ciudad>.json como pares de UPC [superficie, terreno]; se bajan una vez a raw/inegi.
Por huella: n píxeles y percentiles 75 y 95. Sin hoja, n = 0.
Salida: tmp_p2/inegi.npz en el orden de huellas.parquet"""
from p2_comun import *
import rasterio, rasterio.features as rf, urllib.request, zipfile
from rasterio.warp import reproject, Resampling
URL = 'https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/imagen_cartografica/1_10_000/lidar/1_5m/'
D = RAW+'inegi/'; os.makedirs(D, exist_ok=True)
def abre(upc, tipo):
    f = f'{D}{upc}_t.zip'
    if not os.path.exists(f):
        with urllib.request.urlopen(urllib.request.Request(f'{URL}{tipo}/{upc}_t.zip', headers={'User-Agent': 'Mozilla/5.0 (atlas3d)'}), timeout=120) as r, open(f+'.parcial', 'wb') as s:
            while b := r.read(1 << 20): s.write(b)
        os.replace(f+'.parcial', f)
    return rasterio.open(f'/vsizip/{f}/'+next(n for n in zipfile.ZipFile(f).namelist() if n.lower().endswith('.tif')))
# huellas en UTM 14N WGS84; el INEGI usa ITRF2008 en la misma zona, que a esta escala es igual
g = shapely.from_wkb(pq.read_table(TMP+'huellas.parquet', columns=['wkb'])['wkb'].to_numpy(zero_copy_only=False)); N = len(g); c = shapely.centroid(g); x, y = shapely.get_x(c), shapely.get_y(c)
n = np.zeros(N, 'int32'); i75 = np.full(N, np.nan, 'float32'); i95 = i75.copy()
for su, te in CFG.get('inegi', []):
    with abre(su, 'Superficie') as s, abre(te, 'terreno') as e:
        z = s.read(1, masked=True).astype('float32').filled(np.nan); b = np.full(s.shape, np.nan, 'float32'); T, B = s.transform, s.bounds
        reproject(rasterio.band(e, 1), b, dst_transform=T, dst_crs=s.crs, dst_nodata=np.nan, resampling=Resampling.bilinear)
    z -= b; z[(z < -20) | (z > 150)] = np.nan
    ii = np.flatnonzero((x > B.left+20) & (x < B.right-20) & (y > B.bottom+20) & (y < B.top-20)); et = rf.rasterize(((g[i], k+1) for k, i in enumerate(ii)), z.shape, transform=T, dtype='int32')
    m = (et > 0) & np.isfinite(z); k, v = et[m], z[m]; o = np.lexsort((v, k)); k, v = k[o], v[o]; q, ini, m = np.unique(k, return_index=True, return_counts=True); j = ii[q-1]
    n[j] = m; i75[j] = v[ini+((m-1)*.75).astype(int)]; i95[j] = v[ini+((m-1)*.95).astype(int)]; print(su, 'huellas dentro de la hoja', len(ii), 'con 8 píxeles o más', int((m >= 8).sum()))
np.savez(TMP+'inegi.npz', n=n, i75=i75, i95=i95); print('listo')
