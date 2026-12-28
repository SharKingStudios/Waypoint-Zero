"""BOM + CPL in JLCPCB format, from the finished board file (run with KiCad's Python)."""
import csv, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); OUT = os.path.join(ROOT, "..", "production")
bd = pn.LoadBoard(os.path.join(ROOT, "waypoint-zero.kicad_pcb")); org = bd.GetDesignSettings().GetAuxOrigin()
key = lambda r: (r.rstrip("0123456789"), int(r.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))
g = collections.OrderedDict(); cpl = []
for f in sorted([f for f in bd.GetFootprints() if f.HasField("LCSC")], key=lambda f: key(f.GetReference())):
    if f.GetAttributes() & pn.FP_EXCLUDE_FROM_BOM or not f.HasField("LCSC"): continue
    assert f.GetLayer() == pn.F_Cu
    lc = f.GetField("LCSC").GetText(); g.setdefault(lc, [f.GetValue() if f.GetReference()[0] not in "JS" else f.GetField("MPN").GetText(), [], f.GetFPIDAsString().split(":")[1], lc])[1].append(f.GetReference())
    p = f.GetPosition(); cpl.append([f.GetReference(), "%.4f" % pn.ToMM(p.x - org.x), "%.4f" % pn.ToMM(org.y - p.y), "%g" % (f.GetOrientationDegrees() % 360), "top"])
def write(name, head, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf8") as h: w = csv.writer(h); w.writerow(head); w.writerows(rows)
write("bom.csv", ["Designator", "Footprint", "Quantity", "Value", "LCSC Part #"], [[", ".join(d), fp, len(d), c, l] for c, d, fp, l in g.values()])
write("positions.csv", ["Designator", "Mid X", "Mid Y", "Rotation", "Layer"], cpl)
with open(os.path.join(OUT, "designators.csv"), "w", newline="\n", encoding="utf8") as h: h.writelines(r[0] + ":1\n" for r in cpl)
print(len(g), "BOM lines,", len(cpl), "placements")
