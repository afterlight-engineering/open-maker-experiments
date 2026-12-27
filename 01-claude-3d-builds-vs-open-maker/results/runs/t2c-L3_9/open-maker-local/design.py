from build123d import *
import math

PARAMS = {
    "height": {"value": 150, "min": 90, "max": 220, "step": 1, "label": "Height"},
    "base_d": {"value": 60, "min": 50, "max": 90, "step": 1, "label": "Base diameter"},
    "top_d": {"value": 80, "min": 60, "max": 110, "step": 1, "label": "Top diameter"},
    "wave": {"value": 5, "min": 0, "max": 7, "step": 0.5, "label": "Wave amplitude"},
    "wall": {"value": 2.4, "min": 1.2, "max": 3, "step": 0.2, "label": "Wall"},
}

PETALS = 6
POINTS = 72      # points round each section, a multiple of the petals
SECTIONS = 9     # odd, so that one lies exactly at half height
FLOOR = 3


def section(p, z, inset):
    """Closed smooth curve at height z: r = mean + a * cos(6 * angle)."""
    t = z / p["height"]
    mean = (p["base_d"] + (p["top_d"] - p["base_d"]) * t) / 2
    # The wave grows from 0 at the base to its full size at half height, and back
    a = p["wave"] * math.sin(math.pi * min(t, 1)) ** 2
    pts = []
    for i in range(POINTS):
        w = 2 * math.pi * i / POINTS
        r = mean + a * math.cos(PETALS * w)
        dr = -a * PETALS * math.sin(PETALS * w)
        c, s = math.cos(w), math.sin(w)
        # outward normal of the curve, so that the wall is even all round
        nx, ny = r * c + dr * s, r * s - dr * c
        n = math.hypot(nx, ny)
        pts.append(Vector(r * c - inset * nx / n, r * s - inset * ny / n, z))
    params = [i / POINTS for i in range(POINTS + 1)]
    return Wire([Edge.make_spline(pts, periodic=True, parameters=params)])


def build(p):
    h = p["height"]
    outer = Solid.make_loft(
        [section(p, h * i / (SECTIONS - 1), 0) for i in range(SECTIONS)]
    )
    zs = [FLOOR + (h - FLOOR) * i / (SECTIONS - 1) for i in range(SECTIONS)]
    zs.append(h + 2)
    inner = Solid.make_loft([section(p, z, p["wall"]) for z in zs])

    with BuildPart() as vase:
        add(outer)
        add(inner, mode=Mode.SUBTRACT)
        # Soft inner lip; the outside keeps its exact diameter
        rim = vase.faces().sort_by(Axis.Z)[-1]
        fillet(rim.inner_wires()[0].edges(), p["wall"] * 0.4)
    return vase.part
