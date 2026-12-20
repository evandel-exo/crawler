"""Planter waterproofing detail (A2 sheet at 1:5) (concrete planter wall + floor slab, garden soil), fragment, section 1:5.
Build-up after the group's reference (bituminous membranes on a concrete planter): primer, APP membrane,
root-resistant membrane, dimpled HDPE protection/drainage sheet, garden soil; membranes turned up above the
soil and fixed with an aluminium profile + bituminous mastic; waterstop in the wall/slab joint.
DXF (mm, R2018) with an A3 layout at 1:5, plus PNG/PDF."""
from pathlib import Path

import ezdxf
from bidi.algorithm import get_display
from ezdxf.enums import TextEntityAlignment as TA

HERE = Path(__file__).parent
WT, ST = 200, 200                 # wall / slab thickness
SOIL, TURN = 650, 200             # soil depth above the slab, membrane up-stand above the soil
XR, YT = 1000, 1150               # fragment extents (break lines)
L1, L2, HD = 4, 5, 20             # APP membrane, root-resistant membrane, dimpled HDPE (dimple height)

doc = ezdxf.new("R2018", setup=True)
doc.units = ezdxf.units.MM
doc.styles.new("HEB", dxfattribs={"font": "arial.ttf"})
for n, c in {"W-CONC": 8, "W-PRIMER": 6, "W-APP": 1, "W-ROOT": 5, "W-HDPE": 4, "W-SOIL": 34, "W-STEEL": 250,
             "W-MASTIC": 3, "W-STOP": 2, "W-DIM": 3, "W-TEXT": 7, "W-BREAK": 8, "W-VPORT": 9}.items():
    doc.layers.add(n, color=c)
doc.layers.get("W-VPORT").off()
doc.dimstyles.new("D5", dxfattribs={"dimtxt": 12, "dimtsz": 6, "dimexe": 6, "dimexo": 6, "dimgap": 4, "dimdec": 0, "dimtad": 1})
msp = doc.modelspace()


def pl(pts, layer, close=False):
    msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})


def hatch(pts, layer, pattern=None, scale=1.0, rgb=None):
    h = msp.add_hatch(dxfattribs={"layer": layer})
    h.set_solid_fill(rgb=rgb) if rgb else h.set_pattern_fill(pattern, scale=scale)
    h.paths.add_polyline_path(pts, is_closed=True)


def label(target, at, s, right=True):
    tx, ty = at
    pl([target, at, (tx + (25 if right else -25), ty)], "W-TEXT")
    msp.add_circle(target, 2.5, dxfattribs={"layer": "W-TEXT"})
    for i, ln in enumerate(s.split("\n")):
        t = msp.add_text(get_display(ln), height=11, dxfattribs={"layer": "W-TEXT", "style": "HEB"})
        t.set_placement((tx + (30 if right else -30), ty + 3 - i * 17), align=TA.BOTTOM_LEFT if right else TA.BOTTOM_RIGHT)


# ---------------------------------------------------------------- concrete wall + slab with a cant at the corner
F = 60                                                                      # cant (fillet) size
conc = [(-WT, -ST), (XR, -ST), (XR, 0), (F, 0), (0, F), (0, YT), (-WT, YT)]
hatch(conc, "W-CONC", "AR-CONC", scale=0.6); pl(conc, "W-CONC", True)
stop = [(-WT / 2 - 10, -40), (-WT / 2 + 10, -40), (-WT / 2 + 10, 60), (-WT / 2 - 10, 60)]
hatch(stop, "W-STOP", rgb=(40, 120, 40)); pl(stop, "W-STOP", True)        # waterstop in the wall/slab joint
pl([(-WT, 0), (-WT / 2 - 10, 0)], "W-CONC"); pl([(-WT / 2 + 10, 0), (0, 0)], "W-CONC")   # cold joint line

# ---------------------------------------------------------------- membranes (follow wall -> cant -> slab)
up = SOIL + TURN


def layer_line(off):
    """Polyline offset `off` mm from the concrete face: up the wall, round the cant, along the slab."""
    return [(off, up), (off, F + off * 0.4), (F + off * 0.4, off), (XR, off)]


pl(layer_line(1), "W-PRIMER")                                               # primer
for off, lay, rgb in ((L1, "W-APP", (190, 40, 40)), (L1 + L2, "W-ROOT", (40, 70, 170))):
    a, b = layer_line(off - (L1 if lay == "W-APP" else L2)), layer_line(off)
    poly = a + b[::-1]
    hatch(poly, lay, rgb=rgb); pl(poly, lay, True)
# dimpled HDPE sheet: zig-zag along wall and slab
o = L1 + L2 + 2
zz = []
for k in range(int((up - 120) / 30)):
    y = up - 20 - k * 30
    zz.append((o + (HD if k % 2 else 0), y))
for k in range(int((XR - 120) / 30)):
    x = 110 + k * 30
    zz.append((x, o + (HD if k % 2 else 0)))
pl(zz, "W-HDPE")
# garden soil
soil = [(o + HD, SOIL), (XR, SOIL), (XR, o + HD), (110, o + HD), (o + HD, 110)]
hatch(soil, "W-SOIL", "EARTH", scale=5); pl([(o + HD, SOIL), (XR, SOIL)], "W-SOIL")
# termination: aluminium profile + screws + mastic above the soil
pl([(L1 + L2 + 3, up - 60), (L1 + L2 + 3, up + 10), (L1 + L2 + 25, up + 25)], "W-STEEL")
for y in (up - 40, up - 10):
    pl([(L1 + L2 + 3, y), (-60, y)], "W-STEEL")
mastic = [(L1 + L2 + 3, up + 10), (L1 + L2 + 25, up + 25), (L1 + L2 + 3, up + 45), (0, up + 45), (0, up + 10)]
hatch(mastic, "W-MASTIC", rgb=(30, 110, 60)); pl(mastic, "W-MASTIC", True)
# plants for reading
for x in (380, 700):
    pl([(x, SOIL), (x, SOIL + 160)], "W-SOIL")
    for d in (-70, 0, 70):
        pl([(x, SOIL + 120), (x + d, SOIL + 200)], "W-SOIL")
# break lines
for (p0, p1) in (((-WT - 40, YT), (40, YT)), ((XR, -ST - 40), (XR, SOIL + 40))):
    (x0, y0), (x1, y1) = p0, p1
    if y0 == y1:
        m = (x0 + x1) / 2; pl([(x0, y0), (m - 20, y0), (m - 8, y0 + 15), (m + 8, y0 - 15), (m + 20, y0), (x1, y0)], "W-BREAK")
    else:
        m = (y0 + y1) / 2; pl([(x0, y0), (x0, m - 20), (x0 - 15, m - 8), (x0 + 15, m + 8), (x0, m + 20), (x0, y1)], "W-BREAK")

# ---------------------------------------------------------------- dimensions
msp.add_linear_dim(base=(-WT - 90, 0), p1=(0, 0), p2=(0, SOIL), angle=90, dimstyle="D5", dxfattribs={"layer": "W-DIM"}).render()
msp.add_linear_dim(base=(-WT - 90, 0), p1=(0, SOIL), p2=(0, up), angle=90, dimstyle="D5", dxfattribs={"layer": "W-DIM"}).render()
msp.add_linear_dim(base=(0, -ST - 80), p1=(-WT, -ST), p2=(0, -ST), dimstyle="D5", dxfattribs={"layer": "W-DIM"}).render()

# ---------------------------------------------------------------- labels
label((L1 + L2 + 12, up + 30), (300, up + 300), "מסטיק ביטומני – איטום עליון")
label((L1 + L2 + 3, up - 20), (300, up + 255), "פרופיל אלומיניום + ברגים")
label((XR - 150, SOIL - 120), (XR + 40, SOIL + 160), "אדמה גננית")
label((o + HD / 2, 450), (XR + 40, SOIL + 100), "יריעת HDPE מחוררת – הגנה וניקוז")
label((L1 + L2 - 2, 330), (XR + 40, SOIL + 40), "יריעה ביטומנית עמידה לשורשים")
label((L1 - 2, 260), (XR + 40, SOIL - 20), "יריעה ביטומנית APP 4 מ\"מ")
label((1, 200), (XR + 40, SOIL - 80), "פריימר ביטומני")
label((F / 2 + 5, F / 2 + 5), (XR + 40, SOIL - 140), "רולקה (חיזוק פינה) מבטון")
label((-WT / 2, 30), (-WT - 60, -ST - 160), "עצר מים בחיבור קיר–רצפה", right=False)
label((-WT / 2, 700), (-WT - 60, 900), "קיר עציץ בטון מזוין", right=False)
label((500, -100), (XR + 40, -100), "רצפת בטון מזוין")
t = msp.add_text(get_display("פרט איטום עציץ / גינה על בטון – קנ\"מ 1:5"), height=22, dxfattribs={"layer": "W-TEXT", "style": "HEB"})
t.set_placement((XR + 400, YT + 60), align=TA.BOTTOM_RIGHT)

# ---------------------------------------------------------------- A3 sheet at 1:5
lay = doc.layouts.new("PLANTER 1-5")
lay.page_setup(size=(594, 420), margins=(0, 0, 0, 0), units="mm")   # A2: the labelled fragment needs it at 1:5
for e in list(lay.query("VIEWPORT"))[1:]:
    lay.delete_entity(e)
lay.add_lwpolyline([(10, 10), (584, 10), (584, 410), (10, 410)], close=True, dxfattribs={"layer": "W-TEXT"})
lay.add_viewport(center=(297, 210), size=(564, 390), view_center_point=(580, 520), view_height=390 * 5, dxfattribs={"layer": "W-VPORT"})
doc.saveas(HERE / "planter-waterproofing-detail.dxf")
assert len(ezdxf.readfile(HERE / "planter-waterproofing-detail.dxf").modelspace().query('*[layer=="W-ROOT"]')) == 2
print("saved")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
fig = plt.figure(figsize=(594 / 25.4, 420 / 25.4)); ax = fig.add_axes([0, 0, 1, 1])
Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(doc.paperspace("PLANTER 1-5"), finalize=True)
ax.set_xlim(0, 594); ax.set_ylim(0, 420); ax.set_aspect("equal")
fig.savefig(HERE / "planter-waterproofing-detail.pdf", facecolor="white")
fig.savefig(HERE / "planter-waterproofing-detail.png", dpi=220, facecolor="white")
