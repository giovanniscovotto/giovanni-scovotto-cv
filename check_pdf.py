"""Check that the compiled CV is one page and that its text layer is ATS-readable.

Usage: python check_pdf.py <pdf>   (needs pypdf; run from the repository root)
"""
import re
import sys
from pathlib import Path

from pypdf import PdfReader

# Long s, dotless i, odd hyphens and spaces, ligatures, icon glyphs, replacement char
BAD = re.compile("[\u017f\u0131\u00a0\u00ad\u2010\u2011\ufb00-\ufb06\ue000-\uf8ff\ufffd\U0001f000-\U0001faff]")


def plain(tex):
    """Undo the few LaTeX escapes used in headings and entry titles."""
    tex = re.sub(r"\\([&%#_ ])", r"\1", tex).replace("--", "\u2013")
    return " ".join(tex.split())


def problems(pages, text, sources):
    text = " ".join(text.split())
    # Section titles, plus the first two arguments of each entry (role and company)
    wanted = [plain(t) for t in re.findall(r"\\cvsection\{(.+)\}", sources)]
    entries = re.findall(r"\\cventry\s*\{(.+)\}.*\n\s*\{(.+)\}", sources)
    wanted += [plain(t) for entry in entries for t in entry]
    found = [] if pages == 1 else [f"expected 1 page, got {pages}"]
    if not entries:
        found.append("no \\cventry found in resume/*.tex")
    found += [f"missing from text layer: {t!r}" for t in wanted if t not in text]
    found += [f"bad character U+{ord(c):04X}" for c in sorted(set(BAD.findall(text)))]
    return found


if __name__ == "__main__":
    pdf = PdfReader(sys.argv[1])
    tex = "\n".join(p.read_text(encoding="utf-8") for p in sorted(Path("resume").glob("*.tex")))
    errors = problems(len(pdf.pages), "\n".join(p.extract_text() for p in pdf.pages), tex)
    if not (pdf.metadata and pdf.metadata.title and pdf.metadata.author):
        errors.append("PDF title or author metadata is empty")
    print("\n".join(f"FAIL: {e}" for e in errors) or "OK: one page, text layer readable")
    sys.exit(bool(errors))
