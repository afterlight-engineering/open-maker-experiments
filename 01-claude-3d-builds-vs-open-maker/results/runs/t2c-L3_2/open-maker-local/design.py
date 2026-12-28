from build123d import *
import math

PARAMS = {
    "width": {"value": 50, "min": 20, "max": 120, "step": 1, "label": "Width"},
    "base": {"value": 3, "min": 2, "max": 8, "step": 0.5, "label": "Base thickness"},
    "amplitude": {"value": 5, "min": 3, "max": 6, "step": 0.5, "label": "Wave amplitude"},
    "wavelength": {"value": 20, "min": 16, "max": 30, "step": 1, "label": "Wavelength"},
    "wall": {"value": 1, "min": 0.8, "max": 1.6, "step": 0.1, "label": "Fin thickness"},
    "waves": {"value": 5, "min": 2, "max": 7, "step": 1, "label": "Number of waves"},
}


def build(p):
    width, base, amp = p["width"], p["base"], p["amplitude"]
    wave, wall = p["wavelength"], p["wall"]
    waves = int(round(p["waves"]))
    length = waves * wave
    k = 2 * math.pi / wave

    # The centreline is amp * sin(kx) + amp above the base. Both faces lie
    # half a wall from it, at right angles, so the sheet is equally thick.
    # It runs a little past both ends and is then cut flush.
    per_wave = 24
    extra = 3
    upper, lower = [], []
    for i in range(-extra, waves * per_wave + extra + 1):
        x = i * wave / per_wave
        z = base + amp * math.sin(k * x) + amp
        slope = amp * k * math.cos(k * x)
        n = math.hypot(1, slope)
        dx, dz = -slope / n * wall / 2, wall / 2 / n
        upper.append((x - length / 2 + dx, z + dz))
        lower.append((x - length / 2 - dx, z - dz))

    with BuildPart() as fin:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Spline(*upper)
                Line(upper[-1], lower[-1])
                Spline(*lower[::-1])
                Line(lower[0], upper[0])
            make_face()
        extrude(amount=width / 2, both=True)
        Box(length, width, base + 2 * amp + wall + 5,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.INTERSECT)

    with BuildPart() as sink:
        Box(length, width, base, align=(Align.CENTER, Align.CENTER, Align.MIN))
        add(fin.part)

    return {"Heat sink": {"shape": sink.part, "lies_on": "front"}}
