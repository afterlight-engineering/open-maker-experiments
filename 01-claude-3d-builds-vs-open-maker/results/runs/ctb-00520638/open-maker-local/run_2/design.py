from build123d import *

PARAMS = {
    "scale": {"value": 100, "min": 60, "max": 180, "step": 1, "label": "Millimetres per unit"},
    "hole": {"value": 100, "min": 50, "max": 105, "step": 1, "label": "Hole size, % of given"},
    "sink": {"value": 8, "min": 4, "max": 12, "step": 0.5, "label": "Connector sunk in, % of a unit"},
}

# Sizes as given, in units
LENGTH = 1.10769
WIDTH = 0.474725
HEIGHT = 0.18989
INNER = 0.194358


def build(p):
    s = p["scale"]
    length, width, height = LENGTH * s, WIDTH * s, HEIGHT * s
    dia = length / 2
    inner = INNER * s * p["hole"] / 100
    con_h = width / 2
    # The cylinder's axis lies level with the top of the base
    axis_z = height
    con_z = axis_z + dia / 2 - p["sink"] * s / 100 + con_h / 2

    def across(sketch):
        # Profile in x and z, extruded evenly to both sides along the width
        return extrude(Plane.XZ * sketch, amount=width / 2, both=True)

    base = across(Pos(0, height / 2) * Rectangle(length, height))
    cylinder = across(Pos(0, axis_z) * Circle(dia / 2))
    # Nothing of the cylinder hangs below the flat foot
    below = Pos(0, 0, -dia / 2) * Box(length * 2, width * 2, dia)
    cylinder = cylinder - below
    connector = across(Pos(0, con_z) * Rectangle(dia, con_h))
    arm = across(make_face(Polyline(
        (0, 0.316484 * s),
        (-0.056 * s, 0.483119 * s),
        (length / 2, 0.613244 * s),
        (length / 2, 0.434708 * s),
        close=True,
    )))
    body = base + cylinder + connector + arm

    # Openings are cut last, so that the arm doesn't block them
    cut = width * 2
    body = body - Pos(0, 0, axis_z) * Rot(90, 0, 0) * Cylinder(inner / 2, cut)
    body = body - Pos(0, 0, con_z) * Box(inner, cut, inner)

    # A small lead-in at both mouths of the bore
    c = 0.008 * s
    for side in (-1, 1):
        cone = Cone(inner / 2 + 2 * c, inner / 2, 2 * c)
        body = body - Pos(0, side * width / 2, axis_z) * Rot(90 * side, 0, 0) * Pos(0, 0, -c + c) * cone if False else body - (
            Pos(0, side * (width / 2 - c / 2), axis_z)
            * Rot(-90 * side, 0, 0)
            * Cone(inner / 2, inner / 2 + c, c)
        )

    return {"Bracket": {"shape": body, "lies_on": "front"}}
