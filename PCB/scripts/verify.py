"""Independent check of the finished board against the brief.  Expected values are typed in from the brief, not from design.py."""
import os, csv, math, pcbnew as pn
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); bd = pn.LoadBoard(os.path.join(ROOT, "waypoint-zero.kicad_pcb"))
X = lambda v: (round(pn.ToMM(v.x) - 100, 3), round(pn.ToMM(v.y) - 80, 3)); bad = []
def ck(name, ok, info=""):
    print("PASS" if ok else "FAIL", name, info); bad.append(name) if not ok else None
fp = {f.GetReference(): f for f in bd.GetFootprints()}
e = pn.SHAPE_POLY_SET(); bd.GetBoardPolygonOutlines(e, True) if False else bd.GetBoardPolygonOutlines(e, False); bb = e.BBox()
ck("outline 65 x 30", abs(pn.ToMM(bb.GetWidth()) - 65) < .01 and abs(pn.ToMM(bb.GetHeight()) - 30) < .01, "%.3f x %.3f" % (pn.ToMM(bb.GetWidth()), pn.ToMM(bb.GetHeight())))
ck("4 holes 2.75 mm", sorted(X(p.GetPosition()) for i in range(1, 5) for p in fp[f"H{i}"].Pads()) == [(3.5, 3.5), (3.5, 26.5), (61.5, 3.5), (61.5, 26.5)] and all(pn.ToMM(p.GetDrillSize().x) == 2.75 for i in range(1, 5) for p in fp[f"H{i}"].Pads()))
J = {int(p.GetNumber()): p for p in fp["J1"].Pads()}
ck("40 header pads on the Pi grid", len(J) == 40 and all(math.dist(X(J[n].GetPosition()), (8.37 + 2.54*((n-1)//2), 4.77 if n % 2 else 2.23)) < .002 for n in J)); ck("pin 1 square", J[1].GetShape() == pn.PAD_SHAPE_RECT if hasattr(pn, "PAD_SHAPE_RECT") else J[1].GetShape() == pn.PAD_SHAPE_RECTANGLE)
ck("USB-C at X 41.4 / 54.0", X(fp["J2"].GetPosition())[0] == 41.4 and X(fp["J3"].GetPosition())[0] == 54.0)
U = {}
for p in fp["U1"].Pads():
    if p.GetNumber(): U.setdefault(p.GetNetname(), set()).add(p.GetNumber())
pad2io = {i + 4: i for i in range(19)} | {23: 19, 24: 20, 25: 21, 27: 47, 30: 48} | {31 + i: 35 + i for i in range(8)} | {39: 43, 40: 44, 41: 45, 44: 46}   # ESP32-S3-MINI-1 datasheet v1.2, table 2
ck("module power pins", {"1", "2", "42", "43"} | {str(i) for i in range(46, 66)} <= U["GND"] and U["+3V3"] == {"3"} and U["EN"] == {"45"} and U["USB_D-_R"] == {"23"} and U["USB_D+_R"] == {"24"} and U["IO0"] == {"4"})
io = {n: pad2io[int(next(iter(U[J[n].GetNetname()])))] for n in J if J[n].GetNetname() in U and J[n].GetNetname() not in ("GND", "+3V3")}
fixed = {3: 8, 5: 9, 8: 43, 10: 44, 19: 11, 21: 13, 23: 12, 24: 10, 26: 14}
ck("nine fixed pins", all(io[a] == b for a, b in fixed.items()))
free = {1, 2, 4, 5, 6, 7, 15, 16, 17, 18, 21, 35, 36, 37, 38, 39, 40, 41, 42, 47, 48}; rest = [v for k, v in io.items() if k not in fixed]
ck("19 other signals on distinct free GPIOs", len(rest) == 19 and len(set(rest)) == 19 and set(rest) <= free, "spare: %s" % sorted(free - set(rest))); ck("28 signals", len(io) == 28)
ck("power pins", all(J[n].GetNetname() == "+5V" for n in (2, 4)) and all(J[n].GetNetname() == "+3V3" for n in (1, 17)) and all(J[n].GetNetname() == "GND" for n in (6, 9, 14, 20, 25, 30, 34, 39)))
bcm = {3: 2, 5: 3, 7: 4, 8: 14, 10: 15, 11: 17, 12: 18, 13: 27, 15: 22, 16: 23, 18: 24, 19: 10, 21: 9, 22: 25, 23: 11, 24: 8, 26: 7, 27: 0, 28: 1, 29: 5, 31: 6, 32: 12, 33: 13, 35: 19, 36: 16, 37: 26, 38: 20, 40: 21}
ck("BCM names at Pi positions", all(J[n].GetNetname().split("_")[0] == f"BCM{b}" for n, b in bcm.items()))
ck("header nets touch only J1, U1, TX/RX test pads and the I2C pull-ups", all({f.GetReference() for f in bd.GetFootprints() for p in f.Pads() if p.GetNetname() == J[n].GetNetname()} - {"J1", "U1"} <= {8: {"TP6"}, 10: {"TP7"}, 3: {"R13"}, 5: {"R14"}}.get(n, set()) for n in bcm))
pn_ = lambda r: {p.GetNetname() for p in fp[r].Pads()}
ck("2.2k I2C pull-ups to 3V3", pn_("R13") == {"+3V3", J[3].GetNetname()} and pn_("R14") == {"+3V3", J[5].GetNetname()} and fp["R13"].GetValue() == fp["R14"].GetValue() == "2.2k")
d5 = {p.GetNumber(): p.GetNetname() for p in fp["D5"].Pads()}; r11 = pn_("R11"); g3 = next(iter(r11 - {d5["2"]}))
ck("green LED on IO3 near the Pi's LED (59.9, 22.9)", fp["D5"].GetValue() == "GREEN" and d5["1"] == "GND" and d5["2"] in r11 and pad2io[int(next(iter(U[g3])))] == 3 and math.dist(X(fp["D5"].GetPosition()), (59.9, 22.9)) < 1.2, "%.2f mm away" % math.dist(X(fp["D5"].GetPosition()), (59.9, 22.9)))
tr = bd.GetTracks(); vias = {}
for t in tr:
    if t.Type() == pn.PCB_VIA_T: vias[t.GetNetname()] = vias.get(t.GetNetname(), 0) + 1
ck("vias per header signal <= 2", max(vias.get(J[n].GetNetname(), 0) for n in bcm) <= 2, "total %d on 28 nets (2 are test pad taps)" % sum(vias.get(J[n].GetNetname(), 0) for n in bcm))
L = {n: sum(pn.ToMM(t.GetLength()) for t in tr if t.GetNetname() == n and t.Type() != pn.PCB_VIA_T and pn.ToMM(t.GetWidth()) > .22) for n in ("USB_D+", "USB_D-", "USB_D+_R", "USB_D-_R")}
ck("USB skew < 0.15 mm, two vias per line", abs(L["USB_D+"] + L["USB_D+_R"] - L["USB_D-"] - L["USB_D-_R"]) < .15 and vias["USB_D+_R"] == vias["USB_D-_R"] == 2 and "USB_D+" not in vias, "D+ %.2f mm, D- %.2f mm in total" % (L["USB_D+"] + L["USB_D+_R"], L["USB_D-"] + L["USB_D-_R"]))
gz = {l: next(z for z in bd.Zones() if z.GetZoneName() == n) for l, n in ((pn.F_Cu, "GND top"), (pn.B_Cu, "GND bottom"))}; ref = {}
for l, z in gz.items():                                          # copper on the other layer: ground pour plus ground pads and vias
    ref[l] = pn.SHAPE_POLY_SET(z.GetFilledPolysList(l))
    for p in [p for f in bd.GetFootprints() for p in f.Pads()]:
        if p.GetNetname() == "GND" and p.IsOnLayer(l): p.TransformShapeToPolygon(ref[l], l, 0, 5000, pn.ERROR_INSIDE)
miss = n_ = 0; where = []
for t in tr:
    if "USB_D" in t.GetNetname() and t.Type() != pn.PCB_VIA_T:
        for i in range(21):
            q = pn.VECTOR2I(int(t.GetStart().x + (t.GetEnd().x - t.GetStart().x)*i/20), int(t.GetStart().y + (t.GetEnd().y - t.GetStart().y)*i/20)); n_ += 1
            if not ref[pn.B_Cu if t.GetLayer() == pn.F_Cu else pn.F_Cu].Contains(q): miss += 1; where.append(X(q) + (t.GetLayerName(),))
ck("solid GND opposite the USB pair, except at its own vias", all(min(math.dist(w[:2], X(v.GetPosition())) for v in tr if v.Type() == pn.PCB_VIA_T and "USB_D" in v.GetNetname()) < .85 for w in where), f"{n_-miss}/{n_} sample points, gaps only at {sorted({(round(w[0]), round(w[1])) for w in where})}")
u = X(fp["U1"].GetPosition()); body = (u[0] - 7.7, u[1] - 7.7, u[0] + 7.7, u[1] + 12.8)   # rotated 180: antenna down
ck("whole module inside the outline", body[0] >= 0 and body[3] <= 30.001 and fp["U1"].GetOrientationDegrees() % 360 == 180, "X %.2f-%.2f, Y %.2f-%.2f" % (body[0], body[2], body[1], body[3]))
ay = u[1] + 7.75; ax = body[2]; near = 99
for l in (pn.F_Cu, pn.B_Cu):
    cu = pn.SHAPE_POLY_SET()
    for z in bd.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l): cu.Append(z.GetFilledPolysList(l))
    for t in tr:
        if t.IsOnLayer(l): t.TransformShapeToPolygon(cu, l, 0, 5000, pn.ERROR_INSIDE)
    for r, f in fp.items():
        for p in f.Pads():
            if p.IsOnLayer(l) and r != "H3": p.TransformShapeToPolygon(cu, l, 0, 5000, pn.ERROR_INSIDE)
    for i in range(cu.OutlineCount()):
        o = cu.Outline(i)
        for k in range(o.PointCount()):
            x, y = X(o.CPoint(k))
            if y > ay + .01: near = min(near, x - ax)
ck("antenna strip clear of copper (H3 ring aside)", near > 14.5, "nearest copper beside the antenna is %.2f mm to the right" % near)
ck("all SMD parts on top", all(f.GetLayer() == pn.F_Cu for f in fp.values() if f.HasField("LCSC")))
w = [pn.ToMM(t.GetWidth()) for t in tr if t.Type() != pn.PCB_VIA_T]; ck("track widths", min(w) >= .2 and min(pn.ToMM(t.GetWidth()) for t in tr if t.GetNetname() in ("+5V", "+3V3") and t.Type() != pn.PCB_VIA_T) >= .4, "min %.2f" % min(w))
ck("silk lines >= 0.15, text >= 0.8", all((pn.ToMM(d.GetTextHeight())*1.215 >= .8 and pn.ToMM(d.GetTextThickness()) >= .149) if isinstance(d, pn.PCB_TEXT) else (pn.ToMM(d.GetWidth()) >= .149 or d.IsSolidFill()) for d in bd.GetDrawings() if d.GetLayer() in (pn.F_SilkS, pn.B_SilkS)))
want = {"C2913206": 1, "C165948": 2, "C6186": 1, "C22452": 2, "C318884": 2, "C45783": 2, "C15850": 1, "C1525": 4, "C52923": 1, "C25905": 4, "C25744": 2, "C25092": 2, "C25091": 2, "C25117": 2, "C2297": 1, "C2296": 1, "C2290": 1, "C2286": 1, "C25879": 1, "C4190": 1}
b_ = {r["LCSC Part #"]: len(r["Designator"].split(",")) for r in csv.DictReader(open(os.path.join(ROOT, "..", "production", "bom.csv"), encoding="utf8"))}; ck("BOM matches the parts list", b_ == want, b_ if b_ != want else "")
c_ = {r["Designator"] for r in csv.DictReader(open(os.path.join(ROOT, "..", "production", "positions.csv"), encoding="utf8"))}; ck("CPL covers every BOM part", len(c_) == sum(want.values()) and not any(r.startswith(("J1", "H", "TP")) and r != "" for r in c_), len(c_))
leg = [(d.GetText(), X(d.GetPosition())) for d in bd.GetDrawings() if isinstance(d, pn.PCB_TEXT) and d.GetLayer() == pn.F_SilkS and d.GetTextAngleDegrees() == 0]
def beside(n):
    x, y = X(J[n].GetPosition()); return [s for s, q in leg if abs(q[0] - x) < .01 and abs(q[1] - y) < 1.75 and (q[1] > y) == bool(n % 2)]
name = lambda n: [str(io[n])] if n in io else ["5V"] if n in (2, 4) else ["3V3"] if n in (1, 17) else ["GND"]
ck("pin legend: ESP32 GPIO beside every header pad", all(beside(n) == name(n) for n in J), [(n, beside(n)) for n in J if beside(n) != name(n)] or "")
hits = []
for d in bd.GetDrawings():
    if isinstance(d, pn.PCB_TEXT) and d.GetLayer() in (pn.F_SilkS, pn.B_SilkS):
        ps = pn.SHAPE_POLY_SET(); d.TransformTextToPolySet(ps, 0, 5000, pn.ERROR_INSIDE)
        hits += [(d.GetText(), X(v.GetPosition())) for v in tr if v.Type() == pn.PCB_VIA_T and ps.Collide(v.GetPosition(), pn.FromMM(.15))]
ck("no via holes through silkscreen text", not hits, hits or "")
txts = " ".join(d.GetText() for d in bd.GetDrawings() if isinstance(d, pn.PCB_TEXT)).lower(); ck("no trademark text", "raspberry" not in txts and "pi zero" not in txts)
print("\nALL PASS" if not bad else "\nFAILED: %s" % bad)
