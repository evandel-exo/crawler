"""Option B: active ground-floor square under a transparent pergola, after Urban Garden
(taller paralelo + HRBT, Mexico City 2018: glulam blade columns ~20x120 cm, ~12 m bays,
hybrid timber / steel-cable trusses, light roof). Drawn into site-original.dxf (mm) and
laid out on A2 sheets: site 1:500, ground plan 1:100, roof/structure plan 1:100, section 1:50.
Bays here group three site-grid bays (~9.2-10.4 m) so every column stands on the purple grid."""
import math
from pathlib import Path

import ezdxf
from bidi.algorithm import get_display
from ezdxf.enums import TextEntityAlignment as TA

HERE = Path(__file__).parent
doc = ezdxf.readfile(HERE / "site-original.dxf")
doc.dxfversion = "R2018"
msp = doc.modelspace()

O, A = (64114.0, 116696.0), math.radians(6.78)       # purple grid frame (measured, see option_a.py)
U = [64, 2067, 5691, 9404, 12864, 16173, 19764, 23071, 26332, 29592, 32597]
V = [0, 2585, 5885, 9184, 12594, 16004, 19304]
UE, VN = U[-1], V[-1]
CU, CV = [U[0], U[3], U[6], U[9]], [V[0], V[3], V[6]]  # main structural lines (every third grid line)
assert all(8500 < b - a < 11000 for a, b in zip(CU, CU[1:])) and all(8500 < b - a < 11000 for a, b in zip(CV, CV[1:]))


def W(u, v):
    return (O[0] + u * math.cos(A) - v * math.sin(A), O[1] + u * math.sin(A) + v * math.cos(A))


GROUND = {"B-G-PAVING": 8, "B-G-PASSAGE": 41, "B-G-PLANTER": 3, "B-G-TREE": 94, "B-G-FURN": 34, "B-G-STAGE": 32}
ROOF = {"B-R-TRUSS": 30, "B-R-BEAM": 32, "B-R-ROOF": 4}
COMMON = {"B-COLUMN": 7, "B-DIM": 3, "B-SECTION": 7, "B-SECTION-THIN": 8, "B-TITLE": 7, "B-VPORT": 9}
for n, c in {**GROUND, **ROOF, **COMMON}.items():
    if n not in doc.layers:
        doc.layers.add(n, color=c)
doc.layers.get("B-VPORT").off()
if "DASHED" not in doc.linetypes:
    doc.linetypes.add("DASHED", pattern=[12.0, 7.0, -5.0], description="Dashed __ __")
ds = doc.dimstyles.new("B-100", dxfattribs={"dimtxt": 250, "dimtsz": 120, "dimexe": 120, "dimexo": 120,
                                            "dimgap": 80, "dimdec": 0, "dimtad": 1, "dimclrd": 3, "dimclre": 3})
doc.dimstyles.new("B-50", dxfattribs={"dimtxt": 125, "dimtsz": 60, "dimexe": 60, "dimexo": 60,
                                      "dimgap": 40, "dimdec": 0, "dimtad": 1, "dimclrd": 3, "dimclre": 3})


def poly(pts, layer, close=True, frame=True, **kw):
    msp.add_lwpolyline([W(*p) if frame else p for p in pts], close=close, dxfattribs={"layer": layer, **kw})


def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def fill(pts, layer, pattern=None, scale=1.0, rgb=None, frame=True, angle=None):
    h = msp.add_hatch(dxfattribs={"layer": layer})
    if rgb:
        h.set_solid_fill(rgb=rgb)
    else:
        h.set_pattern_fill(pattern, scale=scale, angle=math.degrees(A) if angle is None else angle)
    h.paths.add_polyline_path([W(*p) if frame else p for p in pts], is_closed=True)


def adim(p1, p2, d, style="B-100", frame=True):
    dim = msp.add_aligned_dim(p1=W(*p1) if frame else p1, p2=W(*p2) if frame else p2, distance=d,
                              dimstyle=style, dxfattribs={"layer": "B-DIM"})
    dim.render()


# ================================================================ ground floor: active square
fill(rect(U[0], V[0], UE, VN), "B-G-PAVING", "NET", scale=190)                    # 60/60 paving over the square
passage = rect(U[0], -1200, UE, V[1])                                            # opened passage: existing canopy -> café / building
poly(passage, "B-G-PASSAGE"); fill(passage, "B-G-PASSAGE", "AR-HBONE", scale=8)
for pl in (rect(U[0] + 300, V[1] + 900, U[1], VN - 2400),                       # west planter with seat edge
           rect(U[1] + 900, VN - 1500, U[7], VN - 300)):                         # north planter along the site edge
    poly(pl, "B-G-PLANTER"); fill(pl, "B-G-PLANTER", rgb=(95, 158, 79))
for (u, v) in [(1100, 5000), (1100, 10500), (1100, 15000), (6000, 18200), (11500, 18200), (17000, 18200), (21500, 18200)]:
    msp.add_circle(W(u, v), 1500, dxfattribs={"layer": "B-G-TREE"})
stage = rect(U[7] + 300, 16300, U[9], VN - 300)                         # raised platform for events (+0.30)
poly(stage, "B-G-STAGE"); fill(stage, "B-G-STAGE", "ANSI31", scale=40)
for u in (24600, 27000, 29400, 31600):                                           # café terrace by the building
    for v in (4300, 6900, 9500, 12100):
        msp.add_circle(W(u, v), 400, dxfattribs={"layer": "B-G-FURN"})
        for du in (-700, 700):
            poly(rect(u + du - 200, v - 200, u + du + 200, v + 200), "B-G-FURN")

# ================================================================ structure + transparent roof
roof = rect(U[0] - 600, V[0] - 600, UE, VN + 600)                                # drawn first so the structure sits on top
poly(roof, "B-R-ROOF"); fill(roof, "B-R-ROOF", rgb=(175, 215, 235))             # clear polycarbonate / glass
for u in CU:
    for v in CV:                                                                  # glulam blade columns 200x1200 (long side N-S)
        c = rect(u - 100, v - 600, u + 100, v + 600)
        poly(c, "B-COLUMN"); fill(c, "B-COLUMN", rgb=(205, 160, 105))
for u in CU:                                                                      # main hybrid trusses N-S
    poly(rect(u - 150, V[0] - 600, u + 150, VN + 600), "B-R-TRUSS")
    poly([(u - 150 + 300 * (k % 2), V[0] - 600 + k * (VN + 1200) / 16) for k in range(17)], "B-R-TRUSS", close=False)
for v in CV:                                                                      # main trusses E-W, resting on the building wall
    poly(rect(U[0] - 600, v - 150, UE, v + 150), "B-R-TRUSS")
    poly([(U[0] - 600 + k * (UE + 600) / 24, v - 150 + 300 * (k % 2)) for k in range(25)], "B-R-TRUSS", close=False)
for u in U[1:-1]:
    if u not in CU:
        poly(rect(u - 60, V[0] - 600, u + 60, VN + 600), "B-R-BEAM")             # secondary timber beams
for v in V[1:-1]:
    if v not in CV:
        poly(rect(U[0] - 600, v - 60, UE, v + 60), "B-R-BEAM")

for a, b in zip(CU, CU[1:]):
    adim((a, V[0] - 600), (b, V[0] - 600), 2400)
adim((U[0] - 600, V[0] - 600), (UE, V[0] - 600), 3600)
for a, b in zip(CV, CV[1:]):
    adim((U[0] - 600, a), (U[0] - 600, b), 2400)

# ================================================================ section A-A (N-S, through column line CU[2]) — drawn flat at S0
S0 = (140000.0, 100000.0)
H_COL, H_TR, H_ROOF = 5000, 6200, 6550


def S(x, y):
    return (S0[0] + x, S0[1] + y)


def sp(pts, layer="B-SECTION", close=True):
    msp.add_lwpolyline([S(*p) for p in pts], close=close, dxfattribs={"layer": layer})


def sf(pts, **kw):
    fill([S(*p) for p in pts], frame=False, angle=0, **kw)


sp([(-3500, 0), (VN + 3500, 0)], close=False)
sf(rect(-3500, -300, VN + 3500, 0), layer="B-SECTION-THIN", pattern="EARTH", scale=15)
for v in CV:
    col = rect(v - 600, 0, v + 600, H_COL)
    sp(col); sf(col, layer="B-SECTION", rgb=(205, 160, 105))
    for y0, y1 in ((0, 300), (H_COL - 400, H_COL)):                                 # black steel collars (base shoe / head)
        band = rect(v - 640, y0, v + 640, y1); sp(band); sf(band, layer="B-SECTION", rgb=(30, 30, 30))
    tr = rect(v - 150, H_COL, v + 150, H_TR)                                        # E-W truss cut over the column
    sp(tr); sf(tr, layer="B-SECTION", pattern="ANSI31", scale=10)
sp(rect(-600, H_TR - 200, VN + 600, H_TR))                                          # timber top chord (seen)
for a, b in zip(CV, CV[1:]):                                                         # steel cable under each bay + struts
    m = (a + b) / 2
    sp([(a, H_TR - 250), (m, H_COL - 700), (b, H_TR - 250)], "B-SECTION-THIN", close=False)
    for t in (1 / 3, 2 / 3):
        x = a + (b - a) * t
        y = H_COL - 700 + (H_TR - 250 - (H_COL - 700)) * abs(2 * t - 1)
        sp([(x, y), (x, H_TR - 200)], "B-SECTION-THIN", close=False)
for v in V:                                                                          # secondary beams cut on top of the chord
    if v not in CV:
        b = rect(v - 60, H_TR, v + 60, H_TR + 300); sp(b); sf(b, layer="B-SECTION", rgb=(205, 160, 105))
sp(rect(-600, H_TR + 300, VN + 600, H_ROOF), "B-R-ROOF")                              # clear roof panels
sp([(-3500, 4500), (0, 4500)], "B-SECTION-THIN", close=False)                        # existing canopy edge (assumed height)
msp.query('LWPOLYLINE[layer=="B-SECTION-THIN"]')[-1].dxf.linetype = "DASHED"
for a, b in ((0, H_COL), (H_COL, H_TR), (H_TR, H_ROOF)):
    d = msp.add_linear_dim(base=S(-2500, 0), p1=S(-600, a), p2=S(-600, b), angle=90, dimstyle="B-50",
                           dxfattribs={"layer": "B-DIM"}); d.render()
for a, b in zip(CV, CV[1:]):
    d = msp.add_linear_dim(base=S(0, -1200), p1=S(a, 0), p2=S(b, 0), dimstyle="B-50", dxfattribs={"layer": "B-DIM"}); d.render()

# section cut line on the plan
for (u, v) in ((CU[2], V[0] - 3000), (CU[2], VN + 3000)):
    msp.add_circle(W(u, v), 600, dxfattribs={"layer": "B-DIM"})
msp.add_line(W(CU[2], V[0] - 2400), W(CU[2], VN + 2400), dxfattribs={"layer": "B-DIM", "linetype": "DASHED"})

# ================================================================ A2 sheets with scaled viewports
ALL_B = list(GROUND) + list(ROOF)


def sheet(name, title, scale, center, frozen=()):
    lay = doc.layouts.new(name)
    lay.page_setup(size=(594, 420), margins=(0, 0, 0, 0), units="mm")
    for e in list(lay.query("VIEWPORT"))[1:]:
        lay.delete_entity(e)
    a = {"layer": "B-TITLE"}
    lay.add_lwpolyline([(10, 10), (584, 10), (584, 410), (10, 410)], close=True, dxfattribs=a)
    lay.add_lwpolyline([(10, 10), (584, 10), (584, 34), (10, 34)], close=True, dxfattribs=a)
    for x in (180, 330, 450):
        lay.add_line((x, 10), (x, 34), dxfattribs=a)
    for (x, s, h) in ((580, "מרכז הכרמל, חיפה – כיכר פעילה ופרגולה שקופה", 3.5), (446, title, 5), (326, f"1:{scale}", 5),
                      (176, "מידות במ\"מ", 3)):
        t = lay.add_text(get_display(s), height=h, dxfattribs={"layer": "B-TITLE", "style": "ARIAL"})
        t.set_placement((x, 22), align=TA.MIDDLE_RIGHT)
    vp = lay.add_viewport(center=(297, 222), size=(564, 370), view_center_point=center, view_height=370 * scale,
                          dxfattribs={"layer": "B-VPORT"})
    vp.frozen_layers = list(frozen)


sheet("B-1 SITE", "תכנית אתר עם ההתערבות", 500, (84000, 96000))
sheet("B-2 GROUND", "קומת קרקע – כיכר פעילה", 100, W(16000, 9000), frozen=list(ROOF))
sheet("B-3 ROOF", "תכנית קונסטרוקציה וגג שקוף", 100, W(16000, 9000), frozen=list(GROUND))
sheet("B-4 SECTION", "חתך A-A", 50, S(VN / 2, 2800), frozen=())
doc.saveas(HERE / "haifa-carmel-option-B.dxf")

chk = ezdxf.readfile(HERE / "haifa-carmel-option-B.dxf")
assert len(chk.modelspace().query('LINE[layer=="A-WALL"]')) == 101                 # existing plan untouched
assert len(chk.modelspace().query('*[layer=="B-COLUMN"]')) == 2 * len(CU) * len(CV)
print("saved", [l.name for l in chk.layouts])
