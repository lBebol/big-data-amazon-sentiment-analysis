"""Render the standalone course reports and discussion notes with local Chromium."""
from pathlib import Path
import markdown
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
CSS = """
@page { size:A4; margin:19mm 18mm 19mm;
 @bottom-left { content:"CSCI461    /    FALL 2026"; color:#526877; font:9pt Arial; }
 @bottom-right { content:counter(page); color:#526877; font:9pt Arial; } }
body { font:11pt/1.48 "Liberation Sans",sans-serif; color:#23394b; margin:0; }
h1 { border-top:5pt solid #007d73; padding-top:15pt; font-size:23pt; line-height:1.16; color:#153653; }
h2 { font-size:15pt; color:#006d65; margin:16pt 0 6pt; }
h3 { font-size:12pt; color:#153653; }
h1,h2,h3 { break-after:avoid; }
h2:has(+ table) { break-after:avoid; }
img { display:block; width:96%; margin:6pt auto; break-inside:avoid; }
p,li { orphans:3; widows:3; margin:5pt 0 8pt 0; }
table:first-of-type { break-inside:avoid; }
table { width:100%; border-collapse:collapse; font-size:9.5pt; margin:10pt 0; }
th { text-align:left; color:white; background:#153653; }
td, th { padding:5pt 6pt; vertical-align:top; border-bottom:1px solid #d6e3e6; }
tr { break-inside:avoid; }
tr:nth-child(even) { background:#eef6f7; }
pre { background:#eef6f7; padding:10pt; white-space:pre-wrap; break-inside:avoid; }
code { font-size:9pt; overflow-wrap:anywhere; }
a { color:#006b67; }
* { print-color-adjust:exact; -webkit-print-color-adjust:exact; }
"""


def render(path):
    path = path.resolve()
    content = markdown.markdown(path.read_text(), extensions=["tables","fenced_code","sane_lists"])
    with tempfile.TemporaryDirectory(dir=BASE/"work") as tmp:
        page = Path(tmp)/"report.html"
        page.write_text(f'<!doctype html><meta charset="utf-8"><base href="{path.parent.as_uri()}/">'
                        f'<title>{path.stem}</title><style>{CSS}</style>{content}')
        result = subprocess.run(["chromium","--headless","--disable-gpu","--disable-background-networking",
                                 "--no-pdf-header-footer",f"--user-data-dir={tmp}/browser",
                                 f"--print-to-pdf={path.with_suffix('.pdf')}",page.as_uri()],
                                capture_output=True, timeout=60)
        if result.returncode or not path.with_suffix(".pdf").exists():
            raise ValueError(result.stderr.decode()[-1200:])
        print(path.stem, "rendered")


if __name__ == "__main__":
    (BASE/"work").mkdir(exist_ok=True)
    for f in sys.argv[1:] or ["docs/phase1/phase1.md","docs/phase2/phase2.md","docs/phase3/phase3.md",
                             "presentation/viva.md","docs/checklist.md"]:
        render(BASE/f)
