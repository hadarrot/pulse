"""Writes ../src/dimensions.html (front + top view with sizes taken from pulse_model)."""
import math, os
from pulse_model import L, W, TOP_Z, CAM_X, MY, POT_X, POT_Y, CHAMFER, CAP_D, FOOT_H, Z0, PRESETS

s = 6.0
out = []
A = out.append

def ext(x1, y1, x2, y2):
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#B7AEE6" stroke-width="1" stroke-dasharray="4 3"/>')

def dim(x1, y1, x2, y2, label, dx=0, dy=-10, anchor="middle"):
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5E4DB0" stroke-width="1.6" marker-start="url(#a)" marker-end="url(#a)"/>')
    A(f'<text x="{(x1 + x2) / 2 + dx}" y="{(y1 + y2) / 2 + dy}" font-size="17" font-weight="700" fill="#2B2350" text-anchor="{anchor}">{label}</text>')

def chamfer_path(x0, y0, x1, y1, c, top_only=False):
    if top_only:
        return f"M{x0} {y1} L{x0} {y0 + c} L{x0 + c} {y0} L{x1 - c} {y0} L{x1} {y0 + c} L{x1} {y1} Z"
    return f"M{x0 + c} {y0} L{x1 - c} {y0} L{x1} {y0 + c} L{x1} {y1 - c} L{x1 - c} {y1} L{x0 + c} {y1} L{x0} {y1 - c} L{x0} {y0 + c} Z"

# ---- front view: nose (tap end) on the left, keyboard side under the nose ----
P = PRESETS["thick"]
edge = CAM_X - P["REACH"]
ox, oz = 150, 560
X = lambda x: ox + (L - x) * s
Z = lambda z: oz - z * s
A('<text x="40" y="124" font-size="17" font-weight="700" fill="#8A82A8" letter-spacing="1">FRONT VIEW</text>')
A(f'<rect x="60" y="{Z(0)}" width="{X(edge) - 61}" height="{(P["DECK_H"] - 1.5) * s}" rx="4" fill="#E6E8EC"/>')
A(f'<text x="80" y="{Z(0) + 40}" font-size="14" fill="#8A909A">keyboard</text>')
A(f'<path d="M{X(edge + 8)} {Z(FOOT_H)} L{X(0)} {Z(FOOT_H)} L{X(0)} {Z(0)} L{X(edge - 0.4)} {Z(0)} L{X(edge - 0.4)} {Z(-P["DECK_H"] + 1)} '
  f'L{X(edge + 22)} {Z(-P["DECK_H"] + 1)} L{X(edge + 22)} {Z(-P["DECK_H"])} L{X(edge - 3.4)} {Z(-P["DECK_H"])} L{X(edge - 3.4)} {Z(0)} L{X(edge + 8)} {Z(0)} Z" fill="#2A2D33"/>')
A(f'<path d="{chamfer_path(X(L), Z(TOP_Z), X(0), Z(FOOT_H), CHAMFER * s, top_only=True)}" fill="#5C6169" stroke="#1E2024" stroke-width="2"/>')
A(f'<line x1="{X(L) + 2}" y1="{Z(Z0)}" x2="{X(0) - 2}" y2="{Z(Z0)}" stroke="#1E2024" stroke-width="1.2" stroke-dasharray="6 4"/>')
A(f'<rect x="{X(POT_X + 10)}" y="{Z(TOP_Z + 12)}" width="{20 * s}" height="{12 * s}" rx="8" fill="#C9CDD3" stroke="#8E949C" stroke-width="2"/>')
A(f'<rect x="{X(CAM_X + CAP_D / 2)}" y="{Z(FOOT_H)}" width="{CAP_D * s}" height="{FOOT_H * s}" rx="5" fill="#3D8BFF"/>')
ext(X(L), Z(TOP_Z) - 4, X(L), Z(TOP_Z + 12) - 46); ext(X(0), Z(TOP_Z) - 4, X(0), Z(TOP_Z + 12) - 46)
dim(X(L), Z(TOP_Z + 12) - 40, X(0), Z(TOP_Z + 12) - 40, f"{L:.0f} mm")
ext(X(0) + 4, Z(TOP_Z), X(0) + 66, Z(TOP_Z)); ext(X(0) + 4, Z(FOOT_H), X(0) + 66, Z(FOOT_H)); ext(X(POT_X - 10) + 4, Z(TOP_Z + 12), X(0) + 66, Z(TOP_Z + 12))
dim(X(0) + 60, Z(TOP_Z), X(0) + 60, Z(FOOT_H), f"{TOP_Z - FOOT_H:.0f} mm", dx=12, dy=6, anchor="start")
dim(X(0) + 60, Z(TOP_Z + 12), X(0) + 60, Z(TOP_Z), "12 mm dial", dx=12, dy=6, anchor="start")
dim(X(L) - 30, Z(FOOT_H), X(L) - 30, Z(0), f"{FOOT_H:.0f} mm gap", dx=-10, dy=6, anchor="end")
ext(X(L), Z(0) + 4, X(L), Z(-P["DECK_H"]) + 70); ext(X(CAM_X), Z(0) + 4, X(CAM_X), Z(-P["DECK_H"]) + 70)
dim(X(L), Z(-P["DECK_H"]) + 64, X(CAM_X), Z(-P["DECK_H"]) + 64, f"{L - CAM_X:.0f} mm to tap point", dy=26)
dim(X(edge - 3.4) + 30, Z(0), X(edge - 3.4) + 30, Z(-P["DECK_H"]), "9 or 12.5 mm", dx=10, dy=6, anchor="start")
A(f'<text x="{X(edge + 22)}" y="{Z(-P["DECK_H"]) + 110}" font-size="14" fill="#6B6488">clip: 9 mm (thin) or 12.5 mm (thick) down, 22 mm tongue under the keyboard</text>')

# ---- top view ----
tx, ty = 920, 230
TX = lambda x: tx + (L - x) * s
TY = lambda y: ty + (W / 2 - y) * s
A(f'<text x="{tx}" y="124" font-size="17" font-weight="700" fill="#8A82A8" letter-spacing="1">TOP VIEW</text>')
A(f'<path d="{chamfer_path(TX(L), TY(W / 2), TX(0), TY(-W / 2), CHAMFER * s)}" fill="#5C6169" stroke="#1E2024" stroke-width="2"/>')
A(f'<path d="{chamfer_path(TX(L) + 18, TY(W / 2) + 18, TX(0) - 18, TY(-W / 2) - 18, CHAMFER * s * 0.6)}" fill="none" stroke="#7C828C" stroke-width="1.5"/>')
A(f'<circle cx="{TX(POT_X)}" cy="{TY(POT_Y)}" r="{10 * s}" fill="#C9CDD3" stroke="#8E949C" stroke-width="2"/>')
for a in (-75, -45, -15, 15, 45, 75):
    r = math.radians(a)
    A(f'<circle cx="{TX(POT_X - 12 * math.cos(r))}" cy="{TY(POT_Y + 12 * math.sin(r))}" r="5" fill="#6FB0FF"/>')
A(f'<text x="{TX(POT_X)}" y="{TY(POT_Y) + 6}" font-size="15" font-weight="700" fill="#2A2D33" text-anchor="middle">Ø20</text>')
A(f'<circle cx="{TX(CAM_X)}" cy="{TY(MY)}" r="{CAP_D / 2 * s}" fill="#3D8BFF" stroke="#fff" stroke-width="2" stroke-dasharray="5 3"/>')
A(f'<rect x="{TX(edge + 8)}" y="{TY(10)}" width="{(edge + 8) * s}" height="{20 * s}" fill="none" stroke="#9AA0A8" stroke-width="2" stroke-dasharray="7 5"/>')
ext(TX(L), TY(W / 2) - 4, TX(L), TY(W / 2) - 46); ext(TX(0), TY(W / 2) - 4, TX(0), TY(W / 2) - 46)
dim(TX(L), TY(W / 2) - 40, TX(0), TY(W / 2) - 40, f"{L:.0f} mm")
ext(TX(0) + 4, TY(W / 2), TX(0) + 56, TY(W / 2)); ext(TX(0) + 4, TY(-W / 2), TX(0) + 56, TY(-W / 2))
dim(TX(0) + 50, TY(W / 2), TX(0) + 50, TY(-W / 2), f"{W:.0f} mm", dx=12, dy=6, anchor="start")
ext(TX(L), TY(-W / 2) + 4, TX(L), TY(-W / 2) + 46); ext(TX(CAM_X), TY(MY) + 30, TX(CAM_X), TY(-W / 2) + 46)
dim(TX(L), TY(-W / 2) + 40, TX(CAM_X), TY(-W / 2) + 40, f"{L - CAM_X:.0f}", dy=24)
ext(TX(L) - 4, TY(W / 2), TX(L) - 46, TY(W / 2)); ext(TX(CAM_X) - 26, TY(MY), TX(L) - 46, TY(MY))
dim(TX(L) - 40, TY(W / 2), TX(L) - 40, TY(MY), f"{W / 2 - MY:g}", dx=-10, dy=6, anchor="end")
ext(TX(POT_X), TY(POT_Y) + 62, TX(POT_X), TY(-W / 2) + 46); ext(TX(0), TY(-W / 2) + 4, TX(0), TY(-W / 2) + 46)
dim(TX(POT_X), TY(-W / 2) + 40, TX(0), TY(-W / 2) + 40, f"{POT_X:.0f}", dy=24)
A(f'<text x="{tx}" y="{TY(-W / 2) + 100}" font-size="15" fill="#6B6488">Blue dot: tap point (Ø8 soft tip). Dashed box: clip underneath (20 mm wide).</text>')

html = f'''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"></head><body>
<svg width="1500" height="780" viewBox="0 0 1500 780" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#5E4DB0"/></marker></defs>
<rect width="1500" height="780" fill="#fff"/>
<text x="40" y="60" font-size="34" font-weight="800" fill="#2B2350">Dimensions</text>
<text x="40" y="94" font-size="19" fill="#6B6488">All sizes in mm, taken from the 3D model. Body {L:.0f} × {W:.0f} × {TOP_Z - FOOT_H:.0f}, plus a 12 mm dial on top.</text>
{chr(10).join(out)}
</svg></body></html>'''
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "dimensions.html"), "w").write(html)
