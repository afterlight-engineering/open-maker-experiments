from build123d import *
import math

PARAMS = {
    "thread": {"value": 24, "min": 20, "max": 60, "step": 0.5, "label": "Thread diameter (scales all)"},
    "gap": {"value": 0.15, "min": 0.1, "max": 0.4, "step": 0.05, "label": "Air around the barrel"},
    "mark": {"value": 0.6, "min": 0.4, "max": 1.0, "step": 0.1, "label": "Depth of the vent mark"},
}

LOW = (Align.CENTER, Align.CENTER, Align.MIN)


def cyl(r, z0, z1):
    return Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=LOW)


def turned(points, angle=360):
    face = make_face(Plane.XZ * Polyline(*points, close=True))
    return revolve(face, Axis.Z, angle)


def build(p):
    s = p["thread"] / 24
    r = 12 * s                 # thread and barrel
    bore = 9.4 * s
    z_fl = 9.8 * s             # front of the flange
    z_fb = z_fl + 2.0 * s      # back of the flange
    z_end = z_fb + 10.8 * s    # end of the barrel
    win = 2.7 * s              # height of the four windows

    # connector
    con = cyl(r, 0, z_end) + cyl(19.6 * s, z_fl, z_fb)
    con -= cyl(bore, -1, z_end + 1)
    pitch = 1.0 * s
    start = 1.9 * s
    path = Helix(pitch, 6.6 * s, r, center=(0, 0, start))
    d = 0.55 * s
    o = 0.15 * s
    h = 0.40 * s
    prof = make_face(Polyline(
        (r + o, 0, start - h), (r + o, 0, start + h),
        (r - d, 0, start + 0.06 * s), (r - d, 0, start - 0.06 * s), close=True))
    con -= sweep(prof, path=path, is_frenet=True)
    skin = 0.2 * s
    for a in range(4):
        con -= Rot(0, 0, 90 * a) * Pos(12.0 * s, 0, z_fb - skin) * Box(
            8.0 * s, 5.2 * s, win + skin, align=LOW)

    # packing ring, on the front of the flange
    ring = cyl(14 * s, z_fl - 1.0 * s, z_fl) - cyl(r + 0.05, z_fl - 2 * s, z_fl + 1)

    # membrane gasket, slightly dished
    t, rise = 0.53 * s, 0.56 * s
    mem = turned([
        (1.93 * s, z_end + rise), (9.6 * s, z_end),
        (9.6 * s, z_end + t), (1.93 * s, z_end + rise + t)])

    # cover
    zo = z_fb + win
    zt = zo + 19.6 * s
    R = 20.15 * s
    ch = 1.4 * s
    cov = turned([(0, zo), (R, zo), (R, zt - ch), (R - ch, zt), (0, zt)])
    rv = 18.95 * s
    out = R + 1
    valley = turned([
        (rv, zo - 1), (out, zo - 1), (out, zt - ch - 0.02 + 0), (R, zt - ch - 0.02),
        (rv, zt - ch - 0.02 - (R - rv))], 15.5)
    for i in range(12):
        cov -= Rot(0, 0, 30 * i + 15 - 7.75) * valley
    rb = r + p["gap"]
    ro = 13.2 * s + p["gap"]
    floor = zt - 3.3 * s
    cov -= cyl(17.5 * s, zo - 1, floor) - cyl(ro, zo - 2, floor + 1)
    webs = Part()
    for a in range(4):
        webs += Rot(0, 0, 90 * a) * Pos((ro + 17.5 * s) / 2, 0, zo) * Box(
            17.5 * s - ro + 0.8 * s, 2.3 * s, 2.2 * s, align=LOW)
    cov += webs
    z_in = z_end + 1.25 * s
    cov -= turned([(0, zo - 1), (rb, zo - 1), (rb, z_end), (9.75 * s, z_in), (0, z_in)])

    m = p["mark"]
    cov -= cyl(1.93 * s, z_in - 0.5, zt - m)
    w = 1.25 * s
    sign = cyl(4.6 * s, zt - m, zt + 1) - cyl(3.35 * s, zt - m - 1, zt + 2)
    for a in (0, 120, 240):
        sign += Rot(0, 0, a) * Pos(0, 0, zt - m) * Box(
            7.85 * s, w, m + 1, align=(Align.MIN, Align.CENTER, Align.MIN))
    cov -= sign

    return {
        "Threaded connector": {"shape": con, "lies_on": "bottom"},
        "Packing ring": {"shape": ring, "opens": {"down": 25 * s}},
        "Membrane gasket": {"shape": mem, "opens": {"up": 14 * s}},
        "Cover": {"shape": cov, "lies_on": "top", "opens": {"up": 35 * s}},
    }
