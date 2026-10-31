"""Packs the parts in ../stl into three print-ready plates (one per colour) in ../print/."""
import os
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
STL, OUT = os.path.join(HERE, "..", "stl"), os.path.join(HERE, "..", "print")

PLATES = {
    "1_grey_PETG.stl": [("pulse_cover", 0, 0), ("pulse_base", 0, 50), ("pulse_clip_thick", 76, 0), ("pulse_clip_thin", 76, 24),
                        ("pulse_cam", 76, 44), ("pulse_plunger_short", 98, 44), ("pulse_plunger_mid", 112, 44), ("pulse_plunger_long", 126, 44)],
    "2_blue_PETG.stl": [("pulse_dial", 0, 0), ("pulse_accent_strip_x2", 26, 0), ("pulse_accent_strip_x2", 26, 6)],
    "3_soft_TPU.stl": [("pulse_tip_TPU", 0, 0)],
}

os.makedirs(OUT, exist_ok=True)
for plate, items in PLATES.items():
    meshes = []
    for name, x, y in items:
        m = trimesh.load(os.path.join(STL, name + ".stl"))
        m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]])
        meshes.append(m)
    for i, a in enumerate(meshes):          # parts must not overlap on the bed
        for b in meshes[i + 1:]:
            (a0, a1), (b0, b1) = a.bounds, b.bounds
            assert a1[0] <= b0[0] or b1[0] <= a0[0] or a1[1] <= b0[1] or b1[1] <= a0[1], plate
    out = trimesh.util.concatenate(meshes)
    out.export(os.path.join(OUT, plate))
    e = out.extents
    print(f"{plate:18s} {len(items)} parts, {e[0]:.0f} x {e[1]:.0f} mm on the bed")
