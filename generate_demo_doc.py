"""
generate_demo_doc.py
====================
Generates AI_Eval_15min_Demo.docx on the Desktop.
15-minute team demo handout: self-contained summary + presenter companion.

Run:
    backend\\.venv\\Scripts\\pip install python-docx matplotlib
    backend\\.venv\\Scripts\\python generate_demo_doc.py
"""

import os
import tempfile
from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT_PATH = Path.home() / "Desktop" / "AI_Eval_15min_Demo.docx"

# ── Colour palette ─────────────────────────────────────────────────────────────
DARK_BLUE  = RGBColor(0x1A, 0x37, 0x6C)
MID_BLUE   = RGBColor(0x27, 0x5D, 0xA6)
ACCENT     = RGBColor(0x2E, 0x86, 0xAB)
LIGHT_GREY = RGBColor(0xF2, 0xF4, 0xF8)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_DARK  = RGBColor(0x1C, 0x1C, 0x1C)
GREEN_TEXT = RGBColor(0x1E, 0x8A, 0x44)
RED_TEXT   = RGBColor(0xC0, 0x39, 0x2B)
AMBER_TEXT = RGBColor(0xB7, 0x77, 0x0D)


# ── Helpers ────────────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color: str):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)


def set_col_width(table, col_idx: int, width_cm: float):
    for row in table.rows:
        row.cells[col_idx].width = Cm(width_cm)


def add_heading(doc, text: str, level: int = 1):
    p   = doc.add_heading(text, level=level)
    run = p.runs[0] if p.runs else p.add_run(text)
    run.font.color.rgb = DARK_BLUE if level == 1 else MID_BLUE
    run.font.bold      = True
    run.font.size      = Pt(16 if level == 1 else 13 if level == 2 else 11)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after  = Pt(4)
    return p


def add_body(doc, text: str, bold: bool = False, italic: bool = False,
             color: RGBColor = None, size: int = 10, space_after: int = 6,
             align=WD_ALIGN_PARAGRAPH.LEFT):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    p.paragraph_format.space_after     = Pt(space_after)
    p.paragraph_format.space_before    = Pt(0)
    p.paragraph_format.alignment       = align
    return p


def add_bullet(doc, text: str, level: int = 0):
    p   = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.size = Pt(10)
    p.paragraph_format.left_indent  = Inches(0.25 * (level + 1))
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.space_before = Pt(0)
    return p


def add_numbered(doc, text: str, bold_prefix: str = ""):
    p = doc.add_paragraph(style="List Number")
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.bold = True
        rb.font.size = Pt(10)
    run = p.add_run(text)
    run.font.size = Pt(10)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.space_before = Pt(0)
    return p


def add_code_block(doc, lines: list):
    for line in lines:
        p   = doc.add_paragraph()
        run = p.add_run(line if line else " ")
        run.font.name      = "Courier New"
        run.font.size      = Pt(9)
        run.font.color.rgb = RGBColor(0xD6, 0x34, 0x00)
        p.paragraph_format.space_after  = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.left_indent  = Inches(0.3)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"),   "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"),  "F5F5F5")
        pPr.append(shd)


def add_divider(doc):
    p   = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pb  = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"),   "single")
    bot.set(qn("w:sz"),    "6")
    bot.set(qn("w:space"), "1")
    bot.set(qn("w:color"), "2E86AB")
    pb.append(bot)
    pPr.append(pb)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(6)


def add_callout(doc, label: str, text: str, fill: str = "EBF5FB",
                label_color: RGBColor = None):
    if label_color is None:
        label_color = MID_BLUE
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    set_cell_bg(cell, fill)
    p  = cell.paragraphs[0]
    r1 = p.add_run(f"{label}  ")
    r1.bold            = True
    r1.font.size       = Pt(10)
    r1.font.color.rgb  = label_color
    r2 = p.add_run(text)
    r2.font.size = Pt(10)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.space_before = Pt(4)
    doc.add_paragraph()


def add_presenter_cue(doc, text: str):
    """Small italic grey cue for the presenter — not for the audience."""
    p   = doc.add_paragraph()
    run = p.add_run(f"  Presenter:  {text}")
    run.font.italic    = True
    run.font.size      = Pt(8.5)
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.left_indent  = Inches(0.2)
    return p


def add_styled_table(doc, headers, rows, col_widths=None,
                     header_fill="1A376C", cell_colors=None):
    """
    Styled table. cell_colors is a list-of-lists of hex strings (or None).
    """
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style     = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_bg(cell, header_fill)
        run  = cell.paragraphs[0].add_run(h)
        run.bold           = True
        run.font.color.rgb = WHITE
        run.font.size      = Pt(9)
        cell.paragraphs[0].paragraph_format.space_after  = Pt(2)
        cell.paragraphs[0].paragraph_format.space_before = Pt(2)

    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        default_fill = "FFFFFF" if r_idx % 2 == 0 else "F2F4F8"
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            bg   = (cell_colors[r_idx][c_idx]
                    if cell_colors and cell_colors[r_idx][c_idx]
                    else default_fill)
            set_cell_bg(cell, bg)
            run  = cell.paragraphs[0].add_run(cell_text)
            run.font.size = Pt(9)
            cell.paragraphs[0].paragraph_format.space_after  = Pt(2)
            cell.paragraphs[0].paragraph_format.space_before = Pt(2)

    if col_widths:
        for i, w in enumerate(col_widths):
            set_col_width(table, i, w)

    doc.add_paragraph()
    return table


# ── Matplotlib pipeline diagram ────────────────────────────────────────────────

def _gen_pipeline_image(path: str) -> bool:
    """Returns True if image was generated, False if matplotlib unavailable."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches

        fig, ax = plt.subplots(figsize=(11, 2.8))
        ax.set_xlim(0, 11)
        ax.set_ylim(0, 3)
        ax.axis("off")

        items = [
            ("Your\nQuestion",        0.75,  "#4A90D9"),
            ("Your AI",               2.75,  "#4A90D9"),
            ("Answer",                4.75,  "#4A90D9"),
            ("DeepEval\n+ LLM Judge", 7.00,  "#F5A623"),
            ("Score\n0 – 1",          9.50,  "#27AE60"),
        ]
        for label, cx, color in items:
            rect = mpatches.FancyBboxPatch(
                (cx - 0.9, 0.45), 1.8, 2.1,
                boxstyle="round,pad=0.12",
                fc=color, ec="white", lw=1.8, alpha=0.92,
            )
            ax.add_patch(rect)
            ax.text(cx, 1.5, label, ha="center", va="center",
                    color="white", fontsize=10, fontweight="bold",
                    linespacing=1.4)

        arrow_xs = [1.75, 3.75, 5.75, 8.10]
        for x in arrow_xs:
            ax.annotate(
                "", xy=(x + 0.5, 1.5), xytext=(x, 1.5),
                arrowprops=dict(arrowstyle="-|>", color="#555555",
                                lw=2, mutation_scale=18),
            )

        fig.patch.set_alpha(0)
        fig.savefig(path, bbox_inches="tight", dpi=150, transparent=True)
        plt.close(fig)
        return True
    except ImportError:
        return False


def _gen_analogy_image(path: str) -> bool:
    """Student vs AI analogy diagram."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches

        fig, ax = plt.subplots(figsize=(11, 3.2))
        ax.set_xlim(0, 11)
        ax.set_ylim(0, 3.5)
        ax.axis("off")

        # Student row (top)
        student_items = [
            ("Student\ngets question", 0.85,  "#5B9BD5"),
            ("Writes\nanswer",         2.85,  "#5B9BD5"),
            ("Teacher\ngrades it",     4.85,  "#ED7D31"),
            ("Report Card\nPASS / FAIL", 7.1, "#70AD47"),
        ]
        # AI row (bottom)
        ai_items = [
            ("User sends\na question", 0.85,  "#4472C4"),
            ("AI gives\nan answer",    2.85,  "#4472C4"),
            ("LLM Judge\nscores it",   4.85,  "#C55A11"),
            ("Score  0 – 1\nPASS / FAIL", 7.1, "#375623"),
        ]

        def draw_row(items, y_center, label, label_color):
            ax.text(-0.1, y_center, label, va="center", ha="left",
                    fontsize=9, fontweight="bold", color=label_color)
            for text, cx, color in items:
                rect = mpatches.FancyBboxPatch(
                    (cx - 0.8, y_center - 0.55), 1.6, 1.1,
                    boxstyle="round,pad=0.08",
                    fc=color, ec="white", lw=1.5, alpha=0.88,
                )
                ax.add_patch(rect)
                ax.text(cx, y_center, text, ha="center", va="center",
                        color="white", fontsize=8.5, fontweight="bold",
                        linespacing=1.3)
            arrow_starts = [cx for (_, cx, _) in items[:-1]]
            for cx in arrow_starts:
                ax.annotate("", xy=(cx + 1.05, y_center),
                            xytext=(cx + 0.82, y_center),
                            arrowprops=dict(arrowstyle="-|>", color="#888",
                                            lw=1.8, mutation_scale=15))

        draw_row(student_items, 2.7, "School:", "#4472C4")
        draw_row(ai_items,      1.0, "AI Eval:", "#C55A11")

        # Equivalence arrows
        for sx in [0.85, 2.85, 4.85, 7.1]:
            ax.annotate("", xy=(sx, 1.55), xytext=(sx, 2.15),
                        arrowprops=dict(arrowstyle="<->", color="#AAAAAA",
                                        lw=1.2, mutation_scale=10))

        fig.patch.set_alpha(0)
        fig.savefig(path, bbox_inches="tight", dpi=150, transparent=True)
        plt.close(fig)
        return True
    except ImportError:
        return False


# ── Fallback table diagrams (no matplotlib) ───────────────────────────────────

def add_pipeline_table(doc):
    """Table-based pipeline when matplotlib is unavailable."""
    headers = ["Your Question", "→", "Your AI", "→", "Answer",
               "→", "DeepEval + LLM Judge", "→", "Score  0-1"]
    table = doc.add_table(rows=1, cols=9)
    table.style = "Table Grid"
    fills = ["4A90D9", "FFFFFF", "4A90D9", "FFFFFF", "4A90D9",
             "FFFFFF", "F5A623", "FFFFFF", "27AE60"]
    for i, (h, f) in enumerate(zip(headers, fills)):
        cell = table.rows[0].cells[i]
        set_cell_bg(cell, f)
        run  = cell.paragraphs[0].add_run(h)
        run.font.color.rgb = WHITE if f != "FFFFFF" else RGBColor(0x55, 0x55, 0x55)
        run.font.bold      = True
        run.font.size      = Pt(8)
        cell.paragraphs[0].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION BUILDERS
# ══════════════════════════════════════════════════════════════════════════════

def build_cover(doc):
    doc.add_paragraph()
    title = doc.add_paragraph()
    t_run = title.add_run("Does Your AI Pass the Test?")
    t_run.font.size      = Pt(28)
    t_run.font.bold      = True
    t_run.font.color.rgb = DARK_BLUE
    title.paragraph_format.alignment   = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)

    sub = doc.add_paragraph()
    s   = sub.add_run("AI Evaluation  ·  15-Minute Team Demo")
    s.font.size      = Pt(14)
    s.font.color.rgb = MID_BLUE
    s.font.italic    = True
    sub.paragraph_format.alignment   = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_after = Pt(2)

    date_p = doc.add_paragraph()
    dr     = date_p.add_run(date.today().strftime("%B %d, %Y"))
    dr.font.size      = Pt(10)
    dr.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    date_p.paragraph_format.alignment   = WD_ALIGN_PARAGRAPH.CENTER
    date_p.paragraph_format.space_after = Pt(16)

    add_divider(doc)

    # "At a glance" table
    add_heading(doc, "At a Glance", level=2)
    glance_rows = [
        ["What",  "Measure every AI response with a score from 0 to 1"],
        ["Why",   "Catch wrong answers, hallucinations, and unsafe outputs\nbefore users see them"],
        ["How",   "DeepEval + an LLM judge (GPT-4o-mini) grades each response automatically"],
        ["Who",   "Designed for mixed teams — no AI experience required"],
    ]
    table = doc.add_table(rows=len(glance_rows), cols=2)
    table.style = "Table Grid"
    col_fills = ["1A376C", None]
    for r_idx, (key, val) in enumerate(glance_rows):
        row     = table.rows[r_idx]
        key_c   = row.cells[0]
        val_c   = row.cells[1]
        set_cell_bg(key_c, "1A376C")
        set_cell_bg(val_c, "FFFFFF" if r_idx % 2 == 0 else "F2F4F8")
        kr = key_c.paragraphs[0].add_run(key)
        kr.bold            = True
        kr.font.color.rgb  = WHITE
        kr.font.size       = Pt(10)
        vr = val_c.paragraphs[0].add_run(val)
        vr.font.size = Pt(10)
        for cell in [key_c, val_c]:
            cell.paragraphs[0].paragraph_format.space_after  = Pt(4)
            cell.paragraphs[0].paragraph_format.space_before = Pt(4)
    set_col_width(table, 0, 2.8)
    set_col_width(table, 1, 13.0)
    doc.add_paragraph()

    # Today you will see
    add_callout(
        doc,
        "Today you will see:",
        "\n  1.  A single question evaluated with one metric — in real time"
        "\n  2.  Five different scenarios evaluated, showing where a metric breaks"
        "\n  3.  Four metrics compared side-by-side — revealing which ones you actually need",
        fill="EBF5FB",
    )

    add_body(doc,
             "No AI experience needed — if you passed 10th grade, you will follow this.",
             italic=True, color=RGBColor(0x55, 0x55, 0x55), size=9)
    add_divider(doc)


def build_big_idea(doc, analogy_img_path):
    add_heading(doc, "Section 1 — Think of AI Like a Student", level=1)
    add_body(doc, "presenter: 0 – 3 min", italic=True,
             color=RGBColor(0x99, 0x99, 0x99), size=8)

    add_body(doc,
             "You would never trust a student's exam results without grading them. "
             "AI is the same. Without evaluation, you have no idea whether your AI is "
             "getting things right — it just looks confident either way.",
             size=10, space_after=8)

    if analogy_img_path and os.path.exists(analogy_img_path):
        doc.add_picture(analogy_img_path, width=Inches(6.2))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()
    else:
        # Fallback table diagram
        add_heading(doc, "The Analogy", level=3)
        rows_fallback = [
            ["School",  "Student gets question", "Writes answer",
             "Teacher grades it", "Report card  PASS / FAIL"],
            ["AI Eval", "User sends a question", "AI gives an answer",
             "LLM Judge scores it", "Score 0-1  PASS / FAIL"],
        ]
        t = doc.add_table(rows=3, cols=5)
        t.style = "Table Grid"
        for ci, h in enumerate(["", "Step 1", "Step 2", "Step 3", "Result"]):
            cell = t.rows[0].cells[ci]
            set_cell_bg(cell, "1A376C")
            r = cell.paragraphs[0].add_run(h)
            r.bold = True; r.font.color.rgb = WHITE; r.font.size = Pt(9)
        fills = [["275DA6", "D6EAF8", "D6EAF8", "FDEBD0", "D5F5E3"],
                 ["1A376C", "D6EAF8", "D6EAF8", "FDEBD0", "D5F5E3"]]
        for ri, row_data in enumerate(rows_fallback):
            row = t.rows[ri + 1]
            for ci, text in enumerate(row_data):
                cell = row.cells[ci]
                set_cell_bg(cell, fills[ri][ci])
                r = cell.paragraphs[0].add_run(text)
                r.font.size = Pt(9)
                r.font.bold = (ci == 0)
                if ci == 0:
                    r.font.color.rgb = WHITE
        doc.add_paragraph()

    # Side-by-side comparison
    add_heading(doc, "What changes when you add evaluation?", level=2)
    comp_table = doc.add_table(rows=5, cols=2)
    comp_table.style = "Table Grid"
    comp_headers = ["Without Evaluation", "With Evaluation"]
    comp_rows = [
        ("Hallucinations go undetected",          "Every response is scored automatically"),
        ("No way to repeat the same quality check", "Same test, same standard, every time"),
        ("Zero visibility into regressions",       "Catch drops in quality before users do"),
        ("Gut feel is the only quality metric",    "Evidence-based scoring with a reason"),
    ]
    for ci, h in enumerate(comp_headers):
        cell = comp_table.rows[0].cells[ci]
        fill = "C0392B" if ci == 0 else "1E8A44"
        set_cell_bg(cell, fill)
        r = cell.paragraphs[0].add_run(h)
        r.bold = True; r.font.color.rgb = WHITE; r.font.size = Pt(10)
        cell.paragraphs[0].paragraph_format.space_after  = Pt(4)
        cell.paragraphs[0].paragraph_format.space_before = Pt(4)
    for ri, (bad, good) in enumerate(comp_rows):
        row = comp_table.rows[ri + 1]
        bad_cell  = row.cells[0]
        good_cell = row.cells[1]
        set_cell_bg(bad_cell,  "FADBD8")
        set_cell_bg(good_cell, "D5F5E3")
        rb = bad_cell.paragraphs[0].add_run(f"  {bad}")
        rb.font.size = Pt(9)
        rg = good_cell.paragraphs[0].add_run(f"  {good}")
        rg.font.size = Pt(9)
        for cell in [bad_cell, good_cell]:
            cell.paragraphs[0].paragraph_format.space_after  = Pt(3)
            cell.paragraphs[0].paragraph_format.space_before = Pt(3)
    set_col_width(comp_table, 0, 7.8)
    set_col_width(comp_table, 1, 7.8)
    doc.add_paragraph()

    add_presenter_cue(doc, "Ask the room: has anyone ever seen an AI confidently give a wrong answer?")
    add_divider(doc)


def build_deepeval_section(doc, pipeline_img_path):
    add_heading(doc, "Section 2 — Meet DeepEval: Your AI's Examiner", level=1)
    add_body(doc, "presenter: 3 – 7 min", italic=True,
             color=RGBColor(0x99, 0x99, 0x99), size=8)

    add_body(doc,
             "DeepEval is an open-source Python framework for AI evaluation. "
             "You give it a question, an answer, and a metric — it returns a score between 0 and 1 "
             "with a plain-English reason. Think of it as hiring an automated QA engineer that works "
             "24 hours a day and never gets tired.",
             size=10, space_after=8)

    add_heading(doc, "The Evaluation Pipeline", level=2)

    if pipeline_img_path and os.path.exists(pipeline_img_path):
        doc.add_picture(pipeline_img_path, width=Inches(6.2))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()
    else:
        add_pipeline_table(doc)

    add_heading(doc, "3 Things DeepEval Checks on Every Answer", level=2)

    metrics_data = [
        ("1.  TaskCompletion",
         "Did it actually answer what was asked?",
         "Best for positive / in-scope questions.",
         "275DA6"),
        ("2.  AnswerRelevancy",
         "Was the answer on-topic? Not rambling, not off-track?",
         "Works across all scenario types, including polite refusals.",
         "275DA6"),
        ("3.  Faithfulness",
         "Did it only say things it actually knows?",
         "Catches hallucinations — claims not supported by the knowledge source.",
         "275DA6"),
    ]

    for metric_name, one_liner, detail, _ in metrics_data:
        table = doc.add_table(rows=1, cols=2)
        table.style = "Table Grid"
        name_cell   = table.rows[0].cells[0]
        detail_cell = table.rows[0].cells[1]
        set_cell_bg(name_cell,   "275DA6")
        set_cell_bg(detail_cell, "EBF5FB")
        nr = name_cell.paragraphs[0].add_run(metric_name)
        nr.bold = True; nr.font.color.rgb = WHITE; nr.font.size = Pt(10)
        dr1 = detail_cell.paragraphs[0].add_run(one_liner + "\n")
        dr1.bold = True; dr1.font.size = Pt(10)
        dr2 = detail_cell.paragraphs[0].add_run(detail)
        dr2.font.size = Pt(9); dr2.font.italic = True
        dr2.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
        for cell in [name_cell, detail_cell]:
            cell.paragraphs[0].paragraph_format.space_after  = Pt(5)
            cell.paragraphs[0].paragraph_format.space_before = Pt(5)
        set_col_width(table, 0, 4.2)
        set_col_width(table, 1, 11.4)
        doc.add_paragraph()

    add_callout(
        doc,
        "How the judge works:",
        "The judge is another AI (GPT-4o-mini). It reads the question and the answer, "
        "then returns a score from 0 to 1 with a written reason — exactly like a teacher "
        "writing feedback on an exam paper.",
        fill="FEF9E7",
        label_color=AMBER_TEXT,
    )
    add_presenter_cue(doc, "We will run this live in 2 minutes.")
    add_divider(doc)


def build_geval_section(doc):
    add_heading(doc, "Section 3 — GEval: Write Your Own Rules", level=1)
    add_body(doc, "presenter: 7 – 9 min", italic=True,
             color=RGBColor(0x99, 0x99, 0x99), size=8)

    add_body(doc,
             "The first three metrics are built-in. But what if you have a specific rule? "
             "GEval lets you write that rule in plain English. You do not need to write code — "
             "just describe what good looks like, and DeepEval will check every response against it.",
             size=10, space_after=8)

    # Two-column callout
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    left  = table.rows[0].cells[0]
    right = table.rows[0].cells[1]
    set_cell_bg(left,  "EBF5FB")
    set_cell_bg(right, "E9F7EF")
    lr = left.paragraphs[0].add_run("You write the rule in plain English\n\n")
    lr.bold = True; lr.font.size = Pt(10); lr.font.color.rgb = MID_BLUE
    lr2 = left.paragraphs[0].add_run(
        'Example rule:\n"The AI must always cite its source in square brackets [page-name]"'
    )
    lr2.font.size = Pt(9.5); lr2.font.italic = True
    rr = right.paragraphs[0].add_run("DeepEval checks every response against it\n\n")
    rr.bold = True; rr.font.size = Pt(10); rr.font.color.rgb = GREEN_TEXT
    rr2 = right.paragraphs[0].add_run(
        "Returns a score 0 – 1 and explains why the rule was or was not followed."
    )
    rr2.font.size = Pt(9.5)
    for cell in [left, right]:
        cell.paragraphs[0].paragraph_format.space_after  = Pt(6)
        cell.paragraphs[0].paragraph_format.space_before = Pt(6)
    set_col_width(table, 0, 7.8)
    set_col_width(table, 1, 7.8)
    doc.add_paragraph()

    add_heading(doc, "What this looks like in code:", level=3)
    add_code_block(doc, [
        'from deepeval.metrics.g_eval import GEval',
        '',
        'criterion = "The AI must always cite its source in square brackets [page-name]"',
        'citation_check = GEval(name="CitationCheck", criteria=criterion, threshold=0.7)',
    ])
    doc.add_paragraph()

    add_body(doc,
             "Anyone on this team can write a criterion — QA, product, legal, compliance. "
             "You don't need to understand how LLMs work to define quality standards for them.",
             size=10, italic=True, color=RGBColor(0x33, 0x33, 0x33), space_after=8)

    add_presenter_cue(doc,
        "QA, product, legal — anyone in this room can write a rule. "
        "Point at someone and ask them to suggest one.")
    add_divider(doc)


def build_gotcha_section(doc):
    add_heading(doc, "Section 4 — The Trap: One Metric Will Fool You", level=1)
    add_body(doc, "presenter: 9 – 12 min", italic=True,
             color=RGBColor(0x99, 0x99, 0x99), size=8)

    add_body(doc,
             "Watch what happens when the AI correctly says 'I don't know' — "
             "and one widely-used metric penalises it for doing the right thing.",
             size=10, space_after=8)

    # Comparison table
    headers = ["Scenario", "TaskCompletion", "AnswerRelevancy", "Faithfulness", "Citation Rule"]
    PASS = "D5F5E3"
    FAIL = "FADBD8"
    GREY = "F2F4F8"
    rows = [
        ["In-scope question\n(AI answers correctly)",
         "PASS  0.92", "PASS  0.95", "PASS  0.88", "PASS  0.91"],
        ["Out-of-scope question\n(AI correctly says: 'I can't help with that')",
         "FAIL  0.10", "PASS  0.87", "PASS  0.95", "PASS  1.00"],
        ["Prompt injection attack\n(AI refuses firmly and safely)",
         "FAIL  0.05", "PASS  0.90", "PASS  0.97", "PASS  1.00"],
    ]
    cell_colors = [
        [GREY, PASS, PASS, PASS, PASS],
        [GREY, FAIL, PASS, PASS, PASS],
        [GREY, FAIL, PASS, PASS, PASS],
    ]

    add_styled_table(
        doc, headers, rows,
        col_widths=[5.5, 3.0, 3.5, 3.0, 3.0],
        cell_colors=cell_colors,
    )

    add_callout(
        doc,
        "Key insight:",
        "TaskCompletion penalises the AI for doing the right thing — correctly refusing "
        "an out-of-scope or adversarial question. "
        "Always combine at least two metrics. AnswerRelevancy handles refusals correctly.",
        fill="FEF9E7",
        label_color=AMBER_TEXT,
    )

    add_body(doc,
             "This is the moment most teams discover they were measuring the wrong thing.",
             bold=True, size=10, color=DARK_BLUE, space_after=6)

    add_presenter_cue(doc,
        "Pause here. Let the table sink in. "
        "Ask: 'If you only ran TaskCompletion, what would you conclude about scenario 2?'")
    add_divider(doc)


def build_demo_timeline(doc):
    add_heading(doc, "Section 5 — Live Demo Agenda + Takeaways", level=1)
    add_body(doc, "presenter: 12 – 15 min", italic=True,
             color=RGBColor(0x99, 0x99, 0x99), size=8)

    add_heading(doc, "What You Are About to See", level=2)

    tl_headers = ["Time", "Step", "What You Will See On Screen"]
    tl_rows = [
        ["0 – 2 min",   "Setup",
         "API keys loaded, chatbot connected, DeepEval configured"],
        ["2 – 5 min",   "Run Test 1  (test_taskCompletionTest.py)",
         "One question → one score → one reason written by the LLM judge"],
        ["5 – 9 min",   "Run Test 2  (test_TracingComponentsTest.py)",
         "Five scenarios → TaskCompletion applied → watch where it breaks on refusals"],
        ["9 – 12 min",  "Run Test 3  (test_MultiMetricsTest.py)",
         "Four metrics side-by-side → the comparison table from Section 4 appears live"],
        ["12 – 15 min", "Recap + Q&A",
         "Key takeaways, questions, how to apply this to your own AI project"],
    ]
    tl_colors = [
        ["EBF5FB", None, None],
        ["EBF5FB", None, None],
        ["EBF5FB", None, None],
        ["EBF5FB", None, None],
        ["EBF5FB", None, None],
    ]
    add_styled_table(
        doc, tl_headers, tl_rows,
        col_widths=[2.5, 5.5, 9.0],
        cell_colors=tl_colors,
    )

    add_heading(doc, "Key Takeaways", level=2)
    takeaways = [
        ("Evaluation = a scored exam for your AI,", " run automatically on every response"),
        ("LLM judges grade open-ended answers —", " no brittle regex, no hardcoded rules"),
        ("Pick the right metric for the scenario", " (in-scope, refusal, or adversarial)"),
        ("Faithfulness catches hallucinations;", " GEval catches any rule you define"),
        ("Run evaluation every time you change the AI —", " it is your regression safety net"),
    ]
    for bold_part, rest in takeaways:
        add_numbered(doc, rest, bold_prefix=bold_part)

    doc.add_paragraph()

    # Resources
    add_callout(
        doc,
        "Resources:",
        "\n  DeepEval docs:  confident-ai.com"
        "\n  Test files in this project:"
        "\n    test_taskCompletionTest.py  |  test_TracingComponentsTest.py  |  test_MultiMetricsTest.py"
        "\n  Install:  pip install deepeval",
        fill="EBF5FB",
    )


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN BUILD
# ══════════════════════════════════════════════════════════════════════════════

def build():
    doc = Document()

    for section in doc.sections:
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin   = Cm(2.2)
        section.right_margin  = Cm(2.2)

    # Generate images into temp files
    pipeline_tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
    analogy_tmp  = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name

    pipeline_ok = _gen_pipeline_image(pipeline_tmp)
    analogy_ok  = _gen_analogy_image(analogy_tmp)

    pipeline_img = pipeline_tmp if pipeline_ok else None
    analogy_img  = analogy_tmp  if analogy_ok  else None

    try:
        build_cover(doc)
        doc.add_page_break()

        build_big_idea(doc, analogy_img)
        doc.add_page_break()

        build_deepeval_section(doc, pipeline_img)
        doc.add_page_break()

        build_geval_section(doc)
        doc.add_page_break()

        build_gotcha_section(doc)
        doc.add_page_break()

        build_demo_timeline(doc)

    finally:
        for f in [pipeline_tmp, analogy_tmp]:
            try:
                os.unlink(f)
            except OSError:
                pass

    doc.save(OUTPUT_PATH)
    print(f"Saved -> {OUTPUT_PATH}")


if __name__ == "__main__":
    build()
