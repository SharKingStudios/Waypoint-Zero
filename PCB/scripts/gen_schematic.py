"""Generate the hierarchical schematic (root + 5 sheets) and the project library tables."""
import os, re, uuid, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = os.environ.get("KICAD_SYM", "C:/Program Files/KiCad/10.0/share/kicad/symbols") + "/"
PRJ = "waypoint-zero"; VER = "20260306"
uid = lambda s: str(uuid.uuid5(uuid.UUID("6f1f7c1e-0000-4000-8000-57a7e0000053"), s))
_c = {}
def raw(lib, n):
    t = _c.setdefault(lib, open(LIB + lib + ".kicad_sym", encoding="utf8").read())
    i = t.index('\n\t(symbol "%s"\n' % n) + 2; d = 0; j = i
    while True:
        c = t[j]
        if c == '"':
            j += 1
            while t[j] != '"': j += 2 if t[j] == '\\' else 1
        elif c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return t[i:j+1]
        j += 1
def top_props(s):
    out = {}
    for m in re.finditer(r'\n\t\t\(property "([^"]*)"', s):
        k = m.start() + 3; d = 0; j = k; q = False
        while True:
            c = s[j]
            if c == '"' and s[j-1] != '\\': q = not q
            if not q:
                if c == '(': d += 1
                elif c == ')':
                    d -= 1
                    if d == 0: break
            j += 1
        out[m.group(1)] = s[k:j+1]
    return out
def libsym(lid):
    lib, n = lid.split(":"); s = raw(lib, n); m = re.search(r'\(extends "([^"]*)"\)', s)
    if m:
        p = raw(lib, m.group(1)); pp, cp = top_props(p), top_props(s)
        for k, v in cp.items():
            p = p.replace(pp[k], v) if k in pp else p
        s = p.replace('"%s_' % m.group(1), '"%s_' % n).replace('(symbol "%s"' % m.group(1), '(symbol "%s"' % n, 1)
    return s.replace('(symbol "%s"' % n, '(symbol "%s"' % lid, 1)
def pins(lid):
    return {num: (float(x), float(y)) for x, y, num in re.findall(r'\(pin \w+ \w+\s*\(at (\S+) (\S+) \S+\).*?\(number "([^"]*)"', libsym(lid), re.S)}
def eff(sz=1.27, just="", bold=False):
    return f'(effects (font (size {sz} {sz}){" (bold yes)" if bold else ""}){f" (justify {just})" if just else ""})'

class Sheet:
    def __init__(s, name, file, title, page, paper="A4"):
        s.name, s.file, s.title, s.page, s.paper = name, file, title, page, paper
        s.lib, s.it, s.uuid = {}, [], uid("sheet:" + file); s.npwr = 0; s.k = 0
        s.path = f"/{ROOTID}" if page == 1 else f"/{ROOTID}/{uid('sheetsym:' + file)}"
    def id(s, t): s.k += 1; return uid(f"{s.file}:{t}:{s.k}")
    def sym(s, lid, ref, val, x, y, rot=0, props=None, fp="", rp=None, vp=None, bom=True, dnp=False, mirror=""):
        """Place a symbol; returns {pin: (x, y)} in sheet coordinates."""
        s.lib[lid] = 1; hid = ref.startswith("#")
        def P(k, v, px, py, hide, just=""):
            return f'(property "{k}" "{v}" (at {px:g} {py:g} {90 if rot in (90, 270) else 0}) {"(hide yes)" if hide else ""} {eff(just=just)})'
        rp = rp or (x + 2.54, y - 1.27); vp = vp or (x + 2.54, y + 1.27)
        lines = [f'(symbol (lib_id "{lid}") (at {x:g} {y:g} {rot}) {f"(mirror {mirror})" if mirror else ""} (unit 1) (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{uid("sym:" + ref)}")',
                 P("Reference", ref, *rp, hid, "" if hid else "left"), P("Value", val, *vp, False, "" if hid else "left"),
                 P("Footprint", fp, x, y, True), P("Datasheet", "", x, y, True)]
        for k, v in (props or {}).items(): lines.append(P(k, v, x, y, True))
        pn = pins(lid)
        for n in pn: lines.append(f'(pin "{n}" (uuid "{uid(f"pin:{ref}:{n}")}"))')
        lines.append(f'(instances (project "{PRJ}" (path "{s.path}" (reference "{ref}") (unit 1)))))')
        s.it.append("\n".join(lines))
        out = {}
        for n, (px, py) in pn.items():
            dx, dy = px, -py
            for _ in range(rot // 90): dx, dy = dy, -dx
            if mirror == "x": dy = -dy
            if mirror == "y": dx = -dx
            out[n] = (round(x + dx, 3), round(y + dy, 3))
        return out
    def part(s, ref, x, y, rot=0, **kw):
        if ref in PARTS:
            v, lid, fp, lc, ty, mpn = PARTS[ref]
            return s.sym(lid, ref, v, x, y, rot, {"LCSC": lc, "JLC Type": ty, "MPN": mpn}, f"{PRJ}:{fp}", **kw)
        v, lid, fp = NOBOM[ref]
        return s.sym(lid, ref, v, x, y, rot, None, f"{PRJ}:{fp}", bom=False, dnp=(ref == "J1"), **kw)
    def pwr(s, n, p, rot=0):
        s.npwr += 1; ref = f"#PWR{s.page}{s.npwr:02d}" if n != "PWR_FLAG" else f"#FLG{s.page}{s.npwr:02d}"
        up = -3.81 if n != "GND" else 3.81
        s.sym("power:" + n, ref, n, p[0], p[1], rot, rp=(p[0], p[1] + up*1.4), vp=(p[0], p[1] + up))
    def wire(s, *pts):
        for a, b in zip(pts, pts[1:]):
            if a != b: s.it.append(f'(wire (pts (xy {a[0]:g} {a[1]:g}) (xy {b[0]:g} {b[1]:g})) (stroke (width 0) (type default)) (uuid "{s.id("w")}"))')
    def dot(s, *ps):
        for p in ps: s.it.append(f'(junction (at {p[0]:g} {p[1]:g}) (diameter 0) (color 0 0 0 0) (uuid "{s.id("j")}"))')
    def nc(s, *ps):
        for p in ps: s.it.append(f'(no_connect (at {p[0]:g} {p[1]:g}) (uuid "{s.id("n")}"))')
    def label(s, n, p, a=0):
        s.it.append(f'(global_label "{n}" (shape bidirectional) (at {p[0]:g} {p[1]:g} {a}) (fields_autoplaced yes) {eff(just="left" if a in (0, 90) else "right")} (uuid "{s.id("l")}") '
                    f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {p[0]:g} {p[1]:g} 0) (hide yes) {eff()}))')
    def text(s, t, x, y, sz=1.5, bold=False):
        t = t.replace('"', '\\"').replace("\n", "\\n")
        s.it.append(f'(text "{t}" (exclude_from_sim no) (at {x:g} {y:g} 0) {eff(sz, "left top", bold)} (uuid "{s.id("t")}"))')
    def write(s, extra=""):
        libs = "\n".join(libsym(l) for l in sorted(s.lib))
        o = f'''(kicad_sch (version {VER}) (generator "eeschema") (generator_version "10.0") (uuid "{s.uuid}") (paper "{s.paper}")
(title_block (title "{s.title}") (date "2026-12-27") (rev "1.0") (company "Hack Club Waypoint") (comment 1 "Waypoint Zero - OrphBot brain"))
(lib_symbols {libs})
''' + "\n".join(s.it) + extra + "\n(embedded_fonts no))\n"
        open(os.path.join(ROOT, s.file), "w", encoding="utf8", newline="\n").write(o)

ROOTID = uid("sheet:waypoint-zero.kicad_sch")
# ------------------------------------------------------------------ power
p = Sheet("Power", "power.kicad_sch", "Power: 5 V OR-ing and 3.3 V LDO", 2)
p.text("Three sources share +5V: header pins 2/4 (direct, like a Pi) and each USB VBUS through its own Schottky.\nA USB host can therefore never be back-fed from the robot or from the other port.", 20, 20)
for ref, y, n in (("D1", 50.8, "VBUS_USB"), ("D2", 63.5, "VBUS_PWR")):
    a = p.part(ref, 63.5, y, 180, rp=(61, y - 5.08), vp=(61, y - 2.8))
    p.wire((50.8, y), a["2"]); p.label(n, (50.8, y), 180); p.wire(a["1"], (76.2, y))
p.wire((76.2, 50.8), (76.2, 63.5)); p.dot((76.2, 50.8)); p.pwr("+5V", (76.2, 45.72)); p.wire((76.2, 45.72), (76.2, 50.8))
p.pwr("PWR_FLAG", (83.82, 45.72)); p.wire((83.82, 45.72), (83.82, 50.8), (76.2, 50.8))
q = p.part("C7", 25.4, 58.42); p.wire(q["1"], (25.4, 43.18), (53.34, 43.18), (53.34, 50.8)); p.pwr("GND", q["2"]); p.dot((53.34, 50.8))
y = 101.6
u = p.part("U2", 121.92, y, rp=(116.84, y - 7.62), vp=(116.84, y - 5.08))
p.wire((63.5, y), u["3"]); p.pwr("+5V", (63.5, y - 5.08)); p.wire((63.5, y - 5.08), (63.5, y))
p.wire(u["2"], (180.34, y)); p.pwr("+3V3", (180.34, y - 5.08)); p.wire((180.34, y - 5.08), (180.34, y)); p.pwr("GND", (u["1"][0], 116.84)); p.wire(u["1"], (u["1"][0], 116.84))
for ref, x in (("C1", 76.2), ("C5", 93.98), ("C2", 147.32), ("C6", 165.1)):
    q = p.part(ref, x, y + 7.62); p.wire(q["1"], (x, y)); p.dot((x, y)); p.pwr("GND", (x, 116.84)); p.wire(q["2"], (x, 116.84))
p.pwr("GND", (210.82, 116.84)); p.pwr("PWR_FLAG", (210.82, 109.22)); p.wire((210.82, 109.22), (210.82, 116.84))
p.text("Dropout check, 0.45 A load (355 mA Wi-Fi TX peak + 50 mA sensors + LEDs). SS54 drops about 0.25 V typ. at this current.\nUSB 5.00 V -> 4.75 V at the LDO -> 1.45 V headroom: OK, even against the 1.3 V maximum dropout\nUSB 4.75 V -> 4.50 V at the LDO -> 1.20 V headroom: OK against the 1.1 V typical dropout, 0.1 V short of the maximum.\nIn that worst case 3V3 is still about 3.2 V (the ESP32-S3 needs 3.0 V).\nHeader 5 V has no diode: 1.7 V headroom.", 20, 135)
p.write()
# ------------------------------------------------------------------ USB
s = Sheet("USB", "usb.kicad_sch", "USB-C ports: USB (data) and PWR (power only)", 3)
def usbc(ref, x, y, vbus, r1, r2, data):
    a = s.part(ref, x, y, rp=(x - 10.16, y - 21.59), vp=(x - 10.16, y - 19.05))
    s.wire(a["A4"], (x + 25.4, a["A4"][1])); s.label(vbus, (x + 25.4, a["A4"][1]))
    s.wire(a["A1"], (x, y + 27.94)); s.wire(a["SH"], (a["SH"][0], y + 27.94), (x, y + 27.94)); s.dot((x, y + 27.94)); s.pwr("GND", (x, y + 30.48)); s.wire((x, y + 27.94), (x, y + 30.48))
    for pin, r, rx in (("A5", r1, x + 43.18), ("B5", r2, x + 53.34)):
        yy = a[pin][1]; b = s.part(r, rx, y + 5.08); s.wire(a[pin], (rx, yy), b["1"]); s.pwr("GND", b["2"])
        s.label(f"{ref}_CC{1 if pin == 'A5' else 2}", (x + 20.32, yy)) if False else None
    s.nc(a["A8"], a["B8"])
    if not data: s.nc(a["A6"], a["A7"], a["B6"], a["B7"]); return
    for hi, lo, r, n, m, yy in (("A7", "B7", "R3", "USB_D-", "USB_D-_R", y + 38.1), ("A6", "B6", "R4", "USB_D+", "USB_D+_R", y + 45.72)):
        dx = x + (22.86 if hi == "A7" else 20.32)
        s.wire(a[hi], (dx, a[hi][1]), (dx, yy)); s.wire(a[lo], (dx, a[lo][1])); s.dot((dx, a[lo][1]))
        b = s.part(r, x + 38.1, yy, 90, rp=(x + 36, yy - 4.4), vp=(x + 36, yy - 2.2)); s.wire((dx, yy), b["1"]); s.wire((dx, yy), (x + 15.24, yy)); s.dot((dx, yy)); s.label(n, (x + 15.24, yy), 180)
        s.wire(b["2"], (x + 48.26, yy)); s.label(m, (x + 48.26, yy))
s.text("USB port: native USB of the ESP32-S3 (flashing, USB-Serial/JTAG console, debugging).\nBoth D+ and both D- contacts are joined so either plug orientation works. CC1/CC2 5.1k = UFP (sink).", 20, 20)
usbc("J2", 50.8, 66.04, "VBUS_USB", "R5", "R6", True)
s.text("PWR port: power only. The ESP32-S3 has one USB PHY, so D+/D- are left open on purpose.", 160, 28)
usbc("J3", 187.96, 66.04, "VBUS_PWR", "R7", "R8", False)
s.text("USB full speed (12 Mbit/s). 90 ohm is not practical on 1.6 mm two-layer FR-4:\nthe pair is kept short, length matched and over solid ground instead.", 20, 130)
s.write()
# ------------------------------------------------------------------ MCU
m = Sheet("MCU", "mcu.kicad_sch", "MCU: ESP32-S3-MINI-1-N8, EN and BOOT", 4)
a = m.part("U1", 139.7, 96.52, rp=(127, 63.5), vp=(142.24, 63.5))
for g, pd in PAD.items():
    q = a[str(pd)]; n = net_of_gpio(g); left = q[0] < 139
    e = (q[0] + (-7.62 if left else 7.62), q[1]); m.wire(q, e); m.label(n, e, 180 if left else 0)
e = a[str(EN_PAD)]; m.wire(e, (e[0] - 7.62, e[1])); m.label("EN", (e[0] - 7.62, e[1]), 180); m.nc(*[a[str(n)] for n in NC_PADS])
m.pwr("GND", (a["1"][0], a["1"][1] + 5.08)); m.wire(a["1"], (a["1"][0], a["1"][1] + 5.08))
v = a[str(V33_PAD)]; m.wire(v, (v[0], v[1] - 25.4)); m.pwr("+3V3", (v[0], v[1] - 25.4))
yy = v[1] - 20.32
for ref, x in (("C4", 160.02), ("C3", 172.72)):
    q = m.part(ref, x, yy + 5.08); m.wire(q["1"], (x, yy)); m.pwr("GND", q["2"])
m.wire((v[0], yy), (160.02, yy), (172.72, yy)); m.dot((v[0], yy), (160.02, yy))
def button(sw, r, c, n, x, y):
    q = m.part(r, x, y, rp=(x + 1.9, y - 1), vp=(x + 1.9, y + 1.3)); m.pwr("+3V3", q["1"]); ny = q["2"][1] + 5.08
    m.wire(q["2"], (x, ny)); m.dot((x, ny)); m.wire((x - 12.7, ny), (x, ny)); m.label(n, (x - 12.7, ny), 180)
    b = m.part(sw, x + 20.32, ny + 10.16, 270, rp=(x + 23.5, ny + 8.9), vp=(x + 23.5, ny + 11.4)); m.wire((x, ny), (x + 20.32, ny), b["1"]); m.pwr("GND", b["2"])
    if c: q = m.part(c, x, ny + 8.89); m.wire((x, ny), q["1"]); m.pwr("GND", q["2"])
button("SW2", "R1", "C8", "EN", 40.64, 40.64); button("SW1", "R2", None, "IO0", 40.64, 109.22)
m.text("EN: 10k + 1uF power-on delay (Espressif), RESET to GND.", 20, 25); m.text("IO0: 10k pull-up, BOOT to GND, no capacitor.", 20, 97)
m.text("Strapping (ESP32-S3 datasheet)\nIO0  : pulled up = SPI boot; BOOT held = download mode\nIO45 : internal pull-down = 0 -> 3.3 V flash supply\nIO46 : internal pull-down = 0 -> download boot allowed\nIO3  : floating, ignored unless EFUSE_STRAP_JTAG_SEL is burnt\nAn LED to GND never conducts below its Vf, so it cannot pull a strap\nhigh - but the internal pull-downs, not the LED, set the level.", 195, 90)
m.write()
# ------------------------------------------------------------------ header
h = Sheet("Header", "header.kicad_sch", "40-pin Pi-compatible header, test pads, mounting holes", 5)
a = h.part("J1", 88.9, 86.36, rp=(82, 58), vp=(82, 60.5))
for i in range(1, 41):
    q = a[str(i)]; left = i % 2 == 1; d = -1 if left else 1
    if i in PI:
        b, f, g = PI[i]; e = (q[0] + 10.16*d, q[1]); h.wire(q, e); h.label(net_of_gpio(g), e, 180 if left else 0)
        h.text(f"IO{g}", e[0] + (-28 if left else 22), q[1] - .8, 1.27)
    else:
        n = "+5V" if i in P5V else "+3V3" if i in P3V3 else "GND"
        e = (q[0] + (5.08 if left else 5.08)*d, q[1]); h.wire(q, e); h.pwr(n, e, 0) if False else None
        h.it.append(f'(global_label "{n}" (shape passive) (at {e[0]:g} {e[1]:g} {180 if left else 0}) {eff(just="right" if left else "left")} (uuid "{h.id("pl")}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {e[0]:g} {e[1]:g} 0) (hide yes) {eff()}))')
h.text("J1 is not assembled by JLC: kit builders solder the kit's own 2x20 male header (LCSC C50980).\nNumbers beside the labels are the ESP32-S3 GPIOs.", 20, 20)
h.text("I2C pull-ups on BCM2/BCM3, as on a Pi (1.8k there; 2.2k is the nearest JLC Basic value)", 20, 135)
for r_, n, x in (("R13", net_of_gpio(8), 45.72), ("R14", net_of_gpio(9), 81.28)):
    q = h.part(r_, x, 149.86); h.pwr("+3V3", q["1"]); e = (x, q["2"][1] + 5.08); h.wire(q["2"], e, (x + 5.08, e[1])); h.label(n, (x + 5.08, e[1]))
tp = {"TP1": "+5V", "TP2": "+3V3", "TP3": "GND", "TP4": "EN", "TP5": "IO0", "TP6": "BCM14_TXD", "TP7": "BCM15_RXD", "TP8": "SPARE_IO1", "TP9": "SPARE_IO35"}
h.text("Test pads (bottom side)", 180, 42)
for i, (r, n) in enumerate(tp.items()):
    yy = 53.34 + 10.16*i; q = h.part(r, 187.96, yy, rp=(190.5, yy - 3.8), vp=(190.5, yy - 1.5))["1"]
    if n in ("+5V", "+3V3"): h.wire(q, (200.66, yy)); h.pwr(n, (200.66, yy))
    elif n == "GND": h.wire(q, (200.66, yy)); h.pwr(n, (200.66, yy))
    else: h.wire(q, (200.66, yy)); h.label(n, (200.66, yy))
h.text("Mounting holes, plated and grounded", 180, 145)
for i in range(4):
    q = h.part(f"H{i+1}", 190.5 + 17.78*i, 157.48, rp=(193 + 17.78*i, 155.5), vp=(193 + 17.78*i, 158)); h.pwr("GND", q["1"])
h.write()
# ------------------------------------------------------------------ LEDs
l = Sheet("LEDs", "leds.kicad_sch", "Status and power LEDs", 6)
l.text("Status LEDs, active high on the strapping pins. About 3 mA each.", 20, 20)
for i, (src, r, d, note) in enumerate((("LED_WHT", "R9", "D3", "IO45  Vf 2.6-3.1 V -> 220R"), ("LED_YEL", "R10", "D4", "IO46  Vf 1.8-2.4 V -> 470R"), ("LED_GRN", "R11", "D5", "IO3   Vf 2.6-3.1 V -> 220R"), ("+3V3", "R12", "D6", "power Vf 1.8-2.4 V -> 470R"))):
    y = 45.72 + 22.86*i
    a = l.part(r, 71.12, y, 90, rp=(69, y - 4.8), vp=(69, y - 2.5)); b = l.part(d, 96.52, y, 180, rp=(94, y - 6.6), vp=(94, y - 4.3))
    if src == "+3V3": l.pwr(src, (55.88, y - 2.54)); l.wire((55.88, y - 2.54), (55.88, y), a["1"])
    else: l.label(src, (55.88, y), 180); l.wire((55.88, y), a["1"])
    l.wire(a["2"], b["2"]); l.pwr("GND", (109.22, y + 2.54)); l.wire(b["1"], (109.22, y), (109.22, y + 2.54)); l.text(note, 122, y - 1)
l.write()
# ------------------------------------------------------------------ root
r = Sheet("Root", "waypoint-zero.kicad_sch", "Waypoint Zero - OrphBot brain", 1)
r.text("Waypoint Zero", 20, 18, 5, True); r.text("ESP32-S3 compute board in the Pi Zero 2 W form factor, for Hack Club Waypoint's OrphBot robot kit.\nSheets are connected by global labels.", 20, 30)
for i, (sh, note) in enumerate(((p, "5 V OR-ing, AMS1117-3.3"), (s, "USB (data) + PWR (power only)"), (m, "ESP32-S3-MINI-1-N8, EN, BOOT"), (h, "40-pin header, test pads, holes"), (l, "Status and power LEDs"))):
    x, y = 25.4 + 88.9*(i % 3), 55.88 + 50.8*(i // 3); sid = uid("sheetsym:" + sh.file)
    r.it.append(f'''(sheet (at {x:g} {y:g}) (size 63.5 25.4) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0)) (uuid "{sid}")
(property "Sheetname" "{sh.name}" (at {x:g} {y-.8:g} 0) {eff(1.8, "left bottom", True)}) (property "Sheetfile" "{sh.file}" (at {x:g} {y+26:g} 0) {eff(1.27, "left top")})
(instances (project "{PRJ}" (path "/{ROOTID}" (page "{sh.page}")))))'''); r.text(note, x + 3, y + 10)
r.write('\n(sheet_instances (path "/" (page "1")))')
open(os.path.join(ROOT, "fp-lib-table"), "w", newline="\n").write('(fp_lib_table\n  (version 7)\n  (lib (name "waypoint-zero")(type "KiCad")(uri "${KIPRJMOD}/waypoint-zero.pretty")(options "")(descr "Waypoint Zero footprints"))\n)\n')
