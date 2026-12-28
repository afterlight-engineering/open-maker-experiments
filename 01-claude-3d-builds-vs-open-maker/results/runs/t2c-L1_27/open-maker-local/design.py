from build123d import *

PARAMS = {
    "length": {"value": 100, "min": 50, "max": 200, "step": 1, "label": "Strip length (X)"},
    "width": {"value": 20, "min": 10, "max": 60, "step": 1, "label": "Width (Y)"},
    "thickness": {"value": 10, "min": 3, "max": 30, "step": 0.5, "label": "Strip thickness (Z)"},
    "base_length": {"value": 20, "min": 5, "max": 40, "step": 1, "label": "Base length (X)"},
    "base_height": {"value": 30, "min": 5, "max": 100, "step": 1, "label": "Base height below strip (Z)"},
}


def build(p):
    L = p["length"]
    b = p["base_length"]
    h = p["base_height"]
    top = h + p["thickness"]
    # X is length, Y is width, Z is thickness. Left end at x = 0, base on z = 0.
    with BuildPart() as body:
        with BuildSketch(Plane.XZ.offset(-p["width"] / 2)):
            with BuildLine():
                Polyline((0, 0), (b, 0), (b, h), (L, h), (L, top), (0, top), close=True)
            make_face()
        extrude(amount=p["width"])
    return body.part
