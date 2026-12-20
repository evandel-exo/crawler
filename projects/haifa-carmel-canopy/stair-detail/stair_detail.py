"""Timber stair detail – a fragment of 3 steps (section 1:5), oak treads and risers on battens over a
reinforced-concrete stair. DXF (mm, R2018) with an A3 layout at 1:5, plus a PNG/PDF render."""
from pathlib import Path

import ezdxf
from bidi.algorithm import get_display
from ezdxf.enums import TextEntityAlignment as TA

HERE = Path(__file__).parent
R, G, N = 165, 300, 3                 # riser, going, number of steps in the fragment
T, RB, BAT, NOSE = 40, 20, 25, 30     # tread, riser board, batten height, nosing overhang
GAP = 10                              # riser board -> concrete
XL, XR = -300, N * G + 330            # break lines

doc = ezdxf.new("R2018", setup=True)
doc.units = ezdxf.units.MM
doc.styles.new("HEB", dxfattribs={"font": "arial.ttf"})
for n, c in {"D-CONC": 8, "D-CONC-HATCH": 8, "D-WOOD": 30, "D-WOOD-HATCH": 32, "D-BATTEN": 34, "D-FELT": 5,
             "D-STEEL": 250, "D-LED": 2, "D-DIM": 3, "D-TEXT": 7, "D-BREAK": 8, "D-VPORT": 9}.items():
    doc.layers.add(n, color=c)
doc.layers.get("D-VPORT").off()
doc.dimstyles.new("D5", dxfattribs={"dimtxt": 12, "dimtsz": 6, "dimexe": 6, "dimexo": 6, "dimgap": 4, "dimdec": 0, "dimtad": 1})
msp = doc.modelspace()


def pl(pts, layer, close=True):
    return msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})


def hatch(pts, layer, pattern=None, scale=1.0, angle=0.0, rgb=None):
    h = msp.add_hatch(dxfattribs={"layer": layer})
    if rgb:
        h.set_solid_fill(rgb=rgb)
    else:
        h.set_pattern_fill(pattern, scale=scale, angle=angle)
    h.paths.add_polyline_path(pts, is_closed=True)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def wood(x0, y0, x1, y1):
    p = rect(x0, y0, x1, y1)
    hatch(p, "D-WOOD-HATCH", rgb=(214, 172, 120))
    hatch(p, "D-WOOD-HATCH", "ANSI31", scale=2.5, angle=45 if (y1 - y0) > (x1 - x0) else -45)
    pl(p, "D-WOOD")


def dim(p1, p2, base, vertical=False):
    msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=90 if vertical else 0, dimstyle="D5",
                       dxfattribs={"layer": "D-DIM"}).render()


def label(target, at, s, right=True):
    tx, ty = at
    msp.add_lwpolyline([target, at, (tx + (25 if right else -25), ty)], dxfattribs={"layer": "D-TEXT"})
    msp.add_circle(target, 2.5, dxfattribs={"layer": "D-TEXT"})
    for i, ln in enumerate(s.split("\n")):
        t = msp.add_text(get_display(ln), height=11, dxfattribs={"layer": "D-TEXT", "style": "HEB"})
        t.set_placement((tx + (30 if right else -30), ty + 3 - i * 17), align=TA.BOTTOM_LEFT if right else TA.BOTTOM_RIGHT)


# ---------------------------------------------------------------- concrete stair (existing / cast RC)
top = lambda i: (i + 1) * R - T - BAT                      # concrete tread level under step i
P = [(XL, -T - BAT)]
for i in range(N):
    P += [(i * G + RB + GAP, i * R - T - BAT), (i * G + RB + GAP, top(i))]
waist = lambda x: (x - RB - GAP) * R / G - T - BAT - 150 * (1 + (R / G) ** 2) ** .5
P += [(XR, top(N - 1)), (XR, top(N - 1) - 200)]
x_top = RB + GAP + G * (top(N - 1) - 200 + T + BAT + 150 * (1 + (R / G) ** 2) ** .5) / R
x_bot = RB + GAP + G * (-T - BAT - 200 + T + BAT + 150 * (1 + (R / G) ** 2) ** .5) / R
P += [(x_top, waist(x_top)), (x_bot, waist(x_bot)), (XL, -T - BAT - 200)]
hatch(P, "D-CONC-HATCH", "AR-CONC", scale=0.6)
pl(P, "D-CONC")

# ---------------------------------------------------------------- timber: floor, treads, risers, battens
wood(XL, -T, RB + GAP, 0)                                                  # lower floor finish (oak boards)
for i in range(N):
    x0 = i * G - NOSE
    x1 = (i + 1) * G + RB + GAP if i < N - 1 else XR
    wood(x0, (i + 1) * R - T, x1, (i + 1) * R)                             # oak tread 40 mm with nosing
    wood(i * G, i * R, i * G + RB, (i + 1) * R - T)                        # oak riser 20 mm
    for g in (5, 10):                                                      # anti-slip grooves on the nosing
        pl([(x0 + 10 + g * 2, (i + 1) * R), (x0 + 10 + g * 2, (i + 1) * R - 4)], "D-WOOD", close=False)
    b_xs = (i * G + RB + GAP + 15, (i + 1) * G - 40) if i < N - 1 else (i * G + RB + GAP + 15, (i + 1) * G - 40, (i + 1) * G + 200)
    for bx in b_xs:                                                        # battens 40/25 + plugged screws
        p = rect(bx, top(i), bx + 40, top(i) + BAT); hatch(p, "D-BATTEN", rgb=(190, 150, 100)); pl(p, "D-BATTEN")
        pl([(bx + 20, (i + 1) * R - 8), (bx + 20, top(i) - 60)], "D-STEEL", close=False)
    pl([(i * G + RB + GAP + 55, top(i) + 3), ((i + 1) * G - 40, top(i) + 3)], "D-FELT", close=False)   # acoustic felt
    led = rect(x0 + 8, (i + 1) * R - T - 14, x0 + 26, (i + 1) * R - T); hatch(led, "D-LED", rgb=(255, 214, 80)); pl(led, "D-LED")
    pl([(i * G + RB / 2, i * R + 20), (i * G + RB / 2 + 70, i * R + 20)], "D-STEEL", close=False)    # riser screw into concrete
for x in (XL, XR):                                                         # break lines
    y0, y1 = -T - BAT - 260, (N * R + 60 if x == XR else 60)
    m = (y0 + y1) / 2
    pl([(x, y0), (x, m - 20), (x - 15, m - 8), (x + 15, m + 8), (x, m + 20), (x, y1)], "D-BREAK", close=False)

# ---------------------------------------------------------------- dimensions
dim((0, R), (0, 2 * R), (-110, 0), vertical=True)
dim((0, 0), (0, R), (-110, 0), vertical=True)
dim((G - NOSE, 2 * R), (2 * G - NOSE, 2 * R), (0, 2 * R + 70))
dim((2 * G + 60, 3 * R - T), (2 * G + 60, 3 * R), (2 * G + 120, 0), vertical=True)
dim((G - NOSE, 2 * R), (G, 2 * R), (0, 2 * R + 40))
dim((2 * G, 2 * R), (2 * G + RB, 2 * R), (0, 2 * R + 110))

# ---------------------------------------------------------------- labels
label((G + 150, 2 * R - 10), (G - 50, 3 * R + 150), "משטח מדרך – עץ אלון מלא 40 מ\"מ", right=False)
label((G - NOSE + 30, 2 * R - 2), (G - 50, 3 * R + 115), "אף מעוגל 30 מ\"מ + חריצים נגד החלקה", right=False)
label((2 * G + 10, 2 * R + 60), (G - 50, 3 * R + 45), "רום – עץ אלון 20 מ\"מ", right=False)
label((G - NOSE + 17, 2 * R - T - 7), (G - 50, 3 * R + 80), "פס LED שקוע מתחת לאף המדרגה", right=False)
label((G + 70, 2 * R - T - 12), (2 * G + 330, R - 10), "קורות עץ 40/25 @40 ס\"מ\nמעוגנות לבטון בברגים ודיבלים")
label((G + 150, 2 * R - T - BAT + 3), (2 * G + 330, R - 60), "יריעה אקוסטית 3 מ\"מ")
label((2 * G + 60, top(2) - 30), (2 * G + 330, R - 110), "בורג נסתר + פקק עץ")
label((G + 200, R - 120), (2 * G + 330, R - 160), "מדרגות בטון מזוין")
t = msp.add_text(get_display("פרט מדרגות עץ – קנ\"מ 1:5"), height=22, dxfattribs={"layer": "D-TEXT", "style": "HEB"})
t.set_placement((XR, N * R + 230), align=TA.BOTTOM_RIGHT)

# ---------------------------------------------------------------- A3 sheet at 1:5
lay = doc.layouts.new("STAIR 1-5")
lay.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm")
for e in list(lay.query("VIEWPORT"))[1:]:
    lay.delete_entity(e)
lay.add_lwpolyline([(10, 10), (410, 10), (410, 287), (10, 287)], close=True, dxfattribs={"layer": "D-TEXT"})
lay.add_viewport(center=(210, 148), size=(390, 267), view_center_point=(450, 230), view_height=267 * 5, dxfattribs={"layer": "D-VPORT"})
doc.saveas(HERE / "wooden-stair-detail.dxf")
assert len(ezdxf.readfile(HERE / "wooden-stair-detail.dxf").modelspace().query('LWPOLYLINE[layer=="D-WOOD"]')) >= 2 * N + 1
print("saved")

# ---------------------------------------------------------------- render
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); ax = fig.add_axes([0, 0, 1, 1])
Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(doc.paperspace("STAIR 1-5"), finalize=True)
ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.set_aspect("equal")
fig.savefig(HERE / "wooden-stair-detail.pdf", facecolor="white"); fig.savefig(HERE / "wooden-stair-detail.png", dpi=220, facecolor="white")
