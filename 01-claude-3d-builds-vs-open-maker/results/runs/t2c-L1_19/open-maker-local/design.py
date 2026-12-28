from build123d import *

PARAMS = {
    "outer_od": {"value": 80, "min": 70, "max": 160, "step": 1, "label": "Outer ring, outside diameter"},
    "outer_id": {"value": 60, "min": 48, "max": 66, "step": 1, "label": "Outer ring, inside diameter"},
    "inner_od": {"value": 40, "min": 30, "max": 46, "step": 1, "label": "Inner ring, outside diameter"},
    "inner_id": {"value": 20, "min": 5, "max": 26, "step": 1, "label": "Inner ring, inside diameter"},
    "height": {"value": 20, "min": 3, "max": 100, "step": 1, "label": "Height"},
}

def tube(od, bore, h):
    with BuildPart() as t:
        with BuildSketch():
            Circle(od / 2)
            Circle(bore / 2, mode=Mode.SUBTRACT)
        extrude(amount=h)
    return t.part

def build(p):
    return {
        "Outer ring": tube(p["outer_od"], p["outer_id"], p["height"]),
        "Inner ring": tube(p["inner_od"], p["inner_id"], p["height"]),
    }
