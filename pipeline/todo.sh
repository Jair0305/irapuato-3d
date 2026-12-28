#!/bin/sh
# Rehace todos los datos de una ciudad. Uso: pipeline/todo.sh irapuato
# Los pasos de una misma línea "junto" no dependen entre sí y corren a la vez. La salida de cada uno queda en trabajo/<ciudad>/<paso>.log
set -e; cd "$(dirname "$0")"; export CIUDAD=$1 PYTHONWARNINGS=ignore GDAL_CACHEMAX=256; PY=../.venv/bin/python; T=../trabajo/$1
mkdir -p $T/tmp_p1 $T/tmp_p2 $T/obt ../web/public/datos/$1
costa=$($PY -c "import json;print(int(json.load(open('../ciudades/$1.json'))['costa']))")
p() { t0=$(date +%s); $PY "$@" > $T/${1%.py}.log 2>&1 || { echo "FALLO $1"; tail -20 $T/${1%.py}.log; return 1; }; echo "== $1 $(($(date +%s) - t0)) s"; }
junto() { ids=; for s in "$@"; do p $s & ids="$ids $!"; done; for i in $ids; do wait $i; done; }
./descarga_google.sh $1 & g=$!; ./descarga_overture.sh $1; wait $g
junto p1_02_descarga_glo30.py p1_03_descarga_cobertura_jrc.py p1_06_descarga_sentinel.py p1_13_horizonte.py p2_01_openbuildings.py
junto p1_04_dem.py p1_10_satelite.py p1_11_agua_historica_cobertura.py p2_02_huellas.py p2_06_agua.py
if [ "$costa" = 1 ]; then p p1_07_agua_campo.py; p p1_09_agua_color.py; p p1_12_agua_json_estadisticas.py; fi
rm -f $T/tmp_p2/color.npy
junto p1_05_relieve_pmtiles.py p2_03_muestreo.py p2_12_inegi.py
p p2_04_atributos.py; p p2_09_color.py; p p2_04_atributos.py
junto p2_05_edificios_teselas.py p2_07_base.py p2_10_celdas.py p2_13_lejos.py
p p2_08_arboles.py; p p2_11_resumen.py; p p2_91_valida.py; echo "LISTO $1"
