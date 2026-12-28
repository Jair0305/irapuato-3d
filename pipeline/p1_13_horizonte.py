"""P1.13  horizonte.bin: los cerros de los alrededores, hasta 62 km, como se ven desde la ciudad.

El mapa sólo trae el relieve de la ciudad; esta malla polar alrededor del centro da la silueta de lo que hay más allá.
Base: Copernicus GLO-30 a unos 90 m. Guarda la altura sobre el nivel cero de la escena menos la caída por la curvatura
de la Tierra, con la refracción normal del aire (radio de 7/6).
Formato, todo int16: rumbos, radios, cada radio en decámetros y luego las alturas en metros, radio por radio, con el
primer rumbo al norte y en el sentido del reloj.
"""
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.merge import merge
from scipy.ndimage import map_coordinates

from p1_comun import CENTRO, CFG, MUNDO, SALIDA, merc, merc_inv

RUMBOS, R_MAX = 540, 62000
R = [800.0]
while R[-1] < R_MAX:
    R.append(R[-1] + max(250, R[-1] * .07))
R = np.round(np.minimum(R, R_MAX) / 10) * 10

lon0, lat0 = CENTRO
x0, y0 = merc(lon0, lat0)
E = 1 / (MUNDO * np.cos(np.radians(lat0)))  # un metro de la escena en Mercator 0..1
gx, gy = R_MAX * 1.02 * E * np.array([-1, 1]), R_MAX * 1.02 * E * np.array([1, -1])
(o, e), (s, n) = merc_inv(x0 + gx, y0 + gy)
fs = [rasterio.open(f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{k}/{k}.tif")
      for k in (f"Copernicus_DSM_COG_10_N{la:02d}_00_W{-lo:03d}_00_DEM"
                for la in range(int(np.floor(s)), int(np.floor(n)) + 1) for lo in range(int(np.floor(o)), int(np.floor(e)) + 1))]
a, t = merge(fs, bounds=(o, s, e, n), res=3 / 3600, resampling=Resampling.average)
a = a[0].astype("f4")


def altura(r, az):
    lon, lat = merc_inv(x0 + r * np.sin(az) * E, y0 - r * np.cos(az) * E)
    c, f = ~t * (lon, lat)
    return map_coordinates(a, [f - .5, c - .5], order=1, mode="nearest")


az = np.arange(RUMBOS) / RUMBOS * 2 * np.pi
H = np.empty((len(R), RUMBOS))
for k, r in enumerate(R):
    # De lejos manda la cresta: el punto más alto del tramo que le toca a cada radio, promediado a lo ancho del rumbo
    d = 0 if r < 5000 else r * .035
    sub = np.linspace(-1, 1, 9 if d else 1)
    ancho = np.array([-1, 0, 1]) / 3 * 2 * np.pi / RUMBOS
    H[k] = np.mean([np.max([altura(min(r + d * j, R_MAX), az + w) for j in sub], axis=0) for w in ancho], axis=0)
    H[k] -= CFG["datum"] + r * r / (2 * 7 / 6 * 6371000)
sal = np.concatenate([[RUMBOS, len(R)], R / 10, np.round(H).ravel()]).astype("<i2")
(SALIDA / "horizonte.bin").write_bytes(sal.tobytes())

print(f"horizonte.bin: {RUMBOS} rumbos x {len(R)} radios, {sal.nbytes / 1024:.0f} KB; alturas {H.min():.0f} a {H.max():.0f} m")
A = np.degrees(np.arctan2(H - 80, R[:, None]))  # elevación vista desde unos 55 m sobre el centro
for g in range(0, 360, 15):
    i = int(g / 360 * RUMBOS)
    k = int(A[:, i].argmax())
    print(f"rumbo {g:3d}: asoma {A[k, i]:.2f} grados, {H[k, i]:.0f} m a {R[k] / 1000:.1f} km")
