#!/usr/bin/env bash
# Plot layer SVG/PNG previews into $1
cd "$(dirname "$0")/.."; CLI="${KICAD_CLI:-/c/Program Files/KiCad/10.0/bin/kicad-cli.exe}"; O="$1"; mkdir -p "$O"
"$CLI" pcb render --side top --zoom 1 -w 2200 -h 1200 --quality basic --background opaque -o "$O/top.png" waypoint-zero.kicad_pcb >/dev/null
"$CLI" pcb render --side bottom -w 2200 -h 1200 --quality basic --background opaque -o "$O/bot.png" waypoint-zero.kicad_pcb >/dev/null
"$CLI" pcb export pdf --mode-single --layers F.Cu,F.Mask,Edge.Cuts,F.Fab -o "$O/f.pdf" waypoint-zero.kicad_pcb >/dev/null
"$CLI" pcb export pdf --mode-single --layers B.Cu,B.Mask,Edge.Cuts -o "$O/b.pdf" waypoint-zero.kicad_pcb >/dev/null
