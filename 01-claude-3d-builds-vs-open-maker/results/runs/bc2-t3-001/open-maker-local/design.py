from build123d import *

PARAMS = {
    "width": {"value": 80, "min": 40, "max": 160, "step": 1, "label": "Overall width"},
    "height": {"value": 20, "min": 16, "max": 40, "step": 0.5, "label": "Height"},
    "wall": {"value": 2.4, "min": 1.6, "max": 3.6, "step": 0.2, "label": "Plate thickness"},
    "hole": {"value": 6, "min": 4, "max": 8, "step": 0.1, "label": "Hole diameter"},
    "hole_y": {"value": 9, "min": 8, "max": 22, "step": 0.1, "label": "Hole to step"},
    "pin_y": {"value": 13, "min": 11, "max": 24, "step": 0.1, "label": "Pin to step"},
}

GAP = 0.4        # sideways air between neighbouring plates
BAR = 7.0        # width of the two cross bars
JOIN = 5.5       # width of the web between inner and outer plate


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def disc(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def build(p):
    w, h, t = p["width"], p["height"], p["wall"]
    r = h / 2
    hy, py = p["hole_y"], p["pin_y"]
    hr = p["hole"] / 2
    pr = hr - 0.2
    x3 = w / 2
    x2 = x3 - t
    x1 = x2 - GAP
    x0 = x1 - t

    # outer plate, with its pin on the inside
    side = block(x2, x3, 0, py, 0, h) + disc(x2, x3, py, r, r)
    side += disc(x2 - t, x2 + 0.5, py, r, pr)
    # inner plate and the web that joins both
    inner = block(x0, x1, -hy, BAR, 0, h) + disc(x0, x1, -hy, r, r)
    side += inner
    side += block(x1 - 0.5, x2 + 0.5, 0, JOIN, 0, h)
    side -= disc(x0 - 1, x1 + 1, -hy, r, hr)

    # tapered recess between step and hole
    far = -(hy - hr - 0.6)
    outline = Polyline((x1, -0.2, r - 2.75), (x1, -0.2, r + 2.75),
                       (x1, far, r + 1.3), (x1, far, r - 1.3), close=True)
    side -= extrude(make_face(outline), amount=0.8, dir=(-1, 0, 0))

    link = side + mirror(side, about=Plane.YZ)
    link += block(-x0 - 0.5, x0 + 0.5, 0, BAR, 0, t)
    link += block(-x0 - 0.5, x0 + 0.5, 0, BAR, h - t, h)
    return link
