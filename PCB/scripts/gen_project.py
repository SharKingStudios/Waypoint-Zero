"""Write waypoint-zero.kicad_pro with JLC design rules and net classes."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def cls(name, w, clr, pri, vd=.6, vh=.3, dg=.2, dw=.25):
    return dict(name=name, track_width=w, clearance=clr, via_diameter=vd, via_drill=vh, diff_pair_gap=dg, diff_pair_width=dw, diff_pair_via_gap=.25,
                microvia_diameter=.3, microvia_drill=.1, bus_width=12, wire_width=6, line_style=0, priority=pri, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", tuning_profile="")
pats = [("Power", n) for n in ("+5V", "+3V3", "GND", "VBUS_*")] + [("USB", n) for n in ("USB_D+", "USB_D-", "USB_D+_R", "USB_D-_R")]
pro = {"board": {"design_settings": {"meta": {"version": 2},
  "defaults": {"silk_line_width": .15, "silk_text_size_h": .8, "silk_text_size_v": .8, "silk_text_thickness": .15, "zones": {"min_clearance": .2}},
  "rules": {"min_clearance": .15, "min_track_width": .15, "min_via_diameter": .6, "min_via_annular_width": .15, "min_through_hole_diameter": .3, "min_hole_clearance": .25,
            "min_hole_to_hole": .25, "min_copper_edge_clearance": .3, "min_silk_clearance": 0.0, "min_text_height": .66, "min_text_thickness": .15, "min_connection": .15,
            "min_resolved_spokes": 1, "min_groove_width": 0.0, "solder_mask_to_copper_clearance": 0.0, "use_height_for_length_calcs": True, "max_error": .005},
  "rule_severities": {"missing_courtyard": "warning", "silk_edge_clearance": "warning", "silk_over_copper": "warning", "silk_overlap": "warning", "footprint_symbol_mismatch": "warning", "extra_footprint": "error", "missing_footprint": "error", "net_conflict": "error"},
  "track_widths": [0.0, .2, .25, .4, .6, .8], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": .6, "drill": .3}], "diff_pair_dimensions": [{"gap": 0.0, "via_gap": 0.0, "width": 0.0}]}},
 "boards": [], "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []}, "meta": {"filename": "waypoint-zero.kicad_pro", "version": 3},
 "net_settings": {"meta": {"version": 4}, "classes": [cls("Default", .2, .2, 2147483647), cls("Power", .6, .2, 0), cls("USB", .25, .2, 1)],
   "netclass_patterns": [{"netclass": c, "pattern": p} for c, p in pats], "net_colors": None, "netclass_assignments": None},
 "pcbnew": {"page_layout_descr_file": ""}, "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []}, "sheets": [], "text_variables": {}}
open(os.path.join(ROOT, "waypoint-zero.kicad_pro"), "w", newline="\n").write(json.dumps(pro, indent=2))
