"""Section A-A through the nursery as an AutoCAD DXF (mm, R2018): the existing building traced from
existing-section.jpg (7.8 px/m, building face x=283 px = 0, courtyard ground y=278 px = ±0.00), the new
pergola and nursery as in nursery_section.py, detail 1 (pergola -> building) at the side, and an A1 sheet
with the section at 1:250 and the detail at 1:20. The original section image is attached on layer
REF-EXISTING (keep existing-section.jpg next to the DXF)."""
from pathlib import Path

import ezdxf
from bidi.algorithm import get_display
from ezdxf.enums import TextEntityAlignment as TA

HERE = Path(__file__).parent
PX, X0, Y0 = 7.8, 283, 278
M = lambda px, py: ((px - X0) / PX * 1000, (Y0 - py) / PX * 1000)     # image px -> mm
COL_TOP, LOW, HIGH, BEAM = 7300, 5600, 6950, 240
COLS = [-8560, -17400, -26460]          # every third column row of the floor-1 plan (Urban Garden ~9 m truss spans)
EDGE = -29500
CABLE = [(0.03, 300), (.13, 600), (.32, 1050), (.51, 1200), (.69, 1030), (.88, 570), (.97, 100)]
XS = [EDGE] + sorted(COLS) + [0]
ROOF = (Y0 - 220) / PX * 1000

doc = ezdxf.new("R2018", setup=True)
doc.units = ezdxf.units.MM
doc.styles.new("HEB", dxfattribs={"font": "arial.ttf"})
for n, c in {"S-EXIST": 8, "S-EXIST-CUT": 7, "S-GROUND": 7, "S-COLUMN": 30, "S-BEAM": 32, "S-STEEL": 250,
             "S-ROOF": 4, "S-NURSERY": 3, "S-FURN": 34, "S-PEOPLE": 9, "S-DIM": 3, "S-TEXT": 7,
             "REF-EXISTING": 9, "S-VPORT": 9}.items():
    doc.layers.add(n, color=c)
doc.layers.get("S-VPORT").off()
doc.layers.get("REF-EXISTING").off()
msp = doc.modelspace()


def pl(pts, layer, close=False):
    msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})


def box(x0, y0, x1, y1, layer, rgb=None):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if rgb:
        h = msp.add_hatch(dxfattribs={"layer": layer}); h.set_solid_fill(rgb=rgb)
        h.paths.add_polyline_path(pts, is_closed=True)
    pl(pts, layer, True)


def txt(xy, s, h, align=TA.BOTTOM_CENTER, layer="S-TEXT"):
    t = msp.add_text(get_display(s), height=h, dxfattribs={"layer": layer, "style": "HEB"}); t.set_placement(xy, align=align)


def level(x, y, s, left=True):
    pl([(x - 300, y + 450), (x, y), (x + 300, y + 450)], "S-DIM", True)
    pl([(x - 2000 if left else x, y), (x + 2000 if not left else x, y)], "S-DIM")
    txt((x - 2100 if left else x + 2100, y + 100), s, 350, TA.BOTTOM_RIGHT if left else TA.BOTTOM_LEFT)


# ------------------------------------------------ existing building (traced, simplified)
pl([(EDGE - 2000, 0), M(735, 278)], "S-EXIST-CUT")                              # courtyard ground
pl([(EDGE - 2000, -400), M(735, 283)], "S-EXIST-CUT")
pl([M(283, 278), M(283, 218), M(735, 218)], "S-EXIST-CUT")                     # commercial block wall + roof
pl([M(283, 222), M(735, 222)], "S-EXIST-CUT")
pl([M(283, 251), M(600, 251)], "S-EXIST-CUT"); pl([M(283, 254), M(600, 254)], "S-EXIST-CUT")   # gallery slab
box(*M(543, 278), *M(545, 213), "S-EXIST-CUT")                                  # inner wall
pl([M(263, 218), M(263, 30), M(733, 30), M(733, 218)], "S-EXIST")             # tower (seen)
for k in range(1, 9):
    y = 218 - k * 23.5
    pl([M(263, y), M(733, y)], "S-EXIST")
pl([M(690, 278), M(735, 252)], "S-EXIST-CUT")                                  # ramp
pl([M(735, 252), M(1141, 252)], "S-EXIST-CUT"); pl([M(735, 255), M(1141, 255)], "S-EXIST-CUT")   # street level
box(*M(1011, 252), *M(1141, 160), "S-EXIST")                                   # building across the street
for py in (176, 200, 224):
    pl([M(1011, py), M(1141, py)], "S-EXIST")

# ------------------------------------------------ new pergola (Urban Garden sawtooth system)
for x in COLS:
    box(x - 95, 0, x + 95, COL_TOP, "S-COLUMN", (201, 150, 95))                  # glulam blade column 190x1200
    for y0, h in ((0, 350), (LOW - 450, 500), (HIGH - 300, 500)):
        box(x - 140, y0, x + 140, y0 + h, "S-STEEL", (34, 34, 34))              # bolted steel plates
for a, b in zip(XS, XS[1:]):
    xa, xb = a + (95 if a in COLS else 0), b - (95 if b in COLS else 50)
    lo = LOW if a in COLS else HIGH - (HIGH - LOW) * (b - a) / abs(COLS[1] - COLS[0])   # short cantilever at the far edge
    top = lambda t: lo + (HIGH - lo) * t
    pl([(xa, lo), (xb, HIGH), (xb, HIGH - BEAM), (xa, lo - BEAM)], "S-BEAM", True)         # sloping glulam 190x240
    if a in COLS:
        pts = [(xa, lo - BEAM - 50)] + [(xa + (xb - xa) * t, top(t) - BEAM - d) for t, d in CABLE] + [(xb, HIGH - BEAM - 50)]
        pl(pts, "S-STEEL")                                                                   # Ø30 steel cable
        for t, d in CABLE[1:-1]:
            x = xa + (xb - xa) * t
            box(x - 50, top(t) - BEAM - d, x + 50, top(t) - BEAM, "S-BEAM")                 # struts
    for k in range(1, int((xb - xa) / 1000)):                                                # purlins @1.0 m
        x = xa + k * 1000; t = (x - xa) / (xb - xa)
        box(x - 50, top(t), x + 50, top(t) + 120, "S-BEAM")
    pl([(xa + (300 if a in COLS else 0), lo + 140), (xb, HIGH + 140)], "S-ROOF")             # polycarbonate
    box(xa, lo - 50, xa + 300, lo + 200, "S-STEEL")                                          # gutter at the low end
box(-420, HIGH - BEAM - 450, -20, HIGH - BEAM, "S-STEEL")                                     # steel angle on the wall (detail 1)

# ------------------------------------------------ nursery + people
for x0 in (-28600, -25600, -22600, -19600, -16600):
    box(x0, 750, x0 + 2200, 830, "S-NURSERY")
    for dx in (150, 2050):
        pl([(x0 + dx, 0), (x0 + dx, 750)], "S-NURSERY")
    for k in range(5):
        msp.add_circle((x0 + 250 + k * 430, 1050), 200, dxfattribs={"layer": "S-NURSERY"})
for x in (-12900, -9900, -6900, -4000):
    box(x - 450, 720, x + 450, 770, "S-FURN"); pl([(x, 0), (x, 720)], "S-FURN")
    for d in (-750, 750):
        pl([(x + d - 200, 450), (x + d + 200, 450), (x + d + 200, 0)], "S-FURN")
for x in (-14900, -900):
    box(x - 600, 0, x + 600, 600, "S-NURSERY"); pl([(x, 600), (x, 2600)], "S-NURSERY")
    msp.add_circle((x, 3200), 1000, dxfattribs={"layer": "S-NURSERY"})
for x in (-24000, -18000, -11400, -6000, -2300):
    msp.add_circle((x, 1600), 130, dxfattribs={"layer": "S-PEOPLE"})
    pl([(x, 750), (x, 1470)], "S-PEOPLE"); pl([(x - 200, 0), (x, 750), (x + 200, 0)], "S-PEOPLE")

# levels, dimensions, labels
level(EDGE - 1500, LOW, "+5.60"); level(1200, HIGH, "+6.95", left=False)
level(EDGE - 1500, 0, "±0.00"); level(1200, ROOF, "+%.2f" % (ROOF / 1000), left=False)
doc.dimstyles.new("S-250", dxfattribs={"dimtxt": 400, "dimtsz": 200, "dimexe": 200, "dimexo": 200, "dimgap": 100,
                                       "dimdec": 0, "dimlfac": 1, "dimtad": 1})
msp.add_linear_dim(base=(0, -2200), p1=(EDGE, 0), p2=(0, 0), dimstyle="S-250",
                   dxfattribs={"layer": "S-DIM"}).render()
msp.add_circle((0, HIGH - 100), 1100, dxfattribs={"layer": "S-DIM"}); txt((700, HIGH + 1100), "1", 500)
txt((EDGE / 2, -4200), "משתלה ואזור אירועים מקורה – פרגולה שקופה", 500)
txt((40000, 37000), "חתך A-A – מצב מוצע דרך המשתלה 1:250", 1200)

# original section image as a switch-off reference underlay
w, h = 1320, 374
idef = doc.add_image_def(filename="existing-section.jpg", size_in_pixel=(w, h))
msp.add_image(idef, insert=M(0, h), size_in_units=(w / PX * 1000, h / PX * 1000), dxfattribs={"layer": "REF-EXISTING"})

# ------------------------------------------------ detail 1 (1:20) at D0
D0 = (0, -20000)
D = lambda x, y: (D0[0] + x, D0[1] + y - HIGH)                       # detail coords: x mm from wall, y level
def dbox(x0, y0, x1, y1, layer, rgb=None): box(*D(x0, y0), *D(x1, y1), layer, rgb)
dbox(0, 4600, 300, ROOF, "S-EXIST-CUT"); dbox(0, ROOF - 250, 1600, ROOF, "S-EXIST-CUT"); dbox(0, ROOF, 250, ROOF + 350, "S-EXIST-CUT")
for b in ((0, 4600, 300, ROOF), (0, ROOF - 250, 1600, ROOF), (0, ROOF, 250, ROOF + 350)):
    h = msp.add_hatch(dxfattribs={"layer": "S-EXIST-CUT"}); h.set_pattern_fill("AR-CONC", scale=4)
    h.paths.add_polyline_path([D(b[0], b[1]), D(b[2], b[1]), D(b[2], b[3]), D(b[0], b[3])], is_closed=True)
dbox(-40, ROOF + 350, 290, ROOF + 390, "S-STEEL", (120, 120, 120))                                  # coping
pl([D(-20, HIGH - 690), D(-20, HIGH - 190), D(-420, HIGH - 190), D(-420, HIGH - 270), D(-100, HIGH - 270), D(-100, HIGH - 690)], "S-STEEL", True)
for y in (HIGH - 600, HIGH - 400):
    pl([D(-20, y), D(220, y)], "S-STEEL")                                                             # M16 chemical anchors
sl = (HIGH - LOW) / 8500
pl([D(-1600, HIGH - 1600 * sl - BEAM - 500), D(-120, HIGH - 250)], "S-STEEL")   # Ø30 cable to the bracket
pl([D(-1600, HIGH + 50 - 1600 * sl), D(-30, HIGH + 50), D(-30, HIGH + 50 - BEAM), D(-1600, HIGH + 50 - BEAM - 1600 * sl)], "S-BEAM", True)
for x in (-1350, -750):
    y = HIGH + 50 + (x + 30) * sl; dbox(x - 50, y, x + 50, y + 120, "S-BEAM")                         # purlins
py = lambda x: HIGH + 170 + (x + 30) * sl
pl([D(-1600, py(-1600)), D(-20, py(-20))], "S-ROOF")
pl([D(-20, py(-20)), D(-20, ROOF + 300), D(0, ROOF + 300), D(0, ROOF + 370)], "S-STEEL")             # flashing under the coping
for (x, y), s in (((1000, 5300), "קיר בטון קיים"), ((900, ROOF + 150), "גג קיים"), ((-900, HIGH + 450), "פוליקרבונט 16 מ\"מ על מרישי עץ"),
                  ((-900, HIGH - 700), "קורת עץ למינציה 190/240"), ((-1500, HIGH - 1150), "כבל פלדה Ø30"), ((900, HIGH - 700), "זווית פלדה + ברגים כימיים M16"),
                  ((700, ROOF + 600), "פח איטום מתחת לקופינג")):
    txt(D(x, y), s, 70)
txt(D(0, ROOF + 900), "פרט 1 – חיבור הפרגולה לבניין 1:20", 120)

# ------------------------------------------------ A1 sheet
lay = doc.layouts.new("A-A SECTION")
lay.page_setup(size=(841, 594), margins=(0, 0, 0, 0), units="mm")
for e in list(lay.query("VIEWPORT"))[1:]:
    lay.delete_entity(e)
lay.add_lwpolyline([(10, 10), (831, 10), (831, 584), (10, 584)], close=True, dxfattribs={"layer": "S-TEXT"})
v = lay.add_viewport(center=(420, 420), size=(800, 300), view_center_point=(38000, 14000), view_height=300 * 250, dxfattribs={"layer": "S-VPORT"})
v.frozen_layers = ["REF-EXISTING"]
lay.add_viewport(center=(250, 140), size=(300, 220), view_center_point=D(0, HIGH - 300), view_height=220 * 20, dxfattribs={"layer": "S-VPORT"})
for xy, s in (((810, 262), "חתך A-A – 1:250"), ((400, 22), "פרט 1 – 1:20")):
    t = lay.add_text(get_display(s), height=6, dxfattribs={"layer": "S-TEXT", "style": "HEB"}); t.set_placement(xy, align=TA.MIDDLE_RIGHT)
doc.saveas(HERE / "section-A-A-nursery.dxf")

chk = ezdxf.readfile(HERE / "section-A-A-nursery.dxf")
assert len(chk.modelspace().query('LWPOLYLINE[layer=="S-COLUMN"]')) == len(COLS)
print("saved", len(chk.modelspace()))
