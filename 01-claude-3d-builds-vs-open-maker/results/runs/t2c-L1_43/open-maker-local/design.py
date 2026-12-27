from build123d import *

PARAMS = {
    "length": {"value": 100, "min": 20, "max": 240, "step": 1, "label": "Length (X)"},
    "width": {"value": 50, "min": 44, "max": 120, "step": 1, "label": "Width (Y)"},
    "height": {"value": 30, "min": 27, "max": 100, "step": 1, "label": "Height (Z)"},
    "groove_width": {"value": 30, "min": 10, "max": 40, "step": 1, "label": "Groove width"},
    "groove_depth": {"value": 20, "min": 5, "max": 25, "step": 1, "label": "Groove depth"},
}


def build(p):
    base = (Align.CENTER, Align.CENTER, Align.MIN)
    with BuildPart() as channel:
        Box(p["length"], p["width"], p["height"], align=base)
        # The groove is open at the top and at both ends
        with Locations((0, 0, p["height"] - p["groove_depth"])):
            Box(p["length"] + 2, p["groove_width"], p["groove_depth"] + 1,
                align=base, mode=Mode.SUBTRACT)
    return channel.part
