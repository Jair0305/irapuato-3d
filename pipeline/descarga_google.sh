#!/bin/sh
# Huellas de Google Open Buildings v3 (CC BY 4.0) dentro del área, con todas las que publica Google. Overture solo trae las más seguras.
# Lee el archivo de la celda S2 (campo "s2" de ciudades/<ciudad>.json) sin guardarlo completo. Uso: pipeline/descarga_google.sh irapuato
set -e; cd "$(dirname "$0")"; C=$1; SAL=../trabajo/$C/raw; mkdir -p "$SAL"; [ -s "$SAL/google_v3.csv" ] && exit 0
PY=../.venv/bin/python; eval "$($PY -c "import json;c=json.load(open('../ciudades/$C.json'));b=c['bbox'];print('O=%s S=%s E=%s N=%s T=\"%s\"' % (*b, ' '.join(c.get('s2', []))))")"; [ -n "$T" ] || exit 0
echo 'latitude,longitude,area_in_meters,confidence,geometry,full_plus_code' > "$SAL/google_v3.parcial"
for t in $T; do curl -sSf --retry 4 "https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/${t}_buildings.csv.gz" | gunzip -c | LC_ALL=C awk -F, -v o="$O" -v s="$S" -v e="$E" -v n="$N" '$1 >= s && $1 <= n && $2 >= o && $2 <= e' >> "$SAL/google_v3.parcial"; done
mv "$SAL/google_v3.parcial" "$SAL/google_v3.csv"; wc -l "$SAL/google_v3.csv"
