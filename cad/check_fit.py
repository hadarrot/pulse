"""Checks: parts don't collide and every STL prints without supports."""
import glob
import os
import trimesh
from pulse_model import *

A = assembly("thick")
mz0 = MOTOR_AXIS - MOTOR_H / 2
cam_sweep = Manifold.cylinder(CAM_T + 2.5, CAM_R0 + CAM_LIFT, CAM_R0 + CAM_LIFT, SEG).rotate([0, 90, 0]).translate([CAM_X - CAM_T / 2, MY, MOTOR_AXIS])
# tip + plunger at rest, with the collar allowed to drop 3 mm (Pulse lifted off the keys)
plunger_travel = cyl_z(CAM_X, MY, 0, TIP_H, CAP_D) + cyl_z(CAM_X, MY, TIP_H, CAM_LOW - 3, PLUNGER_D) + cyl_z(CAM_X, MY, CAM_LOW - 6, CAM_LOW - 0.5, 9.0)
bought = {
    "AA holder": box(HOLDER_X0 + 0.2, HOLDER_X0 + HOLDER_L + 0.3, HOLDER_Y1 - HOLDER_W - 0.3, HOLDER_Y1 - 0.2, Z0 + 0.01, Z0 + 14.5),
    "motor": box(MOTOR_X0 + 0.05, MOTOR_X1 + 0.1, MY - MOTOR_W / 2 + 0.05, MY + MOTOR_W / 2 - 0.05, mz0 + 0.05, mz0 + MOTOR_H),
    "motor tabs": box(MOTOR_X0 - 2.5, MOTOR_X0, MY - 4, MY + 4, MOTOR_AXIS - 3, MOTOR_AXIS + 3),
    "stop switch + tabs": box(CAM_X - SW_L / 2 + 0.05, CAM_X + SW_L / 2 - 0.05, MY - SW_W / 2 + 0.05, MY + SW_W / 2 - 0.05, SW_Z0 + 0.05, SW_Z0 + SW_H + SW_PINS - 0.05),
    "dial switch (16 mm)": cyl_z(POT_X, POT_Y, TOP_Z - WALL - 16, TOP_Z - WALL - 0.05, 16.5),
    "timer + booster boards": box(26, 46, -15, 0, Z0 + 15, Z0 + 24),
    "cam sweep": cam_sweep,
}
printed = {"base": A["base"], "cover": A["cover"], "clip": A["clip"], "plunger travel": plunger_travel}
allp = {**bought, **printed}
names = list(allp)
bad = 0
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if {a, b} == {"cam sweep", "plunger travel"}:   # meant to touch
            continue
        v = (allp[a] ^ allp[b]).volume()
        if v > 0.5:
            bad += 1
            print(f"CLASH {a} x {b}: {v:.1f} mm3")
print("clashes:", bad)
print(f"cam lobe top Z={MOTOR_AXIS + CAM_R0 + CAM_LIFT:.1f}, switch body bottom Z={SW_Z0:.1f}, switch tabs top Z={SW_Z0 + SW_H + SW_PINS:.1f}, ceiling Z={TOP_Z - WALL:.1f}")
print(f"plunger top at rest Z={CAM_LOW - 0.5:.1f}, press depth={CAM_LIFT - 0.5:.1f} mm, tube top Z={Z0 + 11:.1f}, collar bottom Z={CAM_LOW - 3:.1f}")
print("hold-down: the clip's tongue sits under the keyboard, so its weight keeps Pulse from lifting")

# ---- printability ----
print()
for f in sorted(glob.glob(os.path.join(OUT, "*.stl"))):
    t = trimesh.load(f)
    n, a, ctr = t.face_normals, t.area_faces, t.triangles_center
    on_bed = a[(n[:, 2] < -0.99) & (ctr[:, 2] < 0.05)].sum()
    over = (n[:, 2] < -0.71) & (ctr[:, 2] > 0.3)
    print(f"{os.path.basename(f):26s} on bed {on_bed:7.0f} mm2   overhang {a[over].sum():6.1f} mm2   watertight {t.is_watertight}")
