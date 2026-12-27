"""Add construction detail to the group's two Revit-exported sections.

Usage: python3 detail_sections.py <Section_25-12.dxf> <dwgg1.dxf>
Writes section-cross-detailed.dxf and section-long-detailed.dxf (R2018) next to
this script. Everything new is on DET-* layers; the original drawing is untouched.
Coordinates below were measured from the two DXFs (units mm).
"""
import sys
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

OUT = Path(__file__).resolve().parent

LAYERS = {  # name: (aci, lineweight)
    "DET-BUILDUP": (8, 13), "DET-MEMBRANE": (5, 50), "DET-INSUL": (2, 13),
    "DET-FOUND": (7, 35), "DET-FOUND-HID": (8, 18), "DET-STEEL": (1, 25),
    "DET-RAIN": (4, 18), "DET-AXIS": (9, 13), "DET-DIM": (7, 13),
    "DET-TAG": (7, 18), "DET-LEGEND": (7, 13), "DET-LEVEL": (7, 13),
    "DET-CALLOUT": (1, 25), "DET-TITLE": (7, 50),
}
FILL = {"screed": 253, "insul": 51, "finish": 252, "conc": 250, "blind": 254, "gravel": 254}
TH = 220  # text height at 1:100


def setup(doc):
    doc.dxfversion = "R2018"
    doc.header["$INSUNITS"] = 4
    for n, (c, lw) in LAYERS.items():
        if n not in doc.layers:
            doc.layers.add(n, color=c, lineweight=lw)
    if "DET" not in doc.styles:
        doc.styles.add("DET", font="arial.ttf")
    for name, pat in (("DET-HIDDEN", [9.0, 6.0, -3.0]), ("DET-CENTER", [32.0, 20.0, -4.0, 4.0, -4.0])):
        if name not in doc.linetypes:
            doc.linetypes.add(name, pattern=pat, description=name)
    if "DET-100" not in doc.dimstyles:
        ds = doc.dimstyles.add("DET-100")
        for k, v in dict(dimtxt=180, dimasz=0, dimtsz=90, dimexe=100, dimexo=120, dimgap=50,
                         dimdec=0, dimlfac=0.1, dimtad=1, dimjust=0, dimtih=0, dimtoh=0,
                         dimclrd=7, dimclre=7, dimclrt=7, dimtxsty="DET").items():
            ds.dxf.set(k, v)


class D:
    """Drawing helpers bound to one modelspace."""

    def __init__(self, doc):
        self.doc, self.m = doc, doc.modelspace()
        self.tags = []  # (n, text)

    def pl(self, pts, layer, closed=False, **kw):
        return self.m.add_lwpolyline(pts, close=closed, dxfattribs={"layer": layer, **kw})

    def fill(self, pts, layer, color, pattern=None, scale=1.0):
        h = self.m.add_hatch(color=color, dxfattribs={"layer": layer})
        if pattern:
            h.set_pattern_fill(pattern, scale=scale, color=color)
        h.paths.add_polyline_path(pts, is_closed=True)
        return h

    def box(self, x0, y0, x1, y1, layer, color=None, pattern=None, scale=1.0, **kw):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if color is not None:
            self.fill(pts, layer, color, pattern, scale)
        self.pl(pts, layer, closed=True, **kw)

    def txt(self, s, x, y, h=TH, layer="DET-LEGEND", align=TA.LEFT, rot=0):
        t = self.m.add_text(s, height=h, rotation=rot, dxfattribs={"layer": layer, "style": "DET"})
        t.set_placement((x, y), align=align)
        return t

    def tag(self, n, target, at, text=None):
        """Numbered bubble at `at` with a leader to `target`; text goes to the legend."""
        r = 200
        self.m.add_circle(at, r, dxfattribs={"layer": "DET-TAG"})
        self.txt(str(n), at[0], at[1], h=170, layer="DET-TAG", align=TA.MIDDLE_CENTER)
        dx, dy = target[0] - at[0], target[1] - at[1]
        L = (dx * dx + dy * dy) ** 0.5 or 1
        self.m.add_line((at[0] + dx / L * r, at[1] + dy / L * r), target, dxfattribs={"layer": "DET-TAG"})
        self.m.add_circle(target, 35, dxfattribs={"layer": "DET-TAG"})
        self.fill([(target[0] + 35 * c, target[1] + 35 * s) for c, s in
                   ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87))], "DET-TAG", 7)
        if text and all(t[0] != n for t in self.tags):
            self.tags.append((n, text))

    def legend(self, x, y, title):
        self.txt(title, x, y, h=300, layer="DET-TITLE")
        y -= 550
        for n, s in sorted(self.tags):
            self.m.add_circle((x + 200, y + 90), 170, dxfattribs={"layer": "DET-LEGEND"})
            self.txt(str(n), x + 200, y + 90, h=150, align=TA.MIDDLE_CENTER)
            self.txt(s, x + 500, y, h=200)
            y -= 420

    def level(self, x, y, label, right=True):
        self.fill([(x, y), (x - 115, y + 200), (x + 115, y + 200)], "DET-LEVEL", 7)
        self.m.add_line((x - 600 if right else x - 2200, y), (x + 2200 if right else x + 600, y),
                        dxfattribs={"layer": "DET-LEVEL"})
        self.txt(label, x + 200 if right else x - 200, y + 60, h=200, layer="DET-LEVEL",
                 align=TA.LEFT if right else TA.RIGHT)

    def hdims(self, xs, y, base_y):
        for a, b in zip(xs, xs[1:]):
            self.m.add_linear_dim(base=(a, y), p1=(a, base_y), p2=(b, base_y), dimstyle="DET-100",
                                  dxfattribs={"layer": "DET-DIM"}).render()

    def vdims(self, ys, x, base_x):
        for a, b in zip(ys, ys[1:]):
            self.m.add_linear_dim(base=(x, a), p1=(base_x, a), p2=(base_x, b), angle=90,
                                  dimstyle="DET-100", dxfattribs={"layer": "DET-DIM"}).render()

    def axes(self, xs, y_top, y_bub, labels):
        for x, lab in zip(xs, labels):
            self.m.add_line((x, y_bub + 350), (x, y_top),
                            dxfattribs={"layer": "DET-AXIS", "linetype": "DET-CENTER", "ltscale": 25})
            self.m.add_circle((x, y_bub), 350, dxfattribs={"layer": "DET-AXIS"})
            self.txt(lab, x, y_bub, h=280, layer="DET-AXIS", align=TA.MIDDLE_CENTER)

    def callout(self, cx, cy, r, num, ref):
        self.m.add_circle((cx, cy), r, dxfattribs={"layer": "DET-CALLOUT", "linetype": "DET-HIDDEN", "ltscale": 30})
        bx, by = cx + r * 0.75 + 700, cy + r * 0.75 + 500
        self.m.add_line((cx + r * 0.707, cy + r * 0.707), (bx - 350, by), dxfattribs={"layer": "DET-CALLOUT"})
        self.m.add_circle((bx, by), 350, dxfattribs={"layer": "DET-CALLOUT"})
        self.m.add_line((bx - 350, by), (bx + 350, by), dxfattribs={"layer": "DET-CALLOUT"})
        self.txt(f"D{num}", bx, by + 160, h=200, layer="DET-CALLOUT", align=TA.MIDDLE_CENTER)
        self.txt(ref[0], bx, by - 160, h=120, layer="DET-CALLOUT", align=TA.MIDDLE_CENTER)
        self.txt(ref[1], bx + 450, by - 60, h=170, layer="DET-CALLOUT")

    def title(self, x, y, s, scale="1:100"):
        self.txt(s, x, y, h=500, layer="DET-TITLE")
        self.txt(scale, x, y - 600, h=300, layer="DET-TITLE")
        self.m.add_line((x, y - 120), (x + len(s) * 330, y - 120), dxfattribs={"layer": "DET-TITLE", "lineweight": 70})

    # --- construction pieces -------------------------------------------------
    def roof(self, x0, x1, y0):
        """Conventional warm roof on an RC slab whose top is y0. Returns finish level."""
        layers = [(60, "screed", None), (80, "insul", None), (10, None, None), (40, "finish", None)]
        y = y0
        for t, key, _ in layers:
            if key:
                self.box(x0, y, x1, y + t, "DET-INSUL" if key == "insul" else "DET-BUILDUP", FILL[key])
            else:
                self.pl([(x0, y + t / 2), (x1, y + t / 2)], "DET-MEMBRANE")
            y += t
        return y

    def parapet(self, xa, xb, top, roof_top, inner):
        """Membrane upstand on the inner face plus aluminium coping with drips."""
        xi = xb if inner == "right" else xa
        s = 1 if inner == "right" else -1
        up = roof_top + 300
        self.pl([(xi + s * 5, roof_top - 50), (xi + s * 5, up)], "DET-MEMBRANE")
        self.box(min(xi + s * 10, xi + s * 25), up - 60, max(xi + s * 10, xi + s * 25), up, "DET-STEEL")
        self.pl([(xi + s * 25, up + 120), (xi + s * 40, up - 20)], "DET-STEEL")  # sealant bead / flashing
        lo, hi = (xa - 60, xb + 60)
        self.pl([(lo, top - 80), (lo, top + 30 + (0 if inner == "right" else 20)),
                 (hi, top + 30 + (20 if inner == "right" else 0)), (hi, top - 80)], "DET-STEEL")

    def footing(self, xc, w, top, d, hidden=False):
        lay = "DET-FOUND-HID" if hidden else "DET-FOUND"
        kw = {"linetype": "DET-HIDDEN", "ltscale": 15} if hidden else {}
        self.box(xc - w / 2, top - d, xc + w / 2, top, lay, None if hidden else FILL["conc"], **kw)
        self.box(xc - w / 2 - 50, top - d - 50, xc + w / 2 + 50, top - d, lay, None if hidden else FILL["blind"], **kw)

    def subbase(self, x0, x1, y_top):
        """PE sheet + 150 compacted gravel under the ground slab."""
        self.box(x0, y_top - 150, x1, y_top, "DET-FOUND", FILL["gravel"], pattern="GRAVEL", scale=8)
        self.pl([(x0, y_top - 3), (x1, y_top - 3)], "DET-MEMBRANE", lineweight=18)

    def retaining(self, x_face, soil_side, y_top, y_bot):
        """Bituminous waterproofing + dimpled drainage board on the soil face, drain at the heel."""
        s = -1 if soil_side == "left" else 1
        self.pl([(x_face + s * 8, y_top), (x_face + s * 8, y_bot)], "DET-MEMBRANE")
        self.pl([(x_face + s * (40 + 10 * (i % 2)), y_top - i * 100) for i in range(int((y_top - y_bot) / 100) + 1)],
                "DET-BUILDUP")
        px, py = x_face + s * 450, y_bot + 120
        tri = [(x_face + s * 60, y_bot - 50), (x_face + s * 900, y_bot - 50), (x_face + s * 60, y_bot + 700)]
        self.fill(tri, "DET-FOUND", FILL["gravel"], pattern="GRAVEL", scale=8)
        self.pl(tri, "DET-FOUND", closed=True)
        self.m.add_circle((px, py), 80, dxfattribs={"layer": "DET-RAIN"})
        self.m.add_circle((px, py), 65, dxfattribs={"layer": "DET-RAIN"})
        return (px, py)

    def base_plate(self, xc, y0):
        """Steel shoe: 300x15 plate, knife plate into column, 2 visible M16 anchors, 50 mm upstand."""
        self.box(xc - 150, y0, xc + 150, y0 + 15, "DET-STEEL", 1)
        self.box(xc - 6, y0 + 15, xc + 6, y0 + 300, "DET-STEEL", 1)
        for dx in (-100, 100):
            self.pl([(xc + dx, y0 + 45), (xc + dx, y0 - 250)], "DET-STEEL")
            self.box(xc + dx - 25, y0 + 15, xc + dx + 25, y0 + 40, "DET-STEEL")
        for dy in (120, 220):
            self.m.add_circle((xc, y0 + dy), 10, dxfattribs={"layer": "DET-STEEL"})

    def beam_plates(self, xc, y, w=180, h=500):
        """Steel side plates + 4 bolts at a beam/column joint."""
        self.box(xc - w / 2, y - h / 2, xc + w / 2, y + h / 2, "DET-STEEL")
        for dx in (-w / 4, w / 4):
            for dy in (-h / 4, h / 4):
                self.m.add_circle((xc + dx, y + dy), 18, dxfattribs={"layer": "DET-STEEL"})

    def gutter(self, x, y, side):
        """200x150 steel box gutter at a sawtooth low end; downpipe runs down the column."""
        s = 1 if side == "right" else -1
        x0, x1 = sorted((x, x + s * 220))
        self.pl([(x0, y), (x0, y - 160), (x1, y - 160), (x1, y)], "DET-RAIN", lineweight=35)
        return (x0 + x1) / 2


def cross(src):
    doc = ezdxf.readfile(src)
    setup(doc)
    d = D(doc)
    # roofs: exposed +8.00 roof (skylight over the courtyard excluded) and the tower roof
    for x0, x1 in ((65769, 83631), (96699, 99615)):
        rt = d.roof(x0, x1, 8000)
    t_rt = d.roof(99815, 111295, 24500)
    d.parapet(65569, 65769, 9000, rt, "right")
    d.parapet(99615, 99815, 25500, t_rt, "right")
    d.parapet(111295, 111495, 25500, t_rt, "left")
    # foundations
    d.subbase(65769, 111295, -300)
    for xc, w, dd in ((65669, 1400, 600), (111395, 1400, 600)):
        d.footing(xc, w, -300 if xc > 70000 else -324, dd)
    for xc in (72069, 79688, 106916):
        d.footing(xc, 800, -450, 450)
    drainL = d.retaining(65569, "left", 3800, -924)
    drainR = d.retaining(111495, "right", 3300, -900)
    # tags
    T = d.tag
    T(1, (70500, 8170), (69500, 9800), "Roof protective layer - concrete tiles 40 mm")
    T(2, (71500, 8135), (71000, 9800), "Waterproofing - 2 x 4 mm SBS bituminous membrane")
    T(3, (72500, 8100), (72500, 9800), "Thermal insulation - XPS 80 mm")
    T(4, (73500, 8030), (74000, 9800), "Screed to falls 1.5% (avg. 60 mm)")
    T(5, (75000, 7900), (75500, 9800), "RC roof slab 200 mm")
    T(6, (65669, 9030), (64800, 10400), "Aluminium coping with drips + membrane upstand 300 mm")
    T(7, (76500, 3990), (76500, 5000), "Floor finish 20 mm (porcelain / stone)")
    T(8, (77300, 3940), (77500, 5000), "Screed 80 mm on acoustic underlay")
    T(9, (78200, 3800), (78500, 5000), "RC floor slab 200 mm")
    T(10, (77000, 3530), (77300, 2700), "Suspended gypsum ceiling + services void")
    T(11, (70000, -400), (70000, -1600), "Ground slab 200 mm on PE sheet + compacted gravel 150 mm")
    T(12, (65669, -650), (64000, -2200), "RC strip footing 1400x600 on 50 mm blinding")
    T(13, (65561, 2000), (63200, 2600), "RC retaining wall + bituminous waterproofing + drainage board")
    T(14, drainL, (62600, -1500), "Perforated drain pipe 160 in gravel, wrapped in filter fabric")
    T(14, drainR, (113600, -1500))
    T(15, (72069, -650), (73300, -2200), "RC strip footing 800x450 under internal wall")
    T(13, (111503, 1500), (113300, 2200))
    T(12, (111395, -650), (112600, -2600))
    T(1, (104000, 24690), (103500, 26200)); T(3, (105000, 24600), (105000, 26200))
    T(6, (111395, 25530), (112400, 26600))
    # levels, dims, axes
    d.level(64000, rt, f"+{rt / 1000:.2f} roof finish", right=False)
    d.level(64000, -924, "-0.92 u/s footing", right=False)
    ax = [65669, 72069, 79688, 99715, 106916, 111395]
    d.axes(ax, 26000, -6400, "ABCDEF")
    d.hdims(ax, -5300, -4300)
    d.hdims([ax[0], ax[-1]], -5850, -4300)
    d.vdims([-924, 0, 4000, 8000, 9030], 63000, 65569)
    d.vdims([4000, 8000, 11100, 14400, 17700, 21000, 24500, 25530], 113000, 111495)
    # detail callouts
    d.callout(94200, 900, 1700, 1, ("1:5", "Wooden stair / bleachers - see stair detail"))
    d.callout(88300, 700, 1300, 2, ("1:5", "Planter - see waterproofing detail"))
    d.callout(65900, 8600, 1100, 3, ("1:10", "Parapet + roof edge (tags 1-6)"))
    d.legend(57500, 27500, "LEGEND - CROSS SECTION")
    d.title(57500, -8200, "CROSS SECTION - DETAILED")
    doc.saveas(OUT / "section-cross-detailed.dxf")


def long_(src):
    doc = ezdxf.readfile(src)
    setup(doc)
    d = D(doc)
    rt = d.roof(-117714, -81714, 8000)
    d.parapet(-117914, -117714, 9000, rt, "right")
    d.box(-81714, 8000, -81514, 8450, "DET-FOUND", FILL["conc"])  # RC upstand at roof edge next to pergola
    d.parapet(-81714, -81514, 8450, rt, "left")
    # ground + retaining wall at the courtyard stair
    d.subbase(-136014, -54014, -300)
    d.footing(-53914, 1400, -300, 600)
    drain = d.retaining(-53814, "right", 3800, -950)
    # pergola columns: base plates on the finish floor, pad footings below (hidden)
    nursery = [-135845, -128374, -120923]
    court = [-81312, -77852, -74392, -70932, -67776, -64316, -61026, -57566]
    for xc in nursery:
        d.base_plate(xc, 0)
        d.footing(xc, 1200, -300, 600, hidden=True)
    for xc in court:
        d.footing(xc, 1200, -300, 600, hidden=True)
    # nursery sawtooth: plates at each column head, gutter + downpipe at each low end
    d.beam_plates(-135845, 7000, h=450)
    d.beam_plates(-128374, 5700, h=450); d.beam_plates(-120923, 5700, h=450)
    for xc in (-128374, -120923):
        g = d.gutter(xc - 82 - 230, 5640, "right")
        d.pl([(g - 50, 5480), (g - 50, 900)], "DET-RAIN"); d.pl([(g + 50, 5480), (g + 50, 900)], "DET-RAIN")
    # tags
    T = d.tag
    T(1, (-112000, 8170), (-112500, 9900), "Roof protective layer - concrete tiles 40 mm")
    T(2, (-111000, 8135), (-111000, 9900), "Waterproofing - 2 x 4 mm SBS bituminous membrane")
    T(3, (-110000, 8100), (-109500, 9900), "Thermal insulation - XPS 80 mm")
    T(4, (-109000, 8030), (-108000, 9900), "Screed to falls 1.5% (avg. 60 mm)")
    T(5, (-107500, 7900), (-106500, 9900), "RC roof slab 200 mm")
    T(6, (-117814, 9030), (-118600, 10500), "Aluminium coping with drips + membrane upstand 300 mm")
    T(6, (-81614, 8480), (-82600, 10500))
    T(7, (-100000, 3990), (-100500, 5100), "Floor finish 20 mm (porcelain / stone)")
    T(8, (-99000, 3940), (-99000, 5100), "Screed 80 mm on acoustic underlay")
    T(9, (-98000, 3800), (-97500, 5100), "RC floor slab 200 mm")
    T(10, (-96500, 3530), (-96500, 2700), "Suspended gypsum ceiling + services void")
    T(11, (-105000, -400), (-105000, -1700), "Ground slab 200 mm on PE sheet + compacted gravel 150 mm")
    T(12, (-53914, -650), (-52300, -2200), "RC strip footing 1400x600 on 50 mm blinding")
    T(13, (-53806, 2000), (-52000, 2600), "RC retaining wall + bituminous waterproofing + drainage board")
    T(14, drain, (-51700, -1300), "Perforated drain pipe 160 in gravel, wrapped in filter fabric")
    T(16, (-128374, 3000), (-127000, 3600), "Continuous glulam timber column")
    T(17, (-132000, 6370), (-132500, 8200), "Sloping glulam timber beam (sawtooth)")
    T(18, (-131500, 5150), (-133000, 4300), "Steel tension cable 30 mm + steel struts")
    T(19, (-130000, 6480), (-130000, 8200), "Turquoise laminated glazing on aluminium glazing profiles")
    T(20, (-128374, 5700), (-126600, 7600), "Steel connection plates + M16 bolts (see sheet 2)")
    T(21, (-128700, 5600), (-127300, 4700), "Steel box gutter 200x150 + downpipe 100 to planters")
    T(22, (-135845, 10), (-137600, 1500), "Steel shoe: base plate 300x15, knife plate, 4 x M16 anchors")
    T(23, (-128374, -700), (-126600, -1900), "RC pad footing 1200x1200x600 (beyond)")
    T(23, (-77852, -700), (-77852, -1900))
    T(16, (-74392, 2500), (-73200, 3000))
    T(20, (-81312, 7243), (-80300, 10700))
    # levels, dims, axes
    d.level(-119300, rt, f"+{rt / 1000:.2f}", right=False)
    d.level(-137000, 7061, "+7.06 pergola top", right=False)
    d.level(-137000, 5137, "+5.14 column head", right=False)
    d.level(-52000, -950, "-0.95 u/s footing")
    ax = nursery + [-117814, -86247] + court + [-53914]
    d.axes(ax, 10500, -6400, [str(i + 1) for i in range(len(ax))])
    d.hdims(ax, -5300, -4300)
    d.hdims([ax[0], ax[-1]], -5850, -4300)
    d.vdims([0, 4000, 8000, 9030], -119400, -117914)
    d.vdims([0, 5137, 7061], -138500, -135927)
    # detail callouts (sheet 2 details + earlier details)
    d.callout(-57000, 1900, 2300, 1, ("SH.2", "Stone stair + landing - sheet 2, detail 1"))
    d.callout(-81500, 8100, 1300, 2, ("SH.2", "Roof / glulam / glazing junction - sheet 2, detail 2"))
    d.callout(-122600, 400, 1100, 3, ("1:5", "Nursery planter - waterproofing detail"))
    d.callout(-128374, 5800, 900, 4, ("1:20", "Column head + gutter connection"))
    d.legend(-155000, 27500, "LEGEND - LONG SECTION")
    d.title(-155000, -8200, "LONG SECTION - NURSERY / CAFE / COURTYARD - DETAILED")
    doc.saveas(OUT / "section-long-detailed.dxf")


if __name__ == "__main__":
    cross(sys.argv[1])
    long_(sys.argv[2])
