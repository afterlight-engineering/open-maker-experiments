from build123d import *

PARAMS = {
    "scale": {"value": 100, "min": 50, "max": 180, "step": 1, "label": "Millimetres per unit"},
    "width": {"value": 0.474725, "min": 0.2, "max": 0.8, "step": 0.000001, "label": "Width (units)"},
    "boss": {"value": 0.553845, "min": 0.45, "max": 0.62, "step": 0.000001, "label": "Cylinder diameter (units)"},
    "bore": {"value": 0.194358, "min": 0.08, "max": 0.3, "step": 0.000001, "label": "Hole and slot (units)"},
}

LENGTH = 1.10769
BASE_H = 0.18989
AXIS_Z = 0.316484      # height of the cylinder's axis, first point of the arm
CONNECTOR_H = 0.474725 / 2


def build(p):
    s = p["scale"]
    length = LENGTH * s
    base_h = BASE_H * s
    width = p["width"] * s
    d = p["boss"] * s
    bore = p["bore"] * s
    cz = AXIS_Z * s
    conn_h = CONNECTOR_H * s
    conn_z = cz + d / 4        # sunk into the round top so that both join
    top = conn_z + conn_h

    base = Pos(0, 0, base_h / 2) * Box(length, width, base_h)
    cylinder = Pos(0, 0, cz) * Rot(90, 0, 0) * Cylinder(d / 2, width)
    connector = Pos(0, 0, conn_z + conn_h / 2) * Box(d, width, conn_h)

    pts = [
        (0, 0.316484 * s),
        (-0.056 * s, 0.483119 * s),
        (length / 2, 0.613244 * s),
        (length / 2, 0.434708 * s),
    ]
    profile = Plane.XZ * make_face(Polyline(*pts, close=True))
    arm = extrude(profile, amount=width / 2, both=True)

    body = base + cylinder + connector + arm

    hole = Pos(0, 0, cz) * Rot(90, 0, 0) * Cylinder(bore / 2, width + 2)
    slot_h = top - cz + 1
    slot = Pos(0, 0, cz + slot_h / 2) * Box(bore, width + 2, slot_h)
    body = body - hole - slot

    return {"Bearing block": {"shape": body, "lies_on": "front"}}
