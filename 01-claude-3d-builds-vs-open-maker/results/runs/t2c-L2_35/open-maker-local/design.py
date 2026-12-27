from build123d import *

PARAMS = {
    "edge": {"value": 60, "min": 50, "max": 100, "step": 1, "label": "Cube edge"},
    "d_x": {"value": 20, "min": 8, "max": 30, "step": 0.5, "label": "Hole along X, diameter"},
    "d_y": {"value": 20, "min": 8, "max": 30, "step": 0.5, "label": "Hole along Y, diameter"},
    "apart": {"value": 10, "min": 0, "max": 16, "step": 0.5, "label": "Height between hole axes"},
    "bevel": {"value": 0.8, "min": 0, "max": 1.4, "step": 0.2, "label": "Edge bevel"},
}


def build(p):
    a = p["edge"]
    mid = a / 2  # the cube's centre, z = 0 in the description
    with BuildPart() as cube:
        Box(a, a, a, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if p["bevel"] > 0:
            chamfer(cube.edges(), p["bevel"])
        # Upper hole, along X
        with Locations((0, 0, mid + p["apart"] / 2)):
            Cylinder(p["d_x"] / 2, a + 10, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
        # Lower hole, along Y
        with Locations((0, 0, mid - p["apart"] / 2)):
            Cylinder(p["d_y"] / 2, a + 10, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
    return cube.part
