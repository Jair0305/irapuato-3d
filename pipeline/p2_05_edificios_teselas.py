#!/usr/bin/env python3
"""P2-05. edificios.pmtiles: z14 completo sin cortar huellas, z12-13 solo grandes o altas."""
from p2_comun import *
import subprocess
t = pq.read_table(TMP+'edificios.parquet').to_pydict(); g = shapely.from_wkb(t['wkb']); N = len(g)
def prop(i):
    p = dict(h=t['h'][i], f=t['f'][i], u=t['u'][i], b=t['b'][i], i=t['i'][i])
    if t['a'][i]: p['a'] = t['a'][i]
    if t['c'][i] >= 0: p['c'] = t['c'][i]
    if t['n'][i]: p['n'] = t['n'][i]
    return p
orden = np.argsort(t['i']); escribe_geojsonl(TMP+'edi14.geojsonl', ((g[i], prop(i)) for i in orden))
with open(TMP+'edi13.geojsonl', 'w') as f:
    for i in orden:
        z = z_min(t['h'][i], t['area'][i], t['u'][i])
        if z: f.write('{"type":"Feature","tippecanoe":{"minzoom":%d},"properties":%s,"geometry":%s}\n' % (z, json.dumps(prop(i), ensure_ascii=False), shapely.to_geojson(g[i])))
com = ['tippecanoe', '-q', '-f', '-P', '-l', 'edificios', '-pf', '-pk', '-ps', '-pt', '-pc', '-b', '0', '-r1', '-d', '13', '-D', '13', '-x', 'zz']
subprocess.run(com+['-Z14', '-z14', '-o', TMP+'e14.pmtiles', TMP+'edi14.geojsonl'], check=True)
subprocess.run(com+['-Z12', '-z13', '-o', TMP+'e13.pmtiles', TMP+'edi13.geojsonl'], check=True)
une(SAL+'edificios.pmtiles', [TMP+'e14.pmtiles', TMP+'e13.pmtiles'], f'Edificios de {CFG["nombre"]}', HUELLAS+('. Alturas: cálculo propio con modelos de elevación del INEGI' if 4 in t['f'] else ''))
