"""Pulse: parametric 3D model.  Run:  python pulse_model.py   ->  writes stl/*.stl

Units are mm. X = back -> front (the nose, over the key), Y = across, Z = up.
Z = 0 is the top surface next to the keys.

Pulse clips onto the side of the keyboard: a C-shaped clip rests on the surface,
runs down the side and slides a thin tongue underneath, so the keyboard's own
weight holds Pulse while the tip near the front taps a key.

Only two numbers depend on your keyboard (see PRESETS):
  DECK_H = height from the desk to the top surface next to the keys
  REACH  = distance from the side of the keyboard to the spot on the key you want tapped
"""
import os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection

SEG = 64
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl")

PRESETS = {
    "thin": dict(DECK_H=9.0, REACH=16.0),    # thin laptops, e.g. MacBook Air 13/15 (approximate)
    "thick": dict(DECK_H=12.5, REACH=30.0),  # thicker laptops, e.g. MacBook Pro 14/16 (approximate)
}

# ---- box ----
L, W = 68.0, 42.0
FOOT_H = 3.0               # clip top bar thickness = gap between box and keyboard surface
FLOOR = 2.0
TOP_Z = 52.0
WALL = 2.0
CHAMFER = 4.0              # cut corners and top edges for the techy look
STRIP_X0, STRIP_X1, STRIP_Z, STRIP_H, STRIP_D = 10.0, 48.0, 17.0, 2.0, 1.0   # accent-strip groove on each long side
Z0 = FOOT_H + FLOOR        # inside floor

# ---- parts inside ----
HOLDER_L, HOLDER_W = 58.0, 16.5      # 1x AA holder (edit to match yours, max 14.5 mm tall)
HOLDER_X0, HOLDER_Y1 = 2.3, 2.5      # holder runs along the -Y side
MY = 8.5                             # mechanism lane (motor, cam, plunger, switch) on the +Y side
MOTOR_AXIS = 29.0                    # Z of motor shaft
MOTOR_X0, MOTOR_X1 = 24.0, 48.0      # N20 can + gearbox, gearbox face at X=48, shaft points to the nose
MOTOR_W, MOTOR_H = 12.0, 10.0
CAM_X = 54.0                         # tap point, 14 mm from the nose
CAM_R0, CAM_LIFT, CAM_T = 7.0, 2.5, 4.0
POT_X, POT_Y = 16.0, -5.0            # dial (rotary switch) position, above the battery
POT_HOLE = 9.5                       # dial switch bushing (M9; use a washer for M7)
SW_L, SW_W, SW_H = 12.8, 5.8, 6.5    # KW10-type micro switch body
SW_PINS = 3.5                        # its solder tabs stick out this far
SW_Z0 = MOTOR_AXIS + CAM_R0 + CAM_LIFT + 1.0   # switch body bottom, 1 mm above the cam lobe; the lever reaches down to it
POSTS = [(4.5, 16.5), (63.5, 16.5), (63.5, -16.5)]
PLUNGER_D, CAP_D, TIP_H = 6.0, 8.0, 7.0


def prism(cs, z0, z1):
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_z(x, y, z0, z1, d, d2=None):
    return Manifold.cylinder(z1 - z0, d / 2, (d2 or d) / 2, SEG).translate([x, y, z0])

def crect(x0, x1, y0, y1, c):
    """Rectangle with 45-degree cut corners."""
    return CrossSection([[(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]])

def outline(inset=0.0):
    # an inward offset of a chamfered outline keeps the chamfer roughly parallel
    return crect(inset, L - inset, -W / 2 + inset, W / 2 - inset, max(CHAMFER - inset * 0.414, 0.5))


# ---------------- BASE (print flat, as is) ----------------
def base():
    b = prism(outline(), FOOT_H, Z0)
    # AA holder cradle
    x0, x1 = HOLDER_X0, HOLDER_X0 + HOLDER_L + 0.5
    y0, y1 = HOLDER_Y1 - HOLDER_W - 0.5, HOLDER_Y1
    b = b + box(x0, x1, y1, y1 + 1.6, Z0, Z0 + 6)                   # rail between battery and mechanism
    b = b + box(x1, x1 + 1.6, y0 + 4, y1 + 1.6, Z0, Z0 + 6)         # front stop
    # plunger guide: the tip moves in the wide bottom part, the plunger in the narrow top part
    b = b + cyl_z(CAM_X, MY, FOOT_H, Z0 + 11, 12.0)
    b = b - cyl_z(CAM_X, MY, FOOT_H - 1, Z0 + 3, CAP_D + 0.8) - cyl_z(CAM_X, MY, FOOT_H - 1, Z0 + 12, PLUNGER_D + 0.4)
    for (x, y) in POSTS:   # countersunk screw holes from below
        b = b - cyl_z(x, y, FOOT_H - 1, Z0 + 3, 2.4) - cyl_z(x, y, FOOT_H - 0.01, FOOT_H + 1.2, 4.4, 2.4)
    return b


# ---------------- COVER (modelled upright, exported upside down) ----------------
def cover():
    outer = Manifold.batch_hull([prism(outline(), Z0, TOP_Z - 3), prism(outline(3), Z0, TOP_Z)])
    inner = Manifold.batch_hull([prism(outline(WALL), Z0 - 1, TOP_Z - 3 - WALL), prism(outline(3 + WALL), Z0 - 1, TOP_Z - WALL)])
    c = outer - inner
    ceil = TOP_Z - WALL
    for (x, y) in POSTS:
        c = c + (cyl_z(x, y, Z0, ceil + 0.5, 5.5) - cyl_z(x, y, Z0 - 1, ceil - 4, 1.7))
    mz0 = MOTOR_AXIS - MOTOR_H / 2
    c = c + box(MOTOR_X0 - 1, MOTOR_X1 + 0.5, MY - MOTOR_W / 2 - 2, MY + MOTOR_W / 2 + 2, mz0, ceil + 0.5)        # motor clamp
    c = c + box(CAM_X - SW_L / 2 - 1, CAM_X + SW_L / 2 + 1, MY - SW_W / 2 - 1, MY + SW_W / 2 + 1, SW_Z0, ceil + 0.5)  # switch holder
    c = c - box(MOTOR_X0 - 3, MOTOR_X1 + 0.2, MY - MOTOR_W / 2 - 0.1, MY + MOTOR_W / 2 + 0.1, mz0 - 1, mz0 + MOTOR_H + 0.1)  # open at the back for the motor's tabs
    r = CAM_R0 + CAM_LIFT + 1.5
    c = c - box(CAM_X - CAM_T / 2 - 1.5, CAM_X + CAM_T / 2 + 4, MY - r, MY + r, MOTOR_AXIS - 12, SW_Z0 - 0.01)  # cam room
    c = c - box(MOTOR_X1 + 0.2, CAM_X, MY - 6, MY + 6, MOTOR_AXIS - 3, MOTOR_AXIS + 3)                           # shaft
    c = c - box(CAM_X - SW_L / 2 - 0.1, CAM_X + SW_L / 2 + 0.1, MY - SW_W / 2 - 0.1, MY + SW_W / 2 + 0.1, SW_Z0 - 1, SW_Z0 + SW_H + SW_PINS)  # switch pocket
    for side in (1, -1):                               # grooves for the blue accent strips
        y = side * (W / 2 - STRIP_D / 2)
        c = c - box(STRIP_X0, STRIP_X1, y - STRIP_D / 2 - 0.01, y + STRIP_D / 2 + 0.01, STRIP_Z, STRIP_Z + STRIP_H)
    c = c - cyl_z(POT_X, POT_Y, ceil - 1, TOP_Z + 1, POT_HOLE)
    for a in np.radians([-75, -45, -15, 15, 45, 75]):     # dial marks every 30 deg: 0(off) 1 2 3 5 10
        c = c - cyl_z(POT_X - 12 * np.cos(a), POT_Y + 12 * np.sin(a), TOP_Z - 0.6, TOP_Z + 1, 1.8)
    return c


# ---------------- small parts ----------------
def cam():
    disk = CrossSection.batch_hull([CrossSection.circle(CAM_R0, SEG), CrossSection.circle(3.0, SEG).translate([0, CAM_R0 + CAM_LIFT - 3.0])])
    d_shaft = CrossSection.circle(1.55, SEG) - CrossSection.square([4, 4]).translate([1.05, -2])  # 3 mm D shaft, 2.5 mm flat
    return Manifold.extrude(disk - d_shaft, CAM_T) + Manifold.extrude(CrossSection.circle(4.0, SEG) - d_shaft, CAM_T + 2.5)

CAM_LOW = MOTOR_AXIS - CAM_R0

def plunger(delta=0.0):
    """In working position: stem from Z=3 (inside the tip) up to the collar under the cam."""
    top = CAM_LOW - 0.5 + delta       # 0.5 mm gap under the cam at rest
    return cyl_z(0, 0, 3.0, TIP_H, 4.0) + cyl_z(0, 0, TIP_H, top - 2.5, PLUNGER_D) + cyl_z(0, 0, top - 2.5, top, 9.0)

def tip():
    # soft cap: 1 mm floor over a 2 mm air gap, so it can squish ~2 mm when the key bottoms out
    return cyl_z(0, 0, 0, TIP_H, CAP_D) - cyl_z(0, 0, 3.0, TIP_H + 1, 3.9) - cyl_z(0, 0, 1.0, 3.01, 5.5)

def accent_strip():
    # sits in the groove and stands 0.6 mm proud of the side
    return box(0, STRIP_X1 - STRIP_X0 - 0.3, 0, STRIP_H - 0.2, 0, STRIP_D + 0.6)

def dial():
    d = cyl_z(0, 0, 0, 12, 20) - cyl_z(0, 0, -1, 9, 6.15)
    for k in range(36):                                # knurled grip
        d = d - box(9.4, 11, -0.45, 0.45, 1.5, 12.1).rotate([0, 0, k * 10])
    d = d + box(1.525, 4, -4, 4, 0, 9)                 # D flat (4.6 mm across)
    d = d - box(-1, 1, 5, 12, 11.2, 13)               # pointer groove
    return d


# ---------------- CLIP: the "bite" ----------------
def clip(DECK_H, REACH, width=20.0, t=3.0, tongue_t=1.0, tongue_l=22.0):
    edge = CAM_X - REACH                  # X of the keyboard's side
    x_back = 0.0                          # flush with the back of the base
    c = box(x_back, edge + 8, -width / 2, width / 2, 0, FOOT_H)                                     # top bar on the keyboard surface
    c = c + box(edge - 0.4 - t, edge - 0.4, -width / 2, width / 2, -DECK_H, FOOT_H)                  # down the side
    c = c + box(edge - 0.4 - t, edge + tongue_l, -width / 2, width / 2, -DECK_H, -DECK_H + tongue_t)  # tongue underneath
    return c


def export(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))
    tm.merge_vertices()
    b = tm.bounds
    tm.apply_translation(-b[0])
    tm.export(os.path.join(OUT, name))
    e = tm.extents
    print(f"{name:26s} {e[0]:5.1f} x {e[1]:5.1f} x {e[2]:5.1f} mm  {tm.volume / 1000:5.1f} cm3  watertight={tm.is_watertight}")


def assembly(preset="thick"):
    """All parts in their working position (for previews and checks)."""
    cm = cam().rotate([0, 90, 0]).translate([CAM_X - CAM_T / 2, MY, MOTOR_AXIS])
    return dict(base=base(), cover=cover(), plunger=plunger(0).translate([CAM_X, MY, 0]),
                tip=tip().translate([CAM_X, MY, 0]), cam=cm, dial=dial().translate([POT_X, POT_Y, TOP_Z]),
                clip=clip(**PRESETS[preset]))


def parts():
    return {
        "pulse_base.stl": base(),
        "pulse_cover.stl": cover().rotate([180, 0, 0]),             # flipped over: top face on the bed
        "pulse_clip_thin.stl": clip(**PRESETS["thin"]).rotate([90, 0, 0]),    # C profile flat on the bed
        "pulse_clip_thick.stl": clip(**PRESETS["thick"]).rotate([90, 0, 0]),
        "pulse_cam.stl": cam(),
        "pulse_plunger_short.stl": plunger(-0.5).rotate([180, 0, 0]),  # collar on the bed
        "pulse_plunger_mid.stl": plunger(0.0).rotate([180, 0, 0]),
        "pulse_plunger_long.stl": plunger(0.5).rotate([180, 0, 0]),
        "pulse_tip_TPU.stl": tip(),
        "pulse_dial.stl": dial().rotate([180, 0, 0]),               # top face on the bed
        "pulse_accent_strip_x2.stl": accent_strip(),                # print two, blue
    }


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    for n, m in parts().items():
        export(m, n)
