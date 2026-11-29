"""Same solution as beams.py, laid out as worked notes (black ink on cream paper), one exercise per page:
pasted beam sketch, boxed results, and V/M diagrams aligned under the beam with vertical guide lines."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

from beams import BEAMS, VM, check, keypoints, reactions

HERE = Path(__file__).parent
PAPER, INK = "#f7f2e4", "#111111"
plt.rcParams.update({"text.color": INK, "axes.edgecolor": INK, "xtick.color": INK, "ytick.color": INK})
# sketch crop + pixel x of beam start / end inside the crop, to align the diagrams under it
SKETCH = {"ex1": ("b1.png", 37, 492), "ex2a": ("b2a.png", 43, 295), "ex2b": ("b2b.png", 58, 282), "ex2c": ("b2c.png", 39, 555)}


def page():
    fig = plt.figure(figsize=(6.3, 8.2)); fig.patch.set_facecolor(PAPER)
    return fig


def T(fig, x, y, s, size=10, box=False, ha="right", **kw):
    fig.text(x, y, s, fontsize=size, ha=ha, va="top", color=INK,
             bbox=dict(boxstyle="square,pad=0.3", ec=INK, fc="none", lw=1.2) if box else None, **kw)


def lines(fig, x, y, rows, size=9.5, dy=0.032, ha="left"):
    for i, r in enumerate(rows):
        box = r.startswith("[") and r.endswith("]")
        T(fig, x, y - i * dy, r.strip("[]"), size, box=box, ha=ha)
    return y - len(rows) * dy


def sketch(fig, name, rect):
    ax = fig.add_axes(rect); ax.imshow(Image.open(HERE / SKETCH[name][0])); ax.axis("off")


def diagrams(fig, name, top=0.62, left=0.05, width=0.6):
    """Beam sketch + V + M stacked on one x-axis, with guide lines through every key point."""
    b = BEAMS[name]; img, p0, p1 = SKETCH[name]; L = b["span"][1] - b["span"][0]
    im = Image.open(HERE / img); w, h = im.size; k = L / (p1 - p0)
    ext = (-p0 * k, (w - p0) * k, -h * k * 0.55, 0)
    x, V, M = check(b)
    axs = [fig.add_axes([left, top - i * 0.25 + 0.02, width, 0.23 if i else 0.2]) for i in range(3)]
    axs[0].imshow(im, extent=ext, aspect="auto"); axs[0].axis("off")
    for a, Y, lab in ((axs[1], V, "V"), (axs[2], M, "M")):
        a.set_facecolor(PAPER); a.axhline(0, color=INK, lw=1); a.plot(x, Y, color=INK, lw=1.4)
        a.fill_between(x, Y, facecolor=PAPER, hatch="////", edgecolor="#777", lw=0)
        a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
        a.text(ext[0], 0, lab, fontsize=11, ha="right", va="center", weight="bold"); a.margins(y=0.25)
        a.set_xlim(ext[0], ext[1])
    for a in axs:
        a.set_xlim(ext[0], ext[1])
    for xp in keypoints(b):
        for a in axs[1:]:
            a.axvline(xp, color="#555", lw=0.7)
        axs[0].axvline(xp, color="#555", lw=0.7, ymin=0, ymax=0.35)
        vl, vr = VM(b, xp - 1e-6)[0], VM(b, xp + 1e-6)[0]
        for sg, v in ([(1, vr)] if abs(vl - vr) < 1e-6 else [(-1, vl), (1, vr)]):
            if b["span"][0] <= xp + sg * 1e-6 <= b["span"][1]:
                axs[1].annotate(f"{v:g}" if v == int(v) else f"{v:.2f}", (xp, v), textcoords="offset points",
                                xytext=(sg * 12, 5 if v >= 0 else -10), ha="center", fontsize=7)
        m = VM(b, xp)[1]
        axs[2].annotate(f"{m:.2f}".rstrip("0").rstrip("."), (xp, m), textcoords="offset points",
                        xytext=(0, 5 if m >= 0 else -10), ha="center", fontsize=7)
    i = np.argmax(np.abs(M)); 
    for j in np.where(np.diff(np.sign(np.round(V, 9))) != 0)[0]:
        if not any(abs(x[j] - kp) < 0.01 for kp in keypoints(b)):
            axs[2].annotate(f"{M[j]:.2f}", (x[j], M[j]), textcoords="offset points", xytext=(0, 6), ha="center",
                            fontsize=7, bbox=dict(boxstyle="square,pad=0.2", ec=INK, fc="none"))
            axs[1].annotate(f"x={x[j]:.2f}", (x[j], 0), textcoords="offset points", xytext=(0, 5), ha="center", fontsize=7)


pages = []
with PdfPages(HERE / "פתרון-קורות-מחברת.pdf") as pdf:
    # 1 — cover
    fig = page(); T(fig, 0.9, 0.85, "תרגיל בית 3 – סטטיקה", 20); T(fig, 0.9, 0.79, "כוחות פנימיים בקורות", 13)
    T(fig, 0.9, 0.7, "שם: ____________________", 12); T(fig, 0.9, 0.64, "ת\"ז: ____________________", 12)
    fig.add_artist(plt.Line2D([0.1, 0.9], [0.58, 0.58], color=INK, lw=1)); pdf.savefig(fig, facecolor=PAPER); plt.close(fig)

    # 2 — ex1 reactions
    fig = page(); T(fig, 0.95, 0.97, "תרגיל 1", 14); sketch(fig, "ex1", [0.03, 0.74, 0.55, 0.22])
    T(fig, 0.95, 0.9, "ΣFx = 0  →  Ax = 0", 10, box=True)
    lines(fig, 0.06, 0.66, ["ΣM_A = 0 :", "30·3 − 60·3 − 20·6 + R_B·8 = 0", "90 − 180 − 120 + 8R_B = 0",
                            "[R_B = 210/8 = 26.25 kN]", "", "ΣFy = 0 :", "−30 + R_A − 60 − 20 + 26.25 = 0",
                            "[R_A = 83.75 kN]", "", "שקול העומס המפורס:", "Q = 15·4 = 60 kN  (x = 6)"], 10.5, 0.04)
    pdf.savefig(fig, facecolor=PAPER); plt.close(fig)

    # 3/4 — ex1 sections
    segs = [("קטע 1", ["0 ≤ x < 3", "ΣFy: −30 − V = 0", "[V = −30 kN]", "ΣM: M + 30x = 0", "[M = −30x]",
                                   "M(0) = 0", "[M(3) = −90]"]),
            ("קטע 2", ["3 < x < 4", "ΣFy: −30 + 83.75 − V = 0", "[V = 53.75 kN]", "M = −30x + 83.75(x−3)",
                                   "[M = 53.75x − 251.25]", "M(3) = −90", "[M(4) = −36.25]"]),
            ("קטע 3", ["4 < x < 8", "V = 53.75 − 15(x−4)", "[V = 113.75 − 15x]", "M = 53.75x − 251.25 − 7.5(x−4)²",
                                   "V = 0  →  x = 7.583", "[Mmax = M(7.583) = 60.05]", "[M(8) = 58.75]"]),
            ("קטע 4", ["8 < x < 9", "V = 53.75 − 60", "[V = −6.25 kN]", "M = 53.75x − 251.25 − 60(x−6)",
                                   "[M = −6.25x + 108.75]", "M(8) = 58.75", "[M(9) = 52.5]"]),
            ("קטע 5", ["9 < x < 11", "V = −6.25 − 20", "[V = −26.25 kN]", "M = −6.25x + 108.75 − 20(x−9)",
                                    "[M = −26.25x + 288.75]", "M(9) = 52.5", "[M(11) = 0]  ✓"])]
    for chunk, title in ((segs[:3], "תרגיל 1 – שיטת החתכים"), (segs[3:], "תרגיל 1 – שיטת החתכים (המשך)")):
        fig = page(); T(fig, 0.95, 0.97, title, 13); y = 0.9
        for head, rows in chunk:
            T(fig, 0.95, y, head, 11, weight="bold"); y = lines(fig, 0.08, y - 0.04, rows, 9.5, 0.031) - 0.025
            fig.add_artist(plt.Line2D([0.05, 0.95], [y + 0.015, y + 0.015], color="#999", lw=0.6))
        pdf.savefig(fig, facecolor=PAPER); plt.close(fig)

    # 5 — ex1 area method
    fig = page(); T(fig, 0.95, 0.97, "תרגיל 1 – שיטת השטחים", 13); diagrams(fig, "ex1", top=0.74)
    lines(fig, 0.95, 0.9, ["שטחי V:", "S1 = −30·3 = −90", "S2 = 53.75·1 = 53.75", "S3 = 53.75·3.58/2 = 96.30",
                           "S4 = −6.25·0.42/2 = −1.30", "S5 = −6.25·1 = −6.25", "S6 = −26.25·2 = −52.5", "",
                           "M(3) = −90", "M(4) = −36.25", "[M(7.58) = 60.05]", "M(8) = 58.75", "M(9) = 52.5",
                           "M(11) = 0 ✓"], 9, 0.03, ha="right")
    pdf.savefig(fig, facecolor=PAPER); plt.close(fig)

    # 6..8 — ex2
    ex2 = {"ex2a": ("תרגיל 2 – קורה א'", ["Ax = 0", "ΣM_A = 0 :", "7R_B = 10·(1+3+5)", "[R_B = 12.857 kN]",
                                           "[R_A = 17.143 kN]", "", "S1 = 17.14", "S2 = 7.14·2 = 14.29",
                                           "S3 = −2.86·2 = −5.71", "S4 = −12.86·2 = −25.71", "",
                                           "M(1) = 17.14", "[M(3) = 31.43]", "M(5) = 25.71", "M(7) = 0 ✓"]),
           "ex2b": ("תרגיל 2 – קורה ב'", ["Ax = 0", "ΣM_A = 0 :", "5R_B + 30 + 180 = 0", "[R_B = −42 kN ↓]",
                                           "[R_A = 42 kN ↑]", "", "S1 = −30·1 = −30", "S2 = 12·5 = 60",
                                           "S3 = −30·1 = −30", "", "[M(1) = −30]", "[M(6) = 30]", "M(7) = 0 ✓"]),
           "ex2c": ("תרגיל 2 – קורה ג'", ["Ax = 0", "ΣM_A = 0 :", "11R_B = 80 + 160 + 560", "[R_B = 72.73 kN]",
                                           "[R_A = 27.27 kN]", "", "V = 0 → x = 2.727", "S1 = 27.27·2.73/2 = 37.19",
                                           "S2 = −12.73·1.27/2 = −8.10", "S3 = −12.73·4 = −50.91",
                                           "S4 = −32.73·3 = −98.18", "S5 = 40·3 = 120", "", "[M(2.73) = 37.19]",
                                           "M(4) = 29.09", "M(8) = −21.82", "[M(11) = −120]", "M(14) = 0 ✓"])}
    for name, (title, rows) in ex2.items():
        fig = page(); T(fig, 0.95, 0.97, title, 13); diagrams(fig, name, top=0.74)
        lines(fig, 0.95, 0.9, rows, 9, 0.03, ha="right"); pdf.savefig(fig, facecolor=PAPER); plt.close(fig)
print("saved")
