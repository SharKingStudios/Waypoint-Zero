"""Replace the board's silkscreen text with silk.py's, in place.  Copper, parts and artwork (shapes, image footprints) are left alone."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn
from design import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); PCB = os.path.join(ROOT, "waypoint-zero.kicad_pcb")
bd = pn.LoadBoard(PCB); mm = pn.FromMM
def V(x, y): return pn.VECTOR2I(pn.FromMM(round(x + 100, 4)), pn.FromMM(round(y + 80, 4)))
for d in [d for d in bd.GetDrawings() if isinstance(d, pn.PCB_TEXT) and d.GetLayer() in (pn.F_SilkS, pn.B_SilkS)]: bd.Delete(d)
exec(open(os.path.join(ROOT, "scripts", "silk.py"), encoding="utf8").read())
pn.SaveBoard(PCB, bd, True)
