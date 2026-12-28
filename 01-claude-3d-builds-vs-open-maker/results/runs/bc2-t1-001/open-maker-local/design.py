from build123d import *
import math

PARAMS = {
    "bore": {"value": 30, "min": 24, "max": 32, "step": 0.5, "label": "Main bore"},
    "port": {"value": 12, "min": 8, "max": 14, "step": 0.5, "label": "Side port bores"},
    "foot_hole": {"value": 8, "min": 5, "max": 9, "step": 0.2, "label": "Foot holes"},
    "flange_hole": {"value": 8, "min": 5, "max": 9, "step": 0.2, "label": "Flange holes"},
    "tap_hole": {"value": 5, "min": 4.5, "max": 6.6, "step": 0.1, "label": "M6 tapping holes"},
}

Q = math.sqrt(0.5)
R_OUT = 20.0
R_BEND = 35.0                       # R15 inside, R55 outside
Z_BEND = 40.0                       # 10 foot + 3 fillet + 27 straight
Z_AX = Z_BEND + R_BEND * math.tan(math.radians(22.5))
AX_BACK = R_BEND * math.tan(math.radians(22.5)) + 18.5685 + 3
AX_FACE = AX_BACK + 10
Z_J = 50.61                         # height where the 30 degree axis meets the pipe axis
S_BACK = 25.62                      # back of the oval plate along that axis
S_FACE = S_BACK + 6
JX, JZ = math.cos(math.radians(30)), 0.5


def cyl(origin, direction, r, length):
    return extrude(Plane(origin=origin, z_dir=direction) * Circle(r), amount=length)


def elbow(r):
    ring = Plane.XY.offset(Z_BEND) * Circle(r)
    return revolve(ring, Axis((-R_BEND, 0, Z_BEND), (0, -1, 0)), 45)


def on_cylinder(edge, origin, d, r):
    for t in (0.15, 0.5, 0.85):
        q = edge.position_at(t) - Vector(*origin)
        s = q.dot(Vector(*d))
        if abs((q - Vector(*d) * s).length - r) > 0.02:
            return False
    return True


def with_neck(tube, jo, n):
    """A tube with the neck of the oval port on it, rounded R3 all around."""
    t = tube + cyl(jo, n, 10, S_BACK + 1)
    ring = [e for e in t.edges() if on_cylinder(e, jo, n, 10)
            and 5 < (e.center() - Vector(*jo)).dot(Vector(*n)) < S_BACK - 0.5
            and e.geom_type != GeomType.LINE]
    return t.fillet(3, ring)


def oval_face(h, big, small):
    c = (big - small) / h
    sn = math.sqrt(1 - c * c)
    a1, a2 = (big * c, big * sn), (h + small * c, small * sn)
    b1, b2 = (h + small * c, -small * sn), (big * c, -big * sn)
    c1, c2 = (-big * c, -big * sn), (-h - small * c, -small * sn)
    d1, d2 = (-h - small * c, small * sn), (-big * c, big * sn)
    with BuildSketch() as s:
        with BuildLine():
            Line(a1, a2)
            ThreePointArc(a2, (h + small, 0), b1)
            Line(b1, b2)
            ThreePointArc(b2, (0, -big), c1)
            Line(c1, c2)
            ThreePointArc(c2, (-h - small, 0), d1)
            Line(d1, d2)
            ThreePointArc(d2, (0, big), a1)
        make_face()
    return s.sketch


def build(p):
    a = (-Q, 0, Q)
    n = (JX, 0, JZ)
    top = (0, 0, Z_AX)
    jo = (0, 0, Z_J)

    # foot
    foot = extrude(RectangleRounded(60, 60, 10), amount=10)
    foot = foot.fillet(3, foot.edges().group_by(Axis.Z)[-1])

    # pipe and branch, each with its half of the neck, meeting at a mitre;
    # the R15 bend on the inside
    mitre = Plane(origin=top, z_dir=(-math.sin(math.radians(22.5)), 0, math.cos(math.radians(22.5))))
    pipe = split(with_neck(cyl((0, 0, 0), (0, 0, 1), R_OUT, 110), jo, n),
                 bisect_by=mitre, keep=Keep.BOTTOM)
    low = (50 * Q, 0, Z_AX - 50 * Q)
    branch = split(with_neck(cyl(low, a, R_OUT, 50 + AX_BACK + 5), jo, n),
                   bisect_by=mitre, keep=Keep.TOP)
    body = foot + pipe + branch + elbow(R_OUT)
    root = [e for e in body.edges() if abs(e.center().Z - 10) < 0.01
            and on_cylinder(e, (0, 0, 0), (0, 0, 1), R_OUT)]
    body = body.fillet(3, root)

    # three-lobed flange
    face = Plane(origin=(-Q * AX_FACE, 0, Z_AX + Q * AX_FACE), x_dir=(Q, 0, Q), z_dir=a)
    spots = [(28 * math.cos(math.radians(k)), 28 * math.sin(math.radians(k))) for k in (0, 120, 240)]
    outline = Circle(28)
    for x, y in spots:
        outline = outline + Pos(x, y) * Circle(10)
    flange = extrude(face * outline, amount=-10)
    back = flange.faces().sort_by(Axis((0, 0, 0), a))[0]
    flange = flange.fillet(3, back.edges())
    body = body + flange
    rim = [e for e in body.edges() if on_cylinder(e, top, a, R_OUT)
           and abs((e.center() - Vector(*top)).dot(Vector(*a)) - AX_BACK) < 0.05]
    body = body.fillet(3, rim)

    # oval plate with two raised pads
    jp = Plane(origin=(JX * S_BACK, 0, Z_J + JZ * S_BACK), x_dir=(0, 1, 0), z_dir=n)
    h = 31.41 / 2
    plate = extrude(jp * oval_face(h, 12, 6.5), amount=6)
    for y in (h, -h):
        plate = plate + extrude(jp.offset(5) * (Pos(y, 0) * Circle(6.49)), amount=1.5)
    body = body + plate

    # front port, 2 mm in front of the foot
    boss = cyl((0, -32, 20), (0, 1, 0), 10, 22)
    boss = boss + Pos(0, -21, 15) * Box(20, 22, 10)
    boss = boss + Pos(0, -22.5, 5) * Box(20, 15, 10)
    body = body + boss
    arc = [e for e in body.edges() if on_cylinder(e, (0, 0, 20), (0, 1, 0), 10)
           and e.center().Z > 20.5 and -25 < e.center().Y < -10
           and e.geom_type != GeomType.LINE]
    body = body.fillet(2.9, arc)

    # bores
    r = p["bore"] / 2
    d = R_BEND * math.tan(math.radians(22.5))
    body = body - cyl((0, 0, -1), (0, 0, 1), r, Z_BEND + 1) - elbow(r)
    body = body - cyl((-Q * d, 0, Z_AX + Q * d), a, r, AX_FACE - d + 1)
    body = body - cyl(jo, n, p["port"] / 2, S_FACE + 2)
    body = body - cyl((0, -33, 20), (0, 1, 0), p["port"] / 2, 33)

    # screw holes
    for x in (-20, 20):
        for y in (-20, 20):
            body = body - cyl((x, y, -1), (0, 0, 1), p["foot_hole"] / 2, 15)
    for x, y in spots:
        body = body - extrude(face * (Pos(x, y) * Circle(p["flange_hole"] / 2)), amount=12, both=True)
    for y in (h, -h):
        body = body - extrude(jp.offset(-2) * (Pos(y, 0) * Circle(p["tap_hole"] / 2)), amount=12)
    return body
