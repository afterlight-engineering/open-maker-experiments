from build123d import *

# 1 unit of the description = 100 mm
U = 100.0

PARAMS = {
    "length": {"value": 110.769, "min": 100, "max": 140, "step": 0.001, "label": "Base length"},
    "width": {"value": 47.4725, "min": 30, "max": 80, "step": 0.0001, "label": "Width"},
    "height": {"value": 18.989, "min": 14, "max": 30, "step": 0.001, "label": "Base height"},
    "bore": {"value": 19.4358, "min": 8, "max": 20, "step": 0.0001, "label": "Bore diameter"},
}


def build(p):
    L, W, H, bore = p["length"], p["width"], p["height"], p["bore"]
    dia = L / 2
    low = (Align.CENTER, Align.CENTER, Align.MIN)

    base = Box(L, W, H, align=low)

    # Cylinder across the base, its axis level with the top of the base
    axis = Pos(0, 0, H) * Rot(90, 0, 0)
    cylinder = axis * Cylinder(dia / 2, W)
    # Keep the underside flat: nothing below z = 0
    cylinder = cylinder & Box(2 * L, 2 * W, 4 * L, align=low)

    # Connector: as wide as the cylinder, half its height
    connector = Pos(0, 0, H) * Box(dia, W, W / 2, align=low)

    body = base + cylinder + connector

    # Inner cylinder and inner box, right through the width
    body -= axis * Cylinder(bore / 2, W + 2)
    body -= Pos(0, 0, H) * Box(bore, W + 2, bore, align=low)

    # Arm, added last; it follows the base height
    dz = H - 0.18989 * U
    pts = [
        (0, 0.316484 * U + dz),
        (-0.056 * U, 0.483119 * U + dz),
        (L / 2, 0.613244 * U + dz),
        (L / 2, 0.434708 * U + dz),
    ]
    profile = Plane.XZ * make_face(Polyline(*pts, close=True))
    body += extrude(profile, amount=W / 2, both=True)

    return {"Bracket": {"shape": body, "lies_on": "front"}}
