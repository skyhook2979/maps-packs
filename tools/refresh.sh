#!/bin/bash
# Weekly refresh of the six southern Turkey packs from the Geofabrik Turkey extract (free, keyless).
set -e
cd "$(dirname "$0")"; export REPO="$(cd .. && pwd)"
curl -fL -o turkey.pbf https://download.geofabrik.de/europe/turkey-latest.osm.pbf
python3 ex_tr.py turkey.pbf > ex.log 2>&1
python3 ex_fw.py turkey.pbf > exfw.log 2>&1
python3 ex_wid.py turkey.pbf > exwid.log 2>&1
python3 mkpoi_tr.py hatay adana gaziantep_kilis osmaniye_maras mersin sanliurfa > mkpoi.log 2>&1
for id in hatay adana gaziantep_kilis osmaniye_maras mersin sanliurfa; do node b5.js $id all; done
python3 finalize.py > fin.log 2>&1
rm -f turkey.pbf nodes.idx
