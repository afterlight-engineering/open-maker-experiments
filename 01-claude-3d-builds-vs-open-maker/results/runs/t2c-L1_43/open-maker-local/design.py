from build123d import *

PARAMS = {
    "length": {"value": 100, "min": 20, "max": 220, "step": 1, "label": "Length (X)"},
    "width": {"value": 50, "min": 40, "max": 100, "step": 1, "label": "Width (Y)"},
    "height": {"value": 30, "min": 25, "max": 80, "step": 1, "label": "Height (Z)"},
    "groove_width": {"value": 30, "min": 5, "max": 36, "step": 1, "label": "Groove width"},
    "groove_depth": {"value": 20, "min": 3, "max": 22, "step": 1, "label": "Groove depth"},
}


def build(p):
    base = (Align.CENTER, Align.CENTER, Align.MIN)
    floor = p["height"] - p["groove_depth"]
    with BuildPart() as channel:
        Box(p["length"], p["width"], p["height"], align=base)
        # The groove runs through both ends and out of the top
        with Locations((0, 0, floor)):
            Box(p["length"] + 2, p["groove_width"], p["groove_depth"] + 1,
                align=base, mode=Mode.SUBTRACT)
    return channel.part
