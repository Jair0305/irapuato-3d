"""Templo de San Francisco: alturas y crucero con cuatro fotos con posición de cámara.
Fotos de Juan Carlos Fonseca Mata, 30 de mayo de 2024, CC BY-SA 4.0, en Wikimedia Commons:
  03  Templo de San Francisco de Asís (Irapuato, Gto.) 05.jpg
  04  Templo de San Francisco de Asís (Irapuato, Guanajuato).jpg
  05  Tercera Orden y San Francisco de Asís (Irapuato, Guanajuato) II.jpg
  19  Centro histórico (Irapuato, Guanajuato) III.jpg
Los pixeles se leyeron en la versión de 1280 de ancho. Origen (-101.34592, 20.67268)."""
from camara import resuelve
import numpy as np
C = lambda X, Y=None: (None if X is None else X/1.35, None if Y is None else Y/1.35)          # s03 y s04
D = lambda X, Y=None: (None if X is None else 380+X/2, None if Y is None else 40+Y/2)          # s19
E = lambda X, Y=None: (None if X is None else 100+X/1.3, None if Y is None else 60+Y/1.3)      # s05
Fi, Fd = np.array([-32.8, -8.4]), np.array([-30.9, 13.7]); L = np.hypot(*(Fd-Fi)); e = (Fd-Fi)/L; n = np.array([e[1], -e[0]])
if n[0] < 0: n = -n
g = lambda V, q: V[q] if isinstance(q, str) else q(V) if callable(q) else q
def P(s, p, y): return (lambda V: Fi[0]+e[0]*g(V, s)+n[0]*g(V, p), y, lambda V: Fi[1]+e[1]*g(V, s)+n[1]*g(V, p))
o = lambda uv, pt, t, *s: (*uv, pt, t, *s)
iz = lambda w: (lambda V: V['ts']-V[w]/2); de = lambda w: (lambda V: V['ts']+V[w]/2); fr = lambda w: (lambda V: V['tp']-V[w]/2); at = lambda w: (lambda V: V['tp']+V[w]/2)
def torre(K, q):   # q: dict con esquinas medidas
    r = []
    for w, y in (('w0', 'y0'), ('w1', 'y1'), ('w2', 'y2')):
        a = q.get(w, {})
        if 'izq' in a: r.append(o(K(a['izq']), P(iz(w), fr(w), y), f'{w} izq'))
        if 'esq' in a: r.append(o(K(a['esq']), P(de(w), fr(w), y), f'{w} esquina SO'))
        if 'der' in a: r.append(o(K(a['der']), P(de(w), at(w), y), f'{w} fondo'))
        if 'ye' in a: r.append(o(K(None, a['ye']), P(de(w), fr(w), y), f'{y} en esquina'))
        if 'yi' in a: r.append(o(K(None, a['yi']), P(iz(w), fr(w), y), f'{y} en izq'))
    for k in ('y_cup', 'y_lin', 'y_cruz'):
        if k in q: r.append(o(K(*q[k]), P('ts', 'tp', k), k))
    return r
fotos = {
 '03': dict(gps=(-89.7, -2.5), f=6640*1280/6143, sf=.02, c=(640, 640), rumbo=92, inc=8, obs=[
   o(C(618, 1349), P(0, 0, 0), 'fachada izq, piso'), o(C(632, 790), P(0, -.3, 'y_muro'), 'muro izq alto'), o(C(1256, None), P(L, 0, 11), 'fachada der', 3),
   o(C(876, 1345), P('pi', 0, 0), 'portada izq, piso'), o(C(1240, 1340), P('pd', 0, 0), 'portada der, piso', 3), o(C(1060, 846), P(lambda V: (V['pi']+V['pd'])/2, 0, 'y_fron'), 'frontón'), o(C(872, 1097), P('pi', 0, 'y_c'), 'cornisa portada'), o(C(1060, 1155), P(lambda V: (V['pi']+V['pd'])/2, 0, 'y_arco'), 'arco puerta')]
   + torre(C, dict(w0=dict(izq=645, esq=900, yi=688), w1=dict(izq=663, esq=881, ye=472, yi=447), w2=dict(izq=683, esq=872, ye=282, yi=255), y_cup=(779, 188), y_lin=(780, 135), y_cruz=(781, 88)))),
 '04': dict(gps=(-78.3, 10.4), f=6640*1280/5870, sf=.02, c=(640, 640), rumbo=85, inc=8, obs=[
   o(C(290, 1518), P(0, 0, 0), 'fachada izq, piso'), o(C(303, 862), P(0, -.3, 'y_muro'), 'muro izq alto'), o(C(1060, None), P(L, 0, 9), 'fachada der', 4),
   o(C(578, 1524), P('pi', 0, 0), 'portada izq, piso'), o(C(1057, 1519), P('pd', 0, 0), 'portada der, piso', 3), o(C(797, 898), P(lambda V: (V['pi']+V['pd'])/2, 0, 'y_fron'), 'frontón'), o(C(570, 1213), P('pi', 0, 'y_c'), 'cornisa portada'), o(C(812, 1285), P(lambda V: (V['pi']+V['pd'])/2, 0, 'y_arco'), 'arco puerta')]
   + torre(C, dict(w0=dict(izq=322, esq=600, yi=755), w1=dict(izq=350, esq=597, ye=487, yi=490), w2=dict(izq=378, esq=585, ye=281, yi=285), y_cup=(493, 202), y_lin=(495, 150), y_cruz=(496, 107)))),
 '19': dict(gps=(-80.1, 62.1), f=6640*1280/6764, sf=.02, c=(640, 459.5), rumbo=50, inc=8, obs=[
   o(D(62, None), P(0, 0, 1), 'fachada izq', 3), o(D(70, 778), P(0, -.3, 'y_muro'), 'muro izq alto'), o(D(545, None), P(L, 0, 3), 'fachada der', 4),
   o(D(1027, 850), P(lambda V: L-V['nz'], 'cx0', 'y_nave'), 'crucero, rincón', 2), o(D(1202, 835), P(lambda V: L-V['nz']+V['cs'], 'cx0', 'y_nave'), 'crucero esq SO', 2), o(D(1331, 880), P(lambda V: L-V['nz']+V['cs'], lambda V: V['cx0']+V['cw'], 'y_nave'), 'crucero esq SE', 2),
   o(D(933, 573), ('dx', 'y_dl', 'dz'), 'cúpula, linterna'), o(D(933, 507), ('dx', 'y_dx', 'dz'), 'cúpula, cruz'), o(D(934, 650), ('dx', 'y_dc', 'dz'), 'cúpula, alto')]
   + torre(D, dict(w0=dict(izq=85, yi=688), w1=dict(izq=112, esq=264, der=385, ye=408, yi=452), w2=dict(izq=138, esq=265, der=372, ye=222, yi=257), y_cup=(260, 138), y_lin=(261, 78), y_cruz=(264, 18)))),
 '05': dict(gps=(-86.8, 62.3), f=6640*1280/6899, sf=.02, c=(640, 427), rumbo=43, inc=8, obs=[
   o(E(862, None), P(0, 0, 15), 'fachada izq', 2), o(E(857, 524), P(0, -.3, 'y_muro'), 'muro izq alto'), o(E(1437, 372), ('dx', 'y_dl', 'dz'), 'cúpula, linterna'), o(E(1437, 424), ('dx', 'y_dc', 'dz'), 'cúpula, alto', 2)]
   + torre(E, dict(w0=dict(yi=470), w1=dict(izq=868, esq=965, der=1044, ye=292, yi=316), w2=dict(izq=877, esq=965, der=1027, ye=181, yi=197), y_cup=(945, 118), y_lin=(945, 83), y_cruz=(944, 47)))),
}
V0 = dict(pi=9., pd=21., ts=4.2, tp=4.2, w0=8.2, w1=7.2, w2=6.4, y_muro=18.5, y0=22., y1=29., y2=35., y_cup=37.5, y_lin=39., y_cruz=40.5, y_fron=17., y_c=8., y_arco=6., nz=.5, cx0=44., cs=8., cw=13., y_nave=17., dx=15.6, dz=3.1, y_dc=24., y_dl=26., y_dx=28.)
print('fachada', round(L, 2)); V, s, _ = resuelve(fotos, V0, dict(tp=(4.4, .8), dx=(15.6, 2), dz=(3.1, 2), cx0=(44, 4), cw=(13, 2), nz=(.5, 1)))
