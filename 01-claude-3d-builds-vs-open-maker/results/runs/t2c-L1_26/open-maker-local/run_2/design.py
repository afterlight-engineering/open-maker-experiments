from build123d import *

PARAMS = {
    "radius": {"value": 30, "min": 30, "max": 80, "step": 1, "label": "Sphere radius"},
    "cut": {"value": 15, "min": 0, "max": 20, "step": 0.5, "label": "Cut above centre"},
}

def build(p):
    r = p["radius"]
    c = p["cut"]
    # The sphere touches z = 0, so its centre is at z = r.
    with BuildPart() as body:
        with Locations((0, 0, r)):
            Sphere(r)
        with Locations((0, 0, r + c)):
            Box(4 * r, 4 * r, 2 * r, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    return {"Sphere": {"shape": body.part, "lies_on": "top"}}
