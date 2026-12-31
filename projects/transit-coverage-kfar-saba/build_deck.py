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

pct = lambda k: 100 * R[k] / A
WA, WM = pct("cov_all_walk_m2"), pct("cov_main_walk_m2")

# 0 - opening
N[0] += 1
s = prs.slides.add_slide(BLANK)
pic(s, "context.png", 0, 0, Inches(6.2), H)
text(s, Inches(6.6), Inches(1.8), Inches(6.3), Inches(1.2), ["כפר סבא הירוקה"], 46, True)
text(s, Inches(6.6), Inches(2.9), Inches(6.3), Inches(1.6),
     ["כיסוי השירות של התחבורה הציבורית", "תרגיל 4 – תחבורה והעיר, חורף 2026–27"], 22, color=ACCENT)
text(s, Inches(6.6), Inches(5.0), Inches(6.3), Inches(1.2), ["מגישות: רימא זאמל, הילה חצב"], 16, color=MUTED)

# 1 - urban context
s = slide("האזור בהקשר העירוני", "שכונת \"העמקים\" בכפר סבא הירוקה, בקצה המזרחי של העיר")
pic(s, "context.png", Inches(5.6), TOP, Inches(7.2), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.9), BODY_H, [
    "**למה בחרנו בה",
    "זו שכונה שתוכננה מאפס בשנות ה-90, עם היררכיית רחובות ברורה: צירים ראשיים מסביב ורחובות מגורים שקטים בפנים. רצינו לבדוק אם התכנון הזה עובד גם בשביל מי שמגיע באוטובוס.",
    "**איפה היא",
    "ממערב פארק כפר סבא ואצטדיון לויטה, מדרום מתחם טבע וכביש 55, ומצפון ומזרח השכונות קפלן ויוספטל.",
    "**הגבולות שקבענו",
    "בן יהודה בצפון, דרך הפועל במערב, לוי אשכול במזרח ודרך אלי הורוביץ בדרום.",
    f"**שטח: כ-{A / 1000:,.0f} דונם ({A / 1e6:.2f} קמ\"ר)",
    "בפנים יש בעיקר מגורים, רחובות מתעקלים עם מבואות סתומים (כמעט כולם נקראים \"עמק ...\"), ורצועות ירוקות שעוברות בין הבתים."], 14)

# 2 - stops, service areas, coverage (part A)
s = slide("שלב א' – תחנות, אזורי שירות ושטח כיסוי", "עיגול של 400 מ' (כ-5 דקות הליכה) סביב כל תחנה פעילה")
pic(s, "coverage-all.png", Inches(5.3), TOP, Inches(7.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.6), BODY_H, [
    f"**מצאנו {len(R['stops'])} תחנות בשכונה ועל הרחובות שתוחמים אותה",
    f"רק ב-{len(active)} מהן עוצרים אוטובוסים. ב-{len(dead)} האחרות (בדרך הפועל הדרומית, בלוי אשכול ובאלי הורוביץ) אין אף נסיעה ביום חול לפי לוחות הזמנים.",
    f"**שטח הכיסוי: כ-{CA / 1000:,.0f} דונם, {R['pct_all']:.1f}% מהשכונה",
    f"החלק היחיד שנשאר מחוץ לכיסוי הוא כיס קטן של כ-{(A - CA) / 1000:,.0f} דונם בפינה הדרום-מערבית, בין דרך הפועל לדרך המוביל.",
    "**אבל עיגול זה לא הליכה",
    f"בשכונה עם רחובות מתעקלים ומבואות סתומים, 400 מ' של הליכה אמיתית שווים בערך 300 מ' בקו אווירי. כשבדקנו עם רדיוס של 300 מ', הכיסוי ירד ל-{WA:.0f}%."], 14)

# 3 - frequencies (part A6)
s = slide("שלב א' – תדירויות הקווים בכל תחנה", "לפי לוחות הזמנים של משרד התחבורה, יום ראשון 3.1.2027, בין 07:00 ל-09:00")
rows = [["מס' תחנה", "תחנה", "ציר", "קווים (כל כמה דק' בשעות השיא)", "סיווג"]]
for st in active:
    lines = ", ".join(f"{ln}" + (f" ({hw})" if hw else " (–)") for ln, (_, hw) in
                      sorted(st["line_hw"].items(), key=lambda kv: (kv[1][1] or 999)))
    rows.append([st["id"], st["name"], "ראשי" if st["main"] else "פנימי", lines, st["klass"]])
table(s, rows, Inches(0.5), TOP, Inches(9.9), [0.8, 2.9, 0.7, 4.4, 1.1], size=9)
text(s, Inches(10.55), TOP, Inches(2.4), BODY_H, [
    "**איך סיווגנו",
    "גבוהה: אוטובוס כל 10 דק' או פחות",
    "בינונית: כל 11–20 דק'",
    "נמוכה: כל 21–30 דק'",
    "נמוכה מאוד: פחות מזה",
    "(–) = הקו עובר שם רק מחוץ לשעות השיא",
    "התחנה מסווגת לפי הקו הכי תכוף שעובר בה.",
    "**מה ראינו",
    "על הצירים הראשיים קווים 2 ו-29 מגיעים כל 7.5–10 דק'. בתחנות הפנימיות (קדומים, עמק החולה) רק קו 2 מגיע בקביעות, כל 15 דק'."], 11)

# 4 - land use (part A5)
s = slide("שלב א' – שימושי הקרקע בשטח הכיסוי", "כמעט כל השכונה בתוך העיגולים, ולכן כמעט כל השימושים בה מכוסים")
pic(s, "coverage-all.png", Inches(7.3), TOP, Inches(5.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(6.6), BODY_H, [
    "**מגורים",
    "רוב השטח. בתים צמודי קרקע, בתים טוריים ובניינים נמוכים של 3–4 קומות לאורך רחובות ה\"עמקים\".",
    "**חינוך ומבני ציבור",
    "בית ספר רמז במזרח השכונה, מבני ציבור במרכז ובתי כנסת.",
    "**שטחים פתוחים",
    "הרצועות הירוקות שחוצות את השכונה וגינות קטנות. במערב השכונה נוגעת בפארק כפר סבא.",
    "**ספורט",
    "הספורטק ואצטדיון לויטה, ממש בגבול המערבי.",
    "**מסחר ותעסוקה",
    "בתוך השכונה כמעט אין. יש מרכזים קטנים מעבר לבן יהודה ולוי אשכול (מרכז דוד, מרכז גלר), ומדרום מתחם טבע ואזור התעשייה.",
    "את השימושים זיהינו לפי מפת OpenStreetMap."], 14)

# 5 - main arteries (part B1)
s = slide("שלב ב' – הצירים הראשיים לפי הסיווג הלונדוני", "רק רחובות שהתנועה בהם משרתת יותר מהשכונה עצמה")
pic(s, "arteries.png", Inches(5.3), TOP, Inches(7.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.6), BODY_H, [
    "**בן יהודה: הדרך הראשית למרכז כפר סבא, מערבה.",
    "**דרך הפועל: מחברת את בן יהודה לאזור התעשייה ולכביש 55.",
    "**דרך אלי הורוביץ: הכניסה לשכונה מצומת כפר סבא מזרח.",
    "**לוי אשכול: ממשיכה לשכונות קפלן ויוספטל.",
    "**דרך המוביל: הציר היחיד שחוצה את השכונה מצפון לדרום, מכביש 55 עד בן יהודה.",
    "**כביש 55: דרך אזורית, צמודה לשכונה מדרום.",
    "כל שאר הרחובות (העמקים, קדומים, עמק החולה) משרתים רק את מי שגר בהם, ולכן לא נכנסו."], 14)

# 6 - coverage from arteries (part B2-3)
s = slide("שלב ב' – כיסוי מתחנות על הצירים הראשיים בלבד", f"{n_main} תחנות פעילות על הצירים הראשיים")
pic(s, "coverage-main.png", Inches(5.3), TOP, Inches(7.5), BODY_H)
text(s, Inches(0.5), TOP, Inches(4.6), BODY_H, [
    f"**שטח הכיסוי: כ-{CM / 1000:,.0f} דונם, {R['pct_main']:.1f}% מהשכונה",
    f"זה רק קצת פחות מה-{R['pct_all']:.1f}% שקיבלנו עם כל התחנות. הכיס הלא מכוסה גדל לכ-{R['uncovered_main_m2'] / 1000:,.0f} דונם, באותה פינה דרום-מערבית.",
    f"עם רדיוס הליכה מציאותי (300 מ') ההבדל כבר גדול: {WM:.0f}% מהצירים לבד לעומת {WA:.0f}% עם כל התחנות.",
    "**מה בתוך הכיסוי",
    "רוב המגורים, בית ספר רמז ומבני הציבור, הרצועות הירוקות, הספורטק והמרכזים המסחריים.",
    "**מה לא בתוך הכיסוי",
    "בתי מגורים בפינה הדרום-מערבית (סביב בקעת סירים ועמק איילון) וקטע מהרצועה הירוקה שלידם. כשמחשבים לפי 300 מ', גם חלק מהבתים במרכז השכונה יוצאים מהכיסוי."], 13)

# 7 - observations + intervention (part C)
s = slide("שלב ג' – הבחנות והצעה להתערבות")
pic(s, "proposal.png", Inches(0.4), TOP, Inches(5.0), BODY_H)
text(s, Inches(5.6), TOP, Inches(7.2), BODY_H, [
    "**הבחנה 1: לפי העיגולים, הכיסוי כמעט זהה. האיכות לא.",
    f"הצירים לבדם מכסים {R['pct_main']:.0f}% מהשכונה, והתחנות הפנימיות מוסיפות רק {R['pct_all'] - R['pct_main']:.1f}%. ההבדל האמיתי הוא בתדירות: על הצירים יש אוטובוס כל 7.5–10 דק', ובפנים כל 15 דק'.",
    "**הבחנה 2: 400 מ' באוויר הם לא 400 מ' ברגל.",
    f"בגלל המבואות הסתומים, ההליכה בפועל ארוכה יותר. לפי רדיוס של 300 מ', הצירים לבד מכסים רק {WM:.0f}% מהשכונה. בדרך הפועל ובלוי אשכול יש תחנות, אבל אף קו לא עוצר בהן.",
    "**ההצעה שלנו: להפוך את דרך המוביל לציר של תחבורה ציבורית",
    "1. להעביר קו תכוף (2 או 29) לדרך המוביל, שהיא הרחוב היחיד שחוצה את השכונה מכביש 55 עד בן יהודה.",
    "2. להוסיף תחנה חדשה במוביל / עמק איילון, בדיוק בכיס הלא מכוסה, ולהפעיל מחדש את התחנות הקיימות בדרך הפועל, בלוי אשכול ובאלי הורוביץ.",
    "3. לפתוח מעברים להולכי רגל מקצות המבואות הסתומים ודרך הרצועות הירוקות אל התחנות.",
    f"לפי החישוב שלנו, אחרי ההתערבות כל השכונה (100%) תהיה במרחק של 5 דקות הליכה אמיתית מתחנה."], 12)

# 8 - method & sources
s = slide("איך עבדנו")
text(s, Inches(0.5), TOP, Inches(12.3), BODY_H, [
    "**תחנות, קווים ותדירויות",
    "לקחנו את לוחות הזמנים הרשמיים של משרד התחבורה (קובץ GTFS מ-gtfs.mot.gov.il, עודכן ב-29.12.2026). זה אותו מאגר שמזין את \"קו נב\" ואת חצב. ספרנו כמה פעמים כל קו יוצא מכל תחנה בין 07:00 ל-09:00 ביום ראשון 3.1.2027, וחילקנו 120 דקות במספר הזה.",
    "**אזורי שירות וכיסוי",
    "שרטטנו עיגול של 400 מ' סביב כל תחנה פעילה, איחדנו את העיגולים כדי לא לספור חפיפות פעמיים, וחתכנו לפי גבול השכונה. החישוב נעשה בכלי GIS (Python + Shapely).",
    "בגלל שהרחובות לא ישרים, בדקנו גם רדיוס של 300 מ'. זה מקדם עקיפה מקובל של כ-1.33 בין מרחק אווירי למרחק הליכה.",
    "**מה נכלל",
    "תחנות עד 40 מ' מהגבול, כלומר תחנות על הרחובות שתוחמים את השכונה. תחנות מוניות לא נכללו.",
    "**מפת רקע: © OpenStreetMap contributors"], 14)

prs.save(HERE / "כפר-סבא-הירוקה-כיסוי-תחבורה-ציבורית.pptx")
print("slides:", N[0])
