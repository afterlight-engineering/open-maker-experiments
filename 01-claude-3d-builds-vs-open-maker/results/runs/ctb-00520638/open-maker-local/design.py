from build123d import *

PARAMS = {
    "unit": {"value": 100, "min": 40, "max": 180, "step": 1, "label": "Millimetres per unit"},
    "length": {"value": 1.10769, "min": 0.95, "max": 1.2, "step": 0.00001, "label": "Base length (units)"},
    "width": {"value": 0.474725, "min": 0.3, "max": 0.7, "step": 0.000001, "label": "Base width (units)"},
    "height": {"value": 0.18989, "min": 0.14, "max": 0.26, "step": 0.00001, "label": "Base height (units)"},
    "bore": {"value": 0.194358, "min": 0.1, "max": 0.26, "step": 0.000001, "label": "Bore diameter (units)"},
}

# Height of the cylinder's axis: the first point of the arm lies on it
AXIS = 0.316484


def build(p):
    u = p["unit"]
    length = p["length"] * u
    width = p["width"] * u
    height = p["height"] * u
    bore = p["bore"] * u
    axis = AXIS * u
    radius = length / 4
    # The connector stands half a cylinder height above the crown
    top = axis + radius + width / 2

    low = (Align.CENTER, Align.CENTER, Align.MIN)

    base = Box(length, width, height, align=low)
    cylinder = Pos(0, 0, axis) * Rot(90, 0, 0) * Cylinder(radius, width)
    # It reaches down to the axis, so that it grows out of the cylinder
    connector = Pos(0, 0, axis) * Box(2 * radius, width, top - axis, align=low)

    points = [
        (0, AXIS * u),
        (-0.056 * u, 0.483119 * u),
        (length / 2, 0.613244 * u),
        (length / 2, 0.434708 * u),
    ]
    profile = Plane.XZ * Polygon(*points, align=None)
    arm = extrude(profile, amount=width / 2, both=True)

    body = base + cylinder + connector + arm

    # The cuts come last, so that the arm does not close the bore
    inner_cylinder = Pos(0, 0, axis) * Rot(90, 0, 0) * Cylinder(bore / 2, width + 2)
    inner_box = Pos(0, 0, axis) * Box(bore, bore, top - axis + 1, align=low)
    body = body - inner_cylinder - inner_box

    return {"Bearing block": {"shape": body, "lies_on": "back"}}
