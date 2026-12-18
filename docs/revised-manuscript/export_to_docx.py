"""Export the revised Thesis 2 Markdown manuscript chapters to a formatted Word (.docx) file."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor


CHAPTER_FILES = [
    "00_Front_Matter_and_Compliance_Matrix.md",
    "Chapter_1_Introduction.md",
    "Chapter_2_Review_of_Related_Literature.md",
    "Chapter_3_Research_Design_and_Methodology.md",
    "Chapter_4_and_5_Scaffolds.md",
    "References_ACM_Author_Date.md",
    "Appendix_PoC_Replay_and_SUS_Instrument.md",
]


def _add_formatted_runs(paragraph, text: str) -> None:
    """Render simple markdown **bold** and `code` spans cleanly without raw asterisks."""
    tokens = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            run = paragraph.add_run(tok[2:-2])
            run.bold = True
        elif tok.startswith("`") and tok.endswith("`"):
            run = paragraph.add_run(tok[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(10)
        else:
            paragraph.add_run(tok)


def _flush_table(doc: Document, table_lines: list[str]) -> None:
    rows = []
    for line in table_lines:
        stripped = line.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return
    n_cols = max(len(r) for r in rows)
    tbl = doc.add_table(rows=len(rows), cols=n_cols)
    tbl.style = "Table Grid"
    for r_i, row in enumerate(rows):
        for c_i in range(n_cols):
            val = row[c_i] if c_i < len(row) else ""
            cell = tbl.cell(r_i, c_i)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            clean_val = val.replace("**", "").replace("`", "")
            run = p.add_run(clean_val)
            run.font.size = Pt(9.5)
            if r_i == 0:
                run.bold = True
    doc.add_paragraph()


def export_manuscript(base_dir: Path) -> Path:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(6)

    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    for idx, fname in enumerate(CHAPTER_FILES):
        fpath = base_dir / fname
        lines = fpath.read_text(encoding="utf-8").splitlines()
        if idx > 0:
            doc.add_page_break()

        in_code = False
        code_buf: list[str] = []
        table_buf: list[str] = []

        for line in lines:
            if line.strip().startswith("```"):
                if table_buf:
                    _flush_table(doc, table_buf)
                    table_buf.clear()
                if in_code:
                    p = doc.add_paragraph()
                    r = p.add_run("\n".join(code_buf))
                    r.font.name = "Consolas"
                    r.font.size = Pt(9)
                    r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
                    code_buf.clear()
                    in_code = False
                else:
                    in_code = True
                continue

            if in_code:
                code_buf.append(line)
                continue

            if line.strip().startswith("|") and "|" in line.strip()[1:]:
                table_buf.append(line)
                continue
            elif table_buf:
                _flush_table(doc, table_buf)
                table_buf.clear()

            s = line.strip()
            if not s or s == "---":
                continue
            if s.startswith("# "):
                doc.add_heading(s[2:].strip(), level=1)
            elif s.startswith("## "):
                doc.add_heading(s[3:].strip(), level=2)
            elif s.startswith("### "):
                doc.add_heading(s[4:].strip(), level=3)
            elif re.match(r"^\d+\.\s+", s):
                p = doc.add_paragraph(style="List Number")
                _add_formatted_runs(p, re.sub(r"^\d+\.\s+", "", s))
            elif s.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                _add_formatted_runs(p, s[2:].strip())
            else:
                p = doc.add_paragraph()
                _add_formatted_runs(p, s)

        if table_buf:
            _flush_table(doc, table_buf)

    out_path = base_dir / "ALTFLEX_Thesis2_Revised_Chapters_1_to_3.docx"
    doc.save(out_path)
    return out_path


if __name__ == "__main__":
    out = export_manuscript(Path(__file__).resolve().parent)
    print(f"Exported DOCX: {out}")
