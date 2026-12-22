"""Clean parts sheet: one tile per printed part, same scale, shown the way it sits in the device."""
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from pulse_model import base, cover, cam, plunger, tip, dial, accent_strip, clip, PRESETS

PURPLE, GREY, PINK, ORANGE, BLUE = "#5C6169", "#C9CDD3", "#4A90FF", "#F4A259", "#4A90FF"
LIGHT = np.array([0.35, -0.55, 0.75]) / np.linalg.norm([0.35, -0.55, 0.75])
parts = [("Lid", cover(), PURPLE), ("Base", base(), PURPLE), ("Clip (the bite)", clip(**PRESETS["thick"]), PURPLE), ("Dial", dial(), GREY), ("Cam", cam(), ORANGE), ("Plunger (3 lengths)", plunger(0), GREY), ("Soft tip (TPU)", tip(), PINK), ("Accent strip ×2", accent_strip(), BLUE)]
SPAN = {0: 72, 1: 72, 2: 72, 3: 30, 4: 30, 5: 30, 6: 30, 7: 45}   # same scale within each row

fig = plt.figure(figsize=(16, 8.4), dpi=170, facecolor="white")
pos = [(0.00, 0.47, 0.33), (0.335, 0.47, 0.33), (0.67, 0.47, 0.33), (0.00, 0.0, 0.2), (0.2, 0.0, 0.2), (0.4, 0.0, 0.2), (0.6, 0.0, 0.2), (0.8, 0.0, 0.2)]
for i, (name, m, col) in enumerate(parts):
    x, y, w = pos[i]
    ax = fig.add_axes([x, y + 0.06, w, 0.41], projection="3d")
    t = m.refine_to_length(1.5).to_mesh(); v = np.asarray(t.vert_properties)[:, :3]; f = np.asarray(t.tri_verts)
    v = v - (v.min(0) + v.max(0)) / 2
    tris = v[f]; n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    shade = np.clip(n @ LIGHT, 0, 1) * 0.5 + 0.5
    ax.add_collection3d(Poly3DCollection(tris, facecolors=np.clip(np.array(matplotlib.colors.to_rgb(col))[None] * shade[:, None], 0, 1), edgecolor="none"))
    r = SPAN[i] / 2
    ax.set_xlim(-r, r); ax.set_ylim(-r, r); ax.set_zlim(-r, r); ax.set_box_aspect((1, 1, 1)); ax.view_init(24, -58); ax.axis("off")
    ext = v.max(0) - v.min(0)
    fig.text(x + w / 2, y + 0.045, name, ha="center", fontsize=17, fontweight="bold", color="#2B2350")
    fig.text(x + w / 2, y + 0.012, f"{ext[0]:.0f} × {ext[1]:.0f} × {ext[2]:.0f} mm", ha="center", fontsize=13, color="#6B6488")
fig.add_artist(matplotlib.lines.Line2D([0.03, 0.97], [0.475, 0.475], color="#E6E2F5", lw=1.5))
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "parts.png"), facecolor="white")
print("ok")
