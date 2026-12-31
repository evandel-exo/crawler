"""Transit coverage analysis - Kfar Saba HaYeruka (Transport and the City, assignment 4).

Usage: python3 analysis.py <gtfs.zip> <basemap z16 png> <context z14 png>
Data: Israel MoT GTFS (gtfs.mot.gov.il), basemap (c) OpenStreetMap contributors.
Outputs maps (img/*.png) and results.json next to this script.
"""
import csv, io, json, math, sys, zipfile
from collections import defaultdict
from pathlib import Path
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parent
DATE, DOW = "20270103", "sunday"  # an ordinary Sunday in the feed's validity window
Z, X0, Y0 = 16, 39124, 26571      # basemap mosaic origin (tile coords at z16)

# neighbourhood boundary traced on the z16 basemap (pixels): Ben Yehuda - Levi Eshkol - Eli Horvitz - HaPoel
POLY_PX = [(635, 850), (1100, 860), (1180, 900), (1225, 960), (1230, 1030), (1200, 1065), (1110, 1095),
           (985, 1165), (995, 1275), (830, 1190), (700, 1120), (640, 1050), (628, 950)]
# "more-than-local" arteries (London link-and-place: they tie the neighbourhood to the city / Route 55)
# artery centrelines traced on the z16 basemap (pixels)
ARTERIES = {
    "בן יהודה": [(380, 868), (635, 855), (1100, 848)],
    "דרך הפועל": [(635, 855), (625, 1000), (660, 1090), (760, 1150), (1000, 1272)],
    "דרך אלי הורוביץ": [(1230, 1032), (1110, 1095), (985, 1165), (995, 1272)],
    "לוי אשכול": [(1100, 848), (1180, 895), (1225, 960), (1230, 1032)],
    "דרך המוביל": [(765, 690), (765, 1150), (775, 1390)],
    "כביש 55": [(650, 1565), (780, 1390), (1000, 1272), (1480, 1060)],
}
WALK_R = 300                      # 400 m walk / detour factor 1.33
NEW_STOP_PX = (763, 1076)          # proposed stop: Derech HaMovil / Emek Ayalon
MAIN_STREETS = ("בן יהודה", "דרך הפועל", "דרך אלי הורוביץ", "דרך המוביל", "לוי אשכול")


def px2ll(px, py):
    n = 2 ** Z
    x, y = X0 + px / 256, Y0 + py / 256
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), x / n * 360 - 180


def ll2px(lat, lon):
    n = 2 ** Z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return (x - X0) * 256, (y - Y0) * 256


LAT0 = 32.18
MX = 111320 * math.cos(math.radians(LAT0))  # metres per degree lon
MY = 110540                                 # metres per degree lat


def m(lat, lon):
    return ((lon - 34.93) * MX, (lat - LAT0) * MY)


def to_px(x, y):
    return ll2px(y / MY + LAT0, x / MX + 34.93)


def main(gtfs, base16, base14):
    zf = zipfile.ZipFile(gtfs)
    rd = lambda n: csv.DictReader(io.TextIOWrapper(zf.open(n), encoding="utf-8-sig"))
    area = Polygon([m(*px2ll(*p)) for p in POLY_PX])
    near = area.buffer(40)  # stops on the boundary streets count
    stops = {r["stop_id"]: r for r in rd("stops.txt")
             if near.contains(Point(m(float(r["stop_lat"]), float(r["stop_lon"]))))
             and "מוניות" not in r["stop_name"]}
    for s in stops.values():
        s["xy"] = m(float(s["stop_lat"]), float(s["stop_lon"]))
        st = s["stop_desc"].split("עיר:")[0].replace("רחוב:", "").strip()
        s["street"] = "".join(c for c in st if not c.isdigit()).strip()
        s["main"] = any(k in s["street"] or k in s["stop_name"] for k in MAIN_STREETS)

    services = {r["service_id"] for r in rd("calendar.txt")
                if r[DOW] == "1" and r["start_date"] <= DATE <= r["end_date"]}
    routes = {r["route_id"]: r["route_short_name"] for r in rd("routes.txt")}
    trips = {r["trip_id"]: r["route_id"] for r in rd("trips.txt") if r["service_id"] in services}
    dep = defaultdict(lambda: defaultdict(list))  # stop -> route -> [minutes]
    for r in rd("stop_times.txt"):
        if r["stop_id"] in stops and r["trip_id"] in trips:
            h, mi, _ = map(int, r["departure_time"].split(":"))
            dep[r["stop_id"]][routes[trips[r["trip_id"]]]].append(h * 60 + mi)

    def klass(n_day, n_peak):
        hw = 120 / n_peak if n_peak else None  # 07:00-09:00 headway
        if hw and hw <= 10: return "גבוהה", hw
        if hw and hw <= 20: return "בינונית", hw
        if hw and hw <= 30: return "נמוכה", hw
        return ("נמוכה מאוד" if n_day else "אין שירות"), hw

    rows = []
    for sid, s in stops.items():
        lines = sorted(dep[sid], key=lambda x: (len(x), x))
        n_day = sum(len(v) for v in dep[sid].values())
        n_peak = sum(1 for v in dep[sid].values() for t in v if 420 <= t < 540)
        k, hw = klass(n_day, n_peak)
        per_line = {ln: klass(len(v), sum(1 for t in v if 420 <= t < 540)) for ln, v in dep[sid].items()}
        best = min((h for _, h in per_line.values() if h), default=None)  # stop class = its most frequent line
        k, hw = klass(n_day, 120 / best if best else 0)
        s.update(lines=lines, n_day=n_day, n_peak=n_peak, klass=k, hw=hw,
                 line_hw={ln: (c, round(h) if h else None) for ln, (c, h) in per_line.items()})
        rows.append(s)
    served = [s for s in rows if s["n_day"]]

    cov = lambda ss, r=400: unary_union([Point(s["xy"]).buffer(r, 64) for s in ss]).intersection(area)
    cov_all, cov_main = cov(served), cov([s for s in served if s["main"]])
    # walking reality: curved streets and cul-de-sacs add ~1/3 to the straight-line distance (detour factor ~1.33),
    # so a real 400 m walk reaches only ~300 m "as the crow flies"
    walk = WALK_R
    # proposal: frequent line on HaMovil - new stop at Emek Ayalon + reactivating the 6 idle stops
    new_stop = {"xy": m(*px2ll(*NEW_STOP_PX)), "main": True}
    prop = served + [s for s in rows if not s["n_day"]] + [new_stop]
    res = dict(
        walk_r=walk,
        cov_all_walk_m2=cov(served, walk).area, cov_main_walk_m2=cov([s for s in served if s["main"]], walk).area,
        cov_prop_m2=cov(prop).area, cov_prop_walk_m2=cov(prop, walk).area,
        area_m2=area.area, cov_all_m2=cov_all.area, cov_main_m2=cov_main.area,
        pct_all=100 * cov_all.area / area.area, pct_main=100 * cov_main.area / area.area,
        uncovered_main_m2=area.area - cov_main.area,
        stops=[dict(id=s["stop_code"], name=s["stop_name"], street=s["street"], main=s["main"],
                    lines=s["lines"], line_hw=s.get("line_hw", {}), n_day=s["n_day"], n_peak=s["n_peak"], klass=s["klass"],
                    headway=round(s["hw"], 1) if s["hw"] else None)
               for s in sorted(rows, key=lambda s: (-s["n_day"], s["stop_name"]))])
    (OUT / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    maps(area, served, cov_all, cov_main, base16, base14, prop=(prop, cov(prop, walk), cov(served, walk)))
    # self-checks: coverage can't exceed the area; main-street coverage is a subset
    assert cov_main.area <= cov_all.area + 1 <= area.area + 1
    print(json.dumps({k: round(v) for k, v in res.items() if k != "stops"}, ensure_ascii=False),
          len(rows), "stops,", len(served), "served")


def maps(area, served, cov_all, cov_main, base16, base14, prop=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    from PIL import Image
    H = str  # matplotlib already reorders RTL text itself
    plt.rcParams["font.family"] = "DejaVu Sans"
    img = Image.open(base16)
    (OUT / "img").mkdir(exist_ok=True)
    COL = {"גבוהה": "#1a9641", "בינונית": "#fdae61", "נמוכה": "#d7191c", "נמוכה מאוד": "#7b3294"}

    def geom_px(g):
        polys = getattr(g, "geoms", [g])
        return [[to_px(*c) for c in p.exterior.coords] for p in polys if not p.is_empty]

    def base(crop=(430, 600, 1450, 1500)):
        fig = plt.figure(figsize=(10, 10 * (crop[3] - crop[1]) / (crop[2] - crop[0])))
        ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(img, alpha=0.55)
        ax.set_xlim(crop[0], crop[2]); ax.set_ylim(crop[3], crop[1]); ax.axis("off")
        ax.add_patch(MP(geom_px(area)[0], fill=False, ec="black", lw=2.5, ls="--"))
        ax.text(crop[2] - 10, crop[3] - 10, H("© OpenStreetMap contributors | GTFS משרד התחבורה"), ha="right",
                va="bottom", fontsize=7, color="#444")
        return fig, ax

    def stops_layer(ax, ss, ring=True):
        for s in ss:
            px, py = to_px(*s["xy"])
            if ring:
                ax.add_patch(plt.Circle((px, py), 400 / 2.02, fill=False, ec="#2b83ba", lw=0.6, alpha=0.6))
            ax.plot(px, py, "o", ms=7, mfc=COL.get(s["klass"], "grey"), mec="black", mew=0.8)

    def legend(ax, extra):
        from matplotlib.lines import Line2D
        h = [Line2D([], [], marker="o", ls="", mfc=c, mec="k", label=H(f"תדירות {k}")) for k, c in COL.items()] + extra
        ax.legend(handles=h, loc="upper left", fontsize=9, framealpha=0.9)

    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D as L2

    def arteries(ax, labels=False):
        for name, pts in ARTERIES.items():
            xs, ys = zip(*pts)
            ax.plot(xs, ys, color="#c51b7d", lw=5, alpha=0.8, solid_capstyle="round")
            if labels:
                i = len(pts) // 2
                ax.text(*pts[i], name, fontsize=11, weight="bold", color="#c51b7d", ha="center", va="center",
                        bbox=dict(fc="white", ec="#c51b7d", alpha=0.9, boxstyle="round,pad=0.2"))

    fig, ax = base()
    arteries(ax, labels=True)
    ax.legend(handles=[L2([], [], color="#c51b7d", lw=5, label="ציר בעל חשיבות על-מקומית"),
                       Patch(fill=False, ls="--", label="גבול השכונה")], loc="upper left", fontsize=10, framealpha=0.9)
    fig.savefig(OUT / "img" / "arteries.png", dpi=150); plt.close(fig)

    fig, ax = base()
    for p in geom_px(cov_all):
        ax.add_patch(MP(p, fc="#2b83ba", alpha=0.25, ec="#2b83ba"))
    stops_layer(ax, served)
    legend(ax, [Patch(fc="#2b83ba", alpha=0.3, label=H("שטח כיסוי (400 מ')")), Patch(fill=False, ls="--", label=H("גבול השכונה"))])
    fig.savefig(OUT / "img" / "coverage-all.png", dpi=150); plt.close(fig)

    fig, ax = base()
    for p in geom_px(cov_main):
        ax.add_patch(MP(p, fc="#e66101", alpha=0.25, ec="#e66101"))
    arteries(ax)
    stops_layer(ax, [s for s in served if s["main"]])
    legend(ax, [Patch(fc="#e66101", alpha=0.3, label=H("כיסוי מתחנות על צירים ראשיים")), L2([], [], color="#c51b7d", lw=4, label="ציר ראשי"), Patch(fill=False, ls="--", label=H("גבול השכונה"))])
    fig.savefig(OUT / "img" / "coverage-main.png", dpi=150); plt.close(fig)

    # proposal map: walk-adjusted coverage today vs. with the HaMovil line
    pstops, pcov, wcov = prop
    fig, ax = base()
    for p in geom_px(pcov):
        ax.add_patch(MP(p, fc="#1a9641", alpha=0.25, ec="#1a9641"))
    for p in geom_px(wcov):
        ax.add_patch(MP(p, fc="none", ec="#2b83ba", lw=1.5, ls=":"))
    xs, ys = zip(*ARTERIES["דרך המוביל"]); ax.plot(xs, ys, color="#1a9641", lw=6, alpha=0.8)
    for s in pstops:
        px, py = to_px(*s["xy"])
        new = "stop_code" not in s
        idle = not new and not s["n_day"]
        ax.plot(px, py, "*" if new else "o", ms=18 if new else 7,
                mfc="#ffd700" if new else ("white" if idle else "#555"), mec="black", mew=1)
    ax.legend(handles=[L2([], [], color="#1a9641", lw=5, label="קו תכוף מוצע בדרך המוביל"),
                       L2([], [], marker="*", ls="", ms=14, mfc="#ffd700", mec="k", label="תחנה חדשה: המוביל / עמק איילון"),
                       L2([], [], marker="o", ls="", mfc="white", mec="k", label="תחנה קיימת שתופעל מחדש"),
                       Patch(fc="#1a9641", alpha=0.3, label="כיסוי אחרי ההתערבות (300 מ' הליכה בפועל)"),
                       Patch(fc="none", ec="#2b83ba", ls=":", label="כיסוי היום (300 מ' הליכה בפועל)"),
                       Patch(fill=False, ls="--", label="גבול השכונה")], loc="upper left", fontsize=9, framealpha=0.9)
    fig.savefig(OUT / "img" / "proposal.png", dpi=150); plt.close(fig)

    # context map (z14): mark the neighbourhood
    im14 = Image.open(base14)
    fig = plt.figure(figsize=(10, 10)); ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(im14); ax.axis("off")
    pts = []
    for px, py in geom_px(area)[0]:
        lat, lon = px2ll(px, py)
        n = 2 ** 14
        pts.append(((lon + 180) / 360 * n * 256 - 9779 * 256,
                    (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256 - 6642 * 256))
    ax.add_patch(MP(pts, fc="#d7191c", alpha=0.35, ec="#d7191c", lw=2.5))
    ax.text(10, 1014, "© OpenStreetMap contributors", fontsize=8, va="bottom")
    fig.savefig(OUT / "img" / "context.png", dpi=110); plt.close(fig)


if __name__ == "__main__":
    main(*sys.argv[1:4])
