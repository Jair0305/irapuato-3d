"""Ajuste de cámaras contra la planta: mínimos cuadrados con alturas y planta parcial como incógnitas.
Marco local del monumento: x este, y arriba, z sur. Cada foto: posición a priori (GPS), focal en px a priori, centro óptico y observaciones (u, v, punto).
Un punto es (X, Y, Z); cada coordenada es número, nombre de variable o función del diccionario de variables."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '2'
import numpy as np
from scipy.optimize import least_squares

def val(q, V): return q(V) if callable(q) else V[q] if isinstance(q, str) else q
def proyecta(c, P, cx, cy):
    x0, y0, z0, yaw, pit, rol, f = c; d = P-np.array([x0, y0, z0])
    sy, cy_ = np.sin(yaw), np.cos(yaw)          # yaw: rumbo desde el norte hacia el este
    der = np.array([cy_, 0, sy]); fre = np.array([sy, 0, -cy_])
    a, b, h = d@der, d@fre, d[1]
    cp, sp = np.cos(pit), np.sin(pit); z = b*cp+h*sp; y = -b*sp+h*cp
    u, v = f*a/z, -f*y/z; cr, sr = np.cos(rol), np.sin(rol)
    return cx+u*cr-v*sr, cy+u*sr+v*cr
def resuelve(fotos, V0, previos={}, sig=1.5, verb=True):
    """fotos: {nombre: dict(gps=(x,z), sg=5, f=, sf=.03, c=(cx,cy), h=1.6, rumbo=grados, inc=grados, obs=[(u,v,(X,Y,Z),etiqueta[,sigma])])}"""
    nv = list(V0); nf = list(fotos); x0 = [V0[k] for k in nv]
    for n in nf:
        q = fotos[n]; x0 += [q['gps'][0], q.get('h', 1.6), q['gps'][1], np.radians(q['rumbo']), np.radians(q.get('inc', 5)), 0., 1.]
    def res(x, todo=False):
        V = dict(zip(nv, x)); r = []; inf = []
        for k, (m, s) in previos.items(): r.append((V[k]-m)/s)
        for i, n in enumerate(nf):
            q = fotos[n]; c = x[len(nv)+7*i:len(nv)+7*i+7]; cc = [*c[:6], c[6]*q['f']]
            sg = q.get('sg', 5); r += [(c[0]-q['gps'][0])/sg, (c[2]-q['gps'][1])/sg, (c[1]-q.get('h', 1.6))/q.get('sh', .4), np.degrees(c[5])/q.get('sr', 1.5), (c[6]-1)/q.get('sf', .03)]
            for o in q['obs']:
                P = np.array([float(val(t, V)) for t in o[2]]); u, v = proyecta(cc, P, *q['c']); s = o[4] if len(o) > 4 else sig
                if o[0] is not None: r.append((u-o[0])/s)
                if o[1] is not None: r.append((v-o[1])/s)
                inf.append((n, o[3], None if o[0] is None else u-o[0], None if o[1] is None else v-o[1]))
        return (np.array(r), inf) if todo else np.array(r)
    k = len(nv); x0 = np.array(x0, float); lo, hi = np.full(len(x0), -np.inf), np.full(len(x0), np.inf); esc = np.r_[np.full(k, 1.), np.tile([5, .5, 5, .1, .1, .02, .02], len(nf))]
    for i, n in enumerate(nf):                      # arranque: rumbo e inclinación que mejor cuadran con la geometría supuesta vista desde el GPS
        q = fotos[n]; j = k+7*i; ru, inc = [], []; cx, cy = q['c']
        for o in q['obs']:
            P = np.array([float(val(t, V0)) for t in o[2]]); d = P-np.array([q['gps'][0], q.get('h', 1.6), q['gps'][1]])
            if o[0] is not None: ru.append(np.arctan2(d[0], -d[2])-np.arctan((o[0]-cx)/q['f']))
            if o[1] is not None: inc.append(np.arctan2(d[1], np.hypot(d[0], d[2]))-np.arctan((cy-o[1])/q['f']))
        if q.get('sg', 5) < 15: x0[j+3], x0[j+4] = np.median(np.unwrap(ru)), np.median(inc)
        r = 4*q.get('sg', 5); m = np.array([r, 4*q.get('sh', .4), r, .6, .4, .12, 4*q.get('sf', .03)]); c = np.array([q['gps'][0], q.get('h', 1.6), q['gps'][1], x0[j+3], x0[j+4], 0, 1]); lo[j:j+7], hi[j:j+7] = c-m, c+m
    x = np.r_[x0[:k], least_squares(lambda y: res(np.r_[x0[:k], y]), x0[k:], x_scale=esc[k:], bounds=(lo[k:], hi[k:]), max_nfev=100).x]   # etapa 1: solo cámaras
    x = least_squares(res, x, x_scale=esc, bounds=(lo, hi), max_nfev=100).x                                                               # etapa 2: todo, error lineal
    s = least_squares(res, x, loss='soft_l1', f_scale=2, x_scale=esc, bounds=(lo, hi), max_nfev=200); C = np.linalg.pinv(s.jac.T@s.jac); e = np.sqrt(np.maximum(np.diag(C), 0)); g = max(1, 2*s.cost/max(1, len(s.fun)-len(x0)))**.5
    if verb:
        for i, n in enumerate(nf):
            c = s.x[len(nv)+7*i:len(nv)+7*i+7]; print(f'{n}: cámara x {c[0]:.1f} z {c[2]:.1f} h {c[1]:.1f}  rumbo {np.degrees(c[3]):.1f} incl {np.degrees(c[4]):.1f} giro {np.degrees(c[5]):.1f} focal x{c[6]:.3f}  (gps {fotos[n]["gps"]})')
        for n, t, du, dv in res(s.x, True)[1]: print(f'   {n:5} {t:30} du {"" if du is None else f"{du:6.1f}"}  dv {"" if dv is None else f"{dv:6.1f}"}')
        for i, k in enumerate(nv): print(f'  {k:14} {s.x[i]:8.2f} ± {e[i]*g:.2f}')
        print('  costo', round(2*s.cost, 1), 'obs', len(s.fun), 'incógnitas', len(x0))
    return dict(zip(nv, s.x)), dict(zip(nv, e*g)), s
