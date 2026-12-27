from build123d import *

PARAMS = {
    "factor": {"value": 7.38186180173805, "min": 0.5, "max": 8, "step": 0.01, "label": "Scale factor"},
    "extrusion": {"value": 101.6, "min": 40, "max": 200, "step": 0.1, "label": "Width before scaling"},
}

# The sketch, in metres
POINTS = [
    (-0.05430806, 0.05735744),
    (-0.05430806, -0.05851911),
    (-0.04704762, -0.05851911),
    (-0.0383351, -0.00217813),
    (0.00232334, -0.00217813),
    (0.0116167, -0.06200412),
    (0.01742505, -0.06200412),
    (0.01452087, 0.01030982),
    (-0.02875133, 0.01030982),
    (-0.0450147, 0.05735744),
]


def build(p):
    pts = [(x * 1000, y * 1000) for x, y in POINTS]
    with BuildPart() as bench:
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(*pts, close=True)
            make_face()
        extrude(amount=p["extrusion"])

    shape = scale(bench.part, by=p["factor"])
    # +90 about X puts the backrest up, then -90 about Z turns the seat to the front
    shape = shape.rotate(Axis.X, 90).rotate(Axis.Z, -90)
    b = shape.bounding_box()
    return shape.translate((-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z))
