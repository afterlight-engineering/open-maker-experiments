from build123d import *

PARAMS = {
    "width": {"value": 60.0, "min": 30.0, "max": 120.0, "step": 1.0, "label": "Enclosure width (mm)"},
    "length": {"value": 90.0, "min": 50.0, "max": 160.0, "step": 1.0, "label": "Enclosure length (mm)"},
    "height": {"value": 30.0, "min": 18.0, "max": 80.0, "step": 1.0, "label": "Enclosure height (mm)"},
    "wall": {"value": 2.5, "min": 1.5, "max": 5.0, "step": 0.5, "label": "Wall thickness (mm)"},
    "mount_spacing_x": {"value": 40.0, "min": 20.0, "max": 100.0, "step": 1.0, "label": "PCB mount spacing X (mm)"},
    "mount_spacing_y": {"value": 70.0, "min": 30.0, "max": 130.0, "step": 1.0, "label": "PCB mount spacing Y (mm)"},
    "standoff_height": {"value": 5.0, "min": 2.0, "max": 15.0, "step": 0.5, "label": "Standoff height (mm)"},
    "port_width": {"value": 12.0, "min": 6.0, "max": 24.0, "step": 0.5, "label": "USB-C port width (mm)"},
    "port_height": {"value": 6.0, "min": 3.0, "max": 12.0, "step": 0.5, "label": "USB-C port height (mm)"},
    "lid_gap": {"value": 0.3, "min": 0.1, "max": 1.0, "step": 0.05, "label": "Lid clearance gap (mm)"},
}

def build(p):
    w, l, h, t = p["width"], p["length"], p["height"], p["wall"]
    mx, my, sh = p["mount_spacing_x"], p["mount_spacing_y"], p["standoff_height"]
    pw, ph, gap = p["port_width"], p["port_height"], p["lid_gap"]
    lid_t = t
    body_h = h - lid_t

    # Outer shell minus inner cavity
    outer = Pos(0, 0, body_h / 2) * Box(w, l, body_h)
    inner = Pos(0, 0, t + (body_h - t) / 2) * Box(w - 2 * t, l - 2 * t, body_h - t + 1.0)
    body = outer - inner

    # Four M3 PCB standoff bosses (OD 6 mm, 3.2 mm bore)
    for sx in (-mx / 2, mx / 2):
        for sy in (-my / 2, my / 2):
            boss = Pos(sx, sy, t + sh / 2) * Cylinder(3.0, sh)
            bore = Pos(sx, sy, t + sh / 2) * Cylinder(1.6, sh + 0.5)
            body = body + boss - bore

    # USB-C cutout centered on front short wall (Y = -l/2), 8 mm above inner floor
    port_z = t + 8.0 + ph / 2
    cutout = Pos(0, -l / 2, port_z) * Box(pw, t * 3, ph)
    body = body - cutout

    # Removable lid with recessed lip and clearance gap
    lip_h = 3.0
    lip_w = w - 2 * t - 2 * gap
    lip_l = l - 2 * t - 2 * gap
    lid_top = Pos(0, 0, body_h + lid_t / 2) * Box(w, l, lid_t)
    lip_outer = Pos(0, 0, body_h - lip_h / 2) * Box(lip_w, lip_l, lip_h)
    lip_inner = Pos(0, 0, body_h - lip_h / 2) * Box(lip_w - 2 * t, lip_l - 2 * t, lip_h + 1.0)
    lid = lid_top + (lip_outer - lip_inner)

    return {
        "Body": {"shape": body, "lies_on": "bottom"},
        "Lid": {"shape": lid, "lies_on": "top"},
    }
