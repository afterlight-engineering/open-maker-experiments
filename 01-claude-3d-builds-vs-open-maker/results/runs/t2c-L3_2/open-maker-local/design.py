from build123d import *
import math

PARAMS = {
    "length": {"value": 100, "min": 80, "max": 200, "step": 1, "label": "Length"},
    "width": {"value": 50, "min": 20, "max": 100, "step": 1, "label": "Width"},
    "base": {"value": 3, "min": 2, "max": 8, "step": 0.5, "label": "Base thickness"},
    "amplitude": {"value": 5, "min": 3, "max": 6, "step": 0.5, "label": "Wave amplitude"},
    "waves": {"value": 5, "min": 3, "max": 6, "step": 1, "label": "Number of waves"},
    "fin": {"value": 1, "min": 0.8, "max": 1.4, "step": 0.1, "label": "Fin thickness"},
}


def build(p):
    length, width, base = p["length"], p["width"], p["base"]
    amp, t = p["amplitude"], p["fin"]
    waves = int(round(p["waves"]))
    wave = length / waves
    k = 2 * math.pi / wave

    # Points at half the fin thickness to each side of the sine centreline.
    # The curve runs a little past both ends and is then cut flush.
    per_wave = 24
    extra = 3
    upper, lower = [], []
    for i in range(-extra, waves * per_wave + extra + 1):
        x = i * wave / per_wave
        z = base + amp + amp * math.sin(k * x)
        slope = amp * k * math.cos(k * x)
        n = math.sqrt(1 + slope * slope)
        dx, dz = -slope / n * t / 2, 1 / n * t / 2
        upper.append((x - length / 2 + dx, z + dz))
        lower.append((x - length / 2 - dx, z - dz))

    with BuildPart() as sheet:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Spline(*upper)
                Line(upper[-1], lower[-1])
                Spline(*lower)
                Line(lower[0], upper[0])
            make_face()
        extrude(amount=width / 2, both=True)
        Box(length, width, base + 2 * amp + 10,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.INTERSECT)

    with BuildPart() as sink:
        Box(length, width, base, align=(Align.CENTER, Align.CENTER, Align.MIN))
        add(sheet.part)

    return {"Heat sink": {"shape": sink.part, "lies_on": "front"}}
