from build123d import *

PARAMS = {
    "scale": {"value": 100, "min": 40, "max": 180, "step": 1, "label": "Millimetres per unit"},
    "length": {"value": 1.10769, "min": 1.0, "max": 1.4, "step": 0.00001, "label": "Base length (units)"},
    "width": {"value": 0.474725, "min": 0.4, "max": 0.6, "step": 0.000001, "label": "Base width (units)"},
    "height": {"value": 0.18989, "min": 0.17, "max": 0.21, "step": 0.00001, "label": "Base height (units)"},
    "bore": {"value": 0.194358, "min": 0.1, "max": 0.21, "step": 0.000001, "label": "Inner diameter (units)"},
}


def build(p):
    s = p["scale"]
    length = p["length"] * s
    width = p["width"] * s
    height = p["height"] * s
    bore = p["bore"] * s
    dia = length / 2
    arm_top = 0.613244 * s

    # The cylinder's axis runs along the width, level with the top of the base
    with BuildPart() as body:
        Box(length, width, height, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations(Location((0, 0, height), (90, 0, 0))):
            Cylinder(dia / 2, width)
        # Nothing of the cylinder below the foot
        with Locations((0, 0, 0)):
            Box(length * 2, width * 2, dia * 2,
                align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT)
        # Connector: as wide as the cylinder, half its height, level with the arm tip
        with Locations((0, 0, arm_top)):
            Box(dia, width, width / 2, align=(Align.CENTER, Align.CENTER, Align.MAX))
        # Arm, extruded along the width of the base
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (0, 0.316484 * s),
                    (-0.056 * s, 0.483119 * s),
                    (length / 2, arm_top),
                    (length / 2, 0.434708 * s),
                    close=True,
                )
            make_face()
        extrude(amount=width / 2, both=True)
        # Inner cylinder
        with Locations(Location((0, 0, height), (90, 0, 0))):
            Cylinder(bore / 2, width * 2, mode=Mode.SUBTRACT)
        # Inner box, from the bore up through the connector
        with Locations((0, 0, height)):
            Box(bore, bore, arm_top, align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT)

    return {"Bracket": {"shape": body.part, "lies_on": "front"}}
