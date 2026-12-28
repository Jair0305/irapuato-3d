"""Santuario de la Soledad: torre, cúpula y muros con cinco fotos con posición de cámara y tres alturas del INEGI.
Fotos de Juan Carlos Fonseca Mata, 30 de mayo de 2024, CC BY-SA 4.0, en Wikimedia Commons:
  07  Templo de la Soledad (Irapuato, Guanajuato).jpg
  09  Templo de Nuestra Señora de la Soledad (Irapuato).jpg
  10  Templo de Nuestra Señora de la Soledad (Irapuato, GTO).jpg
  12  Plaza de los Fundadores (Irapuato, Guanajuato).jpg
  21  Irapuato, Gto. mayo2024 03.jpg
Los pixeles se leyeron en la versión de 1280 de ancho. Origen (-101.3480, 20.6723).
s: metros desde el extremo norte de la fachada hacia el sur; p: metros hacia adentro (poniente).
Uso: python soledad.py [error supuesto de los techos del INEGI, en metros]. Con 30, el INEGI casi no cuenta."""
from camara import resuelve
import numpy as np
N, S = np.array([-3.0, -9.7]), np.array([5.1, 17.2]); L = np.hypot(*(S-N)); e = (S-N)/L; n = np.array([-e[1], e[0]])     # n hacia el poniente
if n[0] > 0: n = -n
g = lambda V, q: V[q] if isinstance(q, str) else q(V) if callable(q) else q
def P(s, p, y): return (lambda V: S[0]+V["sx"]-e[0]*(L-g(V, s))+n[0]*g(V, p), y, lambda V: S[1]+V["sz"]-e[1]*(L-g(V, s))+n[1]*g(V, p))
o = lambda uv, pt, t, *s: (*uv, pt, t, *s)
def K(x0, y0, k): return lambda X, Y=None: (None if X is None else x0+X/k, None if Y is None else y0+Y/k)
A10, B10, A07, A12, A21, A09 = K(330, 0, 1.6), K(0, 380, 1.3), K(0, 0, 1.3), K(0, 0, 1.25), K(0, 0, 1.25), K(0, 0, 1.7)
c = lambda w, a, b: P(lambda V: V['ts']+a*V[w]/2, lambda V: V['w0']/2+V['tp']+b*V[w]/2, None)[0::2]
def esq(w, cual, y):   # esquinas de un cuerpo de la torre: NE, NO, SO, SE
    a, b = dict(NE=(-1, -1), NO=(-1, 1), SO=(1, 1), SE=(1, -1))[cual]; x, z = c(w, a, b); return (x, y, z)
eje = lambda y: P('ts', lambda V: V['w0']/2+V['tp'], y); dom = lambda y: P('ds', 'dp', y)
def noroeste(k, t0, t1, t2, cono, cruz, D, dl, dv, extra=[]):
    r = []
    for w, y, q in (('w0', 'y0', t0), ('w1', 'y1', t1), ('w2', 'y2', t2)):
        iz, de = q
        if iz: r.append(o(k(*iz), esq(w, 'NE', y), f'{w} NE'))
        if de: r.append(o(k(*de), esq(w, 'SO', y), f'{w} SO'))
    return r+[o(k(*cono), eje('y_cono'), 'remate torre'), o(k(*cruz), eje('y_cruz'), 'cruz torre'), o(k(*D), dom('y_dc'), 'cúpula alto', 2), o(k(*dl), dom('y_dl'), 'linterna cúpula'), o(k(*dv), dom('y_dv'), 'veleta cúpula')]+extra
AB = np.array([-41.4, 1.6])-N; AB = AB/np.hypot(*AB)     # muro norte, de A hacia el poniente
M = lambda j, y: (lambda V: N[0]+V["ax"]+AB[0]*g(V, j), y, lambda V: N[1]+V["az"]+AB[1]*g(V, j))
R = np.array([69.4, -1.3])-np.array([5.2, 17.6]); R = R/np.hypot(*R); W = lambda q, y: (lambda V: 5.2+R[0]*g(V, q), y, lambda V: 17.6+R[1]*g(V, q))
F = 6640*1280
fotos = {
 '10': dict(gps=(-38.2, -42.4), f=F/7952, sf=.02, c=(640, 480), rumbo=135, inc=10, obs=noroeste(A10, ((207, 703), None), ((258-12, 545), (463, 553)), ((257, 405), (455, 425)), (358, 292), (356, 232), (1177, 445), (1172, 330), (1165, 268),
   [o(A10(342, 795), M(0, 'y_rojo'), 'muro rojo, rincón', 2), o(A10(975, 683), M('j', 'y_osc'), 'muro oscuro, arranque', 2), o(B10(None, 575), M(0, 0), 'piso en A', 6), o(B10(None, 575), M('j', 0), 'piso en J', 6)])),
 '07': dict(gps=(-48.0, -18.7), f=F/7525, sf=.02, c=(640, 480), rumbo=125, inc=15, obs=noroeste(A07, ((272, 553), None), ((308, 402), (512, 402)), ((330, 283), (510, 293)), (427, 178), (429, 125), (1100, 227), (1084, 118), (1084, 65),
   [o(A07(260, 612), M(0, 'y_rojo'), 'muro rojo, rincón', 2), o(A07(570, 477), M('j', 'y_osc'), 'muro oscuro, arranque', 2), o(A07(1230, 235), M('jb', 'y_osc'), 'muro oscuro, esquina O', 2)])),
 '12': dict(gps=(-50.3, -60.0), f=F/8085, sf=.02, c=(640, 426.5), rumbo=140, inc=8, obs=noroeste(A12, ((700, 503), None), ((718, 408), (848, 413)), ((727, 328), (842, 340)), (785, 258), (785, 222), (1262, 378), (1259, 310), (1259, 270),
   [o(A12(789, 562), M(0, 'y_rojo'), 'muro rojo, rincón', 2), o(A12(1143, 532), M('j', 'y_osc'), 'muro oscuro, arranque', 2), o(A12(None, 858), M('j', 0), 'piso en J', 4), o(A12(None, 855), M(0, 0), 'piso en A', 5)])),
 '21': dict(gps=(-66.9, -37.8), f=F/8021, sf=.02, c=(640, 426.5), rumbo=115, inc=8, obs=noroeste(A21, ((848, 455), None), ((862, 350), (992, 352)), ((868, 275), (984, 272)), (922, 200), (922, 163), (1410, 250), (1409, 175), (1407, 135),
   [o(A21(888, 513), M(0, 'y_rojo'), 'muro rojo, rincón', 2), o(A21(1155, 455), M('j', 'y_osc'), 'muro oscuro, arranque', 2), o(A21(None, 785), M('j', 0), 'piso en J', 4), o(A21(None, 790), M(0, 0), 'piso en A', 5)])),
 '09': dict(gps=(89.7, 15.7), f=F/6455, sf=.02, c=(640, 427), rumbo=-85, inc=5, obs=[
   o(A09(462, 553), P(L, 0, 'y_fs'), 'fachada S alto'), o(A09(1050, 612), P(0, 0, 'y_fn'), 'fachada N alto'), o(A09(1048, 546), esq('w0', 'NE', 'y0'), 'w0 NE'),
   o(A09(818, 405), esq('w1', 'SO', 'y1'), 'w1 SO'), o(A09(1020, 398), esq('w1', 'NE', 'y1'), 'w1 NE'), o(A09(826, 277), esq('w2', 'SO', 'y2'), 'w2 SO'), o(A09(1010, 270), esq('w2', 'NE', 'y2'), 'w2 NE'),
   o(A09(917, 152), eje('y_cono'), 'remate torre'), o(A09(917, 90), eje('y_cruz'), 'cruz torre'), o(A09(454, 412), dom('y_dl'), 'linterna cúpula'), o(A09(458, 338), dom('y_dv2'), 'cruz cúpula'),
   o(A09(774, 462), P(lambda V: V['cs'], 0, 'y_est'), 'estatua central', 2), o(A09(1190, 1113), W('q1', 0), 'piso 1', 3), o(A09(1450, 1133), W('q2', 0), 'piso 2', 3), o(A09(440, 850), W(0, 'y_pres'), 'cornisa Presidencia', 3)]),
}
V0 = dict(sx=0., sz=0., ax=0., az=0., ts=4.5, tp=0., w0=8., w1=7.4, w2=6.8, y0=20., y1=28., y2=35., y_cono=41., y_cruz=43.5, ds=16., dp=30., y_dc=23., y_dl=27.5, y_dv=30., y_dv2=30.5, y_rojo=13., y_osc=14., j=17., jb=36., y_fs=17., y_fn=16., cs=17., y_est=21., q1=20., q2=35., y_pres=7.5)
import sys
q = float(sys.argv[1]) if len(sys.argv) > 1 else .7
print('fachada', round(L, 2), 'sigma INEGI', q); resuelve(fotos, V0, dict(sx=(0, 1.5), sz=(0, 1.5), ax=(0, 1.5), az=(0, 1.5), tp=(0, .25), ds=(17, 3), dp=(30, 4), y_rojo=(14.3, q), y_osc=(14.3, q), y_pres=(8.3, q)))
