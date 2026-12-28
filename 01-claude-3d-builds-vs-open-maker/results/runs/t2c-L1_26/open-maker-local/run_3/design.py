from build123d import *

PARAMS = {
    "radius": {"value": 30, "min": 20, "max": 80, "step": 1, "label": "Sphere radius"},
    "cut": {"value": 15, "min": 0, "max": 18, "step": 0.5, "label": "Cut above centre"},
}

def build(p):
    r = p["radius"]
    h = p["cut"]
    # The sphere's lowest point is at z = 0, its centre at z = r
    ball = Pos(0, 0, r) * Sphere(r)
    keep = Box(4 * r, 4 * r, r + h + r,
               align=(Align.CENTER, Align.CENTER, Align.MAX))
    return ball & (Pos(0, 0, r + h) * keep)
