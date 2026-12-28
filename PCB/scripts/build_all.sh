#!/usr/bin/env bash
# Schematic -> board -> checks -> JLCPCB files -> renders.  OVERWRITES the board, artwork included.  To export the board as it is, use export_all.sh.
set -e; cd "$(dirname "$0")/.."; K="${KICAD_BIN:-/c/Program Files/KiCad/10.0/bin}"; CLI="$K/kicad-cli.exe"
bash scripts/build_schematic.sh; "$K/python.exe" scripts/gen_pcb.py 2>&1 | grep -v Debug; bash scripts/export_all.sh
