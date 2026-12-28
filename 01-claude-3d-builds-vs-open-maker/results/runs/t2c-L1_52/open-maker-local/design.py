from build123d import *

PARAMS = {
    "length": {"value": 120, "min": 100, "max": 200, "step": 1, "label": "Length"},
    "width": {"value": 50, "min": 40, "max": 100, "step": 1, "label": "Width"},
    "thickness": {"value": 6, "min": 2, "max": 20, "step": 0.5, "label": "Thickness"},
    "slot_length": {"value": 80, "min": 35, "max": 90, "step": 1, "label": "Slot length"},
    "slot_width": {"value": 18, "min": 4, "max": 30, "step": 0.5, "label": "Slot width"},
    "corner": {"value": 4, "min": 1, "max": 15, "step": 0.5, "label": "Corner radius"},
}

def build(p):
    with BuildPart() as plate:
        with BuildSketch(Plane.XY):
            RectangleRounded(p["length"], p["width"], p["corner"])
            SlotOverall(p["slot_length"], p["slot_width"], mode=Mode.SUBTRACT)
        extrude(amount=p["thickness"])
    return plate.part
