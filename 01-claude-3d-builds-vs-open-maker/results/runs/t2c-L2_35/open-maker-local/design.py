from build123d import *

PARAMS = {
    "edge": {"value": 60, "min": 50, "max": 100, "step": 1, "label": "Cube edge"},
    "dia_x": {"value": 20, "min": 18, "max": 26, "step": 0.5, "label": "Hole along X, diameter"},
    "dia_y": {"value": 20, "min": 18, "max": 26, "step": 0.5, "label": "Hole along Y, diameter"},
    "spacing": {"value": 10, "min": 2, "max": 16, "step": 0.5, "label": "Height between hole axes"},
}


def build(p):
    e = p["edge"]
    # The cube stands on the bed, so its centre (Z = 0 in the brief) is at e / 2.
    mid = e / 2
    half = p["spacing"] / 2
    through = e + 10

    cube = Box(e, e, e, align=(Align.CENTER, Align.CENTER, Align.MIN))
    hole_x = Pos(0, 0, mid + half) * Rot(0, 90, 0) * Cylinder(p["dia_x"] / 2, through)
    hole_y = Pos(0, 0, mid - half) * Rot(90, 0, 0) * Cylinder(p["dia_y"] / 2, through)
    return cube - hole_x - hole_y
