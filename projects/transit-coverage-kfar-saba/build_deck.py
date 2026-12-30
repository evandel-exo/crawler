"""Assignment 4 deck (Hebrew, RTL): transit coverage of Kfar Saba HaYeruka. Reads results.json + img/."""
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
IMG = HERE / "img"
R = json.loads((HERE / "results.json").read_text())
W, H = Inches(13.333), Inches(7.5)
INK, ACCENT, MUTED = RGBColor(0x26, 0x26, 0x26), RGBColor(0x2B, 0x6C, 0xA3), RGBColor(0x6B, 0x6B, 0x6B)
KCOL = {"גבוהה": RGBColor(0x1A, 0x96, 0x41), "בינונית": RGBColor(0xE0, 0x8A, 0x1E),
        "נמוכה": RGBColor(0xD7, 0x19, 0x1C), "נמוכה מאוד": RGBColor(0x7B, 0x32, 0x94)}
prs = Presentation(); prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]
N = [0]
TOP, BODY_H = Inches(1.7), Inches(5.2)


def para(p, size, bold=False, color=INK, align=PP_ALIGN.RIGHT):
    p.alignment = align
    p._p.get_or_add_pPr().set("rtl", "1")
    for r in p.runs:
        r.font.size, r.font.bold, r.font.name, r.font.color.rgb = Pt(size), bold, "Arial", color
        r._r.get_or_add_rPr().set("lang", "he-IL")


def text(s, x, y, w, h, lines, size=16, bold_first=False, color=INK, align=PP_ALIGN.RIGHT):
    tf = s.shapes.add_textbox(x, y, w, h).text_frame; tf.word_wrap = True
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        bold = bold_first and i == 0
        if ln.startswith("**"):
            ln, bold = ln[2:], True
        p.text = ln; para(p, size, bold, color, align); p.space_after = Pt(6)


def pic(s, name, x, y, w, h):
    f = IMG / name; iw, ih = Image.open(f).size; k = min(w / iw, h / ih)
    s.shapes.add_picture(str(f), int(x + (w - iw * k) / 2), int(y + (h - ih * k) / 2), int(iw * k), int(ih * k))


def slide(title, sub=None):
    N[0] += 1
    s = prs.slides.add_slide(BLANK)
    text(s, Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.8), [title], 30, True)
    if sub:
        text(s, Inches(0.5), Inches(0.95), Inches(12.3), Inches(0.5), [sub], 15, color=ACCENT)
    bar = s.shapes.add_shape(1, Inches(0.5), Inches(1.45), Inches(12.33), Emu(28000))
    bar.fill.solid(); bar.fill.fore_color.rgb = ACCENT; bar.line.fill.background()
    text(s, Inches(0.3), Inches(7.05), Inches(1), Inches(0.4), [str(N[0])], 11, color=MUTED, align=PP_ALIGN.LEFT)
    text(s, Inches(6), Inches(7.05), Inches(7), Inches(0.4), ["תחבורה והעיר – תרגיל 4 | כפר סבא הירוקה"], 11, color=MUTED)
    return s


def table(s, rows, x, y, w, col_w, size=10):
    t = s.shapes.add_table(len(rows), len(rows[0]), x, y, w, Inches(0.25) * len(rows)).table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.text = str(v)
            c.margin_top = c.margin_bottom = Emu(20000)
            for p in c.text_frame.paragraphs:
                col = KCOL.get(v, INK) if i else RGBColor(0xFF, 0xFF, 0xFF)
                para(p, size, bold=(i == 0 or v in KCOL), color=col)
    return t


km2 = lambda v: f"{v / 1e6:.2f} קמ\"ר ({v / 1000:,.0f} דונם)"
A, CA, CM = R["area_m2"], R["cov_all_m2"], R["cov_main_m2"]
active = [s for s in R["stops"] if s["n_day"]]
dead = [s for s in R["stops"] if not s["n_day"]]
n_main = sum(s["main"] for s in active)

# 0 - opening
N[0] += 1
s = prs.slides.add_slide(BLANK)
pic(s, "context.png", 0, 0, Inches(6.2), H)
text(s, Inches(6.6), Inches(1.8), Inches(6.3), Inches(1.2), ["כפר סבא הירוקה"], 46, True)
text(s, Inches(6.6), Inches(2.9), Inches(6.3), Inches(1.6),
     ["כיסוי השירות של התחבורה הציבורית", "תרגיל 4 – תחבורה והעיר, חורף 2026–27"], 22, color=ACCENT)
text(s, Inches(6.6), Inches(5.0), Inches(6.3), Inches(1.2), ["מגישים: [שמות הסטודנטים]", "הטכניון – הפקולטה לארכיטקטורה ובינוי ערים"], 16, color=MUTED)

# 1 - urban context
s = slide("האזור בהקשר העירוני", "שכונת \"העמקים\" / כפר סבא הירוקה – מזרח כפר סבא, תוכננה ונבנתה בשנות ה-90")
pic(s, "context.png", Inches(5.6), TOP, Inches(7.2), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.9), BODY_H, [
    "**מיקום",
    "קצה מזרחי של כפר סבא, בין פארק כפר סבא ואצטדיון לויטה במערב לבין כביש 55 ונווה ימין בדרום-מזרח.",
    "**גבולות האזור שנבחר",
    "צפון – רח' בן יהודה | מערב – דרך הפועל | מזרח – לוי אשכול | דרום – דרך אלי הורוביץ.",
    f"**שטח: {km2(A)}",
    "**אופי",
    "שכונת מגורים מתוכננת: רחובות פנימיים מתעקלים ומבוי סתום (\"עמק ...\"), רצועות ירוקות לאורך השכונה ומוסדות ציבור במרכז.",
    "הנגישות לעיר – דרך בן יהודה (מערבה למרכז העיר) וכביש 55 (לרעננה, לכביש 4 ולכביש 6)."], 15)

# 2 - stops, service areas, coverage (part A)
s = slide("שלב א' – תחנות, אזורי שירות ושטח כיסוי", "רדיוס 400 מ' (5 דקות הליכה) סביב כל תחנה פעילה, ללא חפיפה")
pic(s, "coverage-all.png", Inches(5.3), TOP, Inches(7.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.6), BODY_H, [
    f"**{len(R['stops'])} תחנות בשכונה ובשוליה – {len(active)} פעילות",
    f"{len(dead)} תחנות מופיעות במאגר אבל אין בהן שירות ביום חול (דרך הפועל הדרומית, לוי אשכול).",
    f"**שטח האזור: {km2(A)}",
    f"**שטח כיסוי: {km2(CA)}",
    f"**{R['pct_all']:.1f}% מהשטח מכוסה",
    f"לא מכוסה: {A - CA:,.0f} מ\"ר ({100 - R['pct_all']:.1f}%) – כיס קטן בפינה הדרום-מערבית, בין דרך הפועל לדרך המוביל (סביב בקעת סירים / עמק איילון).",
    "צבע התחנה = התדירות של הקו התכוף ביותר בה (פירוט בשקופית הבאה)."], 15)

# 3 - frequencies (part A6)
s = slide("שלב א' – תדירויות הקווים בכל תחנה", "לפי לוחות הזמנים הרשמיים (GTFS), יום ראשון 3.1.2027, שעות שיא 07:00–09:00")
rows = [["תחנה", "ציר", "קווים (מרווח בשיא, דק')", "סיווג"]]
for st in active:
    lines = ", ".join(f"{ln}" + (f" ({hw})" if hw else " (–)") for ln, (_, hw) in
                      sorted(st["line_hw"].items(), key=lambda kv: (kv[1][1] or 999)))
    rows.append([st["name"], "ראשי" if st["main"] else "פנימי", lines, st["klass"]])
table(s, rows, Inches(0.5), TOP, Inches(9.6), [3.0, 0.8, 4.6, 1.2], size=9)
text(s, Inches(10.3), TOP, Inches(2.6), BODY_H, [
    "**סיווג",
    "גבוהה – מרווח עד 10 דק'",
    "בינונית – 11–20 דק'",
    "נמוכה – 21–30 דק'",
    "נמוכה מאוד – מעל 30 דק' / רק מחוץ לשיא",
    "(–) = הקו לא עובר בתחנה בשעות השיא",
    "**ממצא",
    "תחנות הצירים הראשיים – קווים 2 ו-29 כל 7.5–10 דק'.",
    "התחנות הפנימיות (קדומים, עמק החולה) – קו 2 כל 15 דק', ושאר הקווים נדירים."], 12)

# 4 - land use (part A5)
s = slide("שלב א' – שימושי הקרקע בשטח הכיסוי", "כמעט כל השכונה בתוך שטח הכיסוי, ולכן כל שימושי הקרקע בה מכוסים")
pic(s, "coverage-all.png", Inches(7.3), TOP, Inches(5.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(6.6), BODY_H, [
    "**מגורים – השימוש הדומיננטי",
    "צמודי קרקע, טורי ובנייה רוויה נמוכה (3–4 קומות), לאורך רחובות ה\"עמקים\" הפנימיים.",
    "**מבני ציבור וחינוך",
    "בית ספר רמז, מבני ציבור במרכז השכונה ובתי כנסת.",
    "**שטחים פתוחים",
    "רצועות ירוקות וגינות שכונתיות שחוצות את השכונה, והמשך לפארק כפר סבא במערב.",
    "**ספורט",
    "ספורטק ואצטדיון לויטה – בשולי השכונה המערביים.",
    "**מסחר ותעסוקה",
    "מרכזים שכונתיים קטנים (מרכז דוד, מרכז גלר) בשוליים, ומדרום – מתחם טבע ואזור התעשייה / המסחר של כפר סבא.",
    "* זיהוי השימושים לפי מפת OpenStreetMap וסיור במפה; מומלץ לאמת מול תשריט התב\"ע."], 14)

# 5 - main arteries (part B1)
s = slide("שלב ב' – הצירים הראשיים (סיווג לונדוני)", "צירים בעלי חשיבות על-מקומית – מחברים את השכונה לשאר העיר ולאזור")
pic(s, "arteries.png", Inches(5.3), TOP, Inches(7.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.6), BODY_H, [
    "**בן יהודה – ציר עירוני מזרח-מערב למרכז כפר סבא ולרעננה.",
    "**דרך הפועל – מחבר את בן יהודה לאזור התעשייה ולכביש 55.",
    "**דרך אלי הורוביץ – הכניסה מכביש 55 / צומת כפר סבא מזרח.",
    "**לוי אשכול – מחבר לשכונות קפלן ויוספטל ולצפון-מזרח העיר.",
    "**דרך המוביל – ציר צפון-דרום שחוצה את השכונה מכביש 55 לבן יהודה ולצפון.",
    "**כביש 55 – דרך אזורית (בשולי האזור).",
    "שאר רחובות ה\"עמקים\", קדומים ועמק החולה – בעלי חשיבות מקומית בלבד, ולכן לא נכללו."], 14)

# 6 - coverage from arteries (part B2-3)
s = slide("שלב ב' – שטח כיסוי מתחנות על הצירים הראשיים", f"{n_main} תחנות פעילות על צירים ראשיים")
pic(s, "coverage-main.png", Inches(5.3), TOP, Inches(7.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.6), BODY_H, [
    f"**שטח כיסוי: {km2(CM)}",
    f"**{R['pct_main']:.1f}% מהשטח (לעומת {R['pct_all']:.1f}% בשלב א')",
    f"לא מכוסה: {R['uncovered_main_m2']:,.0f} מ\"ר ({100 - R['pct_main']:.1f}%).",
    "**שימושי קרקע בשטח הכיסוי",
    "מגורים, בית ספר רמז ומבני הציבור, הרצועות הירוקות, הספורטק והמרכזים המסחריים.",
    "**שימושי קרקע שאינם בשטח הכיסוי",
    "מגורים בפינה הדרום-מערבית (בקעת סירים, עמק איילון) וקטע מהרצועה הירוקה שלידם.",
    "ספורט, מסחר ותעסוקה – כולם מכוסים."], 14)

# 7 - observations + intervention (part C)
s = slide("שלב ג' – הבחנות והצעה להתערבות")
text(s, Inches(6.9), TOP, Inches(5.9), BODY_H, [
    "**הבחנה 1 – הכיסוי כמעט זהה, האיכות לא",
    f"הצירים הראשיים לבדם מכסים {R['pct_main']:.0f}% מהשכונה, והקו הפנימי מוסיף רק {R['pct_all'] - R['pct_main']:.1f}%. "
    "השכונה קומפקטית ומוקפת בצירים, ולכן כמעט כל בית נמצא במרחק 400 מ' מציר. ההבדל הוא בתדירות: בצירים – כל 7.5–10 דק', בתחנות הפנימיות – כל 15 דק'.",
    "**הבחנה 2 – \"400 מ' באוויר\" אינם 400 מ' ברגל",
    "הרשת הפנימית של מבואות סתומים ורחובות מתעקלים מאריכה את ההליכה בפועל. בדיוק בפינה הדרום-מערבית, הרחוקה מבן יהודה ומאלי הורוביץ, יש כיס לא מכוסה, "
    f"ושם גם {len(dead)} תחנות על דרך הפועל ולוי אשכול שקיימות אבל לא פעילות."], 14)
text(s, Inches(0.5), TOP, Inches(6.1), BODY_H, [
    "**הצעה – \"המוביל\" כציר תחבורה ציבורית והליכה",
    "1. הסטת קו תכוף (29 או 2) לדרך המוביל, שחוצה את השכונה בין כביש 55 לבן יהודה, עם 2 תחנות חדשות: עמק איילון וקדומים.",
    "2. הפעלה מחדש של התחנות הלא פעילות בדרך הפועל ובלוי אשכול.",
    "3. מעברים להולכי רגל מקצות המבואות הסתומים ודרך הרצועות הירוקות אל התחנות, כדי שהליכה של 400 מ' באמת תיקח 5 דקות.",
    "התוצאה: כיסוי של 100%, ותדירות גבוהה גם בלב השכונה ולא רק בשוליה."], 14)

# 8 - method & sources
s = slide("שיטה ומקורות")
text(s, Inches(0.5), TOP, Inches(12.3), BODY_H, [
    "**תחנות, קווים ותדירויות – קובץ GTFS הרשמי של משרד התחבורה (gtfs.mot.gov.il, עדכון 29.12.2026), אותו מאגר שמזין את \"קו נב\" ואת חצב.",
    "תדירות = מספר היציאות של כל קו מהתחנה בין 07:00 ל-09:00, ביום ראשון 3.1.2027; המרווח = 120 דק' חלקי מספר היציאות.",
    "**אזורי שירות – רדיוס 400 מ' סביב כל תחנה פעילה (\"אווירי\", לא לפי רשת הרחובות). שטח הכיסוי = איחוד העיגולים ללא חפיפה, חתוך לגבול השכונה (Python + Shapely, במקום GIS).",
    "**גבול השכונה – לפי הרחובות התוחמים: בן יהודה, דרך הפועל, לוי אשכול ודרך אלי הורוביץ.",
    "**מפת רקע – © OpenStreetMap contributors.",
    "תחנות על רחובות הגבול (עד 40 מ' מהגבול) נכללו כתחנות השכונה. תחנות מוניות לא נכללו."], 15)

prs.save(HERE / "כפר-סבא-הירוקה-כיסוי-תחבורה-ציבורית.pptx")
print("slides:", N[0])
