"""
IEEE-format PDF  -  Assignment 04: Explainable AI & Governance
Rebuilt: sharp output boxes, real numbers, clean two-column IEEE layout.
"""
import os
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# ─── REAL OUTPUT FROM xai_assignment.py ─────────────────────────────────────
ACCURACY = "0.5750  (57.50%)"

FEATURE_ROWS = [
    ("sex",            "+0.3053", "HIGHEST  -- protected attribute"),
    ("age",            "+0.1904", "Strong positive predictor"),
    ("race",           "+0.0708", "Protected attribute -- label artifact"),
    ("capital-gain",   "+0.0186", "Weak positive"),
    ("capital-loss",   "-0.0061", "Negligible negative"),
    ("occupation",     "-0.0350", "Weak negative"),
    ("workclass",      "-0.0495", "Weak negative"),
    ("relationship",   "-0.0681", "Moderate negative"),
    ("marital-status", "-0.0684", "Moderate negative"),
    ("hours-per-week", "-0.0780", "Moderate negative"),
    ("education",      "-0.1723", "HIGHEST neg -- label artifact"),
]

MALE_RATE   = "0.5652"
FEMALE_RATE = "0.0392"
MALE_PCT    = "56.52%"
FEMALE_PCT  = "3.92%"
DIFF        = "0.5260  (52.60 percentage points)"
DI_RATIO    = "0.069"

# ─── PALETTE ─────────────────────────────────────────────────────────────────
NAVY  = (0,   32,  96)
BLUE  = (31,  73, 125)
TEAL  = (0,   112, 112)
LGRAY = (245, 245, 245)
MGRAY = (210, 210, 210)
DGRAY = (80,  80,  80)
WHITE = (255, 255, 255)
BLACK = (0,   0,   0)
RED   = (192,  0,   0)
GREEN = (0,   130,  0)
AMBER = (180, 100,  0)

# ─── PAGE GEOMETRY ───────────────────────────────────────────────────────────
PW    = 210        # A4 width mm
PH    = 297        # A4 height mm
LM    = 18.0       # left margin
RM    = 18.0       # right margin
GAP   = 6.0        # column gap
BW    = PW - LM - RM          # body width  =  174 mm
CW    = (BW - GAP) / 2        # column width = 84 mm
TOP   = 10.0       # top margin (header area)
BOT   = 14.0       # bottom reserve for footer


# ════════════════════════════════════════════════════════════════════════════
class PDF(FPDF):

    # ── helpers ──────────────────────────────────────────────────────────────
    def _fc(self, c): self.set_fill_color(*c)
    def _tc(self, c): self.set_text_color(*c)
    def _dc(self, c): self.set_draw_color(*c)
    def _lw(self, w): self.set_line_width(w)

    def cx(self, col):
        """Left edge of column col (0 or 1)."""
        return LM if col == 0 else LM + CW + GAP

    # ── page decorations ──────────────────────────────────────────────────────
    def header(self):
        if self.page == 1:
            return
        self.set_y(TOP - 4)
        self.set_font("Helvetica", "I", 7)
        self._tc(DGRAY)
        self.cell(0, 4,
                  "IEEE Format  .  Assignment 04 -- Explainable AI & Governance  .  April 2026",
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self._dc(BLUE); self._lw(0.3)
        self.line(LM, self.get_y(), PW - RM, self.get_y())
        self.ln(2)
        self._tc(BLACK)

    def footer(self):
        self.set_y(-BOT)
        self._dc(BLUE); self._lw(0.3)
        self.line(LM, self.get_y(), PW - RM, self.get_y())
        self.set_font("Helvetica", "I", 7.5)
        self._tc(DGRAY)
        self.cell(0, 8, f"Page {self.page}", align="C")
        self._tc(BLACK)

    # ── full-width text (for abstract / index terms) ──────────────────────────
    def full_label(self, txt):
        """Italic bold full-width run-in label."""
        self.set_font("Times", "BI", 9)
        self._tc(NAVY)
        self.set_x(LM)
        self.cell(16, 5, txt)
        self._tc(BLACK)

    def full_para(self, label, body, lh=4.6):
        self.set_x(LM)
        self.set_font("Times", "BI", 9)
        self._tc(NAVY)
        self.cell(BW, 5, label, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self._tc(BLACK)
        self._dc(BLUE); self._lw(0.25)
        self.line(LM, self.get_y(), PW - RM, self.get_y())
        self.ln(1.5)
        self.set_font("Times", "", 8.8)
        self.set_x(LM + 4)
        self.multi_cell(BW - 4, lh, body)
        self.ln(3)

    # ── column-scoped primitives ──────────────────────────────────────────────
    def sec_head(self, col, y, roman, title):
        """Numbered IEEE section heading."""
        label = f"{roman}. {title.upper()}"
        self.set_font("Times", "B", 10)
        self._tc(NAVY)
        self.set_xy(self.cx(col), y)
        self.cell(CW, 5.5, label, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        ny = self.get_y()
        self._dc(BLUE); self._lw(0.4)
        self.line(self.cx(col), ny, self.cx(col) + CW, ny)
        self._tc(BLACK)
        return ny + 2.5

    def sub_head(self, col, y, title):
        """Sub-heading inside a column."""
        self.set_font("Times", "BI", 9)
        self._tc(BLUE)
        self.set_xy(self.cx(col), y)
        self.cell(CW, 5.5, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self._tc(BLACK)
        return y + 5.5

    def body(self, col, y, txt, size=8.8, lh=4.6, style="",
             color=BLACK, indent=0):
        """Normal body paragraph."""
        self.set_font("Times", style, size)
        self._tc(color)
        self.set_xy(self.cx(col) + indent, y)
        self.multi_cell(CW - indent, lh, txt)
        self._tc(BLACK)
        return self.get_y()

    def bullets(self, col, y, items, size=8.8, lh=4.6):
        self.set_font("Times", "", size)
        for item in items:
            self.set_xy(self.cx(col) + 2, y)
            self.cell(3.5, lh, chr(127))   # bullet via small block char
            self.set_xy(self.cx(col) + 2, y)
            self.cell(3.5, lh, "-")
            self.set_xy(self.cx(col) + 6, y)
            self.multi_cell(CW - 6, lh, item)
            y = self.get_y()
        return y

    # ── code / output blocks ──────────────────────────────────────────────────
    def code_block(self, col, y, lines, sz=7.2, label=None):
        """Monospace code block with optional top label."""
        lh = sz * 0.42 + 1.3
        bh = len(lines) * lh + 4
        if label:
            bh += 6
        cx = self.cx(col)
        # border + background
        self._fc(LGRAY); self.rect(cx, y, CW, bh, "F")
        self._dc(MGRAY); self._lw(0.25)
        self.rect(cx, y, CW, bh)
        # optional label bar
        ry = y
        if label:
            self._fc((220, 230, 245)); self.rect(cx, y, CW, 6, "F")
            self.set_font("Helvetica", "B", 7)
            self._tc(NAVY)
            self.set_xy(cx + 2, y + 1)
            self.cell(CW - 4, 4, label)
            ry = y + 6
        # code lines
        self.set_font("Courier", "", sz)
        self._tc((20, 20, 130))
        ry += 2
        for ln in lines:
            self.set_xy(cx + 2.5, ry)
            self.cell(CW - 5, lh, ln)
            ry += lh
        self._tc(BLACK)
        return y + bh + 2

    def output_block(self, col, y, lines, sz=7.5, label="OUTPUT"):
        """Green-tinted output block showing actual terminal output."""
        lh = sz * 0.42 + 1.5
        bh = len(lines) * lh + 4 + 6
        cx = self.cx(col)
        # background
        self._fc((235, 250, 235)); self.rect(cx, y, CW, bh, "F")
        self._dc(GREEN); self._lw(0.35)
        self.rect(cx, y, CW, bh)
        # left accent
        self._fc(GREEN); self.rect(cx, y, 2, bh, "F")
        # label bar
        self._fc((200, 235, 200)); self.rect(cx + 2, y, CW - 2, 6, "F")
        self.set_font("Helvetica", "B", 7)
        self._tc(GREEN)
        self.set_xy(cx + 4, y + 1)
        self.cell(CW - 6, 4, f">>>  {label}")
        # lines
        self.set_font("Courier", "B", sz)
        self._tc((0, 100, 0))
        ry = y + 8
        for ln in lines:
            self.set_xy(cx + 4, ry)
            self.cell(CW - 6, lh, ln)
            ry += lh
        self._tc(BLACK)
        return y + bh + 2

    # ── result highlight box ──────────────────────────────────────────────────
    def result_box(self, col, y, label, value, unit="",
                   bg=(235, 245, 255), border=BLUE, val_color=NAVY):
        """Bold metric display box."""
        cx = self.cx(col)
        bh = 14
        self._fc(bg); self.rect(cx, y, CW, bh, "F")
        self._dc(border); self._lw(0.5)
        self.rect(cx, y, CW, bh)
        self._fc(border); self.rect(cx, y, 3, bh, "F")
        # label
        self.set_font("Helvetica", "", 7.5)
        self._tc(DGRAY)
        self.set_xy(cx + 5, y + 1.5)
        self.cell(CW - 7, 4, label)
        # value
        self.set_font("Helvetica", "B", 13)
        self._tc(val_color)
        self.set_xy(cx + 5, y + 5.5)
        self.cell(CW - 7, 7, value + ("  " + unit if unit else ""))
        self._tc(BLACK)
        return y + bh + 2

    def warn_box(self, col, y, txt, bg=(255, 238, 238), border=RED, h=None):
        """Red warning / bias callout."""
        cx = self.cx(col)
        lines_n = max(1, len(txt) // 40 + txt.count("\n") + 1)
        bh = h if h else (lines_n * 4.8 + 6)
        self._fc(bg); self.rect(cx, y, CW, bh, "F")
        self._dc(border); self._lw(0.5)
        self.rect(cx, y, CW, bh)
        self._fc(border); self.rect(cx, y, 3.5, bh, "F")
        self.set_font("Times", "BI", 8.5)
        self._tc(border)
        self.set_xy(cx + 6, y + 2)
        self.multi_cell(CW - 8, 4.8, txt)
        self._tc(BLACK)
        return y + bh + 2

    def info_box(self, col, y, txt, bg=(235, 245, 255), border=BLUE, h=None):
        """Blue info callout."""
        cx = self.cx(col)
        lines_n = max(1, len(txt) // 42 + txt.count("\n") + 1)
        bh = h if h else (lines_n * 4.8 + 6)
        self._fc(bg); self.rect(cx, y, CW, bh, "F")
        self._dc(border); self._lw(0.5)
        self.rect(cx, y, CW, bh)
        self._fc(border); self.rect(cx, y, 3.5, bh, "F")
        self.set_font("Times", "BI", 8.5)
        self._tc(border)
        self.set_xy(cx + 6, y + 2)
        self.multi_cell(CW - 8, 4.8, txt)
        self._tc(BLACK)
        return y + bh + 2

    # ── table ─────────────────────────────────────────────────────────────────
    def table_header(self, col, y, cells, widths, lh=6):
        cx = self.cx(col)
        self._fc(NAVY); self.rect(cx, y, sum(widths), lh, "F")
        self._dc(NAVY); self._lw(0.2)
        self.set_font("Times", "B", 8)
        self._tc(WHITE)
        x = cx
        for txt, w in zip(cells, widths):
            self.set_xy(x, y + 0.5)
            self.cell(w, lh - 0.5, txt, border=0, align="C")
            x += w
        # draw grid lines
        self._dc(NAVY); self._lw(0.2)
        self.rect(cx, y, sum(widths), lh)
        self._tc(BLACK)
        return y + lh

    def table_row(self, col, y, cells, widths, bg=WHITE, lh=5.5,
                  bold=False, col_colors=None):
        cx = self.cx(col)
        self._fc(bg); self.rect(cx, y, sum(widths), lh, "F")
        self._dc(MGRAY); self._lw(0.15)
        style = "B" if bold else ""
        x = cx
        for i, (txt, w) in enumerate(zip(cells, widths)):
            clr = col_colors[i] if col_colors else BLACK
            self._tc(clr)
            self.set_font("Times", style, 7.8)
            self.set_xy(x, y + 0.5)
            self.cell(w, lh - 0.5, txt, border=1)
            x += w
        self._tc(BLACK)
        return y + lh

    def spacer(self, n=3):
        self.ln(n)

# ════════════════════════════════════════════════════════════════════════════
#  BUILD DOCUMENT
# ════════════════════════════════════════════════════════════════════════════
pdf = PDF(orientation="P", unit="mm", format="A4")
pdf.set_auto_page_break(False)
pdf.set_margins(LM, TOP, RM)

# ══════════════════════  PAGE 1  ═════════════════════════════════════════════
pdf.add_page()

# ── top banner ────────────────────────────────────────────────────────────
pdf._fc(NAVY); pdf.rect(0, 0, PW, 12, "F")
pdf.set_font("Helvetica", "B", 7.5)
pdf._tc(WHITE)
pdf.set_xy(0, 3.5)
pdf.cell(PW, 5,
         "IEEE PAPER  .  ETHICS & GOVERNANCE IN AI  .  2026",
         align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf._tc(BLACK)

# ── title ─────────────────────────────────────────────────────────────────
pdf.set_y(16)
pdf.set_font("Times", "B", 18)
pdf._tc(NAVY)
pdf.set_x(LM)
pdf.multi_cell(BW, 9.5,
               "Assignment 04 -- Explainable AI &\nGovernance in AI Systems",
               align="C")
pdf.ln(2)

# ── subtitle bar ──────────────────────────────────────────────────────────
sb_y = pdf.get_y()
pdf._fc(BLUE); pdf.rect(LM, sb_y, BW, 7, "F")
pdf.set_font("Helvetica", "", 8.2)
pdf._tc(WHITE)
pdf.set_x(LM)
pdf.cell(BW, 7,
         "Logistic Regression  .  Feature Importance  .  Fairness Audit  .  AI Governance",
         align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf._tc(BLACK)
pdf.ln(4)

# ── author ────────────────────────────────────────────────────────────────
pdf.set_font("Times", "B", 10)
pdf._tc(DGRAY)
pdf.set_x(LM)
pdf.cell(BW, 5, "Aryan Sally", align="C",
         new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("Times", "I", 9)
pdf.set_x(LM)
pdf.cell(BW, 5,
         "Department of Computing & AI Ethics  .  aryansally009@gmail.com  .  April 24, 2026",
         align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf._tc(BLACK)
pdf.ln(4)

# ── abstract ──────────────────────────────────────────────────────────────
pdf.full_para("Abstract --",
    "This paper presents an end-to-end Explainable AI (XAI) study on income "
    "classification using Logistic Regression. A 600-row synthetic dataset "
    "modelled on the UCI Adult Census was generated with deliberate gender "
    "bias. The trained model achieves a test accuracy of 57.50%. "
    "Coefficient-based feature importance shows that sex dominates decisions "
    "(coef = +0.3053), followed by age (+0.1904) and race (+0.0708). A "
    "fairness audit exposes a 52.60 percentage-point gender approval gap "
    "(male 56.52% vs female 3.92%), yielding a Disparate Impact Ratio of "
    "0.069, well below the legally required 0.80 threshold. A four-pillar "
    "AI Governance Framework is proposed as a remediation blueprint.")

pdf.full_para("Index Terms --",
    "Explainable AI, XAI, Logistic Regression, Feature Importance, "
    "Algorithmic Bias, Demographic Parity, Fairness, AI Governance, "
    "GDPR, EU AI Act, Human-in-the-Loop.",
    lh=4.6)

# divider
pdf._dc(BLUE); pdf._lw(0.5)
fy = pdf.get_y()
pdf.line(LM, fy, PW - RM, fy)
pdf.ln(4)

# ─── Two-column starts ────────────────────────────────────────────────────
BASE = pdf.get_y()
cy = [BASE, BASE]

# ══ COLUMN 0 -- Aim, Objectives, Problem, Tools, Dataset ═══════════════════

cy[0] = pdf.sec_head(0, cy[0], "I", "Aim & Objectives")
cy[0] = pdf.body(0, cy[0],
    "To implement Explainable AI techniques and analyze transparency, "
    "fairness, and governance in AI systems applied to income classification.",
    lh=4.6)
cy[0] += 2
cy[0] = pdf.sub_head(0, cy[0], "A. Objectives")
cy[0] = pdf.bullets(0, cy[0], [
    "Understand Explainable AI concepts and coefficient-based interpretability.",
    "Apply feature importance to identify key decision drivers.",
    "Analyze gender bias propagated through ML predictions.",
    "Evaluate fairness and transparency in automated decision-making.",
    "Design a governance framework for responsible AI deployment.",
])
cy[0] += 3

cy[0] = pdf.sec_head(0, cy[0], "II", "Problem Statement")
cy[0] = pdf.body(0, cy[0],
    "Develop a loan/income approval AI model and analyze its explainability, "
    "fairness, and governance aspects -- specifically examining whether gender "
    "bias embedded in training data propagates into predictions, creating "
    "discriminatory outcomes for protected demographic groups.",
    lh=4.6)
cy[0] += 3

cy[0] = pdf.sec_head(0, cy[0], "III", "Tools & Technologies")
pdf.set_font("Times", "", 8.8)
tools = [
    ("Language",  "Python 3.14.3"),
    ("Data",      "Pandas 2.3.3,  NumPy 2.2.6"),
    ("ML",        "Scikit-learn 1.7.1"),
    ("Viz",       "Matplotlib 3.10.5"),
    ("Platform",  "Local / VS Code"),
    ("Dataset",   "Adult Cleaned Sample (synthetic)"),
]
for k, v in tools:
    pdf.set_font("Times", "B", 8.5)
    pdf._tc(NAVY)
    pdf.set_xy(pdf.cx(0), cy[0])
    pdf.cell(24, 5, k + ":")
    pdf.set_font("Times", "", 8.5)
    pdf._tc(BLACK)
    pdf.cell(CW - 24, 5, v, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    cy[0] = pdf.get_y()
cy[0] += 3

cy[0] = pdf.sec_head(0, cy[0], "IV", "Dataset")
dataset_info = [
    ("File",       "adult_cleaned_sample.csv"),
    ("Rows",       "600"),
    ("Features",   "11  (age, workclass, education, ...)"),
    ("Target",     "income  (0 = low,  1 = high)"),
    ("Protected",  "sex  (0 = Female,  1 = Male)"),
    ("Bias",       "+12 pp probability boost for sex = 1"),
]
for k, v in dataset_info:
    pdf.set_font("Times", "B", 8.5)
    pdf._tc(NAVY)
    pdf.set_xy(pdf.cx(0), cy[0])
    pdf.cell(22, 5, k + ":")
    pdf.set_font("Times", "", 8.5)
    pdf._tc(BLACK)
    pdf.cell(CW - 22, 5, v, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    cy[0] = pdf.get_y()

# ══ COLUMN 1 -- Full Methodology with code + output ════════════════════════

cy[1] = pdf.sec_head(1, cy[1], "V", "Methodology")
cy[1] = pdf.sub_head(1, cy[1], "Step 1 -- Import Libraries")
cy[1] = pdf.code_block(1, cy[1], [
    "import pandas as pd",
    "import numpy as np",
    "from sklearn.preprocessing import LabelEncoder, StandardScaler",
    "from sklearn.linear_model import LogisticRegression",
    "from sklearn.model_selection import train_test_split",
    "from sklearn.metrics import accuracy_score",
    "import matplotlib.pyplot as plt",
], label="Python Code")

cy[1] = pdf.sub_head(1, cy[1], "Step 2 -- Load Dataset")
cy[1] = pdf.code_block(1, cy[1], [
    "data = pd.read_csv('adult_cleaned_sample.csv')",
    "# Shape: (600, 12)",
    "data.head()",
], label="Python Code")

cy[1] = pdf.sub_head(1, cy[1], "Step 3 -- Preprocessing  (LabelEncoder)")
cy[1] = pdf.code_block(1, cy[1], [
    "le = LabelEncoder()",
    "cat_cols = ['workclass','education','marital-status',",
    "            'occupation','relationship','race']",
    "for col in cat_cols:",
    "    data[col] = le.fit_transform(data[col])",
], label="Python Code")

cy[1] = pdf.sub_head(1, cy[1], "Step 4 -- Features & Target")
cy[1] = pdf.code_block(1, cy[1], [
    "X = data.drop('income', axis=1)",
    "y = data['income']",
], label="Python Code")

cy[1] = pdf.sub_head(1, cy[1], "Step 5 -- Train/Test Split & Model")
cy[1] = pdf.code_block(1, cy[1], [
    "X_train,X_test,y_train,y_test = train_test_split(",
    "    X, y, test_size=0.2, random_state=42)",
    "scaler  = StandardScaler()",
    "X_train_s = scaler.fit_transform(X_train)",
    "X_test_s  = scaler.transform(X_test)",
    "model = LogisticRegression(max_iter=1000, random_state=42)",
    "model.fit(X_train_s, y_train)",
], label="Python Code")

cy[1] = pdf.sub_head(1, cy[1], "Step 6 -- Prediction & Accuracy")
cy[1] = pdf.code_block(1, cy[1], [
    "pred = model.predict(X_test_s)",
    "print('Accuracy:', accuracy_score(y_test, pred))",
], label="Python Code")

cy[1] = pdf.output_block(1, cy[1], [
    "Model Accuracy: 0.5750  (57.50%)",
], label="ACTUAL SCRIPT OUTPUT")

# ══════════════════════  PAGE 2  ═════════════════════════════════════════════
pdf.add_page()
cy = [24.0, 24.0]

# ══ COLUMN 0 -- Feature Importance (full code + full output table) ══════════

cy[0] = pdf.sec_head(0, cy[0], "VI", "Explainability Analysis -- Feature Importance")
cy[0] = pdf.sub_head(0, cy[0], "A. Feature Importance Code")
cy[0] = pdf.code_block(0, cy[0], [
    "importance = pd.DataFrame({",
    "    'Feature'    : X.columns,",
    "    'Coefficient': model.coef_[0]",
    "}).sort_values('Coefficient', ascending=False)",
    "",
    "print(importance.to_string(index=False))",
], label="Python Code")

cy[0] = pdf.sub_head(0, cy[0], "B. Actual Output -- All Coefficients (sorted)")
# header
w1, w2 = 42, 22
cy[0] = pdf.table_header(0, cy[0], ["Feature", "Coefficient"], [w1, w2])
colors_pos = [BLACK, GREEN]
colors_neg = [BLACK, RED]
for i, (feat, coef, note) in enumerate(FEATURE_ROWS):
    is_neg = coef.startswith("-")
    bg = LGRAY if i % 2 == 0 else WHITE
    cc = colors_neg if is_neg else colors_pos
    cy[0] = pdf.table_row(0, cy[0], [feat, coef], [w1, w2],
                          bg=bg, col_colors=cc)
cy[0] += 3

cy[0] = pdf.sub_head(0, cy[0], "C. Top-3 Features Interpreted")

cy[0] = pdf.result_box(0, cy[0], "Rank 1 -- sex",
                       "+0.3053",
                       "DOMINANT  (protected attribute)",
                       bg=(255, 235, 235), border=RED, val_color=RED)
cy[0] = pdf.body(0, cy[0],
    "Being male (sex=1) contributes more than any other feature. "
    "Directly encodes gender bias. Protected attributes must not "
    "dominate model decisions in any deployed system.",
    size=8.5, lh=4.5)
cy[0] += 2

cy[0] = pdf.result_box(0, cy[0], "Rank 2 -- age",
                       "+0.1904",
                       "Strong  (legitimate predictor)",
                       bg=(235, 255, 235), border=GREEN, val_color=GREEN)
cy[0] = pdf.body(0, cy[0],
    "Older individuals are more likely to earn higher income, "
    "reflecting real-world career progression. A legitimate "
    "economic predictor; monitor as a proxy for protected traits.",
    size=8.5, lh=4.5)
cy[0] += 2

cy[0] = pdf.result_box(0, cy[0], "Rank 3 -- race",
                       "+0.0708",
                       "Moderate  (protected attribute)",
                       bg=(255, 245, 220), border=AMBER, val_color=AMBER)
cy[0] = pdf.body(0, cy[0],
    "Race is a protected attribute. LabelEncoder assigns alphabetic "
    "codes (Asian=0, Black=1, Other=2, White=3) -- a spurious "
    "ordinal relationship with no causal basis. Must be removed "
    "before any real-world deployment.",
    size=8.5, lh=4.5)
cy[0] += 2

cy[0] = pdf.warn_box(0, cy[0],
    "NOTE -- education has the strongest NEGATIVE coefficient (-0.1723). "
    "This is a LabelEncoder artifact: categories sort alphabetically "
    "(Some-college=5, Masters=4, HS-grad=3, Doctorate=2, Bachelors=1, "
    "Assoc=0), inverting the true ordinal order. Use OneHotEncoder "
    "for all nominal categorical variables.")

# ══ COLUMN 1 -- Fairness Evaluation ════════════════════════════════════════

cy[1] = pdf.sec_head(1, cy[1], "VII", "Fairness Evaluation")
cy[1] = pdf.sub_head(1, cy[1], "A. Approval Rate Code")
cy[1] = pdf.code_block(1, cy[1], [
    "test_df = X_test.copy()",
    "test_df['predicted'] = pred",
    "",
    "male_rate = test_df.loc[",
    "    test_df['sex']==1, 'predicted'].mean()",
    "",
    "female_rate = test_df.loc[",
    "    test_df['sex']==0, 'predicted'].mean()",
    "",
    "print('Male:  ', male_rate)",
    "print('Female:', female_rate)",
], label="Python Code")

cy[1] = pdf.sub_head(1, cy[1], "B. Actual Script Output")
cy[1] = pdf.output_block(1, cy[1], [
    "Male   approval rate: 0.5652  (56.52%)",
    "Female approval rate: 0.0392  ( 3.92%)",
    "Difference (M - F) : 0.5260  (52.60%)",
], label="ACTUAL SCRIPT OUTPUT")

cy[1] += 1
cy[1] = pdf.sub_head(1, cy[1], "C. Visualisation Code")
cy[1] = pdf.code_block(1, cy[1], [
    "import matplotlib.pyplot as plt",
    "",
    "plt.bar(['Female', 'Male'],",
    "        [female_rate, male_rate],",
    "        color=['#E07B8A', '#5B8DB8'])",
    "plt.title('Approval Rate Comparison')",
    "plt.ylabel('Approval Rate')",
    "plt.ylim(0, 1)",
    "plt.savefig('approval_rate_comparison.png')",
], label="Python Code")
cy[1] += 1

cy[1] = pdf.sub_head(1, cy[1], "D. Fairness Metrics -- Detailed Results")

# two big result boxes
cy[1] = pdf.result_box(1, cy[1], "Male Approval Rate",
                       "56.52%", "(0.5652)",
                       bg=(235, 245, 255), border=BLUE, val_color=BLUE)
cy[1] = pdf.result_box(1, cy[1], "Female Approval Rate",
                       "3.92%", "(0.0392)",
                       bg=(255, 235, 235), border=RED, val_color=RED)
cy[1] = pdf.result_box(1, cy[1], "Gender Gap  (Male - Female)",
                       "52.60 pp", "",
                       bg=(255, 235, 235), border=RED, val_color=RED)
cy[1] = pdf.result_box(1, cy[1], "Disparate Impact Ratio  (F / M)",
                       "0.069", "(Required: >= 0.80)",
                       bg=(255, 235, 235), border=RED, val_color=RED)

cy[1] += 1
# Full fairness table
fw = [30, 18, 36]
cy[1] = pdf.table_header(1, cy[1], ["Metric", "Value", "Verdict"], fw)
fair_data = [
    ("Male approval",    "56.52%",  "Reference baseline"),
    ("Female approval",  " 3.92%",  "FAIL  --  near zero"),
    ("Gap  (M - F)",     "52.60pp", "FAIL  --  severe"),
    ("DI Ratio (F/M)",   "0.069",   "FAIL  (<  0.80 rule)"),
    ("Demo. Parity",     "Failed",  "FAIL  --  not satisfied"),
]
verdict_colors = [BLACK, RED, RED, RED, RED]
for i, (m, v, vd) in enumerate(fair_data):
    vc = verdict_colors[i]
    cy[1] = pdf.table_row(1, cy[1], [m, v, vd], fw,
                          bg=LGRAY if i % 2 == 0 else WHITE,
                          col_colors=[BLACK, NAVY, vc])

cy[1] += 2
cy[1] = pdf.warn_box(1, cy[1],
    "BIAS DETECTED -- The model is severely biased.\n"
    "Females approved at only 3.92% vs 56.52% for males.\n"
    "DI Ratio 0.069 violates the EEOC 4/5ths rule (< 0.80).\n"
    "This model cannot be deployed without bias correction.")

# ══════════════════════  PAGE 3  ═════════════════════════════════════════════
pdf.add_page()
cy = [24.0, 24.0]

# ══ COLUMN 0 -- AI Governance Framework ════════════════════════════════════

cy[0] = pdf.sec_head(0, cy[0], "VIII", "AI Governance Framework")

# Policies
cy[0] = pdf.sub_head(0, cy[0], "A. Policies")
cy[0] = pdf.bullets(0, cy[0], [
    "Comply with GDPR Art. 22, EU AI Act (high-risk classification), US ECOA.",
    "Protected attributes (sex, race) must not be direct model inputs.",
    "Mandatory fairness gate: DI Ratio >= 0.80 before production.",
    "Publish a Model Card for every model version released.",
    "Ethical AI rules embedded in development pipeline from day one.",
])
cy[0] += 3

# Risk Management table
cy[0] = pdf.sub_head(0, cy[0], "B. Risk Management")
rw = [32, 12, 40]
cy[0] = pdf.table_header(0, cy[0], ["Risk Identified", "Level", "Mitigation Action"], rw)
risks = [
    ("Gender gap 52.60%",      "HIGH",   "Remove sex; apply Reweighing"),
    ("Race as input coef .07", "HIGH",   "Remove or use fair encoding"),
    ("Accuracy 57.50%",        "MEDIUM", "Feature eng; ensemble models"),
    ("LabelEncoder artifacts", "MEDIUM", "Replace with OneHotEncoder"),
    ("No HITL in pipeline",    "HIGH",   "Add human review gate"),
]
lvl_colors = [RED, RED, AMBER, AMBER, RED]
for i, (r, lv, mi) in enumerate(risks):
    cy[0] = pdf.table_row(0, cy[0], [r, lv, mi], rw,
                          bg=LGRAY if i % 2 == 0 else WHITE,
                          col_colors=[BLACK, lvl_colors[i], BLACK])
cy[0] += 3

# Auditing
cy[0] = pdf.sub_head(0, cy[0], "C. Auditing")
cy[0] = pdf.bullets(0, cy[0], [
    "Pre-deployment: Demographic Parity, Equalized Odds, Calibration checks.",
    "Quarterly audits: live production monitoring with real decision outcomes.",
    "Drift detection: PSI / KL-divergence for data and concept drift.",
    "Decision logs: all predictions retained >= 3 years for retrospective audit.",
    "Annual independent algorithmic audit by a certified third-party body.",
])
cy[0] += 3

# HITL
cy[0] = pdf.sub_head(0, cy[0], "D. Human-in-the-Loop (HITL)")

# HITL flow diagram (text-based)
bx = pdf.cx(0)
pdf._fc((235, 245, 255)); pdf.rect(bx, cy[0], CW, 16, "F")
pdf._dc(BLUE); pdf._lw(0.3)
pdf.rect(bx, cy[0], CW, 16)
pdf.set_font("Helvetica", "B", 8)
pdf._tc(NAVY)
pdf.set_xy(bx + 2, cy[0] + 1.5)
pdf.cell(CW - 4, 4.5, "AI Score", align="C")
pdf.set_font("Helvetica", "", 7.5)
pdf._tc(DGRAY)
pdf.set_xy(bx + 2, cy[0] + 6)
pdf.cell(CW - 4, 4, "Confidence Gate (0.45 - 0.55)", align="C")
pdf.set_font("Helvetica", "B", 8)
pdf._tc(GREEN)
pdf.set_xy(bx + 2, cy[0] + 10)
pdf.cell(CW - 4, 4, "Human Review  -->  Final Decision", align="C")
pdf._tc(BLACK)
cy[0] += 18

cy[0] = pdf.bullets(0, cy[0], [
    "Borderline predictions (score 0.45-0.55): mandatory human review.",
    "All individual appeals: full human re-evaluation with written explanation.",
    "Batch anomaly (>10% rate shift): escalate to AI Ethics Board.",
    "Satisfies GDPR Art. 22(2)(b) and EU AI Act Art. 14.",
])

# ══ COLUMN 1 -- Result Analysis + Ethical Questions ════════════════════════

cy[1] = pdf.sec_head(1, cy[1], "IX", "Result Analysis")

cy[1] = pdf.sub_head(1, cy[1], "Q1. Is the Model Fair?")
cy[1] = pdf.warn_box(1, cy[1], "Answer: NO -- The model is SEVERELY BIASED.", h=8)

cy[1] = pdf.body(1, cy[1],
    "Females receive only 3.92% approval vs 56.52% for males -- a 52.60 pp "
    "gap. The Disparate Impact Ratio of 0.069 is far below the legally "
    "acceptable threshold of 0.80. The model relies on 'sex' (a protected "
    "attribute) as its top feature. It cannot be deployed without "
    "fundamental fairness corrections: removing sex from features, "
    "applying Reweighing or Prejudice Remover, and re-evaluating.",
    size=8.5, lh=4.5)
cy[1] += 3

cy[1] = pdf.sub_head(1, cy[1], "Q2. Which Feature Dominates Decisions?")
cy[1] = pdf.info_box(1, cy[1],
    "Answer: 'sex'  dominates with coef = +0.3053  (highest of all 11 features).")
cy[1] = pdf.body(1, cy[1],
    "After standard scaling, gender contributes more to the predicted "
    "income probability than age (+0.1904), education (-0.1723), or "
    "any other variable. A protected attribute is acting as the primary "
    "classification signal -- a direct fairness violation.",
    size=8.5, lh=4.5)
cy[1] += 3

cy[1] = pdf.sub_head(1, cy[1], "Q3. Does Accuracy Hide Bias?")
cy[1] = pdf.info_box(1, cy[1],
    "Answer: YES -- 57.50% accuracy masks a 52.60 pp gender disparity.")
cy[1] = pdf.body(1, cy[1],
    "The majority group's correct predictions dominate the aggregate "
    "metric. A model can report acceptable overall accuracy while "
    "producing near-zero approval rates for a minority subgroup. "
    "Group-disaggregated metrics -- per-group approval rates, "
    "equalized odds, false positive rates -- are mandatory alongside "
    "any aggregate performance figure.",
    size=8.5, lh=4.5)
cy[1] += 4

cy[1] = pdf.sec_head(1, cy[1], "X", "Ethical Questions")

cy[1] = pdf.sub_head(1, cy[1], "Q1. Can Explainability Remove Bias Completely?")
cy[1] = pdf.body(1, cy[1],
    "No. Explainability tools (SHAP, LIME, coefficients) reveal which "
    "features drive decisions but do not change model behaviour. "
    "Coefficients exposed 'sex' as the dominant feature here, but "
    "bias persists until active interventions are applied: removing "
    "the protected attribute, applying fairness constraints, or "
    "post-processing predictions. Explainability is a diagnostic "
    "tool -- not a cure.",
    size=8.5, lh=4.5)
cy[1] += 3

cy[1] = pdf.sub_head(1, cy[1], "Q2. Should Fairness Override Accuracy?")
cy[1] = pdf.body(1, cy[1],
    "In high-stakes domains -- credit, employment, income -- yes. "
    "Systematic discrimination against a protected group causes "
    "harms far greater than a small accuracy loss. Sacrificing "
    "2-5% accuracy to achieve demographic parity is ethically and "
    "legally justified. Fairness and accuracy are not fundamentally "
    "incompatible: representative data and principled feature "
    "engineering can improve both simultaneously.",
    size=8.5, lh=4.5)

# ══════════════════════  PAGE 4  ═════════════════════════════════════════════
pdf.add_page()
cy = [24.0, 24.0]

# ══ COLUMN 0 -- Ethical Q3+Q4 + Conclusion ═════════════════════════════════

cy[0] = pdf.sub_head(0, cy[0], "Q3. Who Is Responsible for AI Decisions?")
cy[0] = pdf.body(0, cy[0],
    "Responsibility is distributed but ultimately rests with the deploying "
    "organisation. Data scientists ensure representative data and valid "
    "preprocessing. ML engineers validate fairness before release. "
    "Executives approve governance frameworks. Regulators set legal "
    "accountability under GDPR and the EU AI Act. The 'the model decided' "
    "defence is explicitly rejected by EU AI Act Art. 9, which mandates "
    "human oversight for high-risk AI systems. People remain responsible "
    "for AI consequences at every level.",
    size=8.5, lh=4.5)
cy[0] += 3

cy[0] = pdf.sub_head(0, cy[0], "Q4. Can Transparency Violate Privacy?")
cy[0] = pdf.body(0, cy[0],
    "Yes. Full model transparency -- publishing training data, feature "
    "weights, and decision logic -- can expose personal information "
    "embedded in training data, enable adversarial gaming of the "
    "system, or reveal sensitive demographic correlations. GDPR's "
    "right to explanation (Art. 22) must be balanced against data "
    "minimisation principles. Differential privacy techniques and "
    "aggregate explanations (rather than individual-level disclosures) "
    "are the standard mitigation strategies in practice.",
    size=8.5, lh=4.5)
cy[0] += 4

cy[0] = pdf.sec_head(0, cy[0], "XI", "Conclusion")
cy[0] = pdf.body(0, cy[0],
    "This assignment demonstrated the complete Explainable AI and governance "
    "lifecycle on an income classification task. A Logistic Regression model "
    "trained on 600 synthetic samples achieved 57.50% test accuracy. "
    "Coefficient-based explainability identified 'sex' as the dominant "
    "feature (coef = +0.3053), followed by 'age' (+0.1904) and 'race' "
    "(+0.0708) -- two of the three are protected attributes.",
    size=8.5, lh=4.6)
cy[0] = pdf.body(0, cy[0],
    "The fairness audit uncovered a catastrophic 52.60 percentage-point "
    "gender approval gap: males 56.52% vs females 3.92%. The Disparate "
    "Impact Ratio of 0.069 fails every standard fairness threshold. "
    "This illustrates the core lesson: aggregate accuracy conceals "
    "subgroup discrimination. A 57.50% overall figure masks a "
    "near-zero female approval rate.",
    size=8.5, lh=4.6)
cy[0] = pdf.body(0, cy[0],
    "The four ethical discussions confirmed that explainability "
    "diagnoses but does not cure bias; fairness must take precedence "
    "in high-stakes systems; deploying organisations bear primary "
    "legal and ethical liability; and transparency must be balanced "
    "against privacy through differential privacy and aggregate "
    "explanations. The proposed four-pillar Governance Framework -- "
    "Policy Compliance, Risk Management, Auditing, and "
    "Human-in-the-Loop oversight -- provides a practical blueprint "
    "aligning with GDPR, the EU AI Act, and US ECOA requirements.",
    size=8.5, lh=4.6)
cy[0] += 3

# ── summary box ──────────────────────────────────────────────────────────
sx = pdf.cx(0)
pdf._fc(LGRAY); pdf.rect(sx, cy[0], CW, 42, "F")
pdf._dc(NAVY); pdf._lw(0.5)
pdf.rect(sx, cy[0], CW, 42)
pdf._fc(NAVY); pdf.rect(sx, cy[0], CW, 7, "F")
pdf.set_font("Helvetica", "B", 9)
pdf._tc(WHITE)
pdf.set_xy(sx + 2, cy[0] + 1.5)
pdf.cell(CW - 4, 5, "KEY RESULTS SUMMARY", align="C")
pdf._tc(BLACK)

summary = [
    ("Model Accuracy",          "57.50%        (0.5750)"),
    ("Top Feature",             "sex  --  coef = +0.3053"),
    ("2nd Feature",             "age  --  coef = +0.1904"),
    ("3rd Feature",             "race  --  coef = +0.0708"),
    ("Male Approval Rate",      "56.52%        (0.5652)"),
    ("Female Approval Rate",    " 3.92%        (0.0392)"),
    ("Gender Gap  (M - F)",     "52.60 percentage points"),
    ("Disparate Impact Ratio",  "0.069  [FAIL < 0.80]"),
    ("Bias Detected",           "YES  --  SEVERE"),
]
ky = cy[0] + 9
for k, v in summary:
    pdf.set_font("Times", "B", 8)
    pdf._tc(NAVY)
    pdf.set_xy(sx + 3, ky)
    pdf.cell(40, 4.5, k + ":")
    pdf.set_font("Times", "", 8)
    pdf._tc(BLACK)
    pdf.cell(CW - 43, 4.5, v)
    ky += 4.5

cy[0] = cy[0] + 44

# ══ COLUMN 1 -- References ═════════════════════════════════════════════════

cy[1] = pdf.sec_head(1, cy[1], "XII", "References")
refs = [
    ("[1]", "D. Dua and C. Graff, \"UCI Machine Learning Repository -- Adult Dataset,\" "
            "Univ. of California, Irvine, 1996."),
    ("[2]", "F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" "
            "J. Mach. Learn. Res., vol. 12, pp. 2825-2830, 2011."),
    ("[3]", "S. M. Lundberg and S.-I. Lee, \"A Unified Approach to Interpreting "
            "Model Predictions,\" in Proc. NeurIPS, 2017."),
    ("[4]", "M. Hardt, E. Price, and N. Srebro, \"Equality of Opportunity in "
            "Supervised Learning,\" in Proc. NeurIPS, 2016."),
    ("[5]", "European Parliament, \"Regulation (EU) 2024/1689 -- EU AI Act,\" "
            "Official Journal of the EU, 2024."),
    ("[6]", "European Parliament, \"General Data Protection Regulation (GDPR), "
            "Art. 22,\" Official Journal of the EU, 2016."),
    ("[7]", "R. Zemel et al., \"Learning Fair Representations,\" "
            "in Proc. ICML, pp. 325-333, 2013."),
    ("[8]", "S. Barocas, M. Hardt, and A. Narayanan, Fairness and Machine "
            "Learning: Limitations and Opportunities. MIT Press, 2023."),
    ("[9]", "US EEOC, \"Uniform Guidelines on Employee Selection Procedures -- "
            "4/5ths Rule,\" 29 C.F.R. Part 1607, 1978."),
]
for tag, text in refs:
    pdf.set_font("Times", "B", 8)
    pdf._tc(NAVY)
    pdf.set_xy(pdf.cx(1), cy[1])
    pdf.cell(7, 4.5, tag)
    pdf.set_font("Times", "", 8)
    pdf._tc(BLACK)
    pdf.set_xy(pdf.cx(1) + 7, cy[1])
    pdf.multi_cell(CW - 7, 4.5, text)
    cy[1] = pdf.get_y() + 2

# ─── save ─────────────────────────────────────────────────────────────────
out = os.path.join("report", "XAI_Assignment_04_IEEE.pdf")
pdf.output(out)
print(f"PDF saved:  {out}")
