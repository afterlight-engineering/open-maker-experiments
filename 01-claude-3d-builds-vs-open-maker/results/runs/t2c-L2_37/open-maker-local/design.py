from build123d import *

PARAMS = {
    "sphere_r": {"value": 20, "min": 14, "max": 35, "step": 0.5, "label": "Sphere radius"},
    "arm_d": {"value": 15, "min": 13, "max": 24, "step": 0.5, "label": "Arm diameter"},
    "arm_l": {"value": 30, "min": 15, "max": 60, "step": 1, "label": "Arm length from sphere"},
    "hole_d": {"value": 8, "min": 3, "max": 10, "step": 0.1, "label": "Hole diameter"},
    "hole_depth": {"value": 10, "min": 4, "max": 20, "step": 0.5, "label": "Hole depth"},
}


def build(p):
    # From the centre of the sphere to the end of each arm
    reach = p["sphere_r"] + p["arm_l"]
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    down = (Align.CENTER, Align.CENTER, Align.MAX)
    directions = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

    with BuildPart() as node:
        Sphere(p["sphere_r"])
        for d in directions:
            with Locations(Plane(origin=(0, 0, 0), z_dir=d)):
                Cylinder(p["arm_d"] / 2, reach, align=up)
        for d in directions:
            end = (d[0] * reach, d[1] * reach, d[2] * reach)
            with Locations(Plane(origin=end, z_dir=d)):
                Cylinder(p["hole_d"] / 2, p["hole_depth"], align=down, mode=Mode.SUBTRACT)

    return Pos(0, 0, reach) * node.part
