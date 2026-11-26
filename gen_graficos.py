"""Generates the v2 graphics for the ESPACIALIA site (not deployed).
Usage: python -I gen_graficos.py docs/assets
Writes mapa-heroe.svg, nube.svg, qr-ejemplo.svg, logo/logo-horizontal-positivo.svg and iconos/*.svg."""
import math, random, sys
import xml.etree.ElementTree as ET
from pathlib import Path

out = Path(sys.argv[1])
CIAN, VERDE, NARANJA, NAVY, NOCHE = "#00C2E0", "#00B37E", "#FF7A2F", "#0A192F", "#112240"


def ring(cx, cy, r, phases, n=28, squash=0.78):
    """Closed, smooth, irregular ring (Catmull-Rom through perturbed polar points). Same as curvas.svg."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        f = 1 + 0.16 * math.sin(2 * t + phases[0]) + 0.08 * math.sin(3 * t + phases[1]) + 0.05 * math.sin(5 * t + phases[2])
        pts.append((cx + r * f * math.cos(t), cy + r * squash * f * math.sin(t)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + "Z"


# 1. Hero map sheet (640x560). No text: labels are HTML over the figure. No orange: the hero CTA owns it.
W, H = 640, 560
grid = "".join(f"M{x} 0V{H}" for x in range(80, W, 80)) + "".join(f"M0 {y}H{W}" for y in range(80, H, 80))
rings = []
for i in range(9):
    r = 34 + i * 30
    tint = VERDE if i < 3 else CIAN
    fill_op = 0.10 if i < 3 else 0.035
    width = 1.6 if i % 4 == 0 else 0.9  # index contour every 4th ring
    rings.append(f'<path d="{ring(330 + 5 * i, 250 - 3 * i, r, (0.5 + .05 * i, 1.7 - .05 * i, .9 + .1 * i))}" '
                 f'fill="{tint}" fill-opacity="{fill_op}" stroke="{CIAN}" stroke-opacity=".45" stroke-width="{width}"/>')
rings.reverse()  # draw outer first so inner tints stack
rnd = random.Random(11)
tin_pts = [(x * 52 + rnd.uniform(-10, 10) * (0 < x < 4), H - 200 + y * 50 + rnd.uniform(-8, 8) * (0 < y < 4)) for y in range(5) for x in range(5)]
tin = ""
for y in range(4):
    for x in range(4):
        a, b, c, d = tin_pts[y * 5 + x], tin_pts[y * 5 + x + 1], tin_pts[(y + 1) * 5 + x], tin_pts[(y + 1) * 5 + x + 1]
        if x + y > 4:
            continue  # keep the mesh to the bottom-left corner
        tin += f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}L{d[0]:.0f} {d[1]:.0f}ZM{a[0]:.0f} {a[1]:.0f}L{c[0]:.0f} {c[1]:.0f}L{d[0]:.0f} {d[1]:.0f}"
P = (420, 214)  # analysed point
route = [(40, 520), (118, 452), (176, 470), (236, 396), (318, 372), (352, 300), P]
route_d = "M" + "L".join(f"{x} {y}" for x, y in route)
parcels = ["M452 168L512 176L506 232L448 226Z", "M376 236L438 244L430 292L372 284Z", "M392 152L440 158L436 196L388 190Z"]
mapa = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="{NOCHE}"/>
<path d="{grid}" stroke="#FFFFFF" stroke-opacity=".08" stroke-width="1"/>
<g>{"".join(rings)}</g>
<path d="{tin}" fill="none" stroke="{CIAN}" stroke-opacity=".3" stroke-width="1"/>
<g fill="{CIAN}" fill-opacity=".22" stroke="{CIAN}" stroke-width="1.5">{"".join(f'<path d="{p}"/>' for p in parcels)}</g>
<circle cx="{P[0]}" cy="{P[1]}" r="92" fill="{VERDE}" fill-opacity=".08" stroke="{VERDE}" stroke-width="2" stroke-dasharray="8 6"/>
<path d="{route_d}" fill="none" stroke="{CIAN}" stroke-width="2.5" stroke-linejoin="round"/>
<g fill="{NOCHE}" stroke="{CIAN}" stroke-width="2">{"".join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in route[:-1])}</g>
<g stroke="#FFFFFF" stroke-width="1.5"><path d="M{P[0] - 22} {P[1]}h14M{P[0] + 8} {P[1]}h14M{P[0]} {P[1] - 22}v14M{P[0]} {P[1] + 8}v14"/></g>
<circle cx="{P[0]}" cy="{P[1]}" r="5" fill="#FFFFFF"/>
<g transform="translate(588 60)" fill="none" stroke="#FFFFFF" stroke-width="1.5"><path d="M0 -28L9 6L0 0L-9 6Z" fill="#FFFFFF" fill-opacity=".85"/><path d="M0 0V24"/></g>
<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="#FFFFFF" stroke-opacity=".25"/>
</svg>
'''
(out / "mapa-heroe.svg").write_text(mapa, encoding="utf-8")


# 2. Point cloud: isometric two-hill surface, 4 hypsometric bands (Cian -> Verde -> blanco). Orange stays reserved for the CTA next to it.
def z(u, v):
    return math.exp(-((u - .35) ** 2 + (v - .4) ** 2) / .035) + .7 * math.exp(-((u - .7) ** 2 + (v - .65) ** 2) / .05)

N, S = 30, 11
bands = [[], [], [], []]
for i in range(N):
    for j in range(N):
        u, v = i / (N - 1), j / (N - 1)
        h = z(u, v)
        x = 300 + (i - j) * S * math.cos(math.pi / 6)
        y = 230 + (i + j) * S * math.sin(math.pi / 6) - h * 190
        bands[min(3, int(h * 4.2))].append(f"M{x:.0f} {y:.0f}h0")
colors = [(CIAN, .22), (CIAN, .55), (VERDE, .75), ("#FFFFFF", .9)]
nube = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">\n' + "\n".join(
    f'<path d="{"".join(b)}" stroke="{c}" stroke-opacity="{o}" stroke-width="5" stroke-linecap="round"/>'
    for b, (c, o) in zip(bands, colors) if b) + "\n</svg>\n"
(out / "nube.svg").write_text(nube, encoding="utf-8")


# 3. Sample QR: finder squares + random modules. Deliberately NOT a scannable code.
q = random.Random(3)
M = 25
mods = set()
for fx, fy in [(0, 0), (M - 7, 0), (0, M - 7)]:
    for a in range(7):
        for b in range(7):
            if a in (0, 6) or b in (0, 6) or (2 <= a <= 4 and 2 <= b <= 4):
                mods.add((fx + a, fy + b))
for a in range(M):
    for b in range(M):
        in_finder = (a < 8 and b < 8) or (a >= M - 8 and b < 8) or (a < 8 and b >= M - 8)
        if not in_finder and q.random() < .48:
            mods.add((a, b))
qr_d = "".join(f"M{a} {b}h1v1h-1z" for a, b in sorted(mods))
(out / "qr-ejemplo.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 {M + 4} {M + 4}" shape-rendering="crispEdges">\n'
    f'<rect x="-2" y="-2" width="{M + 4}" height="{M + 4}" fill="#FFFFFF"/>\n<path fill="{NAVY}" d="{qr_d}"/>\n</svg>\n', encoding="utf-8")

# 4. Positive lockup for light backgrounds (manual: "Azul Espacial sobre claro").
logo = (out / "logo" / "logo-horizontal.svg").read_text(encoding="utf-8")
(out / "logo" / "logo-horizontal-positivo.svg").write_text(logo.replace("#FFFFFF", NAVY).replace(CIAN, NAVY), encoding="utf-8")

# 5. Route icons: 48x48 line drawings, cian stroke, no fill.
ICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none" stroke="#00C2E0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{}</svg>\n'
iconos = {
    # database cylinder + map pin
    "postgis": '<ellipse cx="19" cy="11" rx="12" ry="4.5"/><path d="M7 11v22c0 2.5 5.4 4.5 12 4.5"/><path d="M31 11v8"/>'
               '<path d="M7 22c0 2.5 5.4 4.5 12 4.5"/><path d="M36 44s-8-7.5-8-13a8 8 0 0 1 16 0c0 5.5-8 13-8 13z"/><circle cx="36" cy="31" r="2.6"/>',
    # stacked map layers
    "sig-qgis": '<path d="M24 6 42 15 24 24 6 15z"/><path d="m6 24 18 9 18-9"/><path d="m6 33 18 9 18-9"/>',
    # code brackets around a small network
    "python-geoespacial": '<path d="M13 10 4 24l9 14"/><path d="m35 10 9 14-9 14"/><path d="m18 30 6-12 7 8"/>'
                          '<circle cx="18" cy="30" r="2.5"/><circle cx="24" cy="18" r="2.5"/><circle cx="31" cy="26" r="2.5"/>',
    # satellite over ground swath
    "teledeteccion": '<rect x="19" y="8" width="10" height="10" rx="1" transform="rotate(45 24 13)"/><path d="M8 4l7 7M40 4l-7 7"/>'
                     '<path d="M5 9l6-6M43 9l-6-6"/><path d="M18 26l-10 16h32L30 26"/><path d="M14 34h20"/>',
}
(out / "iconos").mkdir(exist_ok=True)
for name, body in iconos.items():
    (out / "iconos" / f"{name}.svg").write_text(ICON.format(body), encoding="utf-8")

# Self-check: every file parses, stays small, and the hero map leaves orange to the CTA.
files = ["mapa-heroe.svg", "nube.svg", "qr-ejemplo.svg", "logo/logo-horizontal-positivo.svg"] + [f"iconos/{n}.svg" for n in iconos]
for f in files:
    txt = (out / f).read_text(encoding="utf-8")
    ET.fromstring(txt)
    assert len(txt.encode()) < 30_000, f
    print("ok", f, len(txt.encode()), "bytes")
assert NARANJA not in mapa and NARANJA not in nube and "#FFFFFF" not in (out / "logo/logo-horizontal-positivo.svg").read_text(encoding="utf-8")
