from build123d import *

PARAMS = {
    "radius": {"value": 30, "min": 20, "max": 60, "step": 0.5, "label": "Sphere radius"},
    "cut": {"value": 15, "min": 0, "max": 18, "step": 0.5, "label": "Cut above centre"},
}


def build(p):
    r = p["radius"]
    # The lowest point of the sphere is at z = 0, its centre at z = r.
    ball = Pos(0, 0, r) * Sphere(r)
    # Everything above the horizontal plane goes away.
    above = Pos(0, 0, r + p["cut"]) * Box(
        4 * r, 4 * r, 2 * r, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    return (ball - above).solids()[0]
