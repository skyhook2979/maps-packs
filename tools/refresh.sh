#!/bin/bash
# Weekly refresh of the six southern Turkey packs from the Geofabrik Turkey extract (free, keyless).
# A status file is written on success and on failure; a failed run exits non-zero and commits nothing.
set -u
cd "$(dirname "$0")"; export REPO="$(cd .. && pwd)"
STATUS="$REPO/refresh-status.json"
step=download; code=1; attempts=0; upstream=unknown
write_status(){
python3 - "$STATUS" "$1" "$step" "$code" "$attempts" "$upstream" <<'PY'
import json,sys,datetime
p,res,step,code,att,up=sys.argv[1:7]
json.dump({"result":res,"step":step,"exit":int(code),"attempts":int(att),"upstream_date":up,
 "assembly":datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")},open(p,"w"),indent=1)
PY
}
run(){ python3 "$@" > /dev/null 2>&1 || { code=$?; write_status failure; exit "$code"; }; }
for i in 1 2 3; do
  attempts=$i
  if curl -fL --retry 0 -o turkey.pbf https://download.geofabrik.de/europe/turkey-latest.osm.pbf; then code=0; break
  else code=$?; echo "download attempt $i failed ($code)"; [ "$i" -lt 3 ] && sleep $((i*10)); fi
done
if [ "$code" -ne 0 ]; then write_status failure; echo "refresh failed at $step (exit $code after $attempts attempts)"; exit "$code"; fi
upstream=$(osmium fileinfo -e turkey.pbf 2>/dev/null | sed -n 's/.*timestamp=\([^ ]*\).*/\1/p' | head -1)
[ -z "$upstream" ] && upstream=unknown
step=extract; run ex_tr.py turkey.pbf
step=extract; run ex_fw.py turkey.pbf
step=extract; run ex_wid.py turkey.pbf
step=poi;  run mkpoi_tr.py hatay adana gaziantep_kilis osmaniye_maras mersin sanliurfa
step=build
for id in hatay adana gaziantep_kilis osmaniye_maras mersin sanliurfa; do
  node b5.js $id all > /dev/null 2>&1 || { code=$?; write_status failure; exit "$code"; }
done
step=finalize; run finalize.py
rm -f turkey.pbf nodes.idx
step=commit; code=0; write_status success; echo "refresh succeeded (upstream $upstream)"
