#!/usr/bin/env bash
cd "$(dirname "$0")/.."; CLI="${KICAD_CLI:-/c/Program Files/KiCad/10.0/bin/kicad-cli.exe}"; mkdir -p reports
"$CLI" pcb drc --schematic-parity --severity-all --format json -o reports/drc.json waypoint-zero.kicad_pcb >/dev/null
python - <<'P'
import json,collections
d=json.load(open("reports/drc.json",encoding="utf8")); al=d["violations"]+d["unconnected_items"]+d["schematic_parity"]
print(collections.Counter((v["severity"],v["type"]) for v in al))
for v in al[:60]: print(v["type"],"|",v["description"][-70:],"|"," ## ".join("%s @%.2f,%.2f"%(i["description"][:60],i["pos"]["x"]-100,i["pos"]["y"]-80) for i in v["items"]))
P
