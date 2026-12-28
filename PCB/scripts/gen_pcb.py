"""Build waypoint-zero.kicad_pcb: outline, placement, hand-planned routing, pours, stitching, silkscreen.
Run with KiCad's own Python.  Coordinates are Pi Zero drawing coordinates (mm, origin = top-left corner)."""
import os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn
from design import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PCB = os.path.join(ROOT, "waypoint-zero.kicad_pcb"); LIB = os.path.join(ROOT, "waypoint-zero.pretty")
OX, OY = 100.0, 80.0                      # board origin on the sheet
F, B = pn.F_Cu, pn.B_Cu
def V(x, y): return pn.VECTOR2I(pn.FromMM(round(x + OX, 4)), pn.FromMM(round(y + OY, 4)))
mm = pn.FromMM

open(PCB, "w").write('(kicad_pcb (version 20240108) (generator "pcbnew") (general (thickness 1.6)) (paper "A4") (layers (0 "F.Cu" signal) (31 "B.Cu" signal) '
  '(32 "B.Adhes" user) (33 "F.Adhes" user) (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user) (37 "F.SilkS" user) (38 "B.Mask" user) (39 "F.Mask" user) '
  '(40 "Dwgs.User" user) (41 "Cmts.User" user) (44 "Edge.Cuts" user) (45 "Margin" user) (46 "B.CrtYd" user) (47 "F.CrtYd" user) (48 "B.Fab" user) (49 "F.Fab" user)) (net 0 ""))')
bd = pn.LoadBoard(PCB)
tb = bd.GetTitleBlock(); tb.SetTitle("Waypoint Zero - OrphBot brain"); tb.SetDate("2026-12-27"); tb.SetRevision("1.0"); tb.SetCompany("Hack Club Waypoint")
bd.GetDesignSettings().SetAuxOrigin(V(0, 30)); bd.GetDesignSettings().SetGridOrigin(V(0, 0))

# ---------------------------------------------------------------- netlist
nl = open(os.path.join(ROOT, "reports", "waypoint-zero.net"), encoding="utf8").read()
comps = {}
for blk in re.split(r'\n\s*\(comp\s', nl[:nl.index("(libparts")])[1:]:
    ref = re.search(r'\(ref "([^"]*)"', blk).group(1)
    sp = re.search(r'\(sheetpath\s*\(names "([^"]*)"\)\s*\(tstamps "([^"]*)"\)', blk)
    ts = re.findall(r'\(tstamps "([^"]*)"\)', blk)[-1]
    comps[ref] = (sp.group(1), sp.group(2) + ts)
nets, padnet = {}, {}
for blk in re.split(r'\n\s*\(net\s*\(code', nl[nl.index("(nets"):])[1:]:
    n = re.search(r'\(name "([^"]*)"', blk).group(1)
    ni = pn.NETINFO_ITEM(bd, n); bd.Add(ni); nets[n] = ni
    for r, p in re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"', blk): padnet[(r, p)] = n

# ---------------------------------------------------------------- outline
def shape(kind, layer, w, pts, fill=False):
    s = pn.PCB_SHAPE(bd, kind); s.SetLayer(layer); s.SetWidth(mm(w)); s.SetFilled(fill)
    if kind == pn.SHAPE_T_SEGMENT: s.SetStart(V(*pts[0])); s.SetEnd(V(*pts[1]))
    elif kind == pn.SHAPE_T_ARC: s.SetArcGeometry(V(*pts[0]), V(*pts[1]), V(*pts[2]))
    elif kind == pn.SHAPE_T_CIRCLE: s.SetCenter(V(*pts[0])); s.SetEnd(V(pts[0][0] + pts[1], pts[0][1]))
    elif kind == pn.SHAPE_T_POLY:
        c = pn.SHAPE_LINE_CHAIN()
        for p in pts: c.Append(V(*p))
        c.SetClosed(True); ps = pn.SHAPE_POLY_SET(); ps.AddOutline(c); s.SetPolyShape(ps)
    bd.Add(s); return s
SEG, ARC, CIR, POLY = pn.SHAPE_T_SEGMENT, pn.SHAPE_T_ARC, pn.SHAPE_T_CIRCLE, pn.SHAPE_T_POLY
W, H, R = 65, 30, 3; k = R*(1 - math.sqrt(.5))
for a, b in (((R, 0), (W-R, 0)), ((W, R), (W, H-R)), ((W-R, H), (R, H)), ((0, H-R), (0, R))): shape(SEG, pn.Edge_Cuts, .1, (a, b))
for a, b, c in (((0, R), (k, k), (R, 0)), ((W-R, 0), (W-k, k), (W, R)), ((W, H-R), (W-k, H-k), (W-R, H)), ((R, H), (k, H-k), (0, H-R))): shape(ARC, pn.Edge_Cuts, .1, (a, b, c))

# ---------------------------------------------------------------- placement  ref: (x, y, rot, side)
PLACE = {
 "J1": (32.5, 3.5, 0), "H1": (3.5, 3.5, 0), "H2": (61.5, 3.5, 0), "H3": (3.5, 26.5, 0), "H4": (61.5, 26.5, 0),
 "U1": (14.2, 17.2, 180), "J2": (41.4, 25.39, 0), "J3": (54.0, 25.39, 0),            # module: X 6.5-21.9, Y 9.5-30.0 = flush with the edge
 "U2": (50.6, 13.12, 270), "C1": (55.2, 15.4, 270), "C5": (55.2, 12.8, 0), "C2": (46.1, 11.0, 270), "C6": (44.6, 10.7, 270),
 "D1": (46.1, 19.0, 180), "D2": (53.5, 19.0, 0), "C7": (46.0, 21.3, 0),
 "R4": (24.8, 22.35, 180), "R3": (24.8, 23.35, 180), "R5": (39.3, 20.9, 180), "R6": (42.72, 20.9, 180), "R7": (53.18, 21.2, 0), "R8": (55.32, 21.2, 180),
 "C4": (22.5, 21.72, 270), "C3": (25.5, 19.55, 0), "R2": (26.7, 18.1, 0), "SW1": (28.0, 14.76, 180), "SW2": (32.7, 22.1, 180),
 "D3": (2.5, 19.0, 0), "R9": (5.4, 19.0, 180), "D4": (2.5, 21.6, 0), "R10": (5.4, 21.6, 180), "R1": (5.5, 22.6, 0), "C8": (5.5, 23.55, 180),
 "R12": (59.2, 7.4, 0), "D6": (62.1, 7.4, 180), "R11": (59.9, 20.5, 270), "D5": (60.95, 22.5, 180),     # green LED: as near the Pi's own (59.9, 22.9) as J3 and the screw head allow
 "R13": (24.2, 11.2, 180), "R14": (23.7, 9.6, 180),                                  # I2C pull-ups
 "TP9": (11.0, 16.0, 0, B), "TP6": (7.1, 18.05, 0, B), "TP7": (7.1, 20.0, 0, B), "TP8": (19.3, 19.75, 0, B),
 "TP5": (28.4, 15.6, 0, B), "TP2": (31.0, 14.2, 0, B), "TP3": (33.6, 15.6, 0, B), "TP4": (27.0, 24.15, 0, B), "TP1": (49.8, 20.4, 0, B),
}
fps = {}
for ref, pl in PLACE.items():
    x, y, rot = pl[:3]
    if ref in PARTS: val, _, fpn, lc, ty, mpn = PARTS[ref]
    else: val, _, fpn = NOBOM[ref]; lc = None
    fp = pn.FootprintLoad(LIB, fpn); fp.SetFPID(pn.LIB_ID("waypoint-zero", fpn))
    fp.SetReference(ref); fp.SetValue(val); fp.SetPosition(V(x, y)); bd.Add(fp)
    if len(pl) == 4: fp.Flip(V(x, y), pn.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    if lc:
        for a, b in (("LCSC", lc), ("JLC Type", ty), ("MPN", mpn)):
            fp.SetField(a, b); fl = fp.GetField(a); fl.SetVisible(False); fl.SetLayer(pn.F_Fab)
    nm, path = comps[ref]; fp.SetPath(pn.KIID_PATH(path)); fp.SetSheetname(nm)
    for p in fp.Pads():
        n = padnet.get((ref, p.GetNumber()))
        if n: p.SetNet(nets[n])
    fps[ref] = fp
for p in fps["C4"].Pads():
    if p.GetNumber() == "2": p.SetLocalZoneConnection(pn.ZONE_CONNECTION_FULL)     # keeps the ground over the USB pair whole

# ---------------------------------------------------------------- routing helpers
def tr(net, layer, w, *pts):
    for a, b in zip(pts, pts[1:]):
        if abs(a[0]-b[0]) + abs(a[1]-b[1]) < 1e-4: continue
        t = pn.PCB_TRACK(bd); t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetLayer(layer); t.SetWidth(mm(w)); t.SetNet(nets[net]); bd.Add(t)
def via(net, x, y, d=.6, h=.3):
    v = pn.PCB_VIA(bd); v.SetPosition(V(x, y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(nets[net]); bd.Add(v); return v
def hx(pin): return 8.37 + 2.54*((pin - 1)//2)
def climb(pin, gap=0):
    """Final climb into header pad `pin`.  gap = +-1: an outer-row pad, reached through the gap right/left of its column."""
    x = hx(pin)
    if pin % 2: return x, [(x, 4.77)]
    g = x + 1.27*gap; return g, [(g, 3.5), (x, 2.23)]
def lane_end(y, pin, gap=0, c=.5):
    g, tail = climb(pin, gap); return [(g - c, y), (g, y - c)] + tail
net = net_of_gpio; S = .2; P = .4; Y0 = 5.87; T = P*math.tan(math.radians(22.5)); CX, CY = 14.2, 17.2
def top(g): return CX - (-5.95 + .85*(PAD[g] - 16))          # x of a pad on the module's top edge (pads 16-30, right to left)
def left(g): return CY + .85*(PAD[g] - 38)                   # y of a pad on the left edge (31-45, top to bottom)
def right(g): return CY + 5.95 - .85*(PAD[g] - 1)            # y of a pad on the right edge (1-15, bottom to top)
PT, PL, PR = 10.17, 7.22, 21.18

# ================= FRONT: left-hand module pins, seven parallel lanes, no vias =================
for i, (g, dest) in enumerate(((42, (22, -1)), (41, (27,)), (40, (28, 1)), (39, (29,)), (38, (31,)), (37, (32, 1)), (36, (33,)))):
    yp = left(g); xl = 3.8 + P*i; yl = Y0 + P*i; K = 11.62 + P*math.sqrt(2)*i
    tr(net(g), F, S, (PL, yp), (6.7, yp), (xl, yp - (6.7 - xl)), (xl, K - xl), (K - yl, yl), *lane_end(yl, *dest))
# I2C: out of the right-hand side, over the top of the module on the front, one via, up to pins 3 and 5
tr(net(9), F, S, (PR, 12.95), (22.0, 12.95), (22.4, 12.55), (22.4, 11.3), (22.9, 10.8), (22.9, 9.87), (22.5, 9.47), (8.4, 9.47), (8.2, 9.27)); via(net(9), 8.2, 9.27)
tr(net(9), B, S, (8.2, 9.27), (8.95, 9.27), (13.45, 4.77))
tr(net(8), F, S, (PR, 13.8), (22.8, 13.8), (23.2, 13.4), (23.2, 11.9), (23.7, 11.4), (23.7, 9.07), (23.3, 8.67), (7.33, 8.67), (7.1, 8.9)); via(net(8), 7.1, 8.9)
tr(net(8), B, S, (7.1, 8.9), (7.1, 8.58), (10.91, 4.77))
# I2C pull-ups: R13 sits on the IO8 lane, R14 on the IO9 lane with IO8 passing between its pads; 3V3 comes up from the back
tr("+3V3", F, .4, (24.5, 9.6), (24.5, 11.64), (24.1, 12.04), (24.1, 14.0), (24.5, 14.4)); via("+3V3", 24.5, 14.4); tr("+3V3", B, .4, (24.5, 14.4), (24.5, 14.8), (24.9, 15.2))
# green LED (IO3): one front lane, under the BOOT button and down the right-hand edge
tr(net(3), F, S, (PR, 18.05), (22.8, 18.05), (23.2, 17.65), (23.2, 16.7), (26.1, 13.8), (26.1, 9.07), (26.5, 8.67), (57.4, 8.67), (59.9, 11.17), (59.9, 20.07))

# ================= BACK: UART, then sixteen lanes from the top and right-hand pins, one via each =================
tr(net(43), F, S, (PL, 18.05), (8.8, 18.05)); via(net(43), 8.8, 18.05); tr(net(43), B, S, (8.8, 18.05), (8.8, 10.1), (13.0, 5.9), *lane_end(5.9, 8, -1)); tr(net(43), B, S, (8.8, 18.05), (7.1, 18.05))
tr(net(44), F, S, (PL, 18.9), (8.8, 18.9)); via(net(44), 8.8, 18.9)
tr(net(44), B, S, (8.8, 18.9), (9.3, 18.9), (10.1, 18.1), (10.1, 11.3), (15.4, 6.0), *lane_end(6.0, 10, -1)); tr(net(44), B, S, (8.8, 18.9), (8.2, 18.9), (7.1, 20.0))
tr(net(48), F, S, (top(48), PT), (top(48), 10.9), (top(48) + .6, 11.5), (9.45, 11.5)); via(net(48), 9.45, 11.5); tr(net(48), B, S, (9.45, 11.5), (9.45, 11.31), (15.99, 4.77))
YB = 6.4; lane = lambda i: YB + P*i + (.8 if i > 9 else 0)     # the gap after ten lanes holds a ground via
rise = {}                                                        # net -> back-side points up to its riser
for g in (47, 21, 18, 17, 16, 15):
    x = top(g); y = 11.6 if g == 47 else 11.35; tr(net(g), F, S, (x, PT), (x, y)); via(net(g), x, y); rise[g] = [(x, y)]
tr(net(13), F, S, (19.3, PT), (19.3, 10.8), (19.0, 11.1)); via(net(13), 19.0, 11.1); rise[13] = [(19.0, 11.1)]
tr(net(12), F, S, (20.15, PT), (20.15, 10.8), (19.85, 11.1)); via(net(12), 19.85, 11.1); rise[12] = [(19.85, 11.1)]
tr(net(11), F, S, (PR - .4, 11.25), (20.55, 11.25), (19.6, 12.2), (19.2, 12.2)); via(net(11), 19.2, 12.2); rise[11] = [(19.2, 12.2), (18.4, 11.4)]
tr(net(10), F, S, (PR - .4, 12.1), (20.6, 12.1), (19.95, 12.75)); via(net(10), 19.95, 12.75); rise[10] = [(19.95, 12.75), (20.5, 12.2)]
tr(net(14), F, S, (18.45, PT), (18.45, 10.7), (18.35, 10.8), (18.35, 13.4)); via(net(14), 18.35, 13.4); rise[14] = [(18.35, 13.4), (20.5, 13.4), (20.9, 13.0)]
for g, xr in ((7, 22.1), (6, 22.7), (5, 23.1), (4, 23.5), (2, 23.9)):
    y = right(g); tr(net(g), F, S, (PR, y), (22.1, y)); via(net(g), 22.1, y); rise[g] = [(22.1, y), (xr, y - (xr - 22.1))]
dest = {47: (11,), 21: (12, 1), 18: (13,), 17: (16, -1), 16: (15,), 15: (18, -1), 11: (19,), 13: (21,), 12: (23,), 10: (24, 1), 14: (26, 1),
        7: (36, -1), 6: (35,), 5: (38, -1), 4: (37,), 2: (40, -1)}
for i, g in enumerate(dest):
    y = lane(i); x = rise[g][-1][0]; c = max(.4, 22.4 + P*math.sqrt(2)*i - x - y) if i < 6 else .4; pts = rise[g] + [(x, y + c), (x + c, y)]     # first ones fan out at 45 degrees behind RXD
    if i > 10:                                                   # the last five step up once the SPI pins have left
        x1 = 40.9 + T*(i - 11); pts += [(x1, y), (x1 + 11*P + .8, y - 11*P - .8)]; y -= 11*P + .8
    tr(net(g), B, S, *pts, *lane_end(y, *dest[g]))

# ================= USB pair: down the back under the module, up through the 22R resistors, then on the front to J2 =================
U = .25; DP, DM = "USB_D+", "USB_D-"
tr(DM + "_R", F, U, (14.2, PT), (14.2, 11.35)); via(DM + "_R", 14.2, 11.35)
tr(DM + "_R", B, U, (14.2, 11.35), (13.5, 12.05), (13.5, 12.6), (16.9, 16.0), (16.9, 21.55), (18.4, 23.05), (22.7, 23.05), (23.05, 23.4), (23.5, 23.4)); via(DM + "_R", 23.5, 23.4)
tr(DM + "_R", F, U, (23.5, 23.4), (23.55, 23.35), (24.37, 23.35))
tr(DP + "_R", F, U, (13.35, PT), (13.35, 11.5), (14.25, 12.4)); via(DP + "_R", 14.25, 12.4)
tr(DP + "_R", B, U, (14.25, 12.4), (14.25, 12.714), (17.35, 15.814), (17.35, 21.364), (18.586, 22.6), (23.5, 22.6)); via(DP + "_R", 23.5, 22.6)
tr(DP + "_R", F, U, (23.5, 22.6), (23.75, 22.35), (24.37, 22.35))
def bumps(x0s, y, b): return [(x0 + dx, y + dy) for x0 in x0s for dx, dy in ((0, 0), (abs(b), b), (.5 + abs(b), b), (.5 + 2*abs(b), 0))]
BUMP_P, BUMP_M = bumps([34.0], 18.65, -.375), []              # one small length-tuning bump on D+
tr(DP, F, U, (25.23, 22.35), (25.63, 22.35), (29.33, 18.65), *BUMP_P, (39.65, 18.65), (41.15, 20.15), (41.15, 22.4))
tr(DM, F, U, (25.23, 23.35), (25.27, 23.35), (29.52, 19.1), *BUMP_M, (39.464, 19.1), (40.65, 20.286), (40.65, 22.4))
tr(DP, F, S, (41.15, 22.4), (41.15, 21.7), (42.15, 21.7), (42.15, 22.4))
tr(DM, F, S, (40.65, 22.8), (40.65, 23.6), (40.95, 23.9), (41.35, 23.9), (41.65, 23.6), (41.65, 22.8))
CC1, CC2, CC3, CC4 = "Net-(J2-CC1)", "Net-(J2-CC2)", "Net-(J3-CC1)", "Net-(J3-CC2)"
tr(CC1, F, S, (40.15, 22.4), (40.15, 21.75), (39.73, 21.33), (39.73, 20.9)); tr(CC2, F, S, (43.15, 22.4), (43.15, 20.9))
tr(CC3, F, S, (52.75, 22.4), (52.75, 21.2)); tr(CC4, F, S, (55.75, 22.4), (55.75, 21.2))

# ================= power =================
v1, v2 = "VBUS_USB", "VBUS_PWR"
tr(v1, F, .6, (43.85, 22.3), (43.85, 21.7), (44.4, 21.15), (44.4, 19.0)); tr(v1, F, .4, (44.4, 21.3), (45.57, 21.3))
for sx in (-1, 1):
    tr(v1, F, .3, (41.4 + sx*2.45, 23.3), (41.4 + sx*2.45, 23.45), (41.4 + sx*1.9, 24.0)); via(v1, 41.4 + sx*1.9, 24.0)
tr(v1, B, .6, (39.5, 24.0), (40.1, 24.6), (42.7, 24.6), (43.3, 24.0))
tr(v2, F, .6, (56.0, 19.0), (56.45, 19.45), (56.45, 20.3)); tr(v2, F, .4, (56.45, 20.3), (56.45, 22.3))
tr(v2, F, .3, (51.55, 22.4), (51.55, 23.45), (52.05, 23.95), (55.95, 23.95), (56.45, 23.45), (56.45, 22.4))
# 5 V: header pins 2/4 along the top edge on the back, down the right end, to the LDO input and both diodes
tr("+5V", B, .6, (8.37, 2.23), (8.37, 1.2), (8.82, .75)); tr("+5V", B, .6, (10.91, 2.23), (10.91, .75))
tr("+5V", B, .7, (8.82, .75), (57.4, .75)); tr("+5V", B, .6, (57.4, .75), (58.05, 1.4), (58.05, 12.1), (56.45, 13.7))
via("+5V", 56.45, 13.7); via("+5V", 56.45, 14.4); tr("+5V", B, .6, (56.45, 13.7), (56.45, 14.4))
tr("+5V", F, .6, (56.45, 13.7), (56.45, 14.4), (55.2, 14.4)); tr("+5V", F, .8, (55.2, 14.4), (54.0, 14.6), (52.9, 15.7))
tr("+5V", F, .4, (54.77, 12.8), (54.77, 14.2))
tr("+5V", F, .8, (52.9, 15.97), (52.9, 16.9), (51.0, 18.8)); tr("+5V", F, .8, (51.0, 19.0), (48.6, 19.0))
via("+5V", 49.8, 19.0); tr("+5V", B, .4, (49.8, 19.0), (49.8, 20.4))
# 3V3: LDO tab/out -> header pins 1/17 along the top edge (front), and across the back to the module
tr("+3V3", F, .8, (50.6, 15.97), (50.6, 10.0)); tr("+3V3", F, .8, (50.6, 10.0), (46.4, 10.0), (44.6, 10.0)); tr("+3V3", F, .8, (50.6, 9.9), (55.5, 9.9))
via("+3V3", 55.5, 9.9); via("+3V3", 56.2, 9.9); tr("+3V3", F, .6, (55.5, 9.9), (56.2, 9.9))
tr("+3V3", B, .6, (55.5, 9.9), (56.2, 9.9), (57.0, 9.1), (57.0, 7.4)); via("+3V3", 57.0, 7.4)
tr("+3V3", F, .6, (57.0, 7.4), (58.05, 6.35), (58.05, 1.4), (57.4, .75)); tr("+3V3", F, .7, (57.4, .75), (9.64, .75))
tr("+3V3", F, .4, (9.64, .75), (9.64, 3.5), (8.37, 4.77)); tr("+3V3", F, .4, (29.96, .75), (29.96, 3.5), (28.69, 4.77))
tr("+3V3", F, .4, (58.05, 5.45), (58.77, 6.17), (58.77, 7.4))
tr("+3V3", F, .8, (50.6, 12.4), (48.9, 12.4)); via("+3V3", 48.9, 12.4); via("+3V3", 49.6, 12.4)
tr("+3V3", B, .8, (49.6, 12.4), (48.9, 12.4), (47.1, 14.2), (25.9, 14.2), (24.9, 15.2), (24.9, 20.8), (24.1, 20.8))
via("+3V3", 24.9, 20.8); via("+3V3", 24.1, 20.8); tr("+3V3", F, .6, (24.9, 20.8), (24.1, 20.8), (22.9, 20.8), (22.5, 21.2)); tr("+3V3", F, .6, (24.5, 20.8), (24.5, 19.55))
tr("+3V3", F, .4, (22.5, 21.22), (22.27, 21.45), (PR, 21.45)); tr("+3V3", F, .4, (24.9, 19.3), (24.9, 18.87), (25.77, 18.0), (26.27, 18.0))
tr("+3V3", B, .4, (8.37, 4.77), (6.0, 7.14), (6.0, 21.1), (4.35, 22.75)); via("+3V3", 4.35, 22.75); tr("+3V3", F, .4, (4.35, 22.75), (4.5, 22.6), (5.07, 22.6))   # EN pull-up, from header pin 1

# ================= EN / BOOT / LEDs / spare test pads =================
tr("EN", F, S, (PL, 23.15), (6.48, 23.15), (5.93, 22.6)); tr("EN", F, S, (6.33, 23.15), (5.93, 23.55)); tr("EN", F, S, (PL, 23.15), (8.4, 23.15)); via("EN", 8.4, 23.15)
tr("EN", B, S, (8.4, 23.15), (9.4, 24.15), (28.4, 24.15)); via("EN", 28.4, 24.15); tr("EN", F, S, (28.4, 24.15), (29.5, 24.15), (29.7, 23.95), (35.7, 23.95))
tr("IO0", F, S, (PR, 20.6), (21.6, 20.6), (25.0, 17.2), (25.0, 16.45), (31.0, 16.45)); tr("IO0", F, S, (27.13, 18.0), (27.13, 16.45))
tr("IO0", F, S, (28.4, 16.45), (28.4, 17.3)); via("IO0", 28.4, 17.3); tr("IO0", B, S, (28.4, 17.3), (28.4, 15.6))
tr("SPARE_IO1", F, S, (PR, 19.75), (19.85, 19.75)); via("SPARE_IO1", 19.85, 19.75); tr("SPARE_IO1", B, S, (19.85, 19.75), (19.3, 19.75))
tr("SPARE_IO35", F, S, (PL, 11.25), (7.72, 11.25), (11.0, 14.53)); via("SPARE_IO35", 11.0, 14.53); tr("SPARE_IO35", B, S, (11.0, 14.53), (11.0, 16.0))
tr("LED_WHT", F, S, (PL, 19.75), (6.58, 19.75), (5.83, 19.0)); tr("LED_YEL", F, S, (PL, 22.3), (6.55, 22.3), (5.85, 21.6))
for r, d, e_ in (("R9", "D3", .8), ("R10", "D4", 1.05)): tr(f"Net-({d}-A)", F, S, (PLACE[r][0] - .43, PLACE[r][1]), (PLACE[d][0] + e_, PLACE[r][1]))
tr("Net-(D6-A)", F, S, (59.63, 7.4), (61.3, 7.4)); tr("Net-(D5-A)", F, S, (59.9, 20.93), (59.9, 22.5))

# ================= ground ties =================
G = "GND"; g4 = .4
tr(G, B, g4, (31.23, 2.23), (32.5, 3.5), (35.04, 3.5)); via(G, 35.04, 3.5); tr(G, F, g4, (35.04, 3.5), (37.58, 3.5), (38.85, 4.77), (40.12, 3.5), (41.0, 3.5))
via(G, 38.85, 9.3); via(G, 25.4, 10.6); via(G, 21.8, 10.6); tr(G, F, S, (21.8, 10.6), (21.4, 10.2)); via(G, 6.95, 10.2); via(G, 8.17, 15.0)       # pockets between the lanes, and the module's two upper corner pads
tr(G, F, g4, (49.01, 2.23), (50.28, 3.5), (50.28, 6.2))
tr(G, F, g4, (22.5, 22.15), (22.35, 22.3), (PR, 22.3))
for cx in (41.4, 54.0):
    for sx in (-1, 1): tr(G, F, g4, (cx + sx*3.25, 22.77), (cx + sx*4.32, 22.95))

# ---------------------------------------------------------------- zones
def zone(layer, pts, netname=None, name="", keepout=None, clr=.2):
    z = pn.ZONE(bd); z.SetLayer(layer) if not isinstance(layer, (list, tuple)) else z.SetLayerSet(pn.LSET(list(layer)) if False else _ls(layer))
    o = z.Outline(); o.NewOutline()
    for p in pts: o.Append(V(*p))
    z.SetZoneName(name)
    if keepout:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks("t" in keepout); z.SetDoNotAllowVias("v" in keepout); z.SetDoNotAllowZoneFills("z" in keepout); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(nets[netname]); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.4))
        z.SetPadConnection(pn.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS)
    bd.Add(z); return z
def _ls(ls):
    s = pn.LSET()
    for l in ls: s.AddLayer(l)
    return s
def rr(m, r, n=8):
    out = []
    for cx, cy, a in ((W-m-r, m+r, -90), (W-m-r, H-m-r, 0), (m+r, H-m-r, 90), (m+r, m+r, 180)):
        for i in range(n+1): t = math.radians(a + 90*i/n); out.append((cx + r*math.cos(t), cy + r*math.sin(t)))
    return out
zP = zone(F, [(43.9, 8.98), (56.7, 8.98), (56.7, 10.9), (54.0, 10.9), (54.0, 13.7), (47.4, 13.9), (47.4, 10.9), (43.9, 10.9)], "+3V3", "3V3 heat spreader"); zP.SetAssignedPriority(1); zP.SetPadConnection(pn.ZONE_CONNECTION_FULL)
zF = zone(F, rr(.4, 2.6), G, "GND top"); zB = zone(B, rr(.4, 2.6), G, "GND bottom")
for i, (x, y) in enumerate(((3.5, 3.5), (61.5, 3.5), (3.5, 26.5), (61.5, 26.5))):
    zone((F, B), [(x + 3*math.cos(math.radians(a)), y + 3*math.sin(math.radians(a))) for a in range(0, 360, 10)], name=f"M2.5 screw head H{i+1}", keepout="tv")

AX, AY = 37.4, 24.95                                             # antenna clearance: bottom strip from the board corner to USB port 1
zone((F, B), [(0, AY), (AX, AY), (AX, 30), (0, 30)], name="ANTENNA CLEARANCE", keepout="tvz")
zone(B, [(8.7, 24.2), (29.0, 24.2), (29.0, AY), (8.7, AY)], name="no ground sliver beside the antenna", keepout="z")
# ---------------------------------------------------------------- stitching vias (GND), placed only where both layers are clear
def seg_d(px, py, a, b_):
    ax, ay, bx, by = a[0], a[1], b_[0], b_[1]; L = (bx-ax)**2 + (by-ay)**2
    t = 0 if L == 0 else max(0, min(1, ((px-ax)*(bx-ax) + (py-ay)*(by-ay))/L)); return math.hypot(px-ax-t*(bx-ax), py-ay-t*(by-ay))
def mmv(v): return pn.ToMM(v.x) - OX, pn.ToMM(v.y) - OY
def clear(x, y, r=.3, c=.21):
    if min(x, y, W-x, H-y) < .7 or (x < AX + .3 and y > AY - .32): return False
    for hx_, hy_ in ((3.5, 3.5), (61.5, 3.5), (3.5, 26.5), (61.5, 26.5)):
        if math.hypot(x-hx_, y-hy_) < 3.35: return False
    for t in bd.GetTracks():
        if t.Type() == pn.PCB_VIA_T:
            q = mmv(t.GetPosition()); same = t.GetNetname() == G
            if math.hypot(x-q[0], y-q[1]) < (.9 if same else r + .3 + c): return False
        elif t.GetNetname() != G and seg_d(x, y, mmv(t.GetStart()), mmv(t.GetEnd())) < r + pn.ToMM(t.GetWidth())/2 + c: return False
    for f_ in bd.GetFootprints():
        for p in f_.Pads():
            bb = p.GetBoundingBox(); x1, y1 = pn.ToMM(bb.GetLeft()) - OX, pn.ToMM(bb.GetTop()) - OY; x2, y2 = pn.ToMM(bb.GetRight()) - OX, pn.ToMM(bb.GetBottom()) - OY
            if math.hypot(max(x1-x, 0, x-x2), max(y1-y, 0, y-y2)) < r + c: return False
    return True
# rectangles kept free of stitching vias so the silkscreen prints on flat mask
RESERVE = [(46.6, 8.8, 56.0, 11.6), (24.0, 9.2, 43.6, 11.6), (31.6, 11.4, 43.9, 18.1), (.6, 6.6, 3.6, 17.4), (.6, 19.6, 4.4, 21.0), (.6, 22.4, 3.9, 23.6), (30.0, 18.0, 35.6, 19.2), (46.2, 23.4, 49.2, 27.2),
  (60.3, 8.0, 64.0, 9.6), (60.6, 19.9, 63.6, 21.6), (57.3, 1.4, 59.3, 5.6),                                           # top text
  (34.4, 13.7, 59.8, 18.7), (35.9, 18.7, 48.7, 22.0), (52.0, 19.8, 64.2, 21.3), (48.6, 21.0, 51.0, 22.5), (37.4, 26.0, 45.6, 29.4), (51.0, 26.0, 57.0, 29.4), (9.0, 16.6, 13.0, 18.2),
  (17.8, 20.3, 20.9, 21.9), (30.0, 14.9, 35.3, 17.8), (4.0, 17.3, 6.0, 20.8)]                                          # bottom text
STITCH = []
def stitch(x, y, force=False):
    if (force or not any(a < x < c and b_ < y < d for a, b_, c, d in RESERVE)) and clear(x, y): via(G, x, y); STITCH.append((x, y)); return True
    return False
# fixed ones at the pads that need them, then edges, then around the module ground pad, then a coarse grid
GNDV = [(38.1, 22.4), (47.3, 21.9), (54.25, 21.9), (48.3, 13.6), (46.4, 13.0), (44.6, 11.9), (56.9, 12.0), (55.2, 17.4), (45.4, 12.4), (24.2, 21.6), (27.0, 21.0), (22.2, 23.9)]
for p in GNDV: stitch(*p, force=True)
for y_ in (6.9, 17.9, 20.2, 22.4): stitch(1.0, y_, y_ < 18)          # left edge, either side of the "HDMI WENT" text
for i in range(9): stitch(64.0, 13.0 + 1.7*i) if 13.0 + 1.7*i < 23 else None
for x in (38.2, 47.0, 48.4, 59.0): stitch(x, 29.1, True)
for x in [8.9 + 1.7*i for i in range(8)]: stitch(x, 23.35)          # module's ground row beside the antenna
yy = 7.0
while yy < 29.4:
    xx = 1.2
    while xx < 64.4:
        if all(math.hypot(xx-a, yy-b_) > 2.3 for a, b_ in STITCH): stitch(xx, yy)
        xx += .45
    yy += .45

exec(open(os.path.join(ROOT, "scripts", "silk.py"), encoding="utf8").read()) if os.path.exists(os.path.join(ROOT, "scripts", "silk.py")) else None

pn.ZONE_FILLER(bd).Fill(bd.Zones())
bd.BuildConnectivity()
def length(n): return sum(pn.ToMM(t.GetLength()) for t in bd.GetTracks() if t.GetNetname() == n and t.Type() != pn.PCB_VIA_T and pn.ToMM(t.GetWidth()) > .22)
print("pair length D+ %.3f  D- %.3f" % (length("USB_D+"), length("USB_D-")), "| GND stitching vias", len(STITCH), "| unconnected", bd.GetConnectivity().GetUnconnectedCount(False))
pn.SaveBoard(PCB, bd, True)
