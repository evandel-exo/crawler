"""Proposed section 1:250 through the nursery: the transparent pergola (Urban Garden system) drawn
over the group's existing section, plus a 1:20 detail of where the pergola meets the building.
Scale of existing-section.jpg: 7.8 px/m (from floor spacing / cars); building face x=283 px, ground y=278 px."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
PX, X0, Y0 = 7.8, 283, 278                       # px per m, building face, ground line
img = Image.open(HERE / "existing-section.jpg").convert("RGB")
ImageDraw.Draw(img).rectangle((0, 222, 280, 283), fill="white")
ImageDraw.Draw(img).rectangle((1000, 50, 1300, 110), fill="white")   # old "existing section" title      # remove the old trees on the nursery plot
W, H = img.size
ext = (-X0 / PX, (W - X0) / PX, -(H - Y0) / PX, Y0 / PX)              # image extent in metres

COL_TOP, LOW, HIGH, BEAM = 7.3, 5.6, 6.95, 0.24
ROOF = (Y0 - 220) / PX                           # existing roof of the commercial block (~+7.4)
# Urban Garden system (ArchDaily): sawtooth glulam trusses with a steel cable and 5 struts, blade columns.
# Columns stand on every third column row of the 12.12 floor-1 plan (rows ~3 m apart), so the truss
# spans are ~9 m; the first truss rests on the building wall, the roof ends 29.5 m out.
COLS = [-8.56, -17.40, -26.46]
EDGE = -29.5
CABLE = [(0.03, .30), (.13, .60), (.32, 1.05), (.51, 1.20), (.69, 1.03), (.88, .57), (.97, .10)]
WOOD, STEEL, POLY, INK = "#c9965f", "#222", "#59b7d9", "#222"


def bays():
    xs = [EDGE] + sorted(COLS) + [0.0]
    return list(zip(xs, xs[1:]))


def pergola(ax, lw=0.8):
    for x in COLS:                                                   # glulam blade columns, steel plates
        ax.add_patch(Rectangle((x - .1, 0), .2, COL_TOP, fc=WOOD, ec=INK, lw=lw))
        for y0, h in ((0, .35), (LOW - .45, .5), (HIGH - .3, .5)):
            ax.add_patch(Rectangle((x - .14, y0), .28, h, fc=STEEL, ec=STEEL, lw=0))
    for a, b in bays():
        xa, xb = a + (.1 if a in COLS else 0), b - (.1 if b in COLS else .05)
        lo = LOW if a in COLS else HIGH - (HIGH - LOW) * (b - a) / abs(COLS[1] - COLS[0])   # short cantilever at the far edge
        top = lambda t: lo + (HIGH - lo) * t
        ax.add_patch(Polygon([(xa, lo), (xb, HIGH), (xb, HIGH - BEAM), (xa, lo - BEAM)], fc=WOOD, ec=INK, lw=lw))
        if a in COLS:                                                # cable + struts only on the full bays
            pts = [(xa, lo - BEAM - .05)] + [(xa + (xb - xa) * t, top(t) - BEAM - d) for t, d in CABLE] + [(xb, HIGH - BEAM - .05)]
            ax.plot(*zip(*pts), color="#666", lw=lw * .8)
            for t, d in CABLE[1:-1]:
                x = xa + (xb - xa) * t
                ax.plot([x, x], [top(t) - BEAM, top(t) - BEAM - d], color=INK, lw=lw)
        ax.plot([xa + (.3 if a in COLS else 0), xb], [lo + .15, HIGH + .15], color=POLY, lw=lw * 2.2)   # polycarbonate
        ax.add_patch(Rectangle((xa, lo - .05), .3, .25, fc="none", ec=STEEL, lw=lw))                    # gutter at the low end
    ax.plot([EDGE - 2, 0], [0, 0], color=INK, lw=1.2)


def nursery(ax):
    for x0 in (-28.6, -25.6, -22.6, -19.6, -16.6):                                    # plant tables + plants
        ax.add_patch(Rectangle((x0, .75), 2.2, .08, fc="#8a6a4a", ec=INK, lw=.5))
        ax.plot([x0 + .15, x0 + .15], [0, .75], color=INK, lw=.5); ax.plot([x0 + 2.05, x0 + 2.05], [0, .75], color=INK, lw=.5)
        for k in range(5):
            ax.add_patch(Circle((x0 + .25 + k * .43, 1.05), .2, fc="#7fae6a", ec="#3f6b33", lw=.4))
    for x in (-12.9, -9.9, -6.9, -4.0):                                               # café / outdoor seating
        ax.add_patch(Rectangle((x - .45, .72), .9, .05, fc="#8a6a4a", ec=INK, lw=.5)); ax.plot([x, x], [0, .72], color=INK, lw=.6)
        for d in (-.75, .75):
            ax.plot([x + d - .2, x + d + .2, x + d + .2], [.45, .45, 0], color=INK, lw=.5)
    for x in (-14.9, -0.9):                                                            # trees in big planters
        ax.add_patch(Rectangle((x - .6, 0), 1.2, .6, fc="#bbb", ec=INK, lw=.5))
        ax.plot([x, x], [.6, 2.6], color="#5a4632", lw=1)
        ax.add_patch(Circle((x, 3.2), 1.0, fc="#9cc488", ec="#3f6b33", lw=.5, alpha=.9))
    for x in (-24.0, -18.0, -11.4, -6.0, -2.3):                                         # people for scale
        ax.add_patch(Circle((x, 1.6), .13, fc="none", ec=INK, lw=.6))
        ax.plot([x, x], [.75, 1.47], color=INK, lw=.8)
        ax.plot([x - .2, x, x + .2], [0, .75, 0], color=INK, lw=.8)


# ---------------------------------------------------------------- section 1:250
fig, ax = plt.subplots(figsize=(16, 4.9))
ax.imshow(img, extent=ext)
pergola(ax)
nursery(ax)
ax.add_patch(Circle((0, HIGH - .1), 1.1, fill=False, ec="#c0392b", lw=1.2, ls="--"))   # connection detail call-out
ax.text(.6, HIGH + 1.1, "1", color="#c0392b", fontsize=11, weight="bold")
for y, s, dy in ((LOW, "+5.60", 0), (HIGH, "+6.95", 0)):
    xx = EDGE - 1.2 if y < 6 else 1.2
    ax.plot([xx - .5, xx + .5], [y, y], color=INK, lw=.6)
    ax.text(xx - .6 if y < 6 else xx + .6, y, s, fontsize=7, ha="right" if y < 6 else "left", va="center")
ax.text(-14.7, -3.2, "משתלה ואזור אירועים מקורה – פרגולה שקופה (29.5 מ')", fontsize=9, ha="center")
ax.text(-14.7, -4.6, "מערכת Urban Garden: עמודי עץ למינציה · מסבכי \"שן מסור\" עם כבל פלדה · גג פוליקרבונט", fontsize=7.5, ha="center", color="#555")
ax.set_xlim(-33, ext[1]); ax.set_ylim(-5.4, ext[3]); ax.set_aspect("equal"); ax.axis("off")
ax.text(ext[1] - 2, ext[3] - 2, "חתך A-A – מצב מוצע דרך המשתלה 1:250", fontsize=14, ha="right", va="top")
fig.savefig(HERE / "nursery-section-1-250.png", dpi=300, bbox_inches="tight", facecolor="white")
fig.savefig(HERE / "nursery-section-1-250.pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------- detail 1: pergola meets the building, 1:20
fig, ax = plt.subplots(figsize=(8, 8))
ax.add_patch(Rectangle((0, 4.6), .3, ROOF - 4.6, fc="#e6e6e6", ec=INK, lw=1.2, hatch="..."))      # existing concrete wall
ax.add_patch(Rectangle((0, ROOF - .25), 1.6, .25, fc="#e6e6e6", ec=INK, lw=1.2, hatch="..."))      # existing roof slab
ax.add_patch(Rectangle((0, ROOF), .25, .35, fc="#e6e6e6", ec=INK, lw=1.2, hatch="..."))            # parapet
ax.add_patch(Rectangle((-.04, ROOF + .35), .33, .04, fc="#888", ec=INK, lw=.8))                     # coping
ax.add_patch(Polygon([(-.02, HIGH - .69), (-.02, HIGH - .19), (-.42, HIGH - .19), (-.42, HIGH - .27), (-.10, HIGH - .27),
                      (-.10, HIGH - .69)], fc=STEEL, ec=STEEL))                                          # beam sits on this leg                                      # steel angle bracket
for y in (HIGH - .6, HIGH - .4):
    ax.plot([-.02, .22], [y, y], color=STEEL, lw=1.4, ls=(0, (3, 1.5)))                               # chemical anchors M16
xb, slope = -.03, (HIGH - LOW) / 8.5
ax.add_patch(Polygon([(-1.6, HIGH - 1.6 * slope + .05), (xb, HIGH + .05), (xb, HIGH + .05 - BEAM), (-1.6, HIGH - 1.6 * slope + .05 - BEAM)],
                     fc=WOOD, ec=INK, lw=1))                                                          # glulam beam 190x240
for x in (-1.35, -.75):                                                                                # purlins 100x120
    y = HIGH + .05 + (x - xb) * slope
    ax.add_patch(Rectangle((x - .05, y), .1, .12, fc=WOOD, ec=INK, lw=.8))
py = lambda x: HIGH + .05 + .12 + (x - xb) * slope
ax.plot([-1.6, -.02], [py(-1.6), py(-.02)], color=POLY, lw=3)                                         # polycarbonate 16 mm
ax.plot([-.02, -.02, .0, .0], [py(-.02), ROOF + .30, ROOF + .30, ROOF + .37], color="#444", lw=1.4)  # flashing up under the coping
ax.add_patch(Circle((-.02, py(-.02) + .02), .025, fc="#111"))                                         # sealant
notes = [((.15, 5.4), (1.0, 5.4), "קיר בטון קיים"), ((1.2, ROOF - .12), (1.0, ROOF - .7), "גג קיים"),
         ((.12, ROOF + .39), (1.0, ROOF + .55), "קופינג קיים"), ((0, ROOF + .2), (1.0, ROOF + .15), "פח איטום מתחת לקופינג"),
         ((-.75, py(-.75) + .02), (-2.5, 7.75), "פוליקרבונט 16 מ\"מ על מרישי עץ"),
         ((-1.0, HIGH - .2), (-2.5, 7.3), "קורת עץ למינציה 190/240"),
         ((-.06, HIGH - .6), (1.0, 6.0), "זווית פלדה מעוגנת לקיר\nבברגים כימיים M16"),
         ((-1.2, HIGH - .75), (-2.5, 5.3), "כבל פלדה Ø30")]
ax.plot([-1.6, -.12], [HIGH - 1.6 * slope + .05 - BEAM - .55, HIGH - .25], color="#555", lw=1.6)   # Ø30 cable to the bracket
for xy, at, s in notes:
    ax.annotate(s, xy=xy, xytext=at, fontsize=9, ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=.6, color="#555"))
ax.text(1.6, 8.25, "פרט 1 – חיבור הפרגולה לבניין 1:20", fontsize=13, ha="right")
ax.set_xlim(-2.6, 2.6); ax.set_ylim(4.7, 8.4); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(HERE / "detail-1-connection-1-20.png", dpi=300, bbox_inches="tight", facecolor="white")
fig.savefig(HERE / "detail-1-connection-1-20.pdf", bbox_inches="tight", facecolor="white")
print("saved")
