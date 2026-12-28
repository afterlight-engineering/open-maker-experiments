from build123d import *

PARAMS = {
    "scale": {"value": 60, "min": 30, "max": 100, "step": 1, "label": "Millimetres per unit"},
    "right_side": {"value": 0.438776, "min": 0.2, "max": 0.55, "step": 0.000001, "label": "Right square side (units)"},
    "right_height": {"value": 0.280162, "min": 0.1, "max": 0.6, "step": 0.000001, "label": "Right square height (units)"},
    "left_side": {"value": 0.331633, "min": 0.15, "max": 0.55, "step": 0.000001, "label": "Left square side (units)"},
    "left_height": {"value": 0.127551, "min": 0.09, "max": 0.6, "step": 0.000001, "label": "Left square height (units)"},
}

LENGTH = 1.5
WIDTH = 0.55102
HEIGHT = 0.08347

def build(p):
    s = p["scale"]
    half = LENGTH * s / 2
    with BuildPart() as model:
        Box(LENGTH * s, WIDTH * s, HEIGHT * s,
            align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Each square shares a face with one end of the rectangle
        with Locations((half, 0, 0)):
            Box(p["right_side"] * s, p["right_side"] * s, p["right_height"] * s,
                align=(Align.MIN, Align.CENTER, Align.MIN))
        with Locations((-half, 0, 0)):
            Box(p["left_side"] * s, p["left_side"] * s, p["left_height"] * s,
                align=(Align.MAX, Align.CENTER, Align.MIN))
    return model.part
