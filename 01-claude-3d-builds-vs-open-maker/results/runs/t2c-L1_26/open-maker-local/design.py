from build123d import *

PARAMS = {
    "radius": {"value": 30, "min": 25, "max": 80, "step": 0.5, "label": "Sphere radius"},
    "cut_height": {"value": 15, "min": 0, "max": 22, "step": 0.5, "label": "Cut above centre"},
}

def build(p):
    r = p["radius"]
    h = p["cut_height"]
    # The lowest point of the sphere is at z = 0, its centre at z = r
    with BuildPart() as body:
        with Locations((0, 0, r)):
            Sphere(r)
        with Locations((0, 0, r + h)):
            Box(4 * r, 4 * r, 2 * r, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    return body.part
