from build123d import *
import math

PARAMS = {
    "length": {"value": 254, "min": 180, "max": 300, "step": 1, "label": "Overall length"},
    "depth": {"value": 114, "min": 100, "max": 160, "step": 1, "label": "Overall depth"},
    "ear": {"value": 21, "min": 18, "max": 35, "step": 0.5, "label": "Ear height"},
    "slot_l": {"value": 17, "min": 8, "max": 20, "step": 0.5, "label": "Slot length"},
    "slot_w": {"value": 5, "min": 3, "max": 6, "step": 0.1, "label": "Slot width"},
}

H = 19.0        # channel height
T = 2.0         # sheet thickness
RO = 4.0        # outside bend
RI = 2.0        # inside bend
R_SMALL = 15.0  # concave outer corners
R_BIG = 35.0    # inner arcs, same centres


def rect(x0, x1, y0, y1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)


def build(p):
    X = p["length"] / 2
    Y = p["depth"] / 2
    cx, cy = X - T, Y - T
    top = H + p["ear"]

    # Long channel: rounded ring in YZ, up to the end of the lower flange
    ring = Pos(0, H / 2) * (RectangleRounded(2 * Y, H, RO)
                            - RectangleRounded(2 * Y - 2 * T, H - 2 * T, RI))
    body = extrude(Plane.YZ * ring, X - 6, both=True)

    # Folded end walls, open 2 mm above the lower face
    u = Pos(0, H / 2) * (RectangleRounded(2 * X, H, RO)
                         - RectangleRounded(2 * X - 2 * T, H - 2 * T, RI))
    for s in (-1, 1):
        a, b = sorted((s * (X - 6), s * (X + 1)))
        end = u & rect(a, b, T, H + 1)
        # the inner lower bend is cut away, so the wall stays 2 mm to its end
        a2, b2 = sorted((s * (X - 6), s * (X - T)))
        end = end - rect(a2, b2, T, H / 2)
        body += extrude(Plane.XZ * end, Y - 12, both=True)

    # Outline seen from above
    mask = rect(-X, X, -Y, -Y + RO)
    for s in (-1, 1):
        a, b = sorted((s * (X - RO), s * X))
        mask += rect(a, b, -Y + 10, Y - 10)
        for t in (-1, 1):
            mask += Pos(s * cx, t * cy) * Circle(R_BIG)
    mask = mask & Rectangle(2 * X, 2 * Y)
    for s in (-1, 1):
        for t in (-1, 1):
            c = Pos(s * cx, t * cy)
            mask -= c * Circle(R_SMALL)
            mask -= c * (Pos(0, t * 5) * Rectangle(2 * R_SMALL, 10))
            mask -= c * (Pos(s * 5, 0) * Rectangle(10, 2 * R_SMALL))
    body = body & extrude(mask, H)

    # Ears, bent up from the end flanges
    w = cy - math.sqrt(R_BIG ** 2 - T ** 2)
    z0 = H + RO
    r = min(17.0, top - z0, w - 0.5)
    face = rect(-(w - r), w - r, z0, top)
    if top - r - z0 > 0.01:
        face += rect(-w, w, z0, top - r)
    for t in (-1, 1):
        face += Pos(t * (w - r), top - r) * Circle(r) & rect(-w, w, z0, top)
    face -= Pos(0, 28.5) * SlotOverall(p["slot_l"], p["slot_w"])

    for s in (-1, 1):
        bx = s * (X - RO)
        a, b = sorted((bx, bx - s * 7))
        bend = Pos(bx, z0) * (Circle(RO + T) - Circle(RO)) & rect(a, b, z0 - 7, z0)
        body += extrude(Plane.XZ * bend, w, both=True)
        body += extrude(Plane.YZ.offset(s * (X - 9)) * face, T / 2, both=True)
    return body
