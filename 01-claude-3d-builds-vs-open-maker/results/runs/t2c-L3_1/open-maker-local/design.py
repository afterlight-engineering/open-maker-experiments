from build123d import *
import math

PARAMS = {
    "focal": {"value": 50, "min": 25, "max": 80, "step": 1, "label": "Focal length"},
    "depth": {"value": 100, "min": 30, "max": 100, "step": 1, "label": "Depth"},
    "wall": {"value": 2.4, "min": 1.6, "max": 5, "step": 0.2, "label": "Wall at the rim"},
}

# Vertex of the mirror face; the axis runs along +X
VX, VY, VZ = 100, 75, 0


def build(p):
    f, d, w = p["focal"], p["depth"], p["wall"]
    # Mirror face: r^2 = 4 f (x - VX)
    r_in = math.sqrt(4 * f * d)
    # Back: the same parabola, moved back so the rim is w thick
    s = w * math.sqrt(1 + (r_in / (2 * f)) ** 2)
    xb = VX - s
    xe = VX + d
    r_out = math.sqrt(4 * f * (d + s))
    # Below the 45 degree point the back becomes a cone with a flat foot
    r1 = min(2 * f, r_out)
    x1 = xb + r1 ** 2 / (4 * f)
    r_foot = r1 - (x1 - xb)

    with BuildPart() as body:
        with BuildSketch(Plane.XY):
            with BuildLine():
                # A quadratic Bezier is an exact parabola
                Bezier((VX, 0), (VX, r_in / 2), (xe, r_in))
                Line((xe, r_in), (xe, r_out))
                if r_out - r1 > 0.01:
                    Bezier((xe, r_out),
                           (xb + r1 * r_out / (4 * f), (r1 + r_out) / 2),
                           (x1, r1))
                    Line((x1, r1), (xb, r_foot))
                else:
                    Line((xe, r_out), (xb, r_foot))
                Line((xb, r_foot), (xb, 0))
                Line((xb, 0), (VX, 0))
            make_face()
        revolve(axis=Axis.X)

    return {
        "Reflector": {"shape": Pos(0, VY, VZ) * body.part, "lies_on": "left"},
    }
