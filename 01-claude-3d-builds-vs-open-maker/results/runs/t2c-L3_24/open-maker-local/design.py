from build123d import *
import math

PARAMS = {
    "outer_d": {"value": 120, "min": 117.5, "max": 121, "step": 0.1, "label": "Outer diameter"},
    "width": {"value": 40, "min": 30, "max": 50, "step": 1, "label": "Face width"},
    "helix": {"value": 15, "min": 0, "max": 20, "step": 1, "label": "Helix angle (degrees)"},
    "rim_wall": {"value": 5, "min": 4, "max": 7, "step": 0.5, "label": "Rim wall under teeth"},
    "bore": {"value": 25, "min": 15, "max": 28, "step": 0.1, "label": "Bore diameter"},
    "key_w": {"value": 6, "min": 4, "max": 8, "step": 0.1, "label": "Keyway width"},
}

TEETH = 47
PITCH = 8.0
DEPTH = 3.4
GROOVE_R = 2.65   # round bottom of the groove
TIP_R = 0.7       # rounding of the tooth tips
HUB_R = 22.5
SPOKES = 5
MAJOR = 12.0
MINOR = 6.0
ROOT_FILLET = 4.0
CHAMFER = 1.5
KEY_DEPTH = 2.8


def polar(r, a):
    return (r * math.cos(a), r * math.sin(a))


def tooth_face(R):
    """Cross-section of the toothed body, all arcs tangent to each other."""
    rc = R - DEPTH + GROOVE_R
    d1 = R - TIP_R
    d2 = GROOVE_R + TIP_R
    cu = (d1 * d1 - d2 * d2 + rc * rc) / (2 * rc)
    ct = math.sqrt(d1 * d1 - cu * cu)
    # upper half of one groove, in its own frame
    gx = rc + (cu - rc) * GROOVE_R / d2
    gy = ct * GROOVE_R / d2
    ox, oy = cu * R / d1, ct * R / d1
    n1x, n1y = (rc - cu) / d2, -ct / d2
    n2x, n2y = cu / d1, ct / d1
    sx, sy = n1x + n2x, n1y + n2y
    s = math.hypot(sx, sy)
    mx, my = cu + TIP_R * sx / s, ct + TIP_R * sy / s
    step = 2 * math.pi / TEETH

    def at(x, y, a):
        return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))

    edges = []
    for i in range(TEETH):
        a = i * step
        b = a + step
        edges.append(Edge.make_three_point_arc(at(ox, -oy, a), at(mx, -my, a), at(gx, -gy, a)))
        edges.append(Edge.make_three_point_arc(at(gx, -gy, a), at(R - DEPTH, 0, a), at(gx, gy, a)))
        edges.append(Edge.make_three_point_arc(at(gx, gy, a), at(mx, my, a), at(ox, oy, a)))
        edges.append(Edge.make_three_point_arc(at(ox, oy, a), polar(R, a + step / 2), at(ox, -oy, b)))
    return Face(Wire(edges))


def ring(points):
    line = Plane.XZ * Polyline(*points, close=True)
    return revolve(make_face(line), Axis.Z)


def build(p):
    R = p["outer_d"] / 2
    H = p["width"]
    mid = H / 2
    r_in = R - DEPTH - p["rim_wall"]
    c = CHAMFER

    # Rim blank: 1 mm too large, the toothed body trims it. Its cones are the chamfers.
    rim = ring([
        (r_in + c, 0), (R - c, 0), (R + 1, c + 1), (R + 1, H - c - 1),
        (R - c, H), (r_in + c, H), (r_in, H - c), (r_in, c),
    ])
    hub = ring([
        (0, 0), (HUB_R - 1, 0), (HUB_R, 1), (HUB_R, H - 1), (HUB_R - 1, H), (0, H),
    ])

    # One spoke: ellipse turning linearly from axial at the hub to circumferential at the rim
    x0, x1 = HUB_R - 3, r_in + 2.5
    rate = 90 / (r_in - HUB_R)
    a0 = math.radians(90 - rate * (HUB_R - x0))
    start = Plane(origin=(x0, 0, mid), x_dir=(0, math.cos(a0), math.sin(a0)), z_dir=(1, 0, 0))
    oval = (start * Ellipse(MAJOR / 2, MINOR / 2)).faces()[0]
    spoke = Solid.extrude_linear_with_rotation(
        oval, (x0, 0, mid), (x1 - x0, 0, 0), rate * (x1 - x0))

    body = hub + rim
    for i in range(SPOKES):
        body = body + Rot(0, 0, 180 / SPOKES + i * 360 / SPOKES) * spoke

    # R4 where the spokes meet the hub and the rim
    roots = []
    seen = []
    for e in body.edges():
        pts = [e @ t for t in (0.1, 0.35, 0.6, 0.85)]
        rr = [math.hypot(q.X, q.Y) for q in pts]
        zz = [q.Z for q in pts]
        if e.geom_type == GeomType.LINE or max(zz) - min(zz) < 0.5:
            continue
        seen.append("r%.2f-%.2f" % (min(rr), max(rr)))
        for r0 in (HUB_R, r_in):
            if max(abs(r - r0) for r in rr) < 0.1:
                roots.append(e)
    if len(roots) < 2 * SPOKES:
        raise ValueError("roots %d solids %d vol %.0f spoke %.0f ok %s: %s" % (
            len(roots), len(body.solids()), body.volume, spoke.volume, spoke.is_valid,
            "; ".join(seen[:12])))
    body = fillet(roots, ROOT_FILLET)

    # Bore with chamfered mouths, and keyway
    rb = p["bore"] / 2
    body = body - ring([
        (0, -1), (rb + 2, -1), (rb, 1), (rb, H - 1), (rb + 2, H + 1), (0, H + 1),
    ])
    body = body - Pos(0, 0, -1) * Box(
        rb + KEY_DEPTH, p["key_w"], H + 2, align=(Align.MIN, Align.CENTER, Align.MIN))

    # Helical teeth: angle = z * tan(helix) / pitch radius
    r_pitch = TEETH * PITCH / (2 * math.pi)
    length = H + 2
    turn = math.degrees(length * math.tan(math.radians(p["helix"])) / r_pitch)
    face = tooth_face(R)
    if turn > 0.01:
        teeth = Solid.extrude_linear_with_rotation(face, (0, 0, 0), (0, 0, length), turn)
    else:
        teeth = extrude(face, amount=length, dir=(0, 0, 1))
    result = body & (Pos(0, 0, -1) * teeth)
    return result.solids().sort_by(SortBy.VOLUME)[-1]
