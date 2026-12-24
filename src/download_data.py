"""Fetch the public Kaggle archive; validate both CSVs against the matching HF revision."""
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
URL = "https://www.kaggle.com/api/v1/datasets/download/yacharki/amazon-reviews-for-sa-binary-negative-positive-csv"
REV = "e959cd04706ff2e6bfe6cce0244d3390f70be4d2"
MIRROR = f"https://huggingface.co/datasets/yassiracharki/Amazon_Reviews_Binary_for_Sentiment_Analysis/resolve/{REV}"
EXPECTED = {
    "train": "4d278ac6749a1dc3a2d4210196aae1f37aa23ef2e037ffd56f4394ab8bc5c62c",
    "test": "3bca6d5552399022d47593f1c30920fa2d1413db008777f54d43da3e965a26d4",
}


def fetch(url, path):
    subprocess.run(["curl", "-fLsS", "--retry", "4", "--connect-timeout", "20",
                    "--speed-time", "90", "--speed-limit", "1000", "-o", str(path), url], check=True)


def main():
    DATA.mkdir(exist_ok=True)
    archive = DATA / "amazon.zip"
    if not archive.exists() and any(not (DATA / f"{s}.csv").exists() for s in EXPECTED):
        try:
            fetch(URL, archive)
        except subprocess.CalledProcessError:
            print("Kaggle inaccessible; trying pinned mirror")
    records = {}
    for split, digest in EXPECTED.items():
        name = f"{split}.csv"
        dest = DATA / name
        tmp = dest.with_suffix(".part")
        source = "existing local file"
        if not dest.exists():
            if zipfile.is_zipfile(archive):
                import shutil
                with zipfile.ZipFile(archive) as z, z.open("amazon_review_sa_binary_csv/" + name) as src, tmp.open("wb") as out:
                    shutil.copyfileobj(src, out, 1024 * 1024)
                source = URL
            else:
                source = f"{MIRROR}/{name}"
                fetch(source, tmp)
        path = dest if dest.exists() else tmp
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected bytes in {path}; check dataset version before proceeding")
        if path != dest:
            tmp.replace(dest)
        records[split] = dict(bytes=dest.stat().st_size, sha256=digest, source=source)
        print(split, records[split], flush=True)
    (DATA / "manifest.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
