"""Build waypoint-zero.pretty: pads checked against the datasheets, 0-degree orientation and
origin equal to the EasyEDA/JLC part so CPL rotation == KiCad rotation."""
import os, uuid
OUT = os.path.join(os.path.dirname(__file__), "..", "waypoint-zero.pretty")
K3 = "${KICAD10_3DMODEL_DIR}/"; P3 = "${KIPRJMOD}/3dmodels/"
SMD = '"F.Cu" "F.Mask" "F.Paste"'

def pad(n, x, y, w, h, kind="smd", shape="roundrect", drill=None, layers=None, extra=""):
    if layers is None: layers = SMD if kind == "smd" else '"*.Cu" "*.Mask"'
    d = ""
    if drill: d = "(drill %s)" % (("oval %g %g" % drill) if isinstance(drill, tuple) else "%g" % drill)
    rr = "(roundrect_rratio 0.2)" if shape == "roundrect" else ""
    return f'(pad "{n}" {kind} {shape} (at {x:g} {y:g}) (size {w:g} {h:g}) {d} (layers {layers}) {rr} {extra})'
def line(x1, y1, x2, y2, layer="F.SilkS", w=0.15):
    return f'(fp_line (start {x1:g} {y1:g}) (end {x2:g} {y2:g}) (stroke (width {w}) (type solid)) (layer "{layer}"))'
def rect(x1, y1, x2, y2, layer, w):
    return f'(fp_rect (start {x1:g} {y1:g}) (end {x2:g} {y2:g}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))'
def circ(x, y, r, layer="F.SilkS", w=0.15, fill="no"):
    return f'(fp_circle (center {x:g} {y:g}) (end {x+r:g} {y:g}) (stroke (width {w}) (type solid)) (fill {fill}) (layer "{layer}"))'
def model(path, off=(0, 0, 0), rot=(0, 0, 0)):
    return f'(model "{path}" (offset (xyz {off[0]} {off[1]} {off[2]})) (scale (xyz 1 1 1)) (rotate (xyz {rot[0]} {rot[1]} {rot[2]})))'
def fp(name, descr, items, attr="smd", refy=-3, crt=None, fab=None):
    s = [f'(footprint "{name}" (version 20240108) (generator "waypoint") (layer "F.Cu") (descr "{descr}") (attr {attr})',
         f'(property "Reference" "REF**" (at 0 {refy:g} 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))',
         f'(property "Value" "{name}" (at 0 {-refy:g} 0) (layer "F.Fab") hide (effects (font (size 0.6 0.6) (thickness 0.1))))']
    if crt: s.append(rect(*crt, "F.CrtYd", 0.05))
    if fab: s.append(rect(*fab, "F.Fab", 0.1))
    s += items + [")"]
    open(os.path.join(OUT, name + ".kicad_mod"), "w", encoding="utf8", newline="\n").write("\n".join(s))

# --- passives (EasyEDA land patterns)
for n, m in (("R_0402", "Resistor_SMD.3dshapes/R_0402_1005Metric.step"), ("C_0402", "Capacitor_SMD.3dshapes/C_0402_1005Metric.step")):
    fp(n, "0402, JLC land pattern", [pad(1, -.43, 0, .56, .54), pad(2, .43, 0, .56, .54), model(K3 + m)],
       refy=-.9, crt=(-.9, -.45, .9, .45), fab=(-.5, -.25, .5, .25))
fp("R_0603", "0603, JLC land pattern", [pad(1, -.8, 0, .8, .9), pad(2, .8, 0, .8, .9), model(K3 + "Resistor_SMD.3dshapes/R_0603_1608Metric.step")], refy=-1.0, crt=(-1.45, -.7, 1.45, .7), fab=(-.8, -.4, .8, .4))
fp("C_0805", "0805, JLC land pattern", [pad(1, -1, 0, 1.4, 1.35), pad(2, 1, 0, 1.4, 1.35),
   model(K3 + "Capacitor_SMD.3dshapes/C_0805_2012Metric.step")], refy=-1.2, crt=(-1.9, -.9, 1.9, .9), fab=(-1, -.625, 1, .625))
# LEDs: pad 1 = cathode (left), pad 2 = anode.  KENTO's own drawing numbers them the other way round.
for n, px, pw, ph, bx, by, m in (("LED_0603", .8, .8, .8, .8, .4, "LED_0603_1608Metric"), ("LED_0805", 1.05, 1.0, 1.4, 1, .625, "LED_0805_2012Metric")):
    xo = px + pw/2 + .25
    fp(n, "LED, pad 1 = K, pad 2 = A; silk bar marks the cathode",
       [pad(1, -px, 0, pw, ph), pad(2, px, 0, pw, ph), line(-xo, -ph/2, -xo, ph/2, w=.2),
        model(K3 + f"LED_SMD.3dshapes/{m}.step")], refy=-1.2, crt=(-xo-.15, -ph/2-.15, xo, ph/2+.15), fab=(-bx, -by, bx, by))
fp("D_SMA", "SS54 SMA (DO-214AC), pad 1 = K (left, bar), same 0-degree orientation as EasyEDA", [pad(1, -2.5, 0, 2.06, 1.54), pad(2, 2.5, 0, 2.06, 1.54),
   line(-2.3, -1.32, 2.3, -1.32), line(-2.3, 1.32, 2.3, 1.32), line(-1.1, -1.32, -1.1, 1.32, w=.2),
   model(P3 + "SMA.step")], refy=-1.9, crt=(-3.7, -1.4, 3.7, 1.4), fab=(-2.2, -1.3, 2.2, 1.3))
fp("SOT-223", "AMS1117 SOT-223, 1 GND 2 VOUT 3 VIN, tab = VOUT",
   [pad(1, 2.97, 2.3, 2.5, 1.1), pad(2, 2.97, 0, 2.5, 1.1), pad(3, 2.97, -2.3, 2.5, 1.1), pad(2, -2.97, 0, 2.34, 3.6),
    line(-1.7, -3.4, 1.7, -3.4), line(-1.7, 3.4, 1.7, 3.4), line(-1.7, -3.4, -1.7, -2.1), line(-1.7, 3.4, -1.7, 2.1),
    circ(2.6, 3.25, .12, w=.2, fill="yes"), model(P3 + "SOT-223.step", rot=(0, 0, 180))], refy=-4, crt=(-4.4, -3.55, 4.4, 3.55), fab=(-1.75, -3.25, 1.75, 3.25))
fp("SW_TS-1187A", "XKB TS-1187A-B-A-B 5.1x5.1x1.5 mm; pads joined left-right in pairs",
   [pad(1, -3, -1.85, 1, .75), pad(1, 3, -1.85, 1, .75), pad(2, -3, 1.85, 1, .75), pad(2, 3, 1.85, 1, .75),
    line(-2.65, -1.2, -2.65, 1.2), line(2.65, -1.2, 2.65, 1.2), line(-2.2, -2.65, 2.2, -2.65), line(-2.2, 2.65, 2.2, 2.65),
    circ(0, 0, 1.0), model(P3 + "SW_TS-1187A.step")], refy=-3.3, crt=(-3.75, -2.8, 3.75, 2.8), fab=(-2.55, -2.55, 2.55, 2.55))

# --- USB-C: KiCad/HRO pads (the EasyEDA import has broken 0.005 mm power pads), y shifted +1.42 to EasyEDA's origin
O = 1.42; it = []
for n, x, w in (("A1", -3.25, .6), ("B12", -3.25, .6), ("A4", -2.45, .6), ("B9", -2.45, .6), ("B8", -1.75, .3), ("A5", -1.25, .3), ("B7", -.75, .3),
                ("A6", -.25, .3), ("A7", .25, .3), ("B6", .75, .3), ("A8", 1.25, .3), ("B5", 1.75, .3), ("A9", 2.45, .6), ("B4", 2.45, .6),
                ("A12", 3.25, .6), ("B1", 3.25, .6)):
    it.append(pad(n, x, -4.045 + O, w, 1.45, shape="rect"))
for sx in (-1, 1):
    it.append(pad("", sx*2.89, -2.6 + O, .65, .65, "np_thru_hole", "circle", .65))
    it.append(pad("SH", sx*4.32, -3.13 + O, 1, 2.1, "thru_hole", "oval", (.6, 1.7)))
    it.append(pad("SH", sx*4.32, 1.05 + O, 1, 1.6, "thru_hole", "oval", (.6, 1.2)))
    it.append(line(sx*4.62, -1.85 + O, sx*4.62, .02 + O))
EDGE = 3.19 + O   # datasheet: board edge is 5.79 mm in front of the locating pegs
it.append(line(-4.47, EDGE, 4.47, EDGE, "Dwgs.User", .1))
it.append(model(P3 + "USB-C_TYPE-C-31-M-12.step", (0, -2.5, 0), (0, 0, 180)))
fp("USB_C_HRO_TYPE-C-31-M-12", "Korean Hroparts TYPE-C-31-M-12 USB-C 16P receptacle", it, refy=-4.6 + 0.5,
   crt=(-4.95, -4.9 + O, 4.95, 3.9 + O), fab=(-4.47, -3.65 + O, 4.47, 3.7 + O))

# --- ESP32-S3-MINI-1 (Espressif land pattern, datasheet v1.2 fig. 10); origin = centre of the ground pad, as in EasyEDA
it = []; GN = {1, 2, 42, 43} | set(range(46, 66)); Z = "(zone_connect 2)"
def mp(n, x, y, w, h): it.append(pad(n, x, y, w, h, shape="rect", extra=Z if n in GN else ""))
for i in range(15):
    q = -5.95 + .85*i
    mp(1 + i, -6.98, q, .8, .4); mp(16 + i, q, 7.03, .4, .8); mp(31 + i, 6.98, -q, .8, .4); mp(46 + i, -q, -7.03, .4, .8)
for n, x, y in ((62, -7, -7), (63, -7, 7), (64, 7, 7), (65, 7, -7)): mp(n, x, y, .8, .8)
for x in (-1.65, 0, 1.65):
    for y in (-1.65, 0, 1.65): mp(61, x, y, 1.2, 1.2)
for x, y in [(a, b) for a in (-.825, .825) for b in (-1.65, 0, 1.65)] + [(b, a) for a in (-.825, .825) for b in (-1.65, 0, 1.65)]:
    it.append(pad(61, x, y, .62, .62, "thru_hole", "circle", .3, layers='"*.Cu"', extra=Z))   # tented
it += [line(-7.85, 7.85, -6.6, 7.85), line(6.6, 7.85, 7.85, 7.85), line(-7.85, 7.85, -7.85, 6.6), line(7.85, 7.85, 7.85, 6.6),
       circ(-8.05, -5.95, .12, w=.2, fill="yes"), line(-7.7, -7.75, 7.7, -7.75, "F.Fab", .1)]
it.append('(fp_text user "ANTENNA" (at 0 -10.3) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
it.append('(zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (name "ANTENNA (module)") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) '
          '(keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) '
          '(polygon (pts (xy -7.7 -12.8) (xy 7.7 -12.8) (xy 7.7 -7.75) (xy -7.7 -7.75))))')
it.append(model(P3 + "ESP32-S3-MINI-1.step", (0, 2.55, 0)))     # the model is centred on the body, the pads on the ground pad
fp("ESP32-S3-MINI-1", "ESP32-S3-MINI-1, 15.4 x 20.5 x 2.4 mm", it, refy=0, crt=(-7.75, -12.85, 7.75, 7.75), fab=(-7.7, -12.8, 7.7, 7.7))

# --- 2x20 header in Pi orientation: footprint origin = centre of the header, pin 1 inner row, left
it = []
for c in range(20):
    x = -24.13 + 2.54*c
    it.append(pad(2*c+1, x, 1.27, 1.6, 1.6, "thru_hole", "rect" if c == 0 else "circle", 1.0))
    it.append(pad(2*c+2, x, -1.27, 1.6, 1.6, "thru_hole", "circle", 1.0))
fp("PiHeader_2x20", "Unpopulated 2x20 2.54 mm header (kit part LCSC C50980), Pi pin 1 inner row left", it,
   attr="through_hole exclude_from_pos_files exclude_from_bom dnp", refy=0, crt=(-25.6, -2.75, 25.6, 2.75), fab=(-25.4, -2.54, 25.4, 2.54))
fp("MountingHole_2.75_GND", "M2.5 hole, 2.75 mm drill, GND ring, 6 mm track/via keepout",
   [pad(1, 0, 0, 5, 5, "thru_hole", "circle", 2.75, extra="(zone_connect 2)"), circ(0, 0, 3, "Cmts.User", .1)],
   attr="exclude_from_pos_files exclude_from_bom", refy=0, crt=(-2.5, -2.5, 2.5, 2.5))
fp("TestPad_1.2mm", "1.2 mm test pad", [pad(1, 0, 0, 1.2, 1.2, shape="circle", layers='"F.Cu" "F.Mask"')],
   attr="exclude_from_pos_files exclude_from_bom", refy=-1.2, crt=(-.75, -.75, .75, .75))
print(sorted(os.listdir(OUT)))
