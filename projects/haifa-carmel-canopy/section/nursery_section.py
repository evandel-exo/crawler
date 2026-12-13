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

LOW, HIGH, BEAM = 5.6, 6.95, 0.40
ROOF = (Y0 - 220) / PX                           # existing roof of the commercial block (~+7.4)
# from the 12.12 ground-floor plan: column rows every ~3.0 m along the section line, first 2.5 m from the
# café wall, roof edge 29.5 m out; across the section the columns are 7.0 m apart (seen beyond the cut)
COLS = [-2.51, -5.53, -8.56, -11.35, -14.37, -17.40, -20.42, -23.44, -26.46]
EDGE = -29.5
WOOD, STEEL, POLY, INK = "#c9965f", "#222", "#59b7d9", "#222"
top = lambda x: HIGH + (HIGH - LOW) * x / -EDGE   # roof falls from the building (+6.95) to the far edge (+5.60)


def pergola(ax, lw=0.8):
    for x in COLS:                                                   # glulam columns with black steel plates
        ax.add_patch(Rectangle((x - .1, 0), .2, top(x) - BEAM, fc=WOOD, ec=INK, lw=lw))
        for y0, h in ((0, .35), (top(x) - BEAM - .45, .45)):
            ax.add_patch(Rectangle((x - .14, y0), .28, h, fc=STEEL, ec=STEEL, lw=0))
        ax.add_patch(Rectangle((x - .1, top(x) - BEAM), .2, BEAM, fc=WOOD, ec=INK, lw=lw, hatch="////"))   # cross beam (cut)
    ax.add_patch(Polygon([(EDGE, top(EDGE)), (0, HIGH), (0, HIGH - BEAM), (EDGE, top(EDGE) - BEAM)],
                         fc=WOOD, ec=INK, lw=lw, alpha=.55))                                   # main beam along the row (seen)
    ax.plot([EDGE, 0], [top(EDGE) + .15, HIGH + .15], color=POLY, lw=lw * 2.4)                 # polycarbonate
    ax.add_patch(Rectangle((EDGE - .3, top(EDGE) - .1), .3, .28, fc="none", ec=STEEL, lw=lw))  # gutter at the low edge
    ax.plot([EDGE - 2, 0], [0, 0], color=INK, lw=1.2)                                          # ground under the nursery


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
for y, s, dy in ((top(EDGE), "+5.60", 0), (HIGH, "+6.95", 0)):
    xx = EDGE - 1.2 if y < 6 else 1.2
    ax.plot([xx - .5, xx + .5], [y, y], color=INK, lw=.6)
    ax.text(xx - .6 if y < 6 else xx + .6, y, s, fontsize=7, ha="right" if y < 6 else "left", va="center")
ax.text(-14.7, -3.2, "משתלה ואזור אירועים מקורה – פרגולה שקופה (29.5 מ')", fontsize=9, ha="center")
ax.text(-14.7, -4.6, "עמודי עץ כל ~3 מ' לפי תכנית קומה 1 · קורות עץ למינציה · גג פוליקרבונט", fontsize=7.5, ha="center", color="#555")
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
ax.add_patch(Polygon([(-.02, HIGH - .85), (-.02, HIGH - .35), (-.42, HIGH - .35), (-.42, HIGH - .43), (-.10, HIGH - .43),
                      (-.10, HIGH - .85)], fc=STEEL, ec=STEEL))                                          # beam sits on this leg                                      # steel angle bracket
for y in (HIGH - .75, HIGH - .55):
    ax.plot([-.02, .22], [y, y], color=STEEL, lw=1.4, ls=(0, (3, 1.5)))                               # chemical anchors M16
xb, slope = -.03, (HIGH - LOW) / 29.5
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
         ((-1.0, HIGH - .2), (-2.5, 7.3), "קורת עץ למינציה 190/400"),
         ((-.06, HIGH - .8), (-2.5, 5.7), "זווית פלדה מעוגנת לקיר\nבברגים כימיים M16"),
         ]
for xy, at, s in notes:
    ax.annotate(s, xy=xy, xytext=at, fontsize=9, ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=.6, color="#555"))
ax.text(1.6, 8.25, "פרט 1 – חיבור הפרגולה לבניין 1:20", fontsize=13, ha="right")
ax.set_xlim(-2.6, 2.6); ax.set_ylim(4.7, 8.4); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(HERE / "detail-1-connection-1-20.png", dpi=300, bbox_inches="tight", facecolor="white")
fig.savefig(HERE / "detail-1-connection-1-20.pdf", bbox_inches="tight", facecolor="white")
print("saved")
