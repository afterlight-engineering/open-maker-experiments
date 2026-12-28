from build123d import *

PARAMS = {
    "sphere_r": {"value": 20, "min": 15, "max": 35, "step": 0.5, "label": "Sphere radius"},
    "arm_d": {"value": 15, "min": 12, "max": 20, "step": 0.5, "label": "Arm diameter"},
    "arm_len": {"value": 30, "min": 15, "max": 60, "step": 1, "label": "Arm length from sphere"},
    "hole_d": {"value": 8, "min": 3, "max": 9, "step": 0.1, "label": "Hole diameter"},
    "hole_depth": {"value": 10, "min": 4, "max": 15, "step": 0.5, "label": "Hole depth"},
}


def build(p):
    # Arm length counts from the surface of the sphere to the end face.
    reach = p["sphere_r"] + p["arm_len"]
    centre = (0, 0, reach)
    axes = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    down = (Align.CENTER, Align.CENTER, Align.MAX)

    with BuildPart() as node:
        with Locations(centre):
            Sphere(p["sphere_r"])
        for a in axes:
            with Locations(Plane(origin=centre, z_dir=a)):
                Cylinder(p["arm_d"] / 2, reach, align=up)
        for a in axes:
            end = tuple(c + d * reach for c, d in zip(centre, a))
            with Locations(Plane(origin=end, z_dir=a)):
                Cylinder(p["hole_d"] / 2, p["hole_depth"], align=down, mode=Mode.SUBTRACT)
    return node.part
