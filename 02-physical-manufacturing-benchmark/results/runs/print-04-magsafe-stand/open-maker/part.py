from build123d import *
import math

PARAMS = {
    "charger_d": {"value": 56, "min": 54, "max": 58, "step": 0.1, "label": "Charger diameter"},
    "pocket": {"value": 4, "min": 3, "max": 5.4, "step": 0.1, "label": "Charger pocket depth"},
    "grip": {"value": 0.12, "min": 0, "max": 0.3, "step": 0.02, "label": "Charger grip"},
    "tilt": {"value": 15, "min": 10, "max": 25, "step": 1, "label": "Lean in degrees"},
    "gap": {"value": 12, "min": 6, "max": 30, "step": 1, "label": "Gap under phone"},
    "base_d": {"value": 96, "min": 90, "max": 120, "step": 1, "label": "Base diameter"},
}

HALF_PHONE = 74.8   # iPhone 17 is 149.6 mm tall
BASE_H = 16         # base thickness
LEDGE = 4           # height of the slot floor at its back edge
AIR = 0.2           # joint air per side
BACK = 2            # wall behind the cable tunnel
TUN_W, TUN_H = 14, 8.4   # lets a USB-C plug through
CABLE = 5           # cable groove


def side(points, width):
    # points are (y, z), extruded evenly to both sides in x
    return extrude(Plane.YZ * Polygon(*points, align=None), amount=width / 2, both=True)


def build(p):
    a = math.radians(p["tilt"])
    w = p["charger_d"] + 10
    t = p["pocket"] + 9
    floor = t - p["pocket"]
    rp = p["charger_d"] / 2 + 0.2

    # ---- upright, drawn straight: back at y = 0, front at y = -t
    sunk = (BASE_H - LEDGE - t * math.sin(a)) / math.cos(a)
    cz = sunk + p["gap"] + HALF_PHONE
    outline = Pos(0, cz / 2) * Rectangle(w, cz) + Pos(0, cz) * Circle(w / 2)
    slab = extrude(Plane.XZ * outline, amount=t)
    front = [e for e in slab.edges() if abs(e.center().Y + t) < 0.01 and e.center().Z > 1]
    slab = fillet(front, 2)
    rear = [e for e in slab.edges() if abs(e.center().Y) < 0.01 and e.center().Z > 1]
    slab = chamfer(rear, 0.8)

    def disc(r, y_from, y_to, x, z):
        return extrude(Plane((x, y_from, z), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * Circle(r),
                       amount=y_from - y_to)

    # charger pocket with a lead-in and ribs that grip the rim
    slab -= disc(rp, -floor, -t - 1, 0, cz)
    lead = Plane((0, -t + 0.6, cz), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    slab -= loft([lead * Circle(rp), lead.offset(0.7) * Circle(rp + 0.7)])
    for deg in (0, 45, 90, 135, 180, 225, 315):
        r = p["charger_d"] / 2 - p["grip"] + 0.6
        x = r * math.cos(math.radians(deg))
        z = cz + r * math.sin(math.radians(deg))
        slab += disc(0.6, -floor + 0.2, -t + 0.8, x, z)

    # cable tunnel, its roof bevelled so that it bridges well
    rim = cz - rp
    c = 2.5
    top = -(BACK + TUN_H)
    section = Polygon((-TUN_W / 2, -BACK), (TUN_W / 2, -BACK), (TUN_W / 2, top + c),
                      (TUN_W / 2 - c, top), (-TUN_W / 2 + c, top), (-TUN_W / 2, top + c), align=None)
    slab -= extrude(Pos(0, 0, -1) * section, amount=rim + 3, dir=(0, 0, 1))
    # trough under the charger, so that the plug can be led in
    slab -= side([(-BACK, rim - 0.5), (-floor - 0.5, rim - 0.5 + 0.9), (-floor - 0.5, rim + 22),
                  (-floor, rim + 22), (-BACK, rim + 12)], TUN_W)
    # notch for the stiff start of the cable
    slab -= Pos(0, -(floor + t + 1) / 2 + 0.5, rim - 3.5) * Box(6.5, t + 1 - floor + 1, 11)
    slab -= disc(3.25, -floor + 1, -t - 1, 0, rim - 9)
    # push-out hole
    slab -= disc(7, 1, -floor - 0.5, 0, cz + 10)
    # way out for the cable at the lower back
    slab -= Pos(0, -BACK / 2, 3.5) * Box(CABLE + 1, BACK + 2, 9)

    # ---- base
    rb = p["base_d"] / 2
    half = w / 2 + 4
    y0 = -math.sqrt(rb * rb - half * half) + 12.5
    place = Pos(0, y0, LEDGE) * Rot(-p["tilt"], 0, 0)

    base = extrude(Circle(rb), amount=BASE_H)
    base = fillet(base.edges().sort_by(Axis.Z)[-1], 3)
    base = chamfer(base.edges().sort_by(Axis.Z)[0], 0.8)
    slot = Pos(0, -t / 2, 20) * Box(w + 2 * AIR, t + 2 * AIR, 40)
    slot = fillet([e for e in slot.edges().filter_by(Axis.Z) if e.center().Y < -t / 2], 2)
    base -= place * slot
    # the plug goes straight down through the base
    base -= place * (Pos(0, -(BACK + TUN_H / 2), 0) * Box(TUN_W + 1, TUN_H + 1, 24))
    # groove below, out at the back, with a 45 degree roof
    h = CABLE / 2
    gable = Plane((0, y0 - 5, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * Polygon(
        (-h, -1), (h, -1), (h, 3.2), (0.4, 5.3), (-0.4, 5.3), (-h, 3.2), align=None)
    base -= extrude(gable, amount=rb + 7 - y0, dir=(0, 1, 0))
    # slope that spares the cable a sharp bend
    base -= side([(y0 - 4, 1), (y0 - 4, 12), (y0 + 1.6, 12), (y0 + 10.6, 3), (y0 + 10.6, 1)], CABLE)

    return {
        "Base": base,
        "Upright": {
            "shape": Pos(0, y0, LEDGE) * slab,
            "lies_on": "back",
            "on": "Base",
            "bends": {"round": [(1, y0, LEDGE), (0, y0, LEDGE)],
                      "from": 0, "to": p["tilt"], "at": p["tilt"], "label": "Preview only"},
        },
    }
