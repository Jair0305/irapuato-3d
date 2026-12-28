#!/usr/bin/env python3
"""P2-03. Muestrea altura (2023, 1 m) y presencia (2016-2023, 2 m) dentro de cada huella.
Por huella: n píxeles, n con presencia >= 0.34 (umbral que sugiere Google), percentiles 50/75/90 y máximo de altura
sobre esos píxeles, presencia media 2023 y presencia media y máxima de cada año.
Huellas chicas (< 8 píxeles interiores) se rasterizan tocando todos los píxeles.
Salida: ~/work/tmp_p2/muestreo.npz en el orden de huellas.parquet"""
from p2_comun import *
import rasterio.features as rf, time, multiprocessing as mp
from rasterio.transform import from_origin
M = json.load(open(OBT+'malla.json')); X0, X1, Y0, Y1 = M['x0'], M['x1'], M['y0'], M['y1']
g = shapely.from_wkb(pq.read_table(TMP+'huellas.parquet', columns=['wkb'])['wkb'].to_numpy(zero_copy_only=False)); N = len(g)
mm = lambda n, r: np.memmap(OBT+n+'.dat', 'uint8', 'r', shape=((Y1-Y0)//r, (X1-X0)//r))
ALT, PRE = mm('alt_2023', 1), mm('pre_2023_1m', 1); AN = list(range(2016, 2024)); PA = [mm(f'pre_{y}', 2) for y in AN]
UM = 68   # 0.34 x 200
def vacio(n): return dict(npx=np.zeros(n, 'int32'), nval=np.zeros(n, 'int32'), q=np.full((n, 4), np.nan, 'float32'), pm=np.full(n, np.nan, 'float32'), pa=np.full((n, 8), np.nan, 'float32'), px=np.full((n, 8), np.nan, 'float32'))
b = shapely.bounds(g); c = shapely.centroid(g); cx, cy = shapely.get_x(c), shapely.get_y(c)
L, MG = 2000, 260; t0 = time.time()
bl = ((cx-X0)//L).astype(int)*1000+((cy-Y0)//L).astype(int)

def grupos(et, val):
    m = et > 0; e, v = et[m], val[m]; o = np.lexsort((v, e)); e, v = e[o], v[o]
    u, ini, n = np.unique(e, return_index=True, return_counts=True); return u, ini, n, v
def bloque(k):
    """Un cuadro de 2 km: devuelve sus índices y sus medidas"""
    ii = np.flatnonzero(bl == k); r_ = vacio(len(ii)); x0 = X0+(k//1000)*L-MG; y1 = Y0+(k % 1000+1)*L+MG
    x0 = max(X0, x0); y1 = min(Y1, y1); x1 = min(X1, X0+(k//1000+1)*L+MG); y0 = max(Y0, Y0+(k % 1000)*L-MG)
    sh = (int(y1-y0), int(x1-x0)); ar = shapely.area(g[ii]); o = np.argsort(-ar)
    et = rf.rasterize(((g[ii[j]], j+1) for j in o), sh, transform=from_origin(x0, y1, 1, 1), dtype='int32')
    cu = np.bincount(et.ravel(), minlength=len(ii)+1)[1:]
    ch = [j for j in o if cu[j] < 8]
    if ch: rf.rasterize(((g[ii[j]], j+1) for j in ch), out=et, transform=from_origin(x0, y1, 1, 1), all_touched=True)
    s = np.s_[int(Y1-y1):int(Y1-y0), int(x0-X0):int(x1-X0)]; A, P = np.array(ALT[s]), np.array(PRE[s])
    r_['npx'][:] = np.bincount(et.ravel(), minlength=len(ii)+1)[1:]
    va = P < 255; s1 = np.bincount(et.ravel(), (P*va).ravel(), len(ii)+1)[1:]; n1 = np.bincount(et.ravel(), va.ravel(), len(ii)+1)[1:]
    with np.errstate(all='ignore'): r_['pm'][:] = s1/n1/200
    bu = va & (P >= UM) & (A < 255); u, ini, n, v = grupos(np.where(bu, et, 0), A)
    r_['nval'][u-1] = n
    for w, p in enumerate((.5, .75, .9, 1)): r_['q'][u-1, w] = v[ini+np.floor((n-1)*p).astype(int)]/2
    # años a 2 m: se submuestrea la etiqueta (esquina par) ; los que se pierden usan el pixel del centro
    e2 = et[::2, ::2]; s2 = np.s_[s[0].start//2:s[0].start//2+e2.shape[0], s[1].start//2:s[1].start//2+e2.shape[1]]
    for w, R in enumerate(PA):
        B = np.array(R[s2]).astype('float32'); B[B == 255] = 0
        n2 = np.bincount(e2.ravel(), minlength=len(ii)+1)[1:]; sm = np.bincount(e2.ravel(), B.ravel(), len(ii)+1)[1:]
        with np.errstate(all='ignore'): r = sm/n2/200
        f = n2 == 0
        if f.any(): r[f] = B[np.clip(((y1-cy[ii[f]])/2).astype(int), 0, B.shape[0]-1), np.clip(((cx[ii[f]]-x0)/2).astype(int), 0, B.shape[1]-1)]/200
        r_['pa'][:, w] = r
        mx = np.zeros(len(ii)+1, 'float32'); np.maximum.at(mx, e2.ravel(), B.ravel()); r_['px'][:, w] = mx[1:]/200
    return ii, r_
if __name__ == '__main__':
    F = vacio(N)
    with mp.get_context('fork').Pool(min(6, os.cpu_count())) as po:
        for ii, r_ in po.imap_unordered(bloque, sorted(np.unique(bl), key=lambda k: -(bl == k).sum())):
            for c_, v_ in r_.items(): F[c_][ii] = v_
    np.savez(TMP+'muestreo.npz', **F, anios=AN)
    print('listo', round(time.time()-t0), 's; con altura', (F['nval'] > 0).mean())
