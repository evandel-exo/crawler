"""Urban Garden pergola (taller paralelo + HRBT, Mexico City 2018) redrawn as a standalone AutoCAD
intervention, in mm, grid corner A1 at (0,0), so it can be moved/rotated onto any plan.
Dimensions measured from the ArchDaily drawings by their scale bars (sec/alz/d1-d3.jpg):
12.0 m grid, 3x3 bays; glulam blade columns 190x1200, top +7.30; sawtooth trusses @2.40 m:
sloping glulam 190x240 from +5.60 to +6.95 with a 30 mm steel cable and 5 struts; double
longitudinal glulam beams at two levels; purlins @1.0 m; polycarbonate roof."""
from pathlib import Path

import ezdxf
from bidi.algorithm import get_display
from ezdxf.enums import TextEntityAlignment as TA

HERE = Path(__file__).parent
G, N = 12000, 3                      # grid and bays
XS = [i * G for i in range(N + 1)]   # truss span direction (axes A-D)
YS = [i * G for i in range(N + 1)]   # longitudinal direction (axes 1-4)
TRUSS = 2400                         # truss spacing along y
COL_T, COL_W, COL_TOP = 190, 1200, 7300
LOW, HIGH = 5600, 6950               # truss bearing levels (top of sloping beam)
BEAM_D = 240
# cable depth below the top beam, as fraction of span (traced from detail 1)
CABLE = [(0.03, 300), (0.13, 600), (0.32, 1050), (0.51, 1200), (0.69, 1030), (0.88, 570), (0.97, 100)]
STRUTS = [0.13, 0.32, 0.51, 0.69, 0.88]
WOOD, STEEL, POLY = (205, 160, 105), (35, 35, 35), (190, 225, 240)

doc = ezdxf.new("R2018", setup=True)
doc.units = ezdxf.units.MM
doc.styles.new("HEB", dxfattribs={"font": "arial.ttf"})
for n, c in {"P-GRID": 1, "P-COLUMN": 30, "P-STEEL": 250, "P-BEAM": 32, "P-TRUSS": 30, "P-CABLE": 8,
             "P-PURLIN": 33, "P-ROOF": 4, "P-GROUND": 8, "P-DIM": 3, "P-TITLE": 7, "P-VPORT": 9}.items():
    doc.layers.add(n, color=c)
doc.layers.get("P-VPORT").off()
doc.layers.get("P-GRID").dxf.linetype = "CENTER"
doc.dimstyles.new("D100", dxfattribs={"dimtxt": 250, "dimtsz": 120, "dimexe": 120, "dimexo": 120, "dimgap": 80, "dimdec": 0, "dimtad": 1})
doc.dimstyles.new("D50", dxfattribs={"dimtxt": 125, "dimtsz": 60, "dimexe": 60, "dimexo": 60, "dimgap": 40, "dimdec": 0, "dimtad": 1})
msp = doc.modelspace()


def pl(pts, layer, close=True, o=(0, 0)):
    msp.add_lwpolyline([(x + o[0], y + o[1]) for x, y in pts], close=close, dxfattribs={"layer": layer})


def box(x0, y0, x1, y1, layer, rgb=None, o=(0, 0)):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if rgb:
        h = msp.add_hatch(dxfattribs={"layer": layer}); h.set_solid_fill(rgb=rgb)
        h.paths.add_polyline_path([(x + o[0], y + o[1]) for x, y in pts], is_closed=True)
    pl(pts, layer, o=o)


def dim(p1, p2, base, style, vertical=False):
    msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=90 if vertical else 0, dimstyle=style,
                       dxfattribs={"layer": "P-DIM"}).render()


def bubble(c, s, r=500):
    msp.add_circle(c, r, dxfattribs={"layer": "P-GRID"})
    t = msp.add_text(s, height=r, dxfattribs={"layer": "P-GRID", "style": "HEB"}); t.set_placement(c, align=TA.MIDDLE_CENTER)


# ===================================================================== PLAN (roof / structure), origin = A1
E = COL_W / 2
box(-300, -E - 300, XS[-1] + 300, YS[-1] + E + 300, "P-ROOF", POLY)                     # polycarbonate roof
for x in XS:                                                                            # double longitudinal beams clamp the columns
    for s in (-1, 1):
        box(x + s * COL_T / 2, -E, x + s * (COL_T / 2 + 190), YS[-1] + E, "P-BEAM", WOOD)
for a, b in zip(XS, XS[1:]):
    for k in range(int(YS[-1] / TRUSS) + 1):                                            # sawtooth trusses @2.4 m
        y = k * TRUSS
        box(a + COL_T / 2 + 190, y - 95, b - COL_T / 2 - 190, y + 95, "P-TRUSS")
        msp.add_line((a + 400, y), (b - 400, y), dxfattribs={"layer": "P-CABLE", "linetype": "DASHED"})
    for k in range(1, 12):                                                              # purlins @1.0 m
        msp.add_line((a + k * 1000, -E), (a + k * 1000, YS[-1] + E), dxfattribs={"layer": "P-PURLIN"})
    msp.add_line((a + 500, -E), (a + 500, YS[-1] + E), dxfattribs={"layer": "P-STEEL"})   # gutter at the low end
for x in XS:
    for y in YS:
        box(x - COL_T / 2, y - E, x + COL_T / 2, y + E, "P-COLUMN", (120, 80, 40))
for i, x in enumerate(XS):                                                              # grid + bubbles
    msp.add_line((x, -4000), (x, YS[-1] + 3000), dxfattribs={"layer": "P-GRID"}); bubble((x, -4600), "ABCD"[i])
for j, y in enumerate(YS):
    msp.add_line((-3000, y), (XS[-1] + 3000, y), dxfattribs={"layer": "P-GRID"}); bubble((-3600, y), str(j + 1))
for a, b in zip(XS, XS[1:]):
    dim((a, -E), (b, -E), (0, -2600), "D100")
dim((XS[0], -E), (XS[-1], -E), (0, -3400), "D100")
for a, b in zip(YS, YS[1:]):
    dim((XS[-1], a), (XS[-1], b), (XS[-1] + 2200, 0), "D100", vertical=True)
dim((XS[-1], YS[0]), (XS[-1], YS[0] + TRUSS), (XS[-1] + 1400, 0), "D100", vertical=True)
for (x, y) in ((XS[1] + G / 2, -1600), (XS[1] + G / 2, YS[-1] + 1600)):                # section marks on the plan
    msp.add_circle((x, y), 450, dxfattribs={"layer": "P-DIM"})
msp.add_line((XS[1] + G / 2, -1150), (XS[1] + G / 2, YS[-1] + 1150), dxfattribs={"layer": "P-DIM", "linetype": "DASHED"})
for (x, y) in ((-1600, YS[1] + 1200), (XS[-1] + 1600, YS[1] + 1200)):
    msp.add_circle((x, y), 450, dxfattribs={"layer": "P-DIM"})
msp.add_line((-1150, YS[1] + 1200), (XS[-1] + 1150, YS[1] + 1200), dxfattribs={"layer": "P-DIM", "linetype": "DASHED"})


# ===================================================================== SECTION A-A (across the trusses) at SA
SA = (0, -30000)


def column_elev(x, w, o):
    box(x - w / 2, 0, x + w / 2, COL_TOP, "P-COLUMN", WOOD, o=o)
    for y0, y1 in ((0, 350), (LOW - 450, LOW + 50), (HIGH - 300, HIGH + 200)):            # bolted steel plates
        box(x - w / 2 - 20, y0, x + w / 2 + 20, y1, "P-STEEL", STEEL, o=o)
    for dx in (-w / 4, 0, w / 4):                                                        # anchor bolts into the footing
        pl([(x + dx, 0), (x + dx, -450)], "P-STEEL", close=False, o=o)


pl([(-3000, 0), (XS[-1] + 3000, 0)], "P-GROUND", close=False, o=SA)
box(-3000, -600, XS[-1] + 3000, 0, "P-GROUND", (110, 110, 110), o=SA)
for x in XS:
    column_elev(x, COL_T, SA)
for a, b in zip(XS, XS[1:]):
    xa, xb = a + COL_T / 2, b - COL_T / 2
    top = lambda t: LOW + (HIGH - LOW) * t
    pl([(xa, LOW), (xb, HIGH), (xb, HIGH - BEAM_D), (xa, LOW - BEAM_D)], "P-TRUSS", o=SA)    # sloping glulam 190x240
    pts = [(xa, LOW - BEAM_D - 50)] + [(xa + (xb - xa) * t, top(t) - BEAM_D - d) for t, d in CABLE] + [(xb, HIGH - BEAM_D - 50)]
    pl(pts, "P-CABLE", close=False, o=SA)                                                 # Ø30 steel cable
    for t in STRUTS:
        x = xa + (xb - xa) * t
        d = dict(CABLE)[t] if t in dict(CABLE) else 1000
        pl([(x - 50, top(t) - BEAM_D), (x + 50, top(t) - BEAM_D), (x + 50, top(t) - BEAM_D - d), (x - 50, top(t) - BEAM_D - d)], "P-TRUSS", o=SA)
    for k in range(1, 12):                                                                # purlins (cut) + polycarbonate
        x = a + k * 1000; t = (x - xa) / (xb - xa)
        if 0.02 < t < 0.98:
            pl([(x - 50, top(t)), (x + 50, top(t)), (x + 50, top(t) + 120), (x - 50, top(t) + 120)], "P-PURLIN", o=SA)
    pl([(xa + 300, LOW + 140), (xb, HIGH + 140)], "P-ROOF", close=False, o=SA)
    pl([(xa, LOW + 300), (xa, LOW - 50), (xa + 300, LOW - 50), (xa + 300, LOW + 140)], "P-STEEL", close=False, o=SA)  # gutter
o = SA
dim((o[0] - 1000, o[1]), (o[0] - 1000, o[1] + LOW), (o[0] - 2000, 0), "D50", vertical=True)
dim((o[0] - 1000, o[1] + LOW), (o[0] - 1000, o[1] + HIGH), (o[0] - 2000, 0), "D50", vertical=True)
dim((o[0] - 1000, o[1] + HIGH), (o[0] - 1000, o[1] + COL_TOP), (o[0] - 2000, 0), "D50", vertical=True)
for a, b in zip(XS, XS[1:]):
    dim((o[0] + a, o[1]), (o[0] + b, o[1]), (0, o[1] - 1300), "D50")

# ===================================================================== SECTION B-B (along the beams) at SB
SB = (0, -45000)
pl([(-3000, 0), (YS[-1] + 3000, 0)], "P-GROUND", close=False, o=SB)
box(-3000, -600, YS[-1] + 3000, 0, "P-GROUND", (110, 110, 110), o=SB)
for y in YS:
    column_elev(y, COL_W, SB)
for (lvl, d) in ((LOW - BEAM_D - 200, 400), (HIGH - 400, 400)):                         # lower + upper longitudinal beams
    box(-COL_W / 2, lvl, YS[-1] + COL_W / 2, lvl + d, "P-BEAM", WOOD, o=SB)
for k in range(int(YS[-1] / TRUSS) + 1):                                                 # bolted plates where trusses bear
    y = k * TRUSS
    for (lvl, d) in ((LOW - BEAM_D - 200, 400), (HIGH - 400, 400)):
        box(y - 300, lvl - 20, y + 300, lvl + d + 20, "P-STEEL", o=SB)
for y in YS:                                                                             # knee braces next to the columns
    for s in (-1, 1):
        if 0 <= y + s * 1500 <= YS[-1]:
            pl([(y + s * COL_W / 2, LOW - 600), (y + s * 1500, HIGH - 400)], "P-STEEL", close=False, o=SB)
o = SB
for a, b in zip(YS, YS[1:]):
    dim((o[0] + a, o[1]), (o[0] + b, o[1]), (0, o[1] - 1300), "D50")
dim((o[0] - COL_W / 2, o[1]), (o[0] + COL_W / 2, o[1]), (0, o[1] - 2100), "D50")
dim((o[0] - 1500, o[1]), (o[0] - 1500, o[1] + COL_TOP), (o[0] - 2500, 0), "D50", vertical=True)


# ===================================================================== A1 sheets
def sheet(name, title, views):
    lay = doc.layouts.new(name)
    lay.page_setup(size=(841, 594), margins=(0, 0, 0, 0), units="mm")
    for e in list(lay.query("VIEWPORT"))[1:]:
        lay.delete_entity(e)
    a = {"layer": "P-TITLE"}
    lay.add_lwpolyline([(10, 10), (831, 10), (831, 584), (10, 584)], close=True, dxfattribs=a)
    lay.add_lwpolyline([(10, 10), (831, 10), (831, 36), (10, 36)], close=True, dxfattribs=a)
    for x, s, h in ((826, "פרגולה – Urban Garden (taller paralelo + HRBT) – שרטוט חוזר", 4), (480, title, 6)):
        t = lay.add_text(get_display(s), height=h, dxfattribs={"layer": "P-TITLE", "style": "HEB"}); t.set_placement((x, 23), align=TA.MIDDLE_RIGHT)
    for (pc, sz, mc, sc, cap) in views:
        lay.add_viewport(center=pc, size=sz, view_center_point=mc, view_height=sz[1] * sc, dxfattribs={"layer": "P-VPORT"})
        t = lay.add_text(get_display(cap), height=5, dxfattribs={"layer": "P-TITLE", "style": "HEB"})
        t.set_placement((pc[0] + sz[0] / 2, pc[1] - sz[1] / 2 - 7), align=TA.MIDDLE_RIGHT)


sheet("P-1 PLAN", "תכנית קונסטרוקציה וגג", [((420, 315), (800, 520), (XS[-1] / 2, YS[-1] / 2 - 700), 100, "תכנית – קנ\"מ 1:100")])
sheet("P-2 SECTIONS", "חתכים", [((420, 430), (800, 230), (XS[-1] / 2, SA[1] + 3300), 50, "חתך A-A – קנ\"מ 1:50"),
                               ((420, 165), (800, 230), (YS[-1] / 2, SB[1] + 3300), 50, "חתך B-B – קנ\"מ 1:50")])
doc.saveas(HERE / "urban-garden-pergola.dxf")

chk = ezdxf.readfile(HERE / "urban-garden-pergola.dxf").modelspace()
assert len(chk.query('LWPOLYLINE[layer=="P-COLUMN"]')) == 16 + 8                       # 16 in plan + 4+4 in sections
print("saved", len(chk))
