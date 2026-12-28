"""Give a scratch copy of the board a solder mask colour for rendering:  mask_colour.py <copy.kicad_pcb> <RRGGBBAA>"""
import sys
path, colour = sys.argv[1:]; s = open(path, encoding="utf8").read()
assert "(stackup" not in s and s.count("\t(setup\n") == 1, "the board has its own stackup now: set the colour there (Board Setup > Physical Stackup) and drop this step"
mask = lambda side, name: f'(layer "{side}.Mask" (type "{name} Solder Mask") (color "#{colour}") (thickness 0.01))'
s = s.replace("\t(setup\n", f'''\t(setup
\t\t(stackup
\t\t\t(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
\t\t\t(layer "F.Paste" (type "Top Solder Paste"))
\t\t\t{mask("F", "Top")}
\t\t\t(layer "F.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
\t\t\t(layer "B.Cu" (type "copper") (thickness 0.035))
\t\t\t{mask("B", "Bottom")}
\t\t\t(layer "B.Paste" (type "Bottom Solder Paste"))
\t\t\t(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
\t\t\t(copper_finish "ENIG")
\t\t\t(dielectric_constraints no)
\t\t)
''', 1)
open(path, "w", encoding="utf8", newline="\n").write(s)
