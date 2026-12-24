"""Offline integrity checks for the recorded benchmark and executed notebook."""
import csv
import json
import math
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE/"src"))
from evaluate import metrics
from download_data import EXPECTED


def verify():
    evidence = BASE/"results"
    manifest = json.loads((evidence/"metrics/source.json").read_text())
    assert {k:v["sha256"] for k,v in manifest.items()} == EXPECTED
    for mode, sizes in (("smoke", [10000,2000]), ("full", [3600000,400000])):
        d = json.loads((evidence/"metrics"/f"{mode}.json").read_text())
        q = d["quality"]
        assert d["mode"] == mode and d["remaining_overlap"] == 0
        assert len([e for e in d["cluster"]["executors"] if e["completed"] > 0]) == 2
        for split,n in zip(["train","test"],sizes):
            r = q[split]
            assert r["raw"] == n == r["positive"] + r["negative"] + r["invalid_label"]
            assert r["kept"] == r["kept_negative"] + r["kept_positive"]
            assert r["kept"] == n - sum(r[k] for k in ("invalid_label","empty_after_cleaning",
                                      "extra_copies","conflicting_bodies","excluded_overlap"))
            assert r["excluded_overlap"] == r.get("matched_before_filter",0)
        assert d["scale"][-1]["n"] == q["train"]["kept"]
        assert [s["percent"] for s in d["scale"]] == ([10,40,100] if mode=="full" else [100])
        for name in ["majority","nb","lr"]:
            model = d["models"][name]
            recalc = metrics(model["matrix"])
            assert recalc["n"] == model["n"] == q["test"]["kept"]
            for k in ["accuracy","precision","recall","f1"]:
                assert math.isclose(recalc[k],model[k])
            assert [sum(r) for r in model["matrix"]] == [q["test"]["kept_negative"],q["test"]["kept_positive"]]
        print(mode, "counts and confusion-derived metrics verified")
    with (evidence/"tables/performance.csv").open() as f:
        rows = list(csv.DictReader(f))
        assert len(rows)==3
        for row, name in zip(rows,["majority","nb","lr"]):
            for k in ["accuracy","precision","recall","f1","train_s","predict_s"]:
                assert math.isclose(float(row[k]),d["models"][name][k])
    notebook = json.loads((BASE/"notebooks/amazon_sentiment_analysis.ipynb").read_text())
    code = [c for c in notebook["cells"] if c["cell_type"]=="code"]
    assert all(c["execution_count"] and c["outputs"] for c in code)
    assert not any(o["output_type"]=="error" for c in code for o in c["outputs"])
    text = "".join("".join(o.get("text",[])) for c in code for o in c["outputs"])
    assert "All three confusion matrices reproduced." in text
    assert all(str(m["matrix"]) in text for m in d["models"].values())
    print(len(code), "executed notebook cells; all matrices match")
    tex = (BASE/"paper/main.tex").read_text()
    bib = (BASE/"paper/references.bib").read_text()
    citations = {k for group in re.findall(r"\\cite\{([^}]+)\}",tex) for k in group.split(",")}
    assert citations == set(re.findall(r"@\w+\{([^,]+),",bib))
    abstract = tex.split(r"\begin{abstract}")[1].split(r"\end{abstract}")[0]
    assert 150 <= len(abstract.split()) <= 250
    for name in re.findall(r"\\plotfig\{[^}]+\}\{([^}]+)\}",tex):
        assert (BASE/f"paper/figures/{name}.pdf").exists()
    print(len(citations), "bibliography entries matched;", len(abstract.split()), "abstract words")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python without -O to enable validation")
    verify()
