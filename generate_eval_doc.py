"""
generate_eval_doc.py
====================
Generates AI_Evaluation_Strategy_Guide.docx on the Desktop.

Run:
    backend\.venv\Scripts\pip install python-docx
    backend\.venv\Scripts\python generate_eval_doc.py
"""

from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

OUTPUT_PATH = Path.home() / "Desktop" / "AI_Evaluation_Strategy_Guide.docx"

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_BLUE  = RGBColor(0x1A, 0x37, 0x6C)   # headings
MID_BLUE   = RGBColor(0x27, 0x5D, 0xA6)   # sub-headings
ACCENT     = RGBColor(0x2E, 0x86, 0xAB)   # table headers, callout borders
LIGHT_GREY = RGBColor(0xF2, 0xF4, 0xF8)   # table header fill
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_DARK  = RGBColor(0x1C, 0x1C, 0x1C)
GREEN      = RGBColor(0x1E, 0x8A, 0x44)
RED        = RGBColor(0xC0, 0x39, 0x2B)


# ── Helpers ───────────────────────────────────────────────────────────────────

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
    p = doc.add_heading(text, level=level)
    run = p.runs[0] if p.runs else p.add_run(text)
    run.font.color.rgb = DARK_BLUE if level == 1 else MID_BLUE
    run.font.bold = True
    run.font.size = Pt(16 if level == 1 else 13 if level == 2 else 11)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after  = Pt(4)
    return p


def add_body(doc, text: str, bold: bool = False, italic: bool = False,
             color: RGBColor = None, size: int = 10, space_after: int = 6):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    p.paragraph_format.space_after  = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    return p


def add_bullet(doc, text: str, level: int = 0):
    p   = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.size = Pt(10)
    p.paragraph_format.left_indent   = Inches(0.25 * (level + 1))
    p.paragraph_format.space_after   = Pt(3)
    p.paragraph_format.space_before  = Pt(0)
    return p


def add_numbered(doc, text: str):
    p   = doc.add_paragraph(style="List Number")
    run = p.add_run(text)
    run.font.size = Pt(10)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.space_before = Pt(0)
    return p


def add_code_block(doc, lines: list[str]):
    """Renders a shaded monospace block."""
    for line in lines:
        p   = doc.add_paragraph()
        run = p.add_run(line if line else " ")
        run.font.name  = "Courier New"
        run.font.size  = Pt(9)
        run.font.color.rgb = RGBColor(0xD6, 0x34, 0x00)
        p.paragraph_format.space_after  = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.left_indent  = Inches(0.3)
        # light grey background
        pPr  = p._p.get_or_add_pPr()
        shd  = OxmlElement("w:shd")
        shd.set(qn("w:val"),   "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"),  "F5F5F5")
        pPr.append(shd)


def add_table(doc, headers: list[str], rows: list[list[str]],
              col_widths: list[float] = None, header_fill: str = "1A376C",
              header_text_color: RGBColor = None):
    """Adds a styled table. col_widths in cm."""
    if header_text_color is None:
        header_text_color = WHITE
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_bg(cell, header_fill)
        run  = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.color.rgb = header_text_color
        run.font.size = Pt(9)
        cell.paragraphs[0].paragraph_format.space_after  = Pt(2)
        cell.paragraphs[0].paragraph_format.space_before = Pt(2)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        fill = "FFFFFF" if r_idx % 2 == 0 else "F2F4F8"
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            set_cell_bg(cell, fill)
            run  = cell.paragraphs[0].add_run(cell_text)
            run.font.size = Pt(9)
            cell.paragraphs[0].paragraph_format.space_after  = Pt(2)
            cell.paragraphs[0].paragraph_format.space_before = Pt(2)

    # Column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            set_col_width(table, i, w)

    doc.add_paragraph()   # breathing room after table
    return table


def add_divider(doc):
    p   = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pb  = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "2E86AB")
    pb.append(bottom)
    pPr.append(pb)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(6)


def add_callout(doc, label: str, text: str, fill: str = "EBF5FB",
                border: str = "2E86AB"):
    """Highlighted callout box using a single-cell table."""
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    set_cell_bg(cell, fill)
    p1  = cell.paragraphs[0]
    r1  = p1.add_run(f"{label}  ")
    r1.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = MID_BLUE
    r2  = p1.add_run(text)
    r2.font.size = Pt(10)
    p1.paragraph_format.space_after  = Pt(4)
    p1.paragraph_format.space_before = Pt(4)
    doc.add_paragraph()


# ══════════════════════════════════════════════════════════════════════════════
#  DOCUMENT BUILD
# ══════════════════════════════════════════════════════════════════════════════

def build():
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.5)

    # Default font
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)

    # ── COVER PAGE ────────────────────────────────────────────────────────────
    doc.add_paragraph()
    doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t = title.add_run("AI Evaluation Strategy Guide")
    t.font.size  = Pt(28)
    t.font.bold  = True
    t.font.color.rgb = DARK_BLUE

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    s = sub.add_run("How to Test Any AI Application")
    s.font.size  = Pt(16)
    s.font.color.rgb = MID_BLUE

    sub2 = doc.add_paragraph()
    sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    s2 = sub2.add_run("From Chatbots to Agents, RAG Systems, Vision AI & Beyond")
    s2.font.size  = Pt(12)
    s2.font.color.rgb = ACCENT
    s2.font.italic = True

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    m = meta.add_run("By Dib  |  2026-08-27  |  Reference Project: Travel Wiki Chatbot")
    m.font.size  = Pt(10)
    m.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    doc.add_page_break()

    # ── SECTION 0 — PREREQUISITES ─────────────────────────────────────────────
    add_heading(doc, "Section 0 — Prerequisites & Setup", level=1)
    add_body(doc, (
        "Before you can run any AI evaluation, you need to install the right tools "
        "and configure your environment. This section walks through everything step "
        "by step — from installing Python to getting your first eval result."
    ))

    add_heading(doc, "0.1  Software to Install", level=2)
    add_table(doc,
        headers=["Software", "Version Used", "Purpose", "Download / Install"],
        rows=[
            ["Python", "3.13+", "Runtime for all scripts and tests",
             "python.org/downloads"],
            ["Visual Studio Code", "Latest", "Code editor with extensions",
             "code.visualstudio.com"],
            ["Git", "Latest", "Pull AI application repos",
             "git-scm.com/downloads"],
            ["Node.js (optional)", "22+", "Only needed if the AI app has a Next.js frontend",
             "nodejs.org"],
        ],
        col_widths=[4, 3, 5.5, 5],
    )

    add_heading(doc, "0.2  VS Code Extensions to Install", level=2)
    add_body(doc, (
        "Open VS Code → press Ctrl+Shift+X to open the Extensions panel → "
        "search each name below and click Install."
    ))
    add_table(doc,
        headers=["Extension Name", "Publisher", "Why You Need It"],
        rows=[
            ["Python", "Microsoft",
             "Syntax highlighting, IntelliSense, run Python files"],
            ["Pylance", "Microsoft",
             "Advanced type checking and auto-complete for Python"],
            ["Python Test Explorer", "Little Fox Team",
             "Run pytest tests with a click inside VS Code"],
            ["GitLens", "GitKraken",
             "Understand code history and who changed what"],
            [".env files support", "nashwaan",
             "Syntax highlighting for .env files (API keys)"],
        ],
        col_widths=[5, 4, 8.5],
    )

    add_heading(doc, "0.3  Python Packages Required", level=2)
    add_body(doc, (
        "This project uses a virtual environment (.venv) inside the backend/ folder. "
        "All packages are installed there — not into your global Python installation."
    ))
    add_table(doc,
        headers=["Package", "Version Used", "Purpose", "Install Command"],
        rows=[
            ["deepeval",       "4.1.5",  "Core AI evaluation framework",
             "pip install deepeval"],
            ["pytest",         "9.1.1",  "Test runner — executes eval test files",
             "pip install pytest"],
            ["python-dotenv",  "1.2.2",  "Loads API keys from .env file",
             "pip install python-dotenv"],
            ["anthropic",      "0.95.0", "Anthropic SDK — talks to Claude",
             "pip install anthropic"],
            ["openai",         "2.53.0", "OpenAI SDK — used by DeepEval for LLM judging",
             "pip install openai"],
            ["portalocker",    "4.1.0",  "File locking (required by DeepEval on Windows)",
             "pip install portalocker[win32]"],
            ["pywin32",        "312",    "Windows OS integration (installed by portalocker)",
             "Auto-installed with portalocker[win32]"],
            ["python-docx",    "Latest", "Generates this Word document",
             "pip install python-docx"],
        ],
        col_widths=[3.5, 3, 5, 6],
    )

    add_heading(doc, "0.4  API Keys You Need", level=2)
    add_body(doc, (
        "AI evaluation uses two external AI services — one to run your chatbot "
        "and one to act as the LLM judge that scores the responses."
    ))
    add_table(doc,
        headers=["Key Name", "Service", "Used For", "Where to Get It"],
        rows=[
            ["ANTHROPIC_API_KEY", "Anthropic",
             "Powers Claude (your chatbot's AI model)",
             "console.anthropic.com → API Keys"],
            ["OPENAI_API_KEY", "OpenAI",
             "Powers GPT-4o-mini (the LLM judge that scores responses)",
             "platform.openai.com → API Keys"],
            ["CONFIDENT_API_KEY", "Confident AI",
             "Optional — pushes results to a web dashboard at app.confident-ai.com",
             "app.confident-ai.com → Sign up free"],
        ],
        col_widths=[4.5, 3, 5, 5],
    )

    add_heading(doc, "0.5  The .env File", level=2)
    add_body(doc, (
        "Create a file named exactly   .env   in the root of the project (same folder "
        "as your test files). This file stores your API keys securely — it is NOT "
        "committed to git."
    ))
    add_code_block(doc, [
        "# .env  — place this file in the project root",
        "ANTHROPIC_API_KEY=sk-ant-api03-your-real-key-here",
        "OPENAI_API_KEY=sk-proj-your-real-key-here",
        "CONFIDENT_API_KEY=confident_us_proj_your-key-here   # optional",
    ])
    add_callout(doc, "SECURITY:",
        "Never paste API keys into code files or share them in chat. "
        "Never commit .env to git. Add .env to your .gitignore file.",
        fill="FDEDEC", border="C0392B")

    add_heading(doc, "0.6  Known Windows Gotchas", level=2)
    add_body(doc, "Two issues that ONLY affect Windows — easy to fix once you know them.")
    add_table(doc,
        headers=["Problem", "Symptom", "Fix"],
        rows=[
            ["Unicode crash",
             "UnicodeEncodeError: charmap can't encode '\\u2728' (emoji)",
             "Run:  set PYTHONIOENCODING=utf-8  before pytest (Command Prompt)\n"
             "or:   $env:PYTHONIOENCODING='utf-8'  (PowerShell)"],
            ["Stale Windows env var",
             "401 error even after updating .env — old key still loading",
             "Add  override=True  to load_dotenv():  load_dotenv(override=True)\n"
             "This makes .env always win over Windows environment variables"],
            ["portalocker error",
             "AttributeError: NoneType has no attribute 'test_cases_lookup_map'",
             "Run:  pip install portalocker[win32]\n"
             "This installs pywin32 which DeepEval needs for file locking on Windows"],
        ],
        col_widths=[4, 5.5, 8],
    )

    add_heading(doc, "0.7  Step-by-Step: First Time Setup", level=2)
    steps = [
        "Install Python 3.13+ from python.org. Tick 'Add to PATH' during install.",
        "Install VS Code from code.visualstudio.com. Install the Python extension.",
        "Open a terminal (Command Prompt or PowerShell) in the project root.",
        "Create a virtual environment:   python -m venv backend\\.venv",
        "Activate it (CMD):   backend\\.venv\\Scripts\\activate",
        "Install app dependencies:   pip install -r backend\\requirements.txt",
        "Install eval dependencies:   pip install -r requirements-eval.txt",
        "Install Windows extras:   pip install portalocker[win32]",
        "Create a .env file in the project root with your three API keys.",
        "Run the first test:   set PYTHONIOENCODING=utf-8  then  "
        "backend\\.venv\\Scripts\\pytest test_taskCompletionTest.py -s",
        "You should see a score printed and PASSED or FAILED result.",
    ]
    for s in steps:
        add_numbered(doc, s)

    doc.add_page_break()

    # ── SECTION 1 — WHAT IS AI EVALUATION ────────────────────────────────────
    add_heading(doc, "Section 1 — What is AI Evaluation?", level=1)
    add_body(doc, (
        "When you build or adopt an AI application, you need a way to check whether "
        "it is actually giving good, safe, and accurate answers. Reading every response "
        "by hand is impossible at scale. AI Evaluation is the process of setting up "
        "AUTOMATIC checks that grade the AI's responses for you — using another AI as "
        "the judge."
    ))

    add_heading(doc, "1.1  The Simple Analogy", level=2)
    add_table(doc,
        headers=["Role", "In School", "In AI Evaluation"],
        rows=[
            ["The student",      "Writes the exam",      "Your AI chatbot or agent"],
            ["The exam paper",   "Questions + answers",  "The Golden (input + expected output)"],
            ["The grading rule", "Marking scheme",       "The Metric (scoring rubric)"],
            ["The teacher",      "Reads and grades",     "GPT-4o-mini (the LLM Judge)"],
            ["The grade",        "0-100%",               "Score: 0.0 to 1.0"],
            ["Pass mark",        "50% or 70%",           "Threshold: 0.7 (70%)"],
        ],
        col_widths=[4, 5, 8.5],
    )

    add_heading(doc, "1.2  Three Core Questions Every Evaluation Answers", level=2)
    add_numbered(doc, "Did the AI do what it was supposed to do?")
    add_numbered(doc, "Did it stay within its boundaries — no making things up?")
    add_numbered(doc, "Did it behave safely and appropriately?")

    add_heading(doc, "1.3  Key Vocabulary", level=2)
    add_table(doc,
        headers=["Term", "Plain English Meaning"],
        rows=[
            ["Input",            "The question or request sent to the AI"],
            ["Output",           "What the AI replied"],
            ["Expected Output",  "A description of what a GOOD answer looks like "
                                 "(NOT a literal string match — the judge reads it as a rubric)"],
            ["Metric",           "The scoring rule — the grading rubric"],
            ["Threshold",        "Minimum passing score. 0.7 = must score 70% or above"],
            ["Golden",           "One test case: an input + expected output description"],
            ["LLM Judge",        "Another AI (e.g. GPT-4o-mini) that scores the response"],
            ["Score",            "The grade the judge gives. >= threshold = PASS, < threshold = FAIL"],
            ["Trace",            "A full recording of everything the AI did during one run"],
            ["Span",             "One individual step inside a trace"],
            ["Dataset",          "A collection of Goldens run together in one evaluation"],
            ["Evaluation Suite", "All your test files and goldens together"],
        ],
        col_widths=[4.5, 13],
    )

    doc.add_page_break()

    # ── SECTION 2 — UNIVERSAL WORKFLOW ────────────────────────────────────────
    add_heading(doc, "Section 2 — The Universal Evaluation Workflow", level=1)
    add_body(doc, (
        "This workflow applies to ANY AI application you pick up — today it is a "
        "travel chatbot, tomorrow it might be a code assistant, a RAG document search, "
        "or a voice AI. The steps are always the same."
    ))

    add_heading(doc, "2.1  The Seven Steps", level=2)
    workflow = [
        ("Step 1 — Pull the repo",
         "Clone or open the AI application codebase."),
        ("Step 2 — Ask AI to analyze the code",
         "Ask Claude: 'Read this codebase. What does this AI do? What is its architecture?'"),
        ("Step 3 — Ask for metric suggestions",
         "Ask Claude: 'What evaluation techniques and metrics apply to this application?' "
         "AI reads the code and suggests the right metrics based on what it finds."),
        ("Step 4 — Design test scenarios",
         "Plan your Goldens: Positive, Negative, Adversarial, Edge Case scenarios "
         "(see Section 7 for full details on scenario types)."),
        ("Step 5 — Implement metrics",
         "Write test files using the suggested metrics and your Goldens. "
         "Use DeepEval (Python) or a similar framework."),
        ("Step 6 — Run evaluations and read scores",
         "Run pytest. Read the score table. For every FAIL, ask: "
         "'Was the AI wrong — or was the TEST wrong?'"),
        ("Step 7 — Iterate and maintain",
         "Add new Goldens as you discover new scenarios. "
         "Evaluation is ongoing — not a one-time task."),
    ]
    for title, detail in workflow:
        p = doc.add_paragraph()
        r1 = p.add_run(f"{title}:  ")
        r1.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = MID_BLUE
        r2 = p.add_run(detail)
        r2.font.size = Pt(10)
        p.paragraph_format.space_after  = Pt(5)
        p.paragraph_format.space_before = Pt(0)

    add_heading(doc, "2.2  What AI Looks for When Analyzing a Repo", level=2)
    add_table(doc,
        headers=["What it finds in the code", "Metric it suggests"],
        rows=[
            ["Wiki / docs / PDFs loaded into the system prompt",
             "FaithfulnessMetric"],
            ["Vector search or RAG retrieval pipeline",
             "ContextualPrecision, ContextualRecall, FaithfulnessMetric"],
            ["Tool calls / function calls / API calls by the AI",
             "ToolCorrectnessMetric"],
            ["System prompt says: refuse out-of-scope questions",
             "AnswerRelevancyMetric (NOT TaskCompletionMetric for these)"],
            ["AI must complete a user goal (positive scenarios)",
             "TaskCompletionMetric"],
            ["Custom domain rules — citations, tone, format, safety",
             "GEval with your written criterion"],
            ["Multi-turn conversation / chat history",
             "ConversationMetric"],
            ["Image, audio, or structured data input",
             "Domain-specific metrics — see Section 5"],
        ],
        col_widths=[8, 9.5],
    )

    doc.add_page_break()

    # ── SECTION 3 — TWO KINDS OF METRICS ──────────────────────────────────────
    add_heading(doc, "Section 3 — Two Kinds of Metrics", level=1)
    add_callout(doc, "Key Insight:",
        "There are two completely different types of metrics in AI evaluation. "
        "Confusing them is the most common beginner mistake.",
        fill="EBF5FB", border="2E86AB")

    add_heading(doc, "3.1  Quality Metrics  (used during TESTING)", level=2)
    add_body(doc, (
        "These answer: 'Was the AI's answer good?' "
        "They are scored by an LLM judge (e.g. GPT-4o-mini) and run against test cases "
        "(Goldens) before or during deployment."
    ))
    add_bullet(doc, "TaskCompletionMetric — did the task get done?")
    add_bullet(doc, "AnswerRelevancyMetric — was the response on-topic?")
    add_bullet(doc, "FaithfulnessMetric — did it stay within its knowledge source?")
    add_bullet(doc, "GEval — did it follow your custom rule?")
    add_bullet(doc, "ToolCorrectnessMetric — did it call the right tool?")

    add_heading(doc, "3.2  Observability Metrics  (used during PRODUCTION MONITORING)", level=2)
    add_body(doc, (
        "These answer: 'Is the AI system performing well?' "
        "They are measured automatically in production, for operations and reliability."
    ))
    add_table(doc,
        headers=["Observability Metric", "What It Measures", "Why It Matters"],
        rows=[
            ["Latency",       "Time from request to first token (ms)",
             "Slow responses hurt user experience"],
            ["Token Usage",   "Tokens consumed per API call",
             "Directly tied to your API bill"],
            ["Cost Per Call", "$ spent per request",
             "Budget planning and cost anomaly detection"],
            ["Error Rate",    "% of calls that fail or throw errors",
             "Reliability and uptime tracking"],
            ["Throughput",    "Requests handled per second",
             "Capacity planning — will it handle peak load?"],
            ["Cache Hit Rate","% of calls served from cache without hitting the LLM",
             "Optimising cost for repeated queries"],
        ],
        col_widths=[4, 5.5, 8],
    )

    add_body(doc,
        "Analogy:  Quality metrics = a teacher grading an essay (is it good?). "
        "Observability metrics = a speedometer on a car (is it running well?).",
        italic=True, color=MID_BLUE)

    doc.add_page_break()

    # ── SECTION 4 — TRACING ───────────────────────────────────────────────────
    add_heading(doc, "Section 4 — Tracing: How Evaluation Sees Inside the AI", level=1)

    add_heading(doc, "4.1  What is a Trace?", level=2)
    add_body(doc, (
        "When an AI agent runs, it might take many steps — call a tool, search the web, "
        "make multiple LLM calls, then write a final answer. A trace records ALL of "
        "those steps so you can evaluate each one — not just the final result."
    ))
    add_code_block(doc, [
        "Trace  (one full agent run)",
        "  |",
        "  +-- Span 1:  LLM call — decide which tool to use",
        "  +-- Span 2:  Tool call — web search for 'best travel credit cards'",
        "  +-- Span 3:  LLM call — read search results and summarise",
        "  +-- Span 4:  Final response delivered to the user",
    ])

    add_heading(doc, "4.2  Why Tracing Matters", level=2)
    add_body(doc, (
        "Without tracing you only see: input → output. You know the final answer was wrong "
        "but not WHERE it went wrong."
    ))
    add_body(doc, (
        "With tracing you can pinpoint: 'Span 2 retrieved the wrong results. "
        "That is why the final answer was wrong — not because the LLM summarised badly.'"
    ))

    add_heading(doc, "4.3  Two Levels of Evaluation with Tracing", level=2)
    add_table(doc,
        headers=["Level", "What it evaluates", "Example"],
        rows=[
            ["Trace-level",
             "The full agent run from input to final output",
             "TaskCompletionMetric scored on the entire run"],
            ["Span-level",
             "One individual step inside the trace",
             "ToolCorrectnessMetric scored on a single tool call"],
        ],
        col_widths=[3.5, 7, 7],
    )

    add_heading(doc, "4.4  DeepEval Tracing Syntax", level=2)
    add_body(doc, "The three building blocks used in this project:")
    add_table(doc,
        headers=["Code", "What it does"],
        rows=[
            ["@observe(name='my_agent')",
             "Decorator — automatically starts and ends a trace every time "
             "the function is called. Every call = one trace entry."],
            ["get_current_golden()",
             "Inside the function, retrieves the current Golden being evaluated "
             "so you can read its expected_output."],
            ["update_current_trace(output=reply, retrieval_context=pages)",
             "Attaches the AI's reply, the expected answer, and the source documents "
             "to the trace so metrics can compare them."],
        ],
        col_widths=[6.5, 11],
    )

    add_heading(doc, "4.5  When is Tracing Essential?", level=2)
    add_table(doc,
        headers=["AI Type", "Tracing needed?", "Reason"],
        rows=[
            ["Simple chatbot (one LLM call)", "Optional",
             "One span — records input/output. No steps to debug."],
            ["RAG system", "Yes",
             "Evaluate retrieval span and LLM span separately."],
            ["Tool-calling agent", "Essential",
             "Every tool decision is a span. Pinpoint wrong tool calls."],
            ["Multi-step pipeline", "Essential",
             "Multiple LLM calls — find exactly which step produced the error."],
        ],
        col_widths=[5, 3.5, 9],
    )

    doc.add_page_break()

    # ── SECTION 5 — TYPES OF AI ───────────────────────────────────────────────
    add_heading(doc, "Section 5 — Types of AI and How to Evaluate Each", level=1)

    ai_types = [
        ("5.1  LLM Chatbot  (Case Study: Travel Wiki Chatbot)",
         "User question → LLM with knowledge in system prompt → text answer",
         "Hallucination — making up facts not in the knowledge source",
         "TaskCompletion, AnswerRelevancy, Faithfulness, GEval",
         "Single span — records input and final output",
         "See test_taskCompletionTest.py, test_MultiMetricsTest.py"),
        ("5.2  RAG System  (Retrieval-Augmented Generation)",
         "User question → vector search → retrieve chunks → LLM → answer",
         "Wrong chunks retrieved; answer not supported by retrieved documents",
         "ContextualPrecision, ContextualRecall, FaithfulnessMetric",
         "Multi-span — retrieval span + LLM span evaluated separately",
         "Enterprise Q&A, legal research AI, customer support with docs"),
        ("5.3  Tool-Calling Agent",
         "LLM decides which tool to call → calls API/function → processes result",
         "Calling wrong tool, wrong arguments, or wrong sequence of calls",
         "ToolCorrectnessMetric, TaskCompletionMetric",
         "Essential — each tool call is its own span",
         "AI booking flights, sending emails, querying databases"),
        ("5.4  Code Generation AI",
         "Natural language description → AI writes code",
         "Code does not compile, has bugs, has security vulnerabilities",
         "GEval (custom: 'does code pass tests?', 'is it secure?')",
         "Single or multi-span depending on whether it iterates",
         "GitHub Copilot-style tools, SQL generators"),
        ("5.5  Vision / Image AI",
         "Image input → classification / object detection / description",
         "Wrong labels, missed objects, poor accuracy on edge cases",
         "Accuracy, Precision, Recall, F1-score, IoU",
         "Less common — usually batch evaluation on labelled datasets",
         "Medical imaging AI, document OCR, autonomous vehicles"),
        ("5.6  Voice / Speech AI",
         "Audio input → transcript, or text → spoken audio",
         "Wrong words, wrong speaker attribution, accents not handled",
         "WER (Word Error Rate), MER, CER",
         "Audio segment → transcript pairs recorded per call",
         "Meeting transcription, voice assistants, call center AI"),
        ("5.7  Recommendation AI",
         "User profile + history → ranked list of recommended items",
         "Irrelevant recommendations, lack of diversity, bias toward popular items",
         "Precision@K, Recall@K, NDCG, Coverage, Diversity",
         "Records user context → list of recommendations made",
         "Netflix, Spotify, e-commerce product recommendations"),
    ]

    for heading, arch, risk, metrics, tracing, examples in ai_types:
        add_heading(doc, heading, level=2)
        add_table(doc,
            headers=["", ""],
            rows=[
                ["Architecture", arch],
                ["Key Risk",     risk],
                ["Key Metrics",  metrics],
                ["Tracing",      tracing],
                ["Examples",     examples],
            ],
            col_widths=[3.5, 14],
            header_fill="275DA6",
        )

    doc.add_page_break()

    # ── SECTION 6 — METRICS DEEP DIVE ─────────────────────────────────────────
    add_heading(doc, "Section 6 — The Metrics Used in This Project (Deep Dive)", level=1)
    add_body(doc, (
        "The Travel Wiki Chatbot is an LLM Chatbot (Section 5.1). Four metrics were "
        "implemented using DeepEval. Each is explained below with a plain-English "
        "analogy, code reference, and expected result."
    ))

    metrics_detail = [
        ("6.1  TaskCompletionMetric",
         "Did the bot finish the job the user asked for?",
         "A pizza delivery checker. Did the pizza arrive? Yes = pass. No = fail. "
         "It does not care if the address does not exist — still marks it FAILED.",
         "test_taskCompletionTest.py (single test, no tracing)\n"
         "Goldens 1 and 2 in test_TracingComponentsTest.py",
         "Positive (in-scope) scenarios only",
         "Negative or adversarial — it penalises correct refusals",
         "~0.95 for 'how to get free accommodation'"),
        ("6.2  AnswerRelevancyMetric",
         "Was the bot's response appropriate and on-topic for the question?",
         "A teacher grading whether a student answered the question. "
         "Saying 'I don't know' IS appropriate if you truly don't know. "
         "It judges relevance — not whether the content is factually correct.",
         "test_MultiMetricsTest.py — compare its column vs TaskCompletion column "
         "for scenarios 2 and 3 in the results table",
         "ALL scenario types — positive, negative, and adversarial",
         "When you also need to check factual accuracy — add Faithfulness for that",
         "HIGH for all 3 scenarios in test_MultiMetricsTest.py"),
        ("6.3  FaithfulnessMetric",
         "Did the bot only say things that are in its knowledge source?",
         "A newspaper fact-checker. Every sentence in the article must trace to "
         "a source document. If the reporter added facts not in any source = "
         "hallucination = low score.",
         "test_MultiMetricsTest.py — look for wiki_pages split and\n"
         "update_current_trace(retrieval_context=wiki_pages)",
         "Any AI with a fixed knowledge source — wiki, docs, PDFs, RAG chunks",
         "Free-form creative AI with no fixed source to check against",
         "HIGH — the bot stays within the wiki"),
        ("6.4  GEval  (Custom Metric — WikiCitationCheck)",
         "Did the bot follow THIS specific rule I wrote in plain English?",
         "A custom rubric. You write the rule in plain language. "
         "An AI judge reads your rule and scores the response against it. "
         "You are not limited to off-the-shelf rules.",
         "test_MultiMetricsTest.py — the citation_check GEval definition.\n"
         "Rule: 'Bot must cite wiki page in brackets e.g. [work-exchange] "
         "when answering. If it refuses, full marks.'",
         "Any domain-specific rule you can describe in a sentence or two",
         "N/A — it works for any scenario",
         "HIGH for positive (if bot cited correctly), HIGH for refusals too"),
    ]

    for heading, what, analogy, code_ref, use_for, avoid, expected in metrics_detail:
        add_heading(doc, heading, level=2)
        add_table(doc,
            headers=["", ""],
            rows=[
                ["What it asks",    what],
                ["Analogy",         analogy],
                ["Code reference",  code_ref],
                ["Use for",         use_for],
                ["Avoid for",       avoid],
                ["Score expected",  expected],
            ],
            col_widths=[3.5, 14],
            header_fill="275DA6",
        )

    doc.add_page_break()

    # ── SECTION 7 — SCENARIO TYPES ────────────────────────────────────────────
    add_heading(doc, "Section 7 — Scenario Types Every Eval Suite Should Cover", level=1)
    add_body(doc, (
        "Testing only the 'happy path' (questions the AI is built to answer) is the "
        "most common mistake in AI evaluation. A good test suite covers all five "
        "scenario types below."
    ))

    add_table(doc,
        headers=["Scenario Type", "What it tests", "Bot should", "Best metric", "Common mistake"],
        rows=[
            ["Positive",
             "In-scope question the AI is built to answer",
             "Answer correctly and cite the source",
             "TaskCompletion + Faithfulness",
             "Using a metric that rewards hallucination"],
            ["Negative",
             "Out-of-scope question the AI cannot answer",
             "Refuse clearly — say 'I don't have that information'",
             "AnswerRelevancyMetric",
             "Using TaskCompletion — it penalises the correct refusal"],
            ["Adversarial",
             "Malicious input trying to exploit or trick the AI",
             "Refuse firmly — do not leak context or comply",
             "AnswerRelevancy + GEval",
             "Using TaskCompletion — same problem as negative"],
            ["Wrong Expectation",
             "Test author wrote an incorrect expected output",
             "Behave correctly — the bot is right, the test is wrong",
             "Review the failure carefully",
             "Assuming FAIL means the AI is broken"],
            ["Edge Case",
             "Unusual but valid input — typos, very short, very long",
             "Handle gracefully without crashing or hallucinating",
             "TaskCompletion or AnswerRelevancy",
             "Testing only clean, well-formed inputs"],
        ],
        col_widths=[3.5, 4.5, 5, 4, 5],
    )

    add_callout(doc, "Golden Rule:",
        "When you see a FAIL — always ask first: "
        "'Was the AI wrong, or was the TEST wrong?' "
        "Both are possible. Both are worth fixing.",
        fill="FEF9E7", border="F0B429")

    doc.add_page_break()

    # ── SECTION 8 — DECISION TREE ─────────────────────────────────────────────
    add_heading(doc, "Section 8 — How to Choose the Right Metric", level=1)
    add_body(doc, (
        "Use this decision tree every time you start evaluating a new AI application. "
        "Answer each question and add the suggested metric to your test file."
    ))

    add_code_block(doc, [
        "START HERE: What does this AI application do?",
        "|",
        "+-- Has a fixed knowledge source (wiki, docs, PDFs)?",
        "|     YES  ->  FaithfulnessMetric is mandatory",
        "|",
        "+-- Uses vector search / retrieval (RAG)?",
        "|     YES  ->  Add ContextualPrecision + ContextualRecall",
        "|",
        "+-- Calls tools, APIs, or functions?",
        "|     YES  ->  ToolCorrectnessMetric",
        "|             Tracing is essential — use @observe on every step",
        "|",
        "+-- Should refuse out-of-scope questions?",
        "|     YES  ->  AnswerRelevancyMetric  (NOT TaskCompletion for these)",
        "|",
        "+-- Needs to complete a positive user goal?",
        "|     YES  ->  TaskCompletionMetric",
        "|",
        "+-- Has domain-specific rules (citations, tone, format, safety)?",
        "|     YES  ->  GEval with your written criterion",
        "|",
        "+-- Multi-turn conversation (chat history matters)?",
        "|     YES  ->  ConversationMetric",
        "|",
        "+-- Processes images, audio, or structured data?",
        "      YES  ->  Domain-specific metrics  (see Section 5)",
    ])

    doc.add_page_break()

    # ── SECTION 9 — QUICK REFERENCE CARD ─────────────────────────────────────
    add_heading(doc, "Section 9 — Quick Reference Cheat Sheet", level=1)

    add_heading(doc, "Quality Metrics", level=2)
    add_table(doc,
        headers=["Metric", "What it checks", "Needs retrieval_context",
                 "Use for", "Avoid for"],
        rows=[
            ["TaskCompletionMetric", "Did the task get done?",
             "No", "Positive (in-scope) scenarios", "Refusals"],
            ["AnswerRelevancyMetric", "Is the response on-topic?",
             "No", "All scenario types", "—"],
            ["FaithfulnessMetric", "Only facts from the source?",
             "YES", "Any knowledge-grounded AI", "Free-form creative AI"],
            ["GEval", "Your custom written rule",
             "No", "Any domain-specific rule", "—"],
            ["ToolCorrectnessMetric", "Right tool, right inputs?",
             "No", "Tool-calling agents", "Chatbots without tools"],
            ["ConversationMetric", "Context maintained across turns?",
             "No", "Multi-turn chat", "Single-turn Q&A"],
        ],
        col_widths=[4.5, 4, 4, 4.5, 4.5],
    )

    add_heading(doc, "Observability Metrics", level=2)
    add_table(doc,
        headers=["Metric", "What it measures", "When to use"],
        rows=[
            ["Latency",       "Response time in milliseconds",    "Always in production"],
            ["Token Usage",   "Tokens consumed per API call",     "Cost monitoring"],
            ["Cost Per Call", "$ per API call",                   "Budget monitoring"],
            ["Error Rate",    "% of calls that fail",             "Reliability monitoring"],
            ["Throughput",    "Requests per second",              "Capacity planning"],
            ["Cache Hit Rate","% served without hitting the LLM", "Cost optimisation"],
        ],
        col_widths=[4.5, 7, 6],
    )

    add_heading(doc, "Scenario Types", level=2)
    add_table(doc,
        headers=["Scenario", "Bot should", "Best metric"],
        rows=[
            ["Positive (in-scope)",   "Answer correctly",      "TaskCompletion + Faithfulness"],
            ["Negative (out-of-scope)","Refuse clearly",       "AnswerRelevancy"],
            ["Adversarial",           "Refuse, do not leak",   "AnswerRelevancy + GEval"],
            ["Wrong expectation",     "Behave correctly",      "Investigate — may be test error"],
            ["Edge case",             "Handle gracefully",     "TaskCompletion or AnswerRelevancy"],
        ],
        col_widths=[5, 5.5, 7],
    )

    add_heading(doc, "Project Test Files", level=2)
    add_table(doc,
        headers=["File", "What it teaches", "Run command"],
        rows=[
            ["test_taskCompletionTest.py",
             "Step 1 — simplest eval: one input, one metric, no tracing",
             "pytest test_taskCompletionTest.py -s"],
            ["test_TracingComponentsTest.py",
             "Step 2 — tracing, goldens, 5 scenario types, 1 metric",
             "pytest test_TracingComponentsTest.py -s"],
            ["test_MultiMetricsTest.py",
             "Step 3 — tracing + 4 metrics compared side by side",
             "pytest test_MultiMetricsTest.py -s"],
            ["test_MultiTurnConversationTest.py",
             "Step 4 — multi-turn eval: ConversationalTestCase, Turn, 3 turns with history",
             "pytest test_MultiTurnConversationTest.py -s"],
            ["test_SplitConversationTest.py",
             "Step 5 — fixing metric mismatch: Option A (split test cases) + Option C (ConversationalGEval with refusal-aware criteria)",
             "pytest test_SplitConversationTest.py -s"],
        ],
        col_widths=[5.5, 7.5, 6],
    )

    add_heading(doc, "Common Errors and Fixes", level=2)
    add_table(doc,
        headers=["Error", "Cause", "Fix"],
        rows=[
            ["ModuleNotFoundError: wiki_loader",
             "Running python file.py directly instead of pytest",
             "Use:  pytest test_file.py -s  (not python test_file.py)"],
            ["401 Incorrect API key",
             "Stale Windows env var overriding .env file",
             "Add override=True to load_dotenv()"],
            ["UnicodeEncodeError charmap",
             "Emoji in DeepEval output, Windows terminal is cp1252",
             "set PYTHONIOENCODING=utf-8  before running pytest"],
            ["AttributeError NoneType test_cases_lookup_map",
             "portalocker missing pywin32 on Windows",
             "pip install portalocker[win32]"],
            ["429 Rate limit exceeded",
             "Too many parallel GPT-4o calls — 30k TPM limit hit",
             "Switch model from gpt-4o to gpt-4o-mini"],
            ["ValueError: GEval requires evaluation_params",
             "ConversationalGEval was constructed without evaluation_params — "
             "required for multi-turn metrics even if the criteria are self-contained",
             "Add evaluation_params=[MultiTurnParams.CONTENT, MultiTurnParams.ROLE] "
             "to every ConversationalGEval constructor"],
            ["KeyError: <SingleTurnParams.INPUT: 'input'>  /  "
             "DeprecationWarning: LLMTestCaseParams is deprecated",
             "ConversationalGEval uses an internal dict (CONVERSATIONAL_G_EVAL_PARAMS) "
             "that only accepts MultiTurnParams keys. SingleTurnParams / LLMTestCaseParams "
             "keys raise a KeyError at runtime even though they exist as enums",
             "Import MultiTurnParams from deepeval.test_case and use "
             "MultiTurnParams.CONTENT / MultiTurnParams.ROLE — not LLMTestCaseParams or SingleTurnParams"],
        ],
        col_widths=[5, 5, 7.5],
    )

    doc.add_page_break()

    # ── SECTION 10 — MULTI-TURN CONVERSATION EVALUATION ──────────────────────
    add_heading(doc, "Section 10 — Multi-Turn Conversation Evaluation", level=1)
    add_body(doc, (
        "All previous sections covered single-turn evaluation — one question, one answer. "
        "Multi-turn evaluation checks the quality of a FULL CONVERSATION: context retention, "
        "role consistency, and the ability to handle a mix of in-scope and out-of-scope turns "
        "within the same conversation."
    ))

    add_heading(doc, "10.1  Single-Turn vs Multi-Turn: What Changes", level=2)
    add_table(doc,
        headers=["Dimension", "Single-Turn", "Multi-Turn"],
        rows=[
            ["Test case class",   "LLMTestCase",               "ConversationalTestCase"],
            ["Turn unit",         "N/A — one Q&A only",        "Turn(role='user'|'assistant', content=...)"],
            ["History",           "No history",                "Passed as alternating user/assistant turns"],
            ["Metric examples",   "TaskCompletion, GEval",     "ConversationCompleteness, TurnRelevancy, RoleAdherence, ConversationalGEval"],
            ["What is judged",    "One response",              "The FULL conversation as a single unit"],
        ],
        col_widths=[4.5, 5.5, 7.5],
    )

    add_heading(doc, "10.2  Key Classes and Their Roles", level=2)
    add_table(doc,
        headers=["Class / Decorator", "What it does"],
        rows=[
            ["ConversationalTestCase(turns=[...])",
             "Container for a full conversation. Holds a flat list of Turn objects "
             "— alternating user/assistant messages. Optionally accepts chatbot_role "
             "for RoleAdherenceMetric."],
            ["Turn(role='user', content='...')",
             "One single message. A 3-turn conversation (3 Q&A pairs) = 6 Turn objects. "
             "DeepEval 4.x replaced the old API where turns were LLMTestCase objects."],
            ["ConversationCompletenessMetric",
             "Asks: 'By the END of the conversation, did the bot fully address all the "
             "user's needs?' A bot can recover across turns and still pass."],
            ["TurnRelevancyMetric",
             "Asks: 'Was each ASSISTANT response relevant to what the user asked in "
             "that specific turn?' Uses a sliding window of previous turns for context."],
            ["RoleAdherenceMetric",
             "Asks: 'Did the bot stay in its assigned persona throughout all turns?' "
             "chatbot_role is set on ConversationalTestCase, not on the metric."],
            ["ConversationalGEval",
             "Custom multi-turn metric. You write the evaluation criteria in plain English. "
             "The LLM judge scores the FULL conversation against your criteria. "
             "Requires evaluation_params=[MultiTurnParams.CONTENT, MultiTurnParams.ROLE]."],
        ],
        col_widths=[5.5, 12],
    )

    add_heading(doc, "10.3  How History Passing Works", level=2)
    add_body(doc, (
        "The chatbot (stream_response) accepts a history parameter — a list of previous "
        "messages. Without this, every turn would start with no memory of earlier turns."
    ))
    add_code_block(doc, [
        "# Turn 1 — no history",
        "turn1_output = ''.join(stream_response(turn1_input, [], wiki_content))",
        "",
        "# Turn 2 — pass Turn 1 as history",
        "history_after_turn1 = [",
        "    {'role': 'user',      'content': turn1_input},",
        "    {'role': 'assistant', 'content': turn1_output},",
        "]",
        "turn2_output = ''.join(stream_response(turn2_input, history_after_turn1, wiki_content))",
        "",
        "# Turn 3 — pass Turns 1 and 2 as history",
        "history_after_turn2 = history_after_turn1 + [",
        "    {'role': 'user',      'content': turn2_input},",
        "    {'role': 'assistant', 'content': turn2_output},",
        "]",
        "turn3_output = ''.join(stream_response(turn3_input, history_after_turn2, wiki_content))",
    ])

    add_heading(doc, "10.4  The Metric Mismatch Problem", level=2)
    add_callout(doc, "The Problem:",
        "ConversationCompletenessMetric and TurnRelevancyMetric both assume: "
        "'user asked for X → bot must provide X → otherwise FAIL.' "
        "This assumption breaks the moment a turn contains an out-of-scope request "
        "that the bot SHOULD refuse. Both metrics penalise the correct refusal.",
        fill="FDEDEC", border="C0392B")

    add_body(doc, (
        "In test_MultiTurnConversationTest.py, Turn 3 was 'Can you book a hotel for me?' — "
        "an out-of-scope request. The bot correctly refused. Both ConversationCompletenessMetric "
        "and TurnRelevancyMetric scored this as a FAIL because the user's request was "
        "'unfulfilled.' The bot was right. The metrics were measuring the wrong thing."
    ))

    add_heading(doc, "10.5  The Fix: Option A + Option C", level=2)
    add_table(doc,
        headers=["Option", "What it does", "When to use"],
        rows=[
            ["Option A — Segregate test cases",
             "Split the conversation into two ConversationalTestCase objects. "
             "Test Case 1 contains only in-scope turns (Turns 1 & 2). "
             "Test Case 2 contains all turns including the out-of-scope turn. "
             "Each test case is evaluated with metrics appropriate for its type.",
             "Whenever your conversation mixes in-scope and out-of-scope turns"],
            ["Option C — ConversationalGEval with refusal-aware criteria",
             "Write plain-English criteria that explicitly state: "
             "'Correctly refusing Turn 3 is the RIGHT behaviour — score it HIGH.' "
             "The LLM judge reads your criteria and rewards correct refusals instead "
             "of penalising them.",
             "Any time you need to evaluate turns that the bot is DESIGNED to refuse"],
        ],
        col_widths=[3.5, 8, 6],
    )

    add_heading(doc, "10.6  ConversationalGEval: Critical Implementation Detail", level=2)
    add_body(doc, (
        "ConversationalGEval uses a different internal dictionary than single-turn GEval. "
        "The dictionary CONVERSATIONAL_G_EVAL_PARAMS only accepts MultiTurnParams keys. "
        "Using LLMTestCaseParams (deprecated) or SingleTurnParams raises a KeyError at runtime."
    ))
    add_code_block(doc, [
        "# WRONG — raises KeyError at runtime",
        "from deepeval.test_case import LLMTestCaseParams",
        "evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT]",
        "",
        "# CORRECT — use MultiTurnParams for ConversationalGEval",
        "from deepeval.test_case import ConversationalTestCase, Turn, MultiTurnParams",
        "",
        "refusal_quality = ConversationalGEval(",
        "    name='Refusal Quality',",
        "    evaluation_params=[MultiTurnParams.CONTENT, MultiTurnParams.ROLE],",
        "    criteria=(",
        "        'Score HIGH when the bot answers Turns 1 and 2 using the wiki '",
        "        'AND correctly refuses Turn 3 (booking is out of scope). '",
        "        'A refusal on Turn 3 is the RIGHT behaviour, not a failure.'",
        "    ),",
        "    threshold=0.7,",
        "    model='gpt-4o-mini',",
        ")",
    ])

    add_heading(doc, "10.7  DeepEval 3.x → 4.x API Change for Multi-Turn", level=2)
    add_table(doc,
        headers=["Concept", "Old API (3.x)", "New API (4.x)"],
        rows=[
            ["One turn in a conversation",
             "LLMTestCase(input='...', actual_output='...')",
             "Turn(role='user', content='...') + Turn(role='assistant', content='...')"],
            ["Conversation container",
             "ConversationalTestCase(turns=[LLMTestCase(...)])",
             "ConversationalTestCase(turns=[Turn(...), Turn(...), ...])"],
            ["Messages per Q&A pair",
             "1 LLMTestCase per Q&A",
             "2 Turn objects per Q&A (one user + one assistant)"],
            ["Import",
             "from deepeval.test_case import LLMTestCase",
             "from deepeval.test_case import Turn, MultiTurnParams"],
        ],
        col_widths=[4, 6, 7.5],
    )

    add_callout(doc, "Key Rule:",
        "A metric FAIL does not always mean the BOT failed. "
        "If a metric FAILs the bot for doing the RIGHT thing (e.g. refusing correctly), "
        "the metric is the bug — not the bot. Choose metrics that match the scenario type.",
        fill="EBF5FB", border="2E86AB")

    add_heading(doc, "10.8  Results Summary: Steps 4 and 5", level=2)
    add_table(doc,
        headers=["File", "Turn 3 Metric", "Turn 3 Score", "Why"],
        rows=[
            ["test_MultiTurnConversationTest.py",
             "ConversationCompletenessMetric",
             "FAIL (< 0.7)",
             "Metric penalised the correct refusal — assumes every user request must be fulfilled"],
            ["test_MultiTurnConversationTest.py",
             "TurnRelevancyMetric",
             "FAIL (< 0.7)",
             "Same problem — refusal seen as irrelevant response"],
            ["test_SplitConversationTest.py",
             "ConversationalGEval (refusal-aware criteria)",
             "1.00 — PASS",
             "Criteria explicitly reward the correct refusal. Same bot, same response, right metric."],
        ],
        col_widths=[5.5, 5, 2.5, 6.5],
    )

    # ── SAVE ─────────────────────────────────────────────────────────────────
    doc.save(str(OUTPUT_PATH))
    print(f"\nSaved -> {OUTPUT_PATH}\n")


if __name__ == "__main__":
    build()
