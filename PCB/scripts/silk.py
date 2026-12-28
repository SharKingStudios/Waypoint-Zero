# Silkscreen text only (no artwork).  Run by gen_pcb.py on a new board, or by relabel.py on the existing one.
# Every label is an editable KiCad text in FOT-Yuruka Std UB.
FS, BS = pn.F_SilkS, pn.B_SilkS
FACE = "FOT-Yuruka Std UB"
def txt(s, x, y, h=.8, layer=FS, rot=0, just=0, wr=1.0):
    """h = KiCad text height in mm; the capitals of this font come out about 1.2 x h tall, so h = .66 prints 0.8 mm letters."""
    t = pn.PCB_TEXT(bd); t.SetText(s); t.SetLayer(layer); t.SetFontProp(FACE); t.SetTextSize(pn.VECTOR2I(mm(h*wr), mm(h))); t.SetTextThickness(mm(.15))
    t.SetPosition(V(x, y)); t.SetTextAngleDegrees(rot); t.SetMirrored(layer == BS); t.SetVertJustify(pn.GR_TEXT_V_ALIGN_CENTER)
    t.SetHorizJustify({0: pn.GR_TEXT_H_ALIGN_CENTER, -1: pn.GR_TEXT_H_ALIGN_LEFT, 1: pn.GR_TEXT_H_ALIGN_RIGHT}[just]); bd.Add(t); return t
# ---------------------------------------------------------------- TOP
txt("Waypoint", 27.109, 26.0, 1.0); txt("Zero", 27.591, 28.6, 2.0)
for p_ in range(1, 41):                                          # ESP32 GPIO numbers, each beside its own pad
    s_ = str(PI[p_][2]) if p_ in PI else "5V" if p_ in P5V else "3V3" if p_ in P3V3 else "GND"
    txt(s_, 8.37 + 2.54*((p_ - 1)//2), 6.45 if p_ % 2 else .68, .7)
txt("BOOT", 32.4, 14.76, .8, rot=90); txt("RESET", 32.7, 18.55, .8)
txt("USB", 46.95, 25.2, .8, rot=90); txt("PWR", 48.45, 25.2, .8, rot=90)
for s_, x, y in (("ON", 62.1, 8.8), ("IO3", 61.9, 20.75), ("IO45", 2.5, 20.3), ("IO46", 2.4, 23.02)): txt(s_, x, y, .8)
# ---------------------------------------------------------------- BOTTOM: name, version and test pads.  The rest is free for artwork.
txt("Waypoint Zero", 52.768, 26.4, .8, BS); txt("v1.0", 56.2, 28.0, .8, BS)
for s_, x, y in (("TX", 5.65, 18.05), ("RX", 5.6, 20.0), ("IO35", 11.0, 17.15), ("IO1", 19.3, 20.9), ("IO0", 28.4, 14.45), ("3V3", 31.0, 15.35), ("GND", 33.6, 16.75), ("EN", 25.6, 24.15), ("5V", 49.8, 21.55)): txt(s_, x, y, .66, BS)
