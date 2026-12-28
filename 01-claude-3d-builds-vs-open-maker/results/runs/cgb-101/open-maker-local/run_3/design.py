from build123d import *
import math

PARAMS = {
    "height": {"value": 45, "min": 42, "max": 60, "step": 1, "label": "Total height"},
    "bore": {"value": 40, "min": 30, "max": 44, "step": 0.1, "label": "Large bore"},
    "small_bore": {"value": 28, "min": 16, "max": 32, "step": 0.1, "label": "Small bore"},
    "bolt": {"value": 12, "min": 8, "max": 14, "step": 0.1, "label": "Corner holes"},
    "tap": {"value": 10.2, "min": 8, "max": 11.8, "step": 0.1, "label": "M12 core holes"},
    "tap_depth": {"value": 15, "min": 8, "max": 17, "step": 0.5, "label": "M12 hole depth"},
}

CX = -40            # middle of the housing, seen from the large bore
SX, SY = -60, 15    # small bore
POSTS = [(-97, 60), (17, 60), (-97, -60), (17, -60)]
POST_R = 14
PLATE = 30
CEILING = 24
LOW = (Align.CENTER, Align.CENTER, Align.MIN)


def outline(radius, half, corner):
    s = Pos(CX, 0) * Circle(radius) & Pos(CX, 0) * Rectangle(3 * radius, 2 * half)
    vs = [v for v in s.vertices() if abs(abs(v.Y) - half) < 0.01]
    return fillet(vs, corner)


def cyl(x, y, z, r, h):
    return Pos(x, y, z) * Cylinder(r, h, align=LOW)


def flared(x, y, r, z0, f):
    # a round post that widens with radius f into the ceiling
    z1 = CEILING
    m = math.sqrt(0.5)
    with BuildPart() as b:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline((r, z1 - f), (r, z0), (0, z0), (0, z1 + 1), (r + f, z1 + 1), (r + f, z1))
                ThreePointArc((r + f, z1), (r + f - f * m, z1 - f + f * m), (r, z1 - f))
            make_face()
        revolve(axis=Axis.Z)
    return Pos(x, y, 0) * b.part


def build(p):
    top = p["height"]

    # Housing with the R10 round
    body = extrude(outline(100, 60, 18), PLATE)
    body = fillet(body.faces().sort_by(Axis.Z)[-1].edges(), 10)

    # Raised double boss, R10 in the necks, R3 at the foot
    s = Circle(41) + Pos(SX, SY) * Circle(30)
    necks = [v for v in s.vertices()
             if abs(math.hypot(v.X, v.Y) - 41) < 0.01
             and abs(math.hypot(v.X - SX, v.Y - SY) - 30) < 0.01]
    s = fillet(necks, 10)
    body = body + Pos(0, 0, PLATE - 2) * extrude(s, top - PLATE + 2)
    foot = [e for e in body.edges()
            if abs((e @ 0).Z - PLATE) < 0.01 and abs((e @ 0.5).Z - PLATE) < 0.01
            and abs((e @ 1).Z - PLATE) < 0.01
            and (math.hypot((e @ 0.5).X, (e @ 0.5).Y) < 41.5
                 or math.hypot((e @ 0.5).X - SX, (e @ 0.5).Y - SY) < 30.5
                 or (abs((e @ 0.5).Y) < 45 and -60 < (e @ 0.5).X < 0))]
    body = fillet(foot, 3)

    # Corner posts, R2 on top, R2.5 where they meet the housing
    for x, y in POSTS:
        post = Cylinder(POST_R, 35, align=LOW)
        post = fillet(post.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1], 2)
        body = body + Pos(x, y, 0) * Rot(0, 0, 90 if y > 0 else -90) * post
    seam = []
    for e in body.edges():
        for x, y in POSTS:
            pts = [e @ 0, e @ 0.5, e @ 1]
            on = all(abs(math.hypot(q.X - x, q.Y - y) - POST_R) < 0.02 for q in pts)
            m = pts[1]
            if on and 0.01 < m.Z < PLATE + 0.01 and abs(m.Y) < 73:
                seam.append(e)
    body = fillet(seam, 2.5)

    # Cavity with R4 at the ceiling, around posts and bore collars
    cavity = extrude(outline(94, 54, 12), CEILING)
    cavity = fillet(cavity.faces().sort_by(Axis.Z)[-1].edges(), 4)
    for x, y in POSTS:
        cavity = cavity - flared(x, y, POST_R, -1, 4)
    cavity = cavity - flared(0, 0, 25, 19, 4)
    cavity = cavity - flared(SX, SY, 19, 19, 4)
    body = body - cavity

    # Bores
    body = body - cyl(0, 0, -1, p["bore"] / 2, top + 2)
    body = body - cyl(SX, SY, -1, p["small_bore"] / 2, top + 2)
    body = body - cyl(SX, SY, top - 5, 17.5, 6)

    # Corner holes with 1.5 x 45 degrees at both ends
    r = p["bolt"] / 2
    for x, y in POSTS:
        body = body - cyl(x, y, -1, r, 40)
        body = body - Pos(x, y, 0) * Cone(r + 1.5, r, 1.5, align=LOW)
        body = body - Pos(x, y, 33.5) * Cone(r, r + 1.5, 1.5, align=LOW)

    # Six M12 core holes on a 61 mm circle, countersunk to 12 mm
    t = p["tap"] / 2
    for i in range(6):
        a = math.radians(30 + 60 * i)
        x, y = 30.5 * math.cos(a), 30.5 * math.sin(a)
        body = body - cyl(x, y, top - p["tap_depth"], t, p["tap_depth"] + 1)
        body = body - Pos(x, y, top - (6 - t)) * Cone(t, 6, 6 - t, align=LOW)
    return body
