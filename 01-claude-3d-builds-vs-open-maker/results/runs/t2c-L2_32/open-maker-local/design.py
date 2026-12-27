from build123d import *
import math

PARAMS = {
    "petal_d": {"value": 20, "min": 16, "max": 40, "step": 0.5, "label": "Cylinder diameter"},
    "circle_d": {"value": 20, "min": 10, "max": 30, "step": 0.5, "label": "Array circle diameter"},
    "height": {"value": 40, "min": 10, "max": 150, "step": 1, "label": "Height"},
    "edge": {"value": 0.6, "min": 0, "max": 1.6, "step": 0.2, "label": "Edge chamfer"},
}

COUNT = 6


def polar(radius, degrees):
    a = math.radians(degrees)
    return (radius * math.cos(a), radius * math.sin(a))


def build(p):
    r = p["petal_d"] / 2
    ring = p["circle_d"] / 2
    half = 180 / COUNT
    # The outer edge of the six merged circles: each arc runs from one
    # notch, where two neighbours cross, over the tip to the next notch.
    h = math.radians(half)
    notch = ring * math.cos(h) + math.sqrt(r * r - (ring * math.sin(h)) ** 2)
    tip = ring + r

    with BuildPart() as column:
        with BuildSketch():
            with BuildLine():
                for i in range(COUNT):
                    a = i * 360 / COUNT
                    ThreePointArc(polar(notch, a - half), polar(tip, a), polar(notch, a + half))
            make_face()
        extrude(amount=p["height"])
        if p["edge"] > 0:
            ends = column.edges().group_by(Axis.Z)
            chamfer(ends[0] + ends[-1], p["edge"])
    return column.part
