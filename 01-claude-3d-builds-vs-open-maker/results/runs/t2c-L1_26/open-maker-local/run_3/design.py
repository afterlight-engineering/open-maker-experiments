from build123d import *

PARAMS = {
    "radius": {"value": 30, "min": 26, "max": 80, "step": 1, "label": "Sphere radius"},
    "cut": {"value": 15, "min": 0, "max": 18, "step": 0.5, "label": "Cut above centre"},
}


def build(p):
    r = p["radius"]
    # The sphere touches z = 0, so its centre is at z = r.
    with BuildPart() as body:
        with Locations((0, 0, r)):
            Sphere(r)
        # Take away everything above the cutting plane.
        with Locations((0, 0, r + p["cut"])):
            Box(4 * r, 4 * r, 2 * r,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT)
    # Printed upside down, on its flat cut face.
    return {"Sphere": {"shape": body.part, "lies_on": "top"}}
