#!/usr/bin/env bash
# Overlay the finished board on the Pi Zero 2 W drawing dimensions -> ../media/pi-zero-overlay.svg/.png
set -e; cd "$(dirname "$0")/.."; CLI="${KICAD_CLI:-/c/Program Files/KiCad/10.0/bin/kicad-cli.exe}"; T="$(mktemp -d)"
"$CLI" pcb export svg --mode-single --black-and-white --page-size-mode 2 --exclude-drawing-sheet --layers F.Mask,F.Fab,F.Silkscreen,Edge.Cuts -o "$T/b.svg" waypoint-zero.kicad_pcb >/dev/null
python - "$(cygpath -m "$T/b.svg")" <<'P'
import re,sys
s=open(sys.argv[1],encoding="utf8").read(); vb=re.search(r'viewBox="([^"]*)"',s).group(1); print("viewBox",vb); body=s[s.index(">",s.index("<svg"))+1:s.rindex("</svg>")]
m='stroke="#e6007e" stroke-width=".22" fill="none" stroke-dasharray="1 .5"'; o=[f'<rect x="0" y="0" width="65" height="30" rx="3" {m}/>']
for x,y in ((3.5,3.5),(61.5,3.5),(3.5,26.5),(61.5,26.5)): o.append(f'<circle cx="{x}" cy="{y}" r="1.375" {m}/><path d="M{x-2.2} {y}h4.4M{x} {y-2.2}v4.4" stroke="#e6007e" stroke-width=".1"/>')
for i in range(20):
    for y in (2.23,4.77): o.append(f'<circle cx="{8.37+2.54*i:.2f}" cy="{y}" r=".5" fill="#e6007e"/>')
for x,w,n in ((12.4,11.2,"mini-HDMI 12.4"),(41.4,7.6,"USB 41.4"),(54.0,7.6,"PWR 54.0")):
    o.append(f'<rect x="{x-w/2}" y="25.2" width="{w}" height="5.6" {m}/><path d="M{x} 24.4V38" stroke="#e6007e" stroke-width=".12"/><text x="{x}" y="39.6" font-size="1.5" text-anchor="middle" fill="#e6007e" font-family="sans-serif">{n}</text>')
o.append('<path d="M3.5 -2.6H61.5M3.5 -3.4v1.6M61.5 -3.4v1.6M0 -5.6H65M0 -6.4v1.6M65 -6.4v1.6M-3 0V30M-3.8 0h1.6M-3.8 30h1.6" stroke="#e6007e" stroke-width=".12"/>')
for x,y,t in ((32.5,-3,"58.0 between holes, header centred at 32.5"),(32.5,-6,"65.0"),(-5.2,15.5,"30.0")): o.append(f'<text x="{x}" y="{y}" font-size="1.5" text-anchor="middle" fill="#e6007e" font-family="sans-serif">{t}</text>')
o.append('<text x="0" y="43.6" font-size="1.7" font-family="sans-serif" fill="#222">Grey: Waypoint Zero as built. Magenta: Pi Zero 2 W dimensions.</text><text x="0" y="46" font-size="1.4" font-family="sans-serif" fill="#555">Pi connector body sizes are approximate. The ESP32 module ends flush with the board edge.</text>')
x0,y0=map(float,vb.split()[:2])
open("../media/pi-zero-overlay.svg","w",encoding="utf8").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="1160" viewBox="-8 -9 82 57"><rect x="-8" y="-9" width="82" height="57" fill="#fff"/><g opacity=".55" transform="translate({-x0} {-y0})">{body}</g>{"".join(o)}</svg>')
P
rm -rf "$T"
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"; [ -f "$E" ] && "$E" --headless --disable-gpu --hide-scrollbars --user-data-dir="$(cygpath -w "$(mktemp -d)")" --window-size=1560,1160 --screenshot="$(cygpath -w "$PWD/../media/pi-zero-overlay.png")" "file:///$(cygpath -m "$PWD/../media/pi-zero-overlay.svg" | sed 's/ /%20/g')" 2>/dev/null || true
