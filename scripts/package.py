"""Bundle only reviewed, tracked deliverables. No git history, datasets or environment files."""
import hashlib
import subprocess
import zipfile
from pathlib import Path
from shutil import copy2
from verify import BASE, verify

OUT = BASE/"submission"
OUT.mkdir(exist_ok=True)


def archive(dest, files):
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=7) as z:
        for name,path in sorted(files.items()):
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 15_000_000:
                raise ValueError(f"Unexpected artifact: {path}")
            z.write(path, name)
    with zipfile.ZipFile(dest) as z:
        if z.testzip() is not None:
            raise ValueError(f"Corrupt file in {dest}")
        print(dest.name,len(z.namelist()),"entries,",dest.stat().st_size,"bytes")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    verify()
    files = subprocess.check_output(["git","ls-files","-z"],cwd=BASE).decode().split("\0")
    project = {}
    for name in filter(None, files):
        p = Path(name)
        if (p.parts[0] in ("work","submission",".venv","models",".git") or
                (p.parts[0]=="data" and name!="data/README.md") or
                p.suffix.lower() in (".pem",".key",".zip",".log",".parquet",".env") or
                (p.suffix == ".csv" and not name.startswith("results/tables/"))):
            raise ValueError(f"Inspect unsafe package path {name}")
        project[name] = BASE/p
    assert "README.md" in project and "src/train.py" in project
    archive(OUT/"project.zip",project)
    paper = {name[6:]:p for name,p in project.items() if name.startswith("paper/") and name!="paper/main.pdf"}
    assert {"main.tex","authors.tex","references.bib"} <= paper.keys()
    archive(OUT/"overleaf.zip",paper)
    flat = {"paper.pdf":"paper/main.pdf","slides.pptx":"presentation/CSCI461.pptx",
            "slides.pdf":"presentation/CSCI461.pdf","viva.pdf":"presentation/viva.pdf",
            "checklist.pdf":"docs/checklist.pdf","README.md":"README.md",
            "amazon_sentiment_analysis.ipynb":"notebooks/amazon_sentiment_analysis.ipynb",
            "results.csv":"results/tables/performance.csv",
            **{f"phase{i}.pdf":f"docs/phase{i}/phase{i}.pdf" for i in range(1,4)},
            **{f"{s}.pdf":f"docs/diagrams/{s}.pdf" for s in ["architecture","lifecycle","gantt"]}}
    html = BASE/"work/amazon_sentiment_analysis.html"
    if html.exists():
        flat[html.name] = str(html)
    for filename,source in flat.items():
        copy2(BASE/source,OUT/filename)
    items = {k:OUT/k for k in [*flat,"project.zip","overleaf.zip"]}
    checks = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {k}\n" for k,p in sorted(items.items()))
    (OUT/"SHA256SUMS").write_text(checks)
    archive(OUT/"CSCI461-submission.zip",{**items,"SHA256SUMS":OUT/"SHA256SUMS"})


if __name__ == "__main__":
    main()
