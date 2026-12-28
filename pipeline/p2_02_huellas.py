#!/usr/bin/env python3
"""P2-02. Limpia las huellas de Overture y las completa con Google v3: válidas, sin duplicados ni encimes, sin las que reemplaza un monumento.
Un monumento que comparte huella con un vecino trae `recorta` = {huellas, planta}: se le quita su planta al vecino y el resto se queda.
Overture solo toma las huellas más seguras de Google y deja manzanas vacías. De Google Open Buildings v3 (descarga_google.sh) se agregan las que
casi no tocan nada (< 15 %) si su confianza es >= 0.80 o si el satélite ve construcción ahí (presencia media >= 0.34, umbral que sugiere Google).
Una huella de Microsoft >= 150 m2 con 3 o más casas de v3 que cubren >= 60 % de ella es una hilera de casas pegadas: se cambia por esas casas.
Prioridad al encimarse: OSM > Google > Microsoft > Google v3, y a igualdad la de mayor área.
Regla: si el traslape cubre >= 50 % de la menor, se quita la de menor prioridad (salvo que OSM sea un
contenedor mucho mayor sin altura, ver abajo). Si cubre menos, se recorta la de menor prioridad.
Salida: ~/work/tmp_p2/huellas.parquet (wkb en UTM 14N) y huellas.json con las cuentas."""
from p2_comun import *
import pyarrow as pa, collections
t = lee('building', ['id', 'names', 'sources', 'height', 'num_floors', 'subtype', 'class', 'geometry', 'is_underground'])
g = a_utm(shapely.make_valid(geoms(t))); n0 = len(g)
src = np.array([s[0]['dataset'] for s in t['sources'].to_pylist()]); ids = t['id'].to_numpy(zero_copy_only=False)
pri = np.where(src == 'OpenStreetMap', 3, np.where(src == 'Google Open Buildings', 2, 1))
cnt = collections.OrderedDict(entrada=n0)
# solo la parte poligonal mayor
def mayor(x):
    p = partes(x); return max(p, key=lambda q: q.area) if p else shapely.Polygon()
idx = np.flatnonzero(shapely.get_type_id(g) != 3)
for i in idx: g[i] = mayor(g[i])
cnt['multipoligonos_a_parte_mayor'] = len(idx)
area = shapely.area(g)
viva = (area >= 8) & (shapely.get_type_id(g) == 3)
cnt['menores_de_8_m2'] = int((~viva).sum())
cen = shapely.point_on_surface(g); shapely.prepare(CAJA_U); dentro = shapely.contains_properly(CAJA_U, cen)
cnt['fuera_del_area'] = int((viva & ~dentro).sum()); viva &= dentro
sub = np.array([bool(x) for x in t['is_underground'].to_pylist()]); viva &= ~sub; cnt['subterraneas'] = int(sub.sum())
# lo que Google publica y Overture no trae
V3 = 'Google Open Buildings v3'
if os.path.exists(RAW+'google_v3.csv'):
    import csv; csv.field_size_limit(10**9); r = list(csv.reader(open(RAW+'google_v3.csv')))[1:]; con = np.array([float(x[3]) for x in r]); gn = shapely.from_wkt([x[4] for x in r])
    x = ~shapely.is_valid(gn); gn[x] = shapely.make_valid(gn[x]); gn = a_utm(gn)
    for i in np.flatnonzero(shapely.get_type_id(gn) != 3): gn[i] = mayor(gn[i])
    an = shapely.area(gn); ps = shapely.point_on_surface(gn); ok = (an >= 12) & shapely.contains_properly(CAJA_U, ps)
    ms = np.flatnonzero(viva & (src == 'Microsoft ML Buildings') & (area >= 150)); a, b = shapely.STRtree(gn).query(g[ms], predicate='intersects'); it = shapely.area(shapely.intersection(g[ms[a]], gn[b])); m = ok[b] & (it >= .7*an[b])
    hilera = (np.bincount(a[m], minlength=len(ms)) >= 3) & (np.bincount(a[m], it[m], len(ms)) >= .6*area[ms]); viva[ms[hilera]] = False; cnt['hileras_partidas_en_casas'] = int(hilera.sum())
    vi = np.flatnonzero(viva); a, b = shapely.STRtree(g[vi]).query(gn, predicate='intersects'); cub = np.bincount(a, shapely.area(shapely.intersection(gn[a], g[vi[b]])), len(gn)); k = np.flatnonzero(ok & (cub < .15*an))
    # presencia media: puntos a 60 % del camino entre el centro y cada vértice
    c, j = shapely.get_coordinates(gn[k], return_index=True); o = shapely.get_coordinates(ps[k])[j]; c = o+.6*(c-o); M = json.load(open(OBT+'malla.json')); pre = np.memmap(OBT+'pre_2023_1m.dat', 'uint8', 'r', shape=(M['y1']-M['y0'], M['x1']-M['x0']))
    v = pre[np.clip((M['y1']-c[:, 1]).astype(int), 0, pre.shape[0]-1), np.clip((c[:, 0]-M['x0']).astype(int), 0, pre.shape[1]-1)].astype(float); v[v == 255] = 0; pres = np.bincount(j, v, len(k))/np.bincount(j, minlength=len(k))/200
    si = (con[k] >= .8) | (pres >= .34); cnt['google_v3_sin_respaldo'] = int((~si).sum()); k = k[si]; n3 = len(k); cnt['google_v3_agregadas'] = n3
    g, area, viva, ids, pri, src = (np.concatenate(p) for p in ((g, gn[k]), (area, an[k]), (viva, np.ones(n3, bool)), (ids, np.array(['g3:'+r[i][5] for i in k], dtype=object)), (pri, np.zeros(n3, int)), (src, np.full(n3, V3))))
# monumentos que reemplazan huellas
quita = {h for m in MON for h in m.get('huellas', [])}
esmon = np.isin(ids, list(quita)); cnt['reemplazadas_por_monumento'] = int((esmon & viva).sum())
plantas = list(g[esmon]); cnt['recortadas_por_monumento'] = 0
for m in MON:
    q = m.get('recorta')
    if not q: continue
    lo, la = m['centro']; p = a_utm(shapely.Polygon([(lo+x/KX, la-z/KY) for x, z in q['planta']])); plantas.append(p)   # metros desde el centro: x al este, z al sur
    for i in np.flatnonzero(np.isin(ids, q['huellas'])): g[i] = mayor(g[i].difference(p)); area[i] = g[i].area; cnt['recortadas_por_monumento'] += 1
resto = shapely.area(shapely.intersection(g, shapely.union_all(plantas))) > .5*area if plantas else np.zeros(len(g), bool)   # pedazos de otras fuentes dentro del monumento
cnt['restos_dentro_de_monumento'] = int((resto & viva & ~esmon).sum()); viva &= ~(esmon | resto)
# encimes
vi = np.flatnonzero(viva); gv = g[vi]; tr = shapely.STRtree(gv)
a, b = tr.query(gv, predicate='intersects'); m = a < b; a, b = vi[a[m]], vi[b[m]]
it = shapely.area(shapely.intersection(g[a], g[b])); m = it > 1; a, b, it = a[m], b[m], it[m]
cnt['pares_encimados'] = len(a)
alto = np.zeros(len(g), bool); alto[:n0] = [h is not None or f is not None for h, f in zip(t['height'].to_pylist(), t['num_floors'].to_pylist())]
fr = it/np.minimum(area[a], area[b]); orden = np.argsort(-fr); quitadas = recortes = 0
for k in orden[b[orden] < n0]:
    i, j = a[k], b[k]
    if not (viva[i] and viva[j]): continue
    gana, pierde = (i, j) if (pri[i], alto[i], area[i]) >= (pri[j], alto[j], area[j]) else (j, i)
    x = shapely.intersection(g[i], g[j]).area/min(g[i].area, g[j].area)
    if x < .01: continue
    if x >= .5:
        if g[pierde].area > 4*g[gana].area:   # la que perdería es mucho mayor: se le hace el hueco
            d = g[pierde].difference(g[gana].buffer(.3, join_style='mitre'))
        else: viva[pierde] = False; quitadas += 1; continue
    else: d = g[pierde].difference(g[gana].buffer(.2, join_style='mitre'))
    d = mayor(d.buffer(-.4, join_style='mitre').buffer(.4, join_style='mitre')); recortes += 1
    if d.area < 8 or d.area < .25*area[pierde]: viva[pierde] = False; quitadas += 1
    else: g[pierde] = d
# las de v3 pierden contra todas las demás, y entre ellas la menor: se recortan todas juntas
m = b >= n0; a, b, fr = a[m], b[m], fr[m]; m = (a < n0) | (area[b] < area[a]); p, q = np.where(m, b, a), np.where(m, a, b); m = viva[q] & (fr >= .5) & (area[p] <= 4*area[q]); quitadas += len(np.unique(p[m])); viva[p[m]] = False
m = viva[p] & viva[q] & (fr >= .01); o = np.argsort(p[m], kind='stable'); p, q = p[m][o], q[m][o]; u, j = np.unique(p, return_inverse=True); recortes += len(u)
if len(u):
    abre = lambda x, r: shapely.buffer(x, r, join_style='mitre'); d = abre(abre(shapely.difference(g[u], abre(shapely.multipolygons(g[q], indices=j), .2)), -.4), .4)
    for i in np.flatnonzero(shapely.get_type_id(d) != 3): d[i] = mayor(d[i])
    m = (shapely.area(d) < 8) | (shapely.area(d) < .25*area[u]); viva[u[m]] = False; quitadas += int(m.sum()); g[u[~m]] = d[~m]
cnt['duplicadas_quitadas'], cnt['recortadas'] = quitadas, recortes
g = shapely.simplify(shapely.remove_repeated_points(g, .05), .15)
k = np.flatnonzero(viva)
f = lambda c: t[c].take(pa.array(k[k < n0])).to_pylist()+[None]*int((k >= n0).sum())   # las de v3 solo traen su forma
fin = dict(id=list(ids[k]), wkb=list(shapely.to_wkb(g[k])), fuente=list(src[k]), height=f('height'), num_floors=f('num_floors'), subtype=f('subtype'), clase=f('class'),
           nombre=[NOM['edificios'].get(i) or (x or {}).get('primary') for i, x in zip(ids[k], f('names'))])
# tanques que Overture trae como infraestructura y no como edificio (OSM): se agregan si nada los cubre
tq = [(x['id'], mayor(a_utm(shapely.make_valid(shapely.from_wkb(x['geometry'])))), nombre(x)) for x in lee('infrastructure').to_pylist() if x['class'] in ('storage_tank', 'gasometer', 'water_tower')]
gf = shapely.from_wkb(fin['wkb']); tr = shapely.STRtree(gf); na = nc = 0
for i, p, nm in tq:
    if p.area < 8 or not CAJA_U.contains(p): continue
    j = tr.query(p, 'intersects'); cub = [(gf[q].intersection(p).area, q) for q in j]
    if sum(c[0] for c in cub) > .3*p.area:
        c, q = max(cub)
        if c > .5*max(p.area, gf[q].area): fin['clase'][q] = 'storage_tank'; nc += 1
        continue
    na += 1
    for c, v in zip(fin, (i, shapely.to_wkb(p), 'OpenStreetMap', None, None, 'industrial', 'storage_tank', nm)): fin[c].append(v)
cnt['tanques_agregados'], cnt['tanques_ya_estaban'] = na, nc
cnt['salida'] = len(fin['id']); cnt['por_fuente'] = dict(collections.Counter(fin['fuente']))
pq.write_table(pa.table(fin), TMP+'huellas.parquet'); json.dump(cnt, open(TMP+'huellas.json', 'w'), indent=1)
ar = shapely.area(shapely.from_wkb(fin['wkb'])); print(json.dumps(cnt)); print('área', np.percentile(ar, [1, 5, 25, 50, 75, 95, 99, 100]).round(), 'vértices', shapely.get_num_coordinates(shapely.from_wkb(fin['wkb'])).mean())
