from build123d import *

PARAMS = {
    "length": {"value": 80.0, "min": 40.0, "max": 200.0, "step": 1.0, "label": "Plate length (mm)"},
    "width": {"value": 40.0, "min": 16.0, "max": 120.0, "step": 1.0, "label": "Plate width (mm)"},
    "thickness": {"value": 5.0, "min": 2.0, "max": 20.0, "step": 0.5, "label": "Plate thickness (mm)"},
    "hole_diameter": {"value": 6.0, "min": 2.0, "max": 12.0, "step": 0.5, "label": "Hole diameter (mm)"},
    "edge_inset": {"value": 6.0, "min": 2.0, "max": 20.0, "step": 0.5, "label": "Edge inset (mm)"},
}

def build(p):
    l, w, t = p["length"], p["width"], p["thickness"]
    r = p["hole_diameter"] / 2.0
    inset = p["edge_inset"]
    plate = Pos(0, 0, t / 2) * Box(l, w, t)
    cx = l / 2.0 - inset - r
    cy = w / 2.0 - inset - r
    for sx in (-cx, cx):
        for sy in (-cy, cy):
            plate = plate - (Pos(sx, sy, t / 2) * Cylinder(r, t + 2.0))
    return {"Plate": {"shape": plate, "lies_on": "bottom"}}
