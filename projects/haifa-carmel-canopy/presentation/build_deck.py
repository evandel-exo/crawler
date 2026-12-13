"""Merkaz HaCarmel deck (Hebrew, RTL), rebuilt as an editable PowerPoint from the group's Canva PDF:
same content and images, real text boxes, a native program table and a native colour legend."""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
IMG = HERE / "img"
W, H = Inches(13.333), Inches(7.5)
INK, ACCENT, MUTED = RGBColor(0x26, 0x26, 0x26), RGBColor(0xB5, 0x54, 0x3A), RGBColor(0x6B, 0x6B, 0x6B)
prs = Presentation(); prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]
N = [0]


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
        p.text = ln; para(p, size, bold_first and i == 0, color, align); p.space_after = Pt(6)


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
    text(s, Inches(7), Inches(7.05), Inches(6), Inches(0.4), ["מרכז הכרמל, חיפה – כיכר פעילה בקומת הקרקע"], 11, color=MUTED)
    return s


def grid(s, names, x0, y0, w, h, cols, gap=Inches(0.12)):
    rows = (len(names) + cols - 1) // cols
    cw, ch = (w - gap * (cols - 1)) / cols, (h - gap * (rows - 1)) / rows
    for i, n in enumerate(names):
        pic(s, n, x0 + (i % cols) * (cw + gap), y0 + (i // cols) * (ch + gap), cw, ch)


TOP, BODY_H = Inches(1.7), Inches(5.2)

# 1 — title
N[0] += 1
s = prs.slides.add_slide(BLANK)
pic(s, "im-001-000.jpg", 0, 0, Inches(6.2), H)
text(s, Inches(6.6), Inches(2.0), Inches(6.3), Inches(1.2), ["מרכז הכרמל"], 46, True)
text(s, Inches(6.6), Inches(3.1), Inches(6.3), Inches(1.4), ["כיכר פעילה בקומת הקרקע", "פרגולה שקופה, אור ופתיחת המעבר לבית הקפה"], 22, color=ACCENT)
text(s, Inches(6.6), Inches(5.2), Inches(6.3), Inches(1.0), ["שדרות הנשיא 124–126, חיפה", "פרטי בניין"], 16, color=MUTED)

# 2 — history
s = slide("היסטוריה", "מרכז הכרמל כלב חברתי של השכונה")
pic(s, "im-001-000.jpg", Inches(6.9), TOP, Inches(5.9), BODY_H)
grid(s, ["im-008-014.jpg", "im-008-015.jpg"], Inches(0.5), TOP, Inches(6.2), Inches(3.2), 2)
text(s, Inches(0.5), Inches(5.1), Inches(6.2), Inches(1.8), [
    "גלויה, מרכז הכרמל, אפריל 1967: בתי קפה פתוחים, צל עצים וגלריה של חנויות בשתי קומות.",
    "היום – אותו מבנה, אבל החצר והגלריה ריקות ומוזנחות."], 15)

# 3 — location
s = slide("מיקום ואתר", "שדרות הנשיא, מרכז הכרמל")
pic(s, "im-014-026.jpg", Inches(4.6), TOP, Inches(8.2), Inches(3.3))
grid(s, ["im-002-003.jpg", "im-002-001.jpg", "im-002-002.jpg"], Inches(4.6), Inches(5.15), Inches(8.2), Inches(1.75), 3)
text(s, Inches(0.5), TOP, Inches(3.9), BODY_H, [
    "האתר", "• מרכז מסחרי משנות ה-60, צמוד לבניין מגורים גבוה.",
    "• חזית לשדרות הנשיא – רחוב ראשי עם תחבורה ציבורית.",
    "• מאחור: חצר פנימית ושטח פתוח שכמעט לא בשימוש."], 16, True)

# 4 — historical plans
s = slide("תכניות היסטוריות", "תסריט צמוד לת\"בע – בניין ליד גן האם")
grid(s, ["im-005-011.jpg", "im-006-012.jpg"], Inches(4.4), TOP, Inches(8.4), Inches(3.0), 2)
pic(s, "im-015-027.jpg", Inches(4.4), Inches(4.85), Inches(8.4), Inches(2.05))
text(s, Inches(0.5), TOP, Inches(3.7), BODY_H, [
    "מהארכיון", "• תכנית העיר המקורית ותכנית המבנה בקנ\"מ 1:250.",
    "• את התכנית הסרוקה התאמנו לאוטוקאד וסימנו עליה את האתר.",
    "• הגריד הקונסטרוקטיבי הקיים הוא הבסיס להתערבות."], 16, True)

# 5 — ownership & current state
s = slide("בעלות ומצב קיים", "גוש 10807, חלקה 39 – 4,831 מ\"ר רשום")
pic(s, "im-004-010.jpg", Inches(6.9), TOP, Inches(5.9), Inches(2.4))
grid(s, ["im-003-004.jpg", "im-003-005.jpg", "im-003-006.jpg", "im-003-007.jpg"], Inches(0.5), TOP, Inches(6.2), BODY_H, 2)
text(s, Inches(6.9), Inches(4.3), Inches(5.9), Inches(2.6), [
    "מעיריית חיפה נמסר", "\"מדובר בנכס פרטי המצוי בבעלות מספר רב של בעלי זכויות, דבר המקשה על קידום פעילות ושינויים במתחם.",
    "העירייה בוחנת דרכי פעולה אפשריות ואפשרויות לשדרוג המרחב הציבורי, בהתאם לסדרי העדיפויות ולמשאבים.\""], 14, True)

# 6 — program mapping (native table)
s = slide("מיפוי פרוגרמה 1:500", "שטח המחקר: 180 × 140 מ'")
pic(s, "im-021-064.jpg", Inches(0.5), TOP, Inches(7.4), BODY_H)
rows = [("פרוגרמה", "שטח משוער", "אחוז"), ("מסחר", "5,980 מ\"ר", "23.7%"), ("חניה", "200 מ\"ר", "0.8%"),
        ("שטחים ירוקים", "7,510 מ\"ר", "29.8%"), ("כביש", "6,280 מ\"ר", "24.9%"), ("הליכה", "4,550 מ\"ר", "18.1%"),
        ("תחבורה ציבורית", "520 מ\"ר", "2.1%")]
colors = [None, "8A6FC0", "E39A50", "8FB56F", "7D7D85", "F3DFAE", "5D7CF2"]
tb = s.shapes.add_table(len(rows), 3, Inches(8.2), TOP + Inches(0.3), Inches(4.6), Inches(3.4)).table
for i, r in enumerate(rows):
    for j, v in enumerate(r[::-1] if False else r):
        c = tb.cell(i, 2 - j); c.text = v; para(c.text_frame.paragraphs[0], 14, i == 0, align=PP_ALIGN.CENTER)
        if i and j == 0:
            c.fill.solid(); c.fill.fore_color.rgb = RGBColor.from_string(colors[i])
text(s, Inches(8.2), Inches(5.6), Inches(4.6), Inches(1.2), ["כמעט חצי מהשטח מוקדש לכביש ולחניה; שטח ההליכה קטן ולא רציף."], 14)

# 7 — seating & shade
s = slide("מיפוי ישיבה וצל 1:100")
pic(s, "im-019-058.jpg", Inches(6.9), TOP, Inches(5.9), Inches(3.4))
pic(s, "im-020-062.jpg", Inches(0.5), TOP, Inches(6.2), Inches(3.4))
grid(s, ["im-017-033.jpg", "im-017-044.jpg"], Inches(6.9), Inches(5.25), Inches(5.9), Inches(1.65), 2)
text(s, Inches(0.5), Inches(5.25), Inches(6.2), Inches(1.7), [
    "• מקומות ישיבה מעטים ומפוזרים, בעיקר של בתי העסק.",
    "• הצל מגיע רק מעצי השדרה – החצר והמעבר חשופים או חשוכים."], 15)

# 8 — cleanliness / physical state
s = slide("ניקיון ומצב פיזי", "רצפת בטון מול ריצוף · מדרגות הרוסות · פינות מוזנחות")
grid(s, ["im-024-075.jpg", "im-024-076.jpg", "im-022-068.jpg", "im-022-069.jpg", "im-022-070.jpg", "im-022-071.jpg"],
     Inches(0.5), TOP, Inches(12.3), Inches(4.4), 6)
text(s, Inches(0.5), Inches(6.2), Inches(12.3), Inches(0.8), [
    "שילוב פעולות: ניקיון + ריצוף מחדש + הוספת פינות ישיבה – צעד ראשון שכבר משנה את התחושה במקום."], 16, True)

# 9 — existing sections
s = slide("חתכי מצב קיים 1:250")
pic(s, "page-23.jpg", Inches(0.5), TOP, Inches(6.1), BODY_H)
pic(s, "page-28.jpg", Inches(6.7), TOP, Inches(6.1), BODY_H)

# 10 — proposed section
s = slide("מצב קיים מול מצב מוצע 1:250", "סככה שקופה מעל החצר, המשך הגריד הקיים")
pic(s, "page-27.jpg", Inches(0.5), TOP, Inches(12.3), BODY_H)

# 10a — floor plans 12.12 (section lines A-A and B-B are marked on them)
for name, title, sub, notes in (
        ("plan-floor-1.jpg", "תכנית קומה 1 – מפלס החצר", "משתלה, אזור אירועים מקורה, בית קפה וחדרי עבודה",
         ["• משתלה ואזור אירועים מקורה (400–500 מ\"ר) מתחת לפרגולה השקופה.",
          "• עמודי הפרגולה על הגריד הקיים: כל שורה שלישית (~9 מ') לאורך וכל 7 מ' לרוחב.",
          "• בית קפה, מטבח, חדרי סדנה וחדרי עבודה שקטים בין המשתלה לחצר.",
          "• קו החתך A-A עובר לאורך המתחם – מהמשתלה, דרך בית הקפה והחצר, אל הרחוב."]),
        ("plan-floor-2.jpg", "תכנית קומה 2 – מפלס הרחוב", "חנויות סביב החצר הכפולה, כניסות מהרחוב",
         ["• חנויות 24.5 מ\"ר משני צידי החצר בגובה כפול.",
          "• המשתלה מסומנת בקו מקווקו – היא במפלס הנמוך, מתחת.",
          "• כניסת ספקים ורמפה לחניה בצד המזרחי."])):
    s = slide(title, sub)
    pic(s, name, Inches(0.5), TOP, Inches(6.0), BODY_H)
    text(s, Inches(6.8), TOP, Inches(6.0), BODY_H, ["מה רואים בתכנית"] + notes, 16, True)

# 10b — proposed section A-A through the nursery + connection detail
s = slide("חתך A-A – מצב מוצע דרך המשתלה 1:250", "הפרגולה השקופה מעל המשתלה והחיבור שלה לבניין")
pic(s, "nursery-section-1-250.png", Inches(0.5), TOP, Inches(12.3), Inches(2.6))
pic(s, "detail-1-connection-1-20.png", Inches(0.5), Inches(4.4), Inches(5.6), Inches(2.6))
text(s, Inches(6.4), Inches(4.4), Inches(6.4), Inches(2.6), [
    "לפי ההשראה – Urban Garden (ArchDaily)", "• עמודי עץ למינציה עם לוחות פלדה, מסבכי \"שן מסור\" עם כבל פלדה Ø30 ותמוכות, גג פוליקרבונט.",
    "• העמודים על כל שורה שלישית בגריד של תכנית קומה 1 – מפתחים של ~9 מ', לאורך 29.5 מ'.",
    "• פרט 1: המסבך האחרון נשען על זווית פלדה בקיר הבניין הקיים, ופח איטום נכנס מתחת לקופינג."], 15, True)

# 11 — Urban Garden
s = slide("השראה: Urban Garden", "taller paralelo + HRBT, מקסיקו סיטי, 2018")
pic(s, "im-025-077.jpg", Inches(6.9), TOP, Inches(5.9), Inches(3.4))
pic(s, "im-026-078.jpg", Inches(6.9), Inches(5.2), Inches(5.9), Inches(1.7))
text(s, Inches(0.5), TOP, Inches(6.2), BODY_H, [
    "ביתן עץ לגינה קהילתית", "• ריבוע 36×36 מ' (1,296 מ\"ר), גריד 12 מ'.",
    "• עמודי עץ למינציה 0.19×1.20 מ' עם לוחות פלדה שחורים.",
    "• מסבכי \"שן מסור\" כל 2.4 מ': קורת עץ משופעת, כבל פלדה Ø30 ותמוכות.",
    "• גג פוליקרבונט – צל והגנה מגשם, והרבה אור.",
    "• מגיע מעל העצים הקיימים – \"חממה ויקטוריאנית\" בבנייה עכשווית."], 16, True)

# 12 — adjustable transparent roof
s = slide("גג שקוף ומתכוונן", "רפפות שנפתחות לאוורור ונסגרות בגשם")
grid(s, ["im-029-089.jpg", "im-029-088.jpg"], Inches(7.6), TOP, Inches(5.2), Inches(2.4), 2)
grid(s, ["im-029-087.jpg", "im-029-085.jpg"], Inches(0.5), TOP, Inches(6.9), BODY_H, 1)
text(s, Inches(7.6), Inches(4.3), Inches(5.2), Inches(2.6), [
    "למה?", "• שליטה באור ובצל לאורך היום והשנה.",
    "• אוורור טבעי בקיץ, הגנה מגשם בחורף.",
    "• אפשרות לשלב פאנלים סולאריים בגג."], 16, True)

# 13 — spatial references
s = slide("השראה: חלל, אור ומדרגות")
grid(s, ["im-030-090.jpg", "im-030-091.jpg", "im-033-097.jpg", "im-033-096.jpg"], Inches(0.5), TOP, Inches(12.3), BODY_H, 4)

# 14 — new program (native legend)
s = slide("חלוקה לפרוגרמה חדשה", "ישיבה ושהייה · מסחר וצריכה · תשתיות")
items = [("אזורי ישיבה ושהייה", "9DB7D9"), ("מסחר וחנויות", "D9A2BC"), ("משתלה ומכירת צמחים", "8FB56F"),
         ("בית קפה ומסעדות", "D99A6C"), ("שוק ודוכנים מתחלפים", "E3C46B"), ("גינון וצמחייה ציבורית", "B9D39A"),
         ("משחק ופנאי", "B3A2D9"), ("פעילות קהילתית וסדנאות", "7FC5BD"), ("רחבת אירועים והופעות", "D98080"),
         ("מעברים ותנועה", "D9CDB6"), ("שירותים ותשתיות", "A6A6A6")]
for i, (name, col) in enumerate(items):
    c, r = divmod(i, 6)
    x = Inches(12.8) - Inches(0.45) - c * Inches(6.2); y = TOP + Inches(0.15) + r * Inches(0.85)
    sw = s.shapes.add_shape(1, x, y, Inches(0.45), Inches(0.45))
    sw.fill.solid(); sw.fill.fore_color.rgb = RGBColor.from_string(col); sw.line.fill.background()
    text(s, x - Inches(5.4), y - Inches(0.05), Inches(5.3), Inches(0.5), [name], 18)

# 15 — layout & furniture
s = slide("חלוקה ראשונית ומיקום רהיטים", "על גבי התכנית הקיימת והגריד המורחב")
pic(s, "im-032-094.jpg", Inches(6.9), TOP, Inches(5.9), BODY_H)
pic(s, "im-032-095.jpg", Inches(0.5), TOP, Inches(6.2), BODY_H)

# 16 — the intervention
s = slide("ההתערבות", "כיכר פעילה בקומת הקרקע")
pic(s, "im-025-077.jpg", Inches(0.5), TOP, Inches(6.2), BODY_H)
text(s, Inches(6.9), TOP, Inches(5.9), BODY_H, [
    "מה אנחנו מציעות", "• פרגולה שקופה מעץ ופלדה על הגריד הקיים – אור וצל במקום חושך.",
    "• פתיחת המעבר בין הסככה הקיימת, הכיכר ובית הקפה.",
    "• כיכר פעילה: ישיבה, דוכנים מתחלפים, רחבת אירועים וצמחייה.",
    "• ניקיון, ריצוף חדש ותיקון המדרגות – החייאת הגלריה."], 18, True)

# 17 — drawing style references
s = slide("רפרנסים לשפת הגרפיקה")
grid(s, ["im-034-098.jpg", "im-034-099.jpg", "im-034-100.jpg"], Inches(0.5), TOP, Inches(12.3), BODY_H, 3)

out = HERE / "מרכז-הכרמל-מצגת-v5.pptx"
prs.save(out); print("saved", len(prs.slides))
