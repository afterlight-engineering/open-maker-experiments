from build123d import *

PARAMS = {
    "length": {"value": 100, "min": 50, "max": 200, "step": 1, "label": "Strip length (X)"},
    "width": {"value": 20, "min": 10, "max": 60, "step": 1, "label": "Width (Y)"},
    "thick": {"value": 10, "min": 3, "max": 30, "step": 0.5, "label": "Strip thickness (Z)"},
    "base_length": {"value": 20, "min": 5, "max": 45, "step": 1, "label": "Base length (X)"},
    "base_height": {"value": 30, "min": 5, "max": 100, "step": 1, "label": "Base height (Z)"},
}


def build(p):
    L, W, T = p["length"], p["width"], p["thick"]
    BL, BH = p["base_length"], p["base_height"]
    corner = (Align.MIN, Align.CENTER, Align.MIN)
    with BuildPart() as body:
        # Base block at the left end, standing on z = 0
        Box(BL, W, BH, align=corner)
        # Strip on top of it, flush at the left end
        with Locations((0, 0, BH)):
            Box(L, W, T, align=corner)
    # Printed on its side, so the overhanging strip needs no supports
    return {"Cantilever": {"shape": body.part.clean(), "lies_on": "front"}}
