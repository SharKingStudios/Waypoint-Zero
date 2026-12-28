#!/usr/bin/env bash
# Regenerate footprints, project file and schematic, then ERC + netlist + PDF
set -e; cd "$(dirname "$0")/.."; CLI="${KICAD_CLI:-/c/Program Files/KiCad/10.0/bin/kicad-cli.exe}"
python scripts/gen_footprints.py >/dev/null; python scripts/gen_schematic.py; [ -f waypoint-zero.kicad_pro ] || python scripts/gen_project.py
"$CLI" fp upgrade --force waypoint-zero.pretty >/dev/null
for f in *.kicad_sch; do "$CLI" sch upgrade --force "$f" >/dev/null; done
mkdir -p reports; "$CLI" sch erc --severity-all -o reports/erc.rpt waypoint-zero.kicad_sch
"$CLI" sch export pdf -o reports/schematic.pdf waypoint-zero.kicad_sch >/dev/null
"$CLI" sch export netlist -o reports/waypoint-zero.net waypoint-zero.kicad_sch >/dev/null
