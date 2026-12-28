from build123d import *

PARAMS = {
    "size": {"value": 100, "min": 10, "max": 100, "step": 5, "label": "Size in % of full scale"},
    "depth": {"value": 101.6, "min": 40, "max": 200, "step": 0.1, "label": "Extrusion before scaling"},
    "turn_x": {"value": -90, "min": -90, "max": 90, "step": 180, "label": "Turn around X (degrees)"},
}

# The given points, in metres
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
    (-0.05430806, 0.05735744),
]
FACTOR = 7.38186180173805


def build(p):
    # Metres to millimetres, then the given scale factor
    k = FACTOR * p["size"] / 100
    pts = [(x * 1000 * k, y * 1000 * k) for x, y in POINTS]
    with BuildPart() as bench:
        with BuildSketch(Plane.XY):
            with BuildLine():
                Polyline(*pts)
            make_face()
        extrude(amount=p["depth"] * k)
    shape = bench.part.rotate(Axis.X, p["turn_x"]).rotate(Axis.Z, -90)
    # Rest it on the ground
    return shape.translate((0, 0, -shape.bounding_box().min.Z))
