"""Templo del Hospitalito: alturas con dos fotos de Wikimedia Commons.
  01   El Hospitalito (Irapuato, Gto.) 04.jpg, de Juan Carlos Fonseca Mata, 30 de mayo de 2024, CC BY-SA 4.0, con posición de cámara
  b10  TemplodelHospitalito.jpg, de Davelapo555, dominio público, 1024 de ancho, sin posición: se resuelve en el ajuste
Los pixeles de la primera se leyeron en la versión de 1280 de ancho. Origen (-101.34868, 20.67346)."""
from camara import resuelve
import numpy as np
# recortes: h01 = 600+X/2.6, 60+Y/2.6 ; hb10 = 230+X/2, Y/2
A = lambda X, Y: (None if X is None else 600+X/2.6, None if Y is None else 60+Y/2.6)
B = lambda X, Y: (None if X is None else 230+X/2, None if Y is None else Y/2)
Fi, Fd = np.array([-6.6, 19.5]), np.array([8.7, 17.8]); L = np.hypot(*(Fd-Fi)); e = (Fd-Fi)/L; n = np.array([e[1], -e[0]])   # e: a lo largo de la fachada; n: hacia adentro (norte)
if n[1] > 0: n = -n
def F(s, p=0):   # punto a s metros del extremo izquierdo de la fachada y p metros hacia adentro
    g = lambda V, q: V[q] if isinstance(q, str) else q(V) if callable(q) else q
    return lambda V: Fi[0]+e[0]*g(V, s)+n[0]*g(V, p), lambda V: Fi[1]+e[1]*g(V, s)+n[1]*g(V, p)
def P(s, p, y): x, z = F(s, p); return (x, y, z)
o = lambda uv, pt, t, *s: (*uv, pt, t, *s)
f01 = 6640*1280/7959
fotos = {
 '01': dict(gps=(38.1, 51.8), sg=6, f=f01, sf=.02, c=(640, 437.5), rumbo=-54, inc=7, obs=[
   o(A(20, None), P(0, 0, 3), 'extremo izq fachada', 3), o(A(735, 1410), P(L, 0, 0), 'esquina der fachada, piso', 2),
   o(A(305, None), P('pi', 0, 5), 'portada izq'), o(A(645, None), P('pd', 0, 5), 'portada der'),
   o(A(160, None), P('ts', 0, 14), 'torre izq 1er cuerpo'), o(A(328, None), P(lambda V: V['ts']+V['tw'], 0, 14), 'torre esquina SE'), o(A(478, None), P(lambda V: V['ts']+V['tw'], 'tw', 14), 'torre fondo'),
   o(A(328, 880), P(lambda V: V['ts']+V['tw'], 0, 'y_basa'), 'torre arranque 1er cuerpo'), o(A(328, 672), P(lambda V: V['ts']+V['tw'], 0, 'y_c1'), 'cornisa 1'), o(A(328, 443), P(lambda V: V['ts']+V['tw'], 0, 'y_c2'), 'cornisa 2'),
   o(A(309, 357), P(lambda V: V['ts']+V['tw']/2, lambda V: V['tw']/2, 'y_cup'), 'cúpula torre'), o(A(307, 277), P(lambda V: V['ts']+V['tw']/2, lambda V: V['tw']/2, 'y_lin'), 'linterna'), o(A(306, 186), P(lambda V: V['ts']+V['tw']/2, lambda V: V['tw']/2, 'y_vel'), 'veleta'),
   o(A(470, 818), P(lambda V: (V['pi']+V['pd'])/2, 0, 'y_fron'), 'frontón', 3), o(A(645, 942), P('pd', 0, 'y_corp'), 'cornisa portada'), o(A(20, 1062), P(0, 0, 'y_muro_i'), 'muro izq alto', 3),
   o(A(1035, 818), ('dx', 'y_dlin', 'dz'), 'linterna cúpula'), o(A(1034, 765), ('dx', 'y_dcruz', 'dz'), 'cruz cúpula'), o(A(1040, 906), ('dx', 'y_dcup', 'dz'), 'cúpula alta', 2),
   o(A(1310, None), (9.6, 3, -7.0), 'crucero SE', 6), o(A(1410, 1366), (8.7, 0, -14.7), 'crucero NE', 6)]),
 'b10': dict(gps=(20, 80), sg=40, f=1024*1.0, sf=.35, h=10, sh=6, sr=2, c=(512, 384), rumbo=-10, inc=-2, obs=[
   o((192, None), P(0, 0, 3), 'extremo izq fachada', 3), o(B(748, 1288), P(L, 0, 0), 'esquina der fachada, piso', 2),
   o(B(297, 1284), P('pi', 0, 0), 'portada izq, piso'), o(B(668, 1290), P('pd', 0, 0), 'portada der, piso', 2),
   o(B(95, None), P('ts', 0, 14), 'torre izq 1er cuerpo'), o(B(330, None), P(lambda V: V['ts']+V['tw'], 0, 14), 'torre esquina SE'), o(B(433, None), P(lambda V: V['ts']+V['tw'], 'tw', 14), 'torre fondo'),
   o(B(335, 728), P(lambda V: V['ts']+V['tw'], 0, 'y_basa'), 'torre arranque 1er cuerpo'), o(B(338, 486), P(lambda V: V['ts']+V['tw'], 0, 'y_c1'), 'cornisa 1'), o(B(325, 243), P(lambda V: V['ts']+V['tw'], 0, 'y_c2'), 'cornisa 2'),
   o(B(258, 121), P(lambda V: V['ts']+V['tw']/2, lambda V: V['tw']/2, 'y_cup'), 'cúpula torre'), o(B(258, 22), P(lambda V: V['ts']+V['tw']/2, lambda V: V['tw']/2, 'y_lin'), 'linterna'),
   o(B(487, 675), P(lambda V: (V['pi']+V['pd'])/2, 0, 'y_fron'), 'frontón', 2), o(B(660, 822), P('pd', 0, 'y_corp'), 'cornisa portada'),
   o(B(934, 514), ('dx', 'y_dlin', 'dz'), 'linterna cúpula'), o(B(933, 453), ('dx', 'y_dcruz', 'dz'), 'cruz cúpula'), o(B(934, 625), ('dx', 'y_dcup', 'dz'), 'cúpula alta', 2),
   o(B(1218, None), (9.6, 3, -7.0), 'crucero SE', 4), o(B(1310, None), (8.7, 3, -14.7), 'crucero NE', 4), o(B(1218, 850), (9.6, 'y_cruc', -7.0), 'azotea crucero', 3)]),
}
V0 = dict(pi=6.9, pd=13.9, ts=3.3, tw=4.7, y_basa=10.4, y_c1=15, y_c2=19.5, y_cup=21.8, y_lin=23.6, y_vel=25.6, y_fron=11.5, y_corp=8.7, y_muro_i=7.5, dx=0., dz=-10., y_dcup=14., y_dlin=16.5, y_dcruz=18., y_cruc=8.)
print('fachada', round(L, 2)); resuelve(fotos, V0, dict(dx=(0, 1.5), dz=(-10, 1.5)))
