from build123d import *

PARAMS = {
    "petal_d": {"value": 20, "min": 16, "max": 30, "step": 0.5, "label": "Cylinder diameter"},
    "circle_d": {"value": 20, "min": 10, "max": 28, "step": 0.5, "label": "Array circle diameter"},
    "height": {"value": 60, "min": 10, "max": 150, "step": 1, "label": "Height"},
    "edge": {"value": 0.6, "min": 0.2, "max": 1.5, "step": 0.1, "label": "Edge chamfer"},
}

def build(p):
    ring = p["circle_d"] / 2
    with BuildPart() as column:
        with BuildSketch():
            # Lies wholly inside the petals: closes the point where all six meet
            Circle(ring * 0.9)
            with PolarLocations(ring, 6):
                Circle(p["petal_d"] / 2)
        extrude(amount=p["height"])
        ends = column.faces().sort_by(Axis.Z)
        chamfer(ends[0].edges() + ends[-1].edges(), p["edge"])
    return column.part
