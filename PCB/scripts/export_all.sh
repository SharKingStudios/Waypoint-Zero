#!/usr/bin/env bash
# Checks, then ../production (JLCPCB files) and ../media (renders) from the board as it is.  Never changes the board.
set -e; cd "$(dirname "$0")/.."; K="${KICAD_BIN:-/c/Program Files/KiCad/10.0/bin}"; CLI="$K/kicad-cli.exe"
mkdir -p reports; "$CLI" sch erc --severity-all -o reports/erc.rpt waypoint-zero.kicad_sch
"$CLI" sch export pdf -o reports/schematic.pdf waypoint-zero.kicad_sch >/dev/null; "$CLI" sch export netlist -o reports/waypoint-zero.net waypoint-zero.kicad_sch >/dev/null; bash scripts/drc.sh
"$CLI" pcb drc --schematic-parity --severity-all -o reports/drc.rpt waypoint-zero.kicad_pcb | tail -3; rm -f reports/drc.json
P=../production; M=../media; G="$(mktemp -d)"; GW="$(cygpath -m "$G" 2>/dev/null || echo "$G")"; mkdir -p "$P" "$M"
"$CLI" pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --use-drill-file-origin --subtract-soldermask -o "$GW/" waypoint-zero.kicad_pcb >/dev/null
"$CLI" pcb export drill --format excellon --drill-origin plot --excellon-separate-th --excellon-units mm --generate-map --map-format gerberx2 -o "$GW/" waypoint-zero.kicad_pcb >/dev/null
python -c "
import zipfile,glob,os,sys
z=zipfile.ZipFile('../production/waypoint-zero.zip','w',zipfile.ZIP_DEFLATED)
[z.write(f,os.path.basename(f)) for f in sorted(glob.glob(sys.argv[1]+'/*')) if not f.endswith('.gbrjob') and 'drl_map' not in f]; print(z.namelist())" "$GW"; rm -rf "$G"
"$CLI" pcb export ipcd356 -o "$P/netlist.ipc" waypoint-zero.kicad_pcb >/dev/null
"$K/python.exe" scripts/export_jlc.py 2>&1 | grep -v Debug; "$K/python.exe" scripts/verify.py 2>&1 | grep -v Debug | tee reports/verify.txt
if [ "$1" != "--no-render" ]; then
# Each render gets its own copy of the project, because KiCad locks the project file and parallel runs would collide on it.
# The solder mask colour (RRGGBBAA) is set in those copies only.  It changes the pictures, not the gerbers.
MASK="${MASK:-0C0C0EF5}"
r() { local T; T="$(mktemp -d)"; cp -r waypoint-zero.kicad_pcb waypoint-zero.kicad_pro 3dmodels waypoint-zero.pretty fp-lib-table "$T/"; python scripts/mask_colour.py "$(cygpath -m "$T" 2>/dev/null || echo "$T")/waypoint-zero.kicad_pcb" "$MASK"; "$CLI" pcb render -w 2400 -h 1500 --quality high "$@" "$(cygpath -m "$T" 2>/dev/null || echo "$T")/waypoint-zero.kicad_pcb" >/dev/null; rm -rf "$T"; }
r --side top --zoom 1.5 -o "$M/top.png" & r --side bottom --zoom 1.5 -o "$M/bottom.png" &
r --rotate "-40,0,20" --zoom 0.95 --perspective --floor -o "$M/perspective.png" & wait
"$K/python.exe" scripts/flatten.py "$M/top.png" "$M/bottom.png" "$M/perspective.png"; fi
bash scripts/overlay.sh
