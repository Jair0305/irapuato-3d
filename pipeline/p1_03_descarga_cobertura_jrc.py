"""P1.3  Recortes de ESA WorldCover 2021 v200 (10 m) y JRC Global Surface Water 1984-2021 (30 m)."""
import math

import rasterio
from rasterio.windows import from_bounds

from p1_comun import BBOX, TMP

M = 0.05
B = (BBOX[0] - M, BBOX[1] - M, BBOX[2] + M, BBOX[3] + M)
# Los mosaicos se llaman por una esquina: WorldCover por la suroeste (3 grados) y JRC por la noroeste (10 grados).
WC = {f"N{math.floor(y / 3) * 3:02d}W{-math.floor(x / 3) * 3:03d}" for x in B[::2] for y in B[1::2]}
JRC = {f"{-math.floor(x / 10) * 10}W_{math.ceil(y / 10) * 10}N" for x in B[::2] for y in B[1::2]}
if len(WC) > 1 or len(JRC) > 1:
    raise SystemExit(f"El recuadro cruza mosaicos y este paso lee uno solo: {WC} {JRC}")
FUENTES = {
    "worldcover": f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{WC.pop()}_Map.tif",
    "gsw_ocurrencia": f"https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_{JRC.pop()}v1_4_2021.tif",
}
for n, u in FUENTES.items():
    with rasterio.open("/vsicurl/" + u) as s:
        w = from_bounds(*B, s.transform).round_offsets().round_lengths()
        a = s.read(1, window=w)
        p = dict(driver="GTiff", height=a.shape[0], width=a.shape[1], count=1, dtype=a.dtype, crs=s.crs,
                 transform=s.window_transform(w), compress="deflate", tiled=True)
    with rasterio.open(TMP / f"{n}.tif", "w", **p) as d:
        d.write(a, 1)
    print(n, a.shape, sorted(set(a[::7, ::7].ravel().tolist()))[:20])
