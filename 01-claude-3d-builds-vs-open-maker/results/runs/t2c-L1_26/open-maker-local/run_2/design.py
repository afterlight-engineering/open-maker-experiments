from build123d import *

PARAMS = {
    "radius": {"value": 30, "min": 25, "max": 60, "step": 1, "label": "Sphere radius"},
    "cut": {"value": 15, "min": 0, "max": 22, "step": 0.5, "label": "Cut above center"},
}

def build(p):
    r = p["radius"]
    # The sphere's lowest point is at z = 0, its center at z = r
    ball = Pos(0, 0, r) * Sphere(r)
    top = Pos(0, 0, r + p["cut"]) * Box(
        4 * r, 4 * r, 2 * r, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    return ball - top
