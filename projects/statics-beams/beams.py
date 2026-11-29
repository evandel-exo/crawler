"""Statics homework: reactions, shear (V) and moment (M) diagrams for 4 simply supported beams.
Sign convention: upward forces +, V(x) = sum of vertical forces left of the cut, M(x) = moment of the
left part about the cut (sagging +). Plots: V and M drawn with + upward."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent

# loads: ("P", x, F_down) or ("q", x0, x1, q_down); supports: (xA pin, xB roller); span: (x_start, x_end)
BEAMS = {
    "ex1":  dict(title="תרגיל 1", span=(0, 11), sup=(3, 11),
                 loads=[("P", 0, 30), ("q", 4, 8, 15), ("P", 9, 20)]),
    "ex2a": dict(title="תרגיל 2א", span=(0, 7), sup=(0, 7),
                 loads=[("P", 1, 10), ("P", 3, 10), ("P", 5, 10)]),
    "ex2b": dict(title="תרגיל 2ב", span=(0, 7), sup=(1, 6),
                 loads=[("P", 0, 30), ("P", 7, -30)]),          # 30 kN up at the right end
    "ex2c": dict(title="תרגיל 2ג", span=(0, 14), sup=(0, 11),
                 loads=[("q", 0, 4, 10), ("P", 8, 20), ("P", 14, 40)]),
}


def reactions(b):
    xa, xb = b["sup"]
    F = M = 0.0                                  # total downward load and its moment about A
    for L in b["loads"]:
        if L[0] == "P":
            F += L[2]; M += L[2] * (L[1] - xa)
        else:
            w = L[3] * (L[2] - L[1]); F += w; M += w * ((L[1] + L[2]) / 2 - xa)
    RB = M / (xb - xa)
    return F - RB, RB


def VM(b, x):
    """Section method: sum everything left of x."""
    RA, RB = reactions(b)
    pts = [(b["sup"][0], RA), (b["sup"][1], RB)] + [(L[1], -L[2]) for L in b["loads"] if L[0] == "P"]
    V = M = 0.0
    for (xp, f) in pts:
        if xp <= x:
            V += f; M += f * (x - xp)
    for L in b["loads"]:
        if L[0] == "q" and x > L[1]:
            a = min(x, L[2]) - L[1]
            V -= L[3] * a; M -= L[3] * a * (x - L[1] - a / 2)
    return V, M


def check(b):
    """Area method check: M from integrating V equals M from sections, and M=0 at free/hinged ends."""
    x = np.linspace(*b["span"], 20001)
    V = np.array([VM(b, xi)[0] for xi in x]); M = np.array([VM(b, xi)[1] for xi in x])
    Mint = np.concatenate([[0], np.cumsum((V[1:] + V[:-1]) / 2 * np.diff(x))])
    assert np.allclose(M, Mint, atol=0.05), "area method disagrees with sections"
    assert abs(M[-1]) < 1e-6 and abs(VM(b, b["span"][1] + 1e-9)[0]) < 1e-6
    return x, V, M


def keypoints(b):
    pts = {b["span"][0], b["span"][1], *b["sup"]}
    for L in b["loads"]:
        pts |= {L[1]} | ({L[2]} if L[0] == "q" else set())
    return sorted(pts)


def plot(name, b):
    x, V, M = check(b)
    RA, RB = reactions(b)
    fig, ax = plt.subplots(3, 1, figsize=(9, 8.2), sharex=True, gridspec_kw=dict(height_ratios=[1, 1.2, 1.2]))
    a = ax[0]; a.axhline(0, color="k", lw=3)
    for L in b["loads"]:
        if L[0] == "P":
            d = 1 if L[2] > 0 else -1
            a.annotate("", xy=(L[1], 0), xytext=(L[1], d * 1.0), arrowprops=dict(arrowstyle="-|>", lw=1.6))
            a.text(L[1], d * 1.15, f"{abs(L[2])} kN", ha="center", va="bottom" if d > 0 else "top")
        else:
            a.fill_between([L[1], L[2]], 0, 0.6, color="#cfd8e6")
            for xi in np.linspace(L[1], L[2], 7):
                a.annotate("", xy=(xi, 0), xytext=(xi, 0.6), arrowprops=dict(arrowstyle="-|>", lw=0.8))
            a.text((L[1] + L[2]) / 2, 0.7, f"{L[3]} kN/m", ha="center", va="bottom")
    for xs, R in zip(b["sup"], (RA, RB)):
        a.plot(xs, -0.25, marker="^", ms=13, color="#555")
        a.annotate("", xy=(xs, -0.4) if R > 0 else (xs, -1.2), xytext=(xs, -1.2) if R > 0 else (xs, -0.4),
                   arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#b03030"))
        a.text(xs, -1.45, f"R = {abs(R):.2f} kN " + ("↑" if R > 0 else "↓"), ha="center", va="top", color="#b03030")
    a.set_ylim(-2, 2); a.axis("off"); a.set_title(b["title"], fontsize=14, weight="bold")

    for a, Y, lab, col in ((ax[1], V, "V [kN]", "#2a6fb0"), (ax[2], M, "M [kNm]", "#b0602a")):
        a.axhline(0, color="k", lw=0.8); a.fill_between(x, Y, color=col, alpha=0.25, step=None); a.plot(x, Y, color=col, lw=1.8)
        a.set_ylabel(lab); a.grid(alpha=0.3); a.margins(y=0.2)
    # annotate V just left/right of key points, M at key points and at V = 0
    eps = 1e-6
    for xp in keypoints(b):
        vl, vr = VM(b, xp - eps)[0], VM(b, xp + eps)[0]
        sides = [(-1, vl), (1, vr)] if abs(vl - vr) > 1e-6 else [(1, vr)]   # one label where V is continuous
        for sgn, v in sides:
            if b["span"][0] <= xp + sgn * eps <= b["span"][1] and not (xp == b["span"][1] and sgn > 0):
                ax[1].annotate(f"{v:.2f}", (xp + sgn * eps, v), textcoords="offset points",
                               xytext=(sgn * 20, 6 if v >= 0 else -12), ha="center", fontsize=8, color="#2a6fb0")
        m = VM(b, xp)[1]
        ax[2].annotate(f"{m:.2f}", (xp, m), textcoords="offset points", xytext=(0, 6 if m >= 0 else -12),
                       ha="center", fontsize=8, color="#b0602a")
    for i in np.where(np.diff(np.sign(np.round(V, 9))) != 0)[0]:
        if i + 1 < len(x) and abs(V[i]) < 5 and abs(V[i + 1]) < 5 and not any(abs(x[i] - k) < 0.01 for k in keypoints(b)):
            ax[2].annotate(f"Mmax = {M[i]:.2f}\nx = {x[i]:.3f}", (x[i], M[i]), textcoords="offset points",
                           xytext=(0, 22), ha="center", fontsize=8, weight="bold", color="#b0602a")
    ax[2].set_xticks(keypoints(b)); ax[2].set_xlabel("x [m]")
    fig.tight_layout(); fig.savefig(HERE / f"{name}.png", dpi=140); plt.close(fig)
    return RA, RB


if __name__ == "__main__":
    for n, b in BEAMS.items():
        RA, RB = plot(n, b)
        print(n, f"RA={RA:.3f} RB={RB:.3f}", [(k, round(VM(b, k)[1], 3)) for k in keypoints(b)])
