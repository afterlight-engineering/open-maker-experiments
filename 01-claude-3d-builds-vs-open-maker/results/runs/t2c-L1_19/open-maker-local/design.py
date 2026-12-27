from build123d import *

PARAMS = {
    "outer_od": {"value": 80, "min": 72, "max": 160, "step": 1, "label": "Outer ring, outer diameter"},
    "outer_id": {"value": 60, "min": 50, "max": 68, "step": 1, "label": "Outer ring, inner diameter"},
    "inner_od": {"value": 40, "min": 30, "max": 48, "step": 1, "label": "Inner ring, outer diameter"},
    "inner_id": {"value": 20, "min": 5, "max": 26, "step": 1, "label": "Inner ring, inner diameter"},
    "height": {"value": 20, "min": 3, "max": 100, "step": 1, "label": "Height"},
}


def tube(od, bore, h):
    with BuildPart() as t:
        with BuildSketch():
            Circle(od / 2)
            Circle(bore / 2, mode=Mode.SUBTRACT)
        extrude(amount=h)
    return t.part.solids()[0]


def build(p):
    outer = tube(p["outer_od"], p["outer_id"], p["height"])
    inner = tube(p["inner_od"], p["inner_id"], p["height"])
    return Compound([outer, inner])
