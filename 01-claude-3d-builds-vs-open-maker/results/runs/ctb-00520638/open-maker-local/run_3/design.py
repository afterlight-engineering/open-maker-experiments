from build123d import *

PARAMS = {
    "unit": {"value": 100, "min": 40, "max": 150, "step": 1, "label": "One unit in mm"},
    "length": {"value": 1.10769, "min": 0.8, "max": 1.4, "step": 0.00001, "label": "Base length (units)"},
    "width": {"value": 0.474725, "min": 0.38, "max": 0.65, "step": 0.000001, "label": "Base width (units)"},
    "height": {"value": 0.18989, "min": 0.1, "max": 0.28, "step": 0.00001, "label": "Base height (units)"},
    "bore": {"value": 0.194358, "min": 0.08, "max": 0.24, "step": 0.000001, "label": "Bore diameter (units)"},
}


def build(p):
    u = p["unit"]
    length = p["length"] * u
    width = p["width"] * u
    height = p["height"] * u
    bore = p["bore"] * u

    dia = length / 2          # cylinder: half the base length
    cyl_h = width             # cylinder: as high as the base is wide
    con_h = cyl_h / 2         # connector: half the cylinder height
    z_con = height + cyl_h
    top = z_con + con_h
    up = (Align.CENTER, Align.CENTER, Align.MIN)

    body = Box(length, width, height, align=up)
    body += Pos(0, 0, height) * Cylinder(dia / 2, cyl_h, align=up)
    body += Pos(0, 0, z_con) * Box(dia, dia, con_h, align=up)

    # Arm: the given outline in the x-z plane, across the base width
    pts = [
        (0, 0.316484 * u),
        (-0.056 * u, 0.483119 * u),
        (length / 2, 0.613244 * u),
        (length / 2, 0.434708 * u),
    ]
    outline = Plane.XZ * make_face(Polyline(*pts, close=True))
    body += extrude(outline, amount=width / 2, both=True)

    # Cut last, so that the arm does not close the bore
    body -= Pos(0, 0, -1) * Cylinder(bore / 2, top + 2, align=up)
    body -= Pos(0, 0, z_con) * Box(bore, bore, con_h + 1, align=up)
    return body
