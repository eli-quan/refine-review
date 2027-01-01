"""Convert a manuscript into the Markdown that every review stage reads (Refine stage "converting").

Usage:
    python convert.py INPUT RUNDIR [--engine auto|mathpix|pymupdf] [--dpi 100] [--no-pages]

INPUT may be .pdf, .md, .markdown or .txt.  Outputs in RUNDIR:
    paper.md       Markdown, with <!-- page N --> markers when the input is a PDF
    images/        figure images referenced from paper.md
    pages/         page renders page_001.png ... (vision checks of equations, tables, figures)
    convert.json   engine, pages, words, warnings

Engines
    mathpix  Mathpix v3/pdf API, the converter Refine names in its privacy policy.  Needs the
             environment variables MATHPIX_APP_ID and MATHPIX_APP_KEY.  It UPLOADS the PDF to
             Mathpix, so use it only when the author agrees.  Untested here (no keys).
    pymupdf  Local.  Text from the PDF text layer, tables as fixed-width text, figures as page
             renders.  Math comes out as Unicode, so reviewers check page renders for equations.
    auto     mathpix if both keys are set, else pymupdf.
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

CAPTION = re.compile(r"^\s*(Appendix\s+)?(Table|Figure)\s+[A-Z]?\d+[.:]", re.M)
FIG_CAPTION = re.compile(r"^\s*(Appendix\s+)?Figure\s+[A-Z]?\d+[.:]", re.M)
TAB_CAPTION = re.compile(r"^\s*(Appendix\s+)?Table\s+[A-Z]?\d+[.:]", re.M)


# ----------------------------------------------------------------------------------------------
# Mathpix
# ----------------------------------------------------------------------------------------------
def convert_mathpix(pdf: Path, out: Path, warnings: list) -> str:
    import requests

    app_id, app_key = os.environ["MATHPIX_APP_ID"], os.environ["MATHPIX_APP_KEY"]
    headers = {"app_id": app_id, "app_key": app_key}
    options = {
        "conversion_formats": {"md": True},
        "math_inline_delimiters": ["$", "$"],
        "math_display_delimiters": ["$$", "$$"],
        "rm_spaces": True,
    }
    with open(pdf, "rb") as f:
        r = requests.post("https://api.mathpix.com/v3/pdf", headers=headers,
                          files={"file": f}, data={"options_json": json.dumps(options)}, timeout=120)
    r.raise_for_status()
    pdf_id = r.json()["pdf_id"]
    for _ in range(360):  # up to 30 min
        s = requests.get(f"https://api.mathpix.com/v3/pdf/{pdf_id}", headers=headers, timeout=60).json()
        if s.get("status") == "completed":
            break
        if s.get("status") == "error":
            raise RuntimeError(f"Mathpix error: {s}")
        time.sleep(5)
    md = None
    for _ in range(120):  # the md conversion finishes after the pdf processing
        c = requests.get(f"https://api.mathpix.com/v3/converter/{pdf_id}", headers=headers, timeout=60).json()
        st = (c.get("conversion_status") or {}).get("md", {}).get("status")
        if st == "completed":
            md = requests.get(f"https://api.mathpix.com/v3/pdf/{pdf_id}.md", headers=headers, timeout=120).text
            break
        if st == "error":
            break
        time.sleep(5)
    if md is None:
        warnings.append("md conversion unavailable; used .mmd")
        md = requests.get(f"https://api.mathpix.com/v3/pdf/{pdf_id}.mmd", headers=headers, timeout=120).text
    # Download cropped images and renumber them image_001.jpg ... (Refine does the same)
    imgdir = out / "images"
    imgdir.mkdir(parents=True, exist_ok=True)
    k = 0

    def fetch(m):
        nonlocal k
        url = m.group(2)
        host = urllib.parse.urlparse(url).hostname or ""
        if not url.startswith("https://") or not (host == "mathpix.com" or host.endswith(".mathpix.com")):
            warnings.append(f"image link left as is (not a Mathpix image): {url}")
            return m.group(0)
        k += 1
        name = f"image_{k:03d}.jpg"
        try:
            data = requests.get(url, timeout=60).content
            (imgdir / name).write_bytes(data)
            return f"![{m.group(1)}](images/{name})"
        except Exception as e:  # keep the remote link if the download fails
            warnings.append(f"image download failed: {url} ({e})")
            return m.group(0)

    md = re.sub(r"!\[([^\]]*)\]\((https?://[^)]+)\)", fetch, md)
    return md


# ----------------------------------------------------------------------------------------------
# PyMuPDF (local)
# ----------------------------------------------------------------------------------------------
def _layout_text(pdf: Path, pno: int, page) -> str:
    """Fixed-width text of one page, keeping table columns aligned."""
    exe = shutil.which("pdftotext")
    if exe:
        r = subprocess.run([exe, "-layout", "-enc", "UTF-8", "-eol", "unix", "-f", str(pno), "-l", str(pno), str(Path(pdf).resolve()), "-"],
                           capture_output=True)
        if r.returncode == 0:
            return r.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    # fallback: place spans by x position
    d = page.get_text("dict")
    rows = []
    for b in d["blocks"]:
        for line in b.get("lines", []):
            y = round(line["bbox"][1] / 3)
            for s in line["spans"]:
                rows.append((y, s["bbox"][0], s["text"]))
    rows.sort()
    out, cur_y, buf = [], None, ""
    for y, x, t in rows:
        if y != cur_y:
            if buf:
                out.append(buf.rstrip())
            buf, cur_y = "", y
        col = int(x / 4.5)
        buf = buf.ljust(col) + t if len(buf) < col else buf + " " + t
    if buf:
        out.append(buf.rstrip())
    return "\n".join(out)


def _clean_join(lines: list[str]) -> str:
    text = ""
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if text.endswith("-") and ln[:1].islower():
            text = text[:-1] + ln  # de-hyphenate across line breaks
        else:
            text = (text + " " + ln) if text else ln
    for a, b in (("ﬁ", "fi"), ("ﬂ", "fl"), ("ﬀ", "ff"), ("ﬃ", "ffi"), ("ﬄ", "ffl"), ("ﬀ", "ff")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text)


def convert_pymupdf(pdf: Path, out: Path, dpi: int, render_pages: bool, warnings: list) -> str:
    import pymupdf

    doc = pymupdf.open(pdf)
    imgdir, pagedir = out / "images", out / "pages"
    imgdir.mkdir(parents=True, exist_ok=True)
    if render_pages:
        pagedir.mkdir(parents=True, exist_ok=True)

    # body font size = most common span size
    sizes = []
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    if s["text"].strip():
                        sizes.append(round(s["size"], 1))
    body = statistics.mode(sizes) if sizes else 10.0

    parts = []
    for pno, page in enumerate(doc, start=1):
        if render_pages:
            page.get_pixmap(dpi=dpi).save(pagedir / f"page_{pno:03d}.png")
        raw = page.get_text()
        parts.append(f"\n<!-- page {pno} -->\n")
        is_table_page = bool(TAB_CAPTION.search(raw))
        is_fig_page = bool(FIG_CAPTION.search(raw))
        if is_fig_page:
            name = f"page_{pno:03d}.png"
            page.get_pixmap(dpi=max(dpi, 130)).save(imgdir / name)
        if is_table_page:
            # caption + notes as prose, the grid as fixed-width text
            lay = _layout_text(pdf, pno, page).rstrip()
            lay = re.sub(r"\n\s*\d+\s*$", "", lay)  # page number
            parts.append("```text\n" + lay + "\n```\n")
            if is_fig_page:
                parts.append(f"![page {pno}](images/page_{pno:03d}.png)\n")
            continue
        blocks = page.get_text("dict")["blocks"]
        fig_inserted = False
        prev_para = False  # last part written for this page is a body paragraph
        for b in blocks:
            if b.get("type") == 1:  # image block
                continue
            lines = [" ".join(s["text"] for s in line["spans"]) for line in b.get("lines", [])]
            text = _clean_join(lines)
            if not text:
                continue
            if re.fullmatch(r"\d{1,3}", text):  # page number
                continue
            spans = [s for line in b.get("lines", []) for s in line["spans"] if s["text"].strip()]
            size = max((s["size"] for s in spans), default=body)
            bold = all("Bold" in s.get("font", "") or (s.get("flags", 0) & 16) for s in spans) if spans else False
            if is_fig_page and not fig_inserted and FIG_CAPTION.match(text):
                parts.append(f"![page {pno}](images/page_{pno:03d}.png)\n")
                fig_inserted = True
                prev_para = False
            if size >= body + 1.5 and len(text) < 140:
                level = "#" if size >= body + 4 else "##" if size >= body + 2.5 else "###"
                parts.append(f"{level} {text}\n")
                prev_para = False
            elif bold and len(text) < 100 and re.match(r"^[A-Z0-9][\w .:\-–,()']+$", text):
                parts.append(f"### {text}\n")
                prev_para = False
            else:
                last = parts[-1].rstrip() if prev_para else ""
                # PyMuPDF splits some paragraphs into several blocks: rejoin a block that
                # continues a sentence (no terminal punctuation before it, or starts lowercase)
                if prev_para and (not re.search(r"[.!?:]['\")\]]*$", last) or text[:1].islower()):
                    if last.endswith("-") and text[:1].islower():
                        parts[-1] = last[:-1] + text + "\n"
                    else:
                        parts[-1] = last + " " + text + "\n"
                else:
                    parts.append(text + "\n")
                prev_para = True
        if is_fig_page and not fig_inserted:
            parts.append(f"![page {pno}](images/page_{pno:03d}.png)\n")
    md = "\n".join(parts)
    md = re.sub(r"\n{3,}", "\n\n", md)
    warnings.append("pymupdf engine: math is Unicode text; check pages/ renders for equations")
    return md


# ----------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("rundir")
    ap.add_argument("--engine", default="auto", choices=["auto", "mathpix", "pymupdf"])
    ap.add_argument("--dpi", type=int, default=100)
    ap.add_argument("--no-pages", action="store_true", help="skip page renders")
    a = ap.parse_args()

    src, out = Path(a.input), Path(a.rundir)
    out.mkdir(parents=True, exist_ok=True)
    warnings = []
    engine = a.engine
    if src.suffix.lower() in (".md", ".markdown", ".txt"):
        md, engine, pages = src.read_text(encoding="utf-8"), "copy", None
    elif src.suffix.lower() == ".pdf":
        if engine == "auto":
            engine = "mathpix" if os.environ.get("MATHPIX_APP_ID") and os.environ.get("MATHPIX_APP_KEY") else "pymupdf"
        if engine == "mathpix":
            md = convert_mathpix(src, out, warnings)
            if not a.no_pages:  # page renders still help the vision checks
                import pymupdf
                (out / "pages").mkdir(exist_ok=True)
                for pno, page in enumerate(pymupdf.open(src), start=1):
                    page.get_pixmap(dpi=a.dpi).save(out / "pages" / f"page_{pno:03d}.png")
        else:
            md = convert_pymupdf(src, out, a.dpi, not a.no_pages, warnings)
        import pymupdf
        pages = len(pymupdf.open(src))
    else:
        sys.exit(f"Unsupported input type: {src.suffix} (convert .docx/.tex to PDF first)")

    (out / "paper.md").write_text(md, encoding="utf-8", newline="\n")
    info = {"input": str(src), "engine": engine, "pages": pages,
            "words": len(re.findall(r"\w+", md)), "lines": md.count("\n") + 1, "warnings": warnings}
    (out / "convert.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
