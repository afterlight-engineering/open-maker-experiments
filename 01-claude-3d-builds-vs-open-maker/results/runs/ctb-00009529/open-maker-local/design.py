from build123d import *

# All sizes but the scale are in the units of the description.
WIDTH = 0.55102
THICK = 0.08347

PARAMS = {
    "scale": {"value": 80, "min": 40, "max": 110, "step": 1, "label": "Scale (mm per unit)"},
    "length": {"value": 1.5, "min": 0.8, "max": 2.0, "step": 0.01, "label": "Bar length (units)"},
    "right_side": {"value": 0.438776, "min": 0.2, "max": 0.55, "step": 0.000001, "label": "Right square side (units)"},
    "right_height": {"value": 0.280162, "min": 0.1, "max": 0.6, "step": 0.000001, "label": "Right square height (units)"},
    "left_side": {"value": 0.331633, "min": 0.15, "max": 0.55, "step": 0.000001, "label": "Left square side (units)"},
    "left_height": {"value": 0.127551, "min": 0.09, "max": 0.6, "step": 0.000001, "label": "Left square height (units)"},
}


def build(p):
    s = p["scale"]
    half = p["length"] * s / 2
    a = p["right_side"] * s
    b = p["left_side"] * s
    with BuildPart() as body:
        Box(2 * half, WIDTH * s, THICK * s, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((half, 0, 0)):
            Box(a, a, p["right_height"] * s, align=(Align.MIN, Align.CENTER, Align.MIN))
        with Locations((-half, 0, 0)):
            Box(b, b, p["left_height"] * s, align=(Align.MAX, Align.CENTER, Align.MIN))
    return body.part
