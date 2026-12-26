#!/usr/bin/env python3
"""Draws the heddle block with all heddle positions to heddle_block_positions.png (requires inkscape)."""
import os
import subprocess

import generate_laser as g

HERE = os.path.dirname(os.path.abspath(__file__))
S = 4.0                                        # pixels per mm
X0, Y0 = g.BLOCK_X - 25, g.EAR_UP + 45         # top left of the view in panel coordinates
W, H = int((g.BLOCK_X1 - X0 + 140) * S), int((Y0 - g.BLOCK_Y + 30) * S)
EAR_T = g.HEDDLE_T                              # thickness of the ear
HEDDLE1, HEDDLE2 = "#c96a3a", "#2f7f86"        # ear colour of heddle 1 and heddle 2


def p(x, y):
    return (x - X0) * S, (Y0 - y) * S


def poly(pts, fill, stroke="#5b4630", extra=""):
    d = " ".join(f"{a:.1f},{b:.1f}" for a, b in (p(*q) for q in pts))
    return f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="2" {extra}/>'


def text(x, y, s, size=17, colour="#2d2a26", anchor="start"):
    a, b = p(x, y)
    return (f'<text x="{a:.1f}" y="{b:.1f}" font-family="DejaVu Sans, sans-serif" font-size="{size}" '
            f'fill="{colour}" text-anchor="{anchor}">{s}</text>')


def ear(x_mid, bottom, fill, extra=""):
    return poly([(x_mid - EAR_T / 2, bottom), (x_mid + EAR_T / 2, bottom), (x_mid + EAR_T / 2, bottom + g.EAR_H),
                 (x_mid - EAR_T / 2, bottom + g.EAR_H)], fill, "#7a3d1c", extra)


out = [f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
       '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
       'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#c0392b"/></marker>'
       '<marker id="arrowb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
       'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#2d6a8a"/></marker></defs>']
# side panel (behind the block) and heddle block
out.append(poly([(X0, g.BLOCK_Y), (g.BLOCK_X1 + 40, g.BLOCK_Y), (g.BLOCK_X1 + 40, g.PANEL_TOP), (X0, g.PANEL_TOP)],
                "#e9dcc6", "#b59b74"))
out.append(text(X0 + 4, g.PANEL_TOP - 14, "side panel", 16, "#8a7556"))
out.append(poly(g.heddle_block_outline(), "#d8b47e"))
for x, y in g.BLOCK_HOLES:
    a, b = p(x, y)
    out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{2.75 * S:.1f}" fill="#fff" stroke="#5b4630" stroke-width="2"/>')

# per heddle: lower the ear beside the hooks, slide it in under the lower hook and let the warp pull
# it up into the notch (dashed); the ear in down, neutral and up
for nr, colour in ((1, HEDDLE1), (2, HEDDLE2)):
    sgn = 1 if nr == 1 else -1                     # direction from the outside inwards
    xl, bl = g.POSITIONS[f"down {nr}"]
    low = g.DOWN_TIP_BOTTOM - g.EAR_H - 1          # bottom of the ear while it passes under the tip
    x_out = xl - sgn * (g.NOTCH_W + g.WALL_W + 4)   # ear outside the hooks
    out.append(ear(x_out, low + 45, "none", 'stroke-dasharray="6,4"'))
    out.append(ear(x_out, low, "none", 'stroke-dasharray="6,4"'))
    out.append(ear(xl, low, "none", 'stroke-dasharray="6,4"'))
    for (xa, ya), (xb, yb), c, m in (((x_out, low + 43), (x_out, low + g.EAR_H + 3), "#c0392b", "arrow"),
                                     ((x_out + sgn * 3, low - 5), (xl - sgn * 2, low - 5), "#c0392b", "arrow"),
                                     ((xl, low + g.EAR_H - 4), (xl, bl + g.EAR_H + 24), "#2d6a8a", "arrowb")):
        a0, b0 = p(xa, ya)
        a1, b1 = p(xb, yb)
        out.append(f'<line x1="{a0:.1f}" y1="{b0:.1f}" x2="{a1:.1f}" y2="{b1:.1f}" stroke="{c}" stroke-width="2.5" '
                   f'marker-end="url(#{m})"/>')
    out.append(ear(xl, bl, colour))
    out.append(text((x_out + xl) / 2, low - 16, "1. down  2. in", 14, "#c0392b", "middle"))
    for pos in ("neutral", "up"):
        x, b = g.POSITIONS[f"{pos} {nr}"]
        out.append(ear(x, b, colour, 'opacity="0.35"'))
    out.append(text(xl, g.BLOCK_Y + 6, f"heddle {nr}", 18, colour, "middle"))

# labels on the right
lx = g.BLOCK_X1 + 35
out.append(text(lx, g.EAR_UP + 4, "up: on the upper hook", 16))
out.append(text(lx, g.EAR_UP - 2.5, "(the warp pushes it down)", 16))
out.append(text(lx, g.EAR_NEUTRAL + 4, "neutral: on the lower hook,", 16))
out.append(text(lx, g.EAR_NEUTRAL - 2.5, "under the upper hook", 16))
out.append(text(lx, g.EAR_DOWN + 4, "down: in the notch under the lower", 16, "#c0392b"))
out.append(text(lx, g.EAR_DOWN - 2.5, "hook (the warp pulls it up)", 16, "#c0392b"))
out.append(text(lx, g.EAR_DOWN - 9, "(blue arrow = pull of the warp)", 14, "#2d6a8a"))
out.append(text(lx, g.BLOCK_Y + 30, "orange = heddle 1 (front)", 16, HEDDLE1))
out.append(text(lx, g.BLOCK_Y + 23.5, "teal = heddle 2 (back)", 16, HEDDLE2))
out.append(text(lx, g.BLOCK_Y + 17, "with one heddle: heddle 1 only", 16))
out.append(text(X0 + 4, Y0 - 8, "Symmetric heddle block (side view, front on the left): each heddle stays in one slot, down, neutral and up stacked",
                18, "#2d2a26"))

svg = os.path.join(HERE, "heddle_block_positions.svg")
with open(svg, "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + "\n".join(out) + "</svg>")
png = os.path.join(HERE, "heddle_block_positions.png")
subprocess.run(["inkscape", svg, "--export-type=png", f"--export-filename={png}"], check=True,
               stderr=subprocess.DEVNULL)
os.remove(svg)
print("written:", png)
