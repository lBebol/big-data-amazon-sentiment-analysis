"""Rebuild publication graphics and CSVs only from measured aggregates."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import StrMethodFormatter

BASE = Path(__file__).resolve().parents[1] / "results"
INK, TEAL, ORANGE, GREY = "#153653", "#007D73", "#BC5322", "#637787"
COLORS = [GREY, TEAL, INK]
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#B2C4D1", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "axes.axisbelow": True, "pdf.fonttype": 42})


def save(fig, name):
    dest = BASE/"figures"
    dest.mkdir(exist_ok=True)
    fig.tight_layout(pad=1.2)
    for ext in ["pdf", "png"]:
        fig.savefig(dest/f"{name}.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def table(name, records):
    (BASE/"tables").mkdir(exist_ok=True)
    with (BASE/"tables"/f"{name}.csv").open("w", newline="") as file:
        fields = list(dict.fromkeys(key for row in records for key in row))
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    d = json.loads((BASE/"metrics/full.json").read_text())
    q = d["quality"]
    names = ["Majority", "Naive Bayes", "Logistic regression"]
    models = [d["models"][k] for k in ("majority", "nb", "lr")]
    table("performance", [dict(model=n, **{k: m[k] for k in
          ("n", "accuracy", "precision", "recall", "f1", "train_s", "predict_s", "rows_s")},
          TN=m["matrix"][0][0], FP=m["matrix"][0][1], FN=m["matrix"][1][0], TP=m["matrix"][1][1])
          for n, m in zip(names, models)])
    table("scaling", d["scale"])
    table("quality", [dict(split=s, **{k:v for k,v in r.items() if isinstance(v, (float,int))})
                      for s,r in q.items()])
    table("words", d["words"])
    fig, axes = plt.subplots(1, 2, figsize=(8, 3))
    for ax, (split, r) in zip(axes, q.items()):
        bars = ax.bar(["Negative", "Positive"], [r["negative"], r["positive"]], color=[ORANGE, TEAL], width=.6)
        ax.bar_label(bars, labels=[f"{v.get_height():,}" for v in bars], padding=3)
        ax.set(title=split.title()+" • raw reviews", ylim=(0, r["raw"]*.64), yticks=[])
        ax.spines["left"].set_visible(False)
    save(fig, "classes")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    for ax, fields, labels, title in [
            (axes[0], ["missing_title", "missing_body", "missing_label", "invalid_label"],
             ["Blank title", "Blank body", "Blank label", "Invalid label"], "Input checks"),
            (axes[1], ["empty_after_cleaning", "extra_copies", "conflicting_bodies", "excluded_overlap"],
             ["Empty body¹", "Extra copies", "Conflicts", "Overlap"], "Exclusions by step")]:
        ax.axis("off")
        ax.set_title(title)
        rows = [[label, *[f"{r[k]:,}" for r in q.values()]] for label,k in zip(labels, fields)]
        tbl = ax.table(cellText=rows, colLabels=["Check", "Train", "Test"], colWidths=[.45,.28,.27],
                       bbox=[0,.12,1,.88], cellLoc="right")
        for (i,j), cell in tbl.get_celld().items():
            cell.set_edgecolor("white")
            cell.set_facecolor(INK if i==0 else ("#E6F4F2" if i%2 else "#F2F6FA"))
            if i==0:
                cell.get_text().set_color("white")
    fig.text(.52,.05,"¹ After normalization, among valid labels.", fontsize=9)
    save(fig, "quality")
    fig, ax = plt.subplots(figsize=(7.3,3.3))
    for (split,r),color in zip(q.items(),[TEAL,ORANGE]):
        xs, ys = zip(*r["histogram"])
        ax.plot(np.array(xs)+25, 100*np.array(ys)/r["raw"], "o-", ms=4, color=color, label=split.title())
    ax.set(xlabel="Body length in characters (50-character bin midpoints)", ylabel="Share of split (%)", ylim=(0,None))
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=.2)
    save(fig,"length")
    fig, axes = plt.subplots(1,2,figsize=(8,4))
    for i,ax in enumerate(axes):
        rows = [w for w in d["words"] if w["label"]==i][::-1]
        ax.barh([r["word"] for r in rows], [r["count"] for r in rows], color=[ORANGE,TEAL][i])
        ax.set(title=["Negative", "Positive"][i], xlabel="Token occurrences")
        ax.set_xlim(0, max(w["count"] for w in d["words"])*1.06)
        ax.set_xticks([0,50000,100000,150000])
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    save(fig,"words")
    fig, axes = plt.subplots(1,2,figsize=(9,3.6),gridspec_kw={"width_ratios":[1,1.65]})
    bars = axes[0].bar(["Base","NB","LR"],[100*m["accuracy"] for m in models],color=COLORS,width=.6)
    axes[0].bar_label(bars,fmt="%.2f",padding=2,fontsize=9)
    axes[0].set(ylabel="Score (%)",title="Accuracy",ylim=(0,104))
    for i,(model,color,n) in enumerate(zip(models,COLORS,names)):
        axes[1].bar(np.arange(3)+(i-1)*.24, [100*model[k] for k in ["precision","recall","f1"]],
                    width=.23,color=color,label=n)
    axes[1].set(xticks=[0,1,2],xticklabels=["Precision","Recall","F1"],title="Macro averages",ylim=(0,104))
    axes[1].legend(frameon=False,loc="lower center",bbox_to_anchor=(.5,-.31),ncol=3,fontsize=8)
    save(fig,"scores")
    fig, axes = plt.subplots(1,3,figsize=(9,3.2))
    vmax=max(max(max(r) for r in m["matrix"]) for m in models)
    for ax, m, n in zip(axes,models,names):
        ax.imshow(m["matrix"],cmap="Blues",vmin=0,vmax=vmax)
        ax.set(xticks=[0,1],yticks=[0,1],xticklabels=["Neg","Pos"],yticklabels=["Neg","Pos"],
               xlabel="Predicted",title=n)
        for i,row in enumerate(m["matrix"]):
            for j,val in enumerate(row):
                ax.text(j,i,f"{val:,}",ha="center",va="center",color="white" if val>vmax*.55 else INK)
    axes[0].set_ylabel("Actual")
    save(fig,"confusion")
    fig, axes = plt.subplots(1,2,figsize=(9,3.6))
    for ax,key,title in zip(axes,["train_s","predict_s"],["Fit / majority count","Score and aggregate"]):
        bars=ax.bar(["Base","NB","LR"],[m[key] for m in models],color=COLORS,width=.6)
        ax.bar_label(bars,fmt="%.3f",padding=2)
        ax.set(ylabel="Seconds",title=title,ylim=(0,max(m[key] for m in models)*1.22))
    save(fig,"timing")
    fig, ax=plt.subplots(figsize=(7.5,3.5))
    x=[r["n"]/1e6 for r in d["scale"]]
    for k,n,c in zip(["features_s","nb_s","lr_s"],["TF–IDF preparation","Naive Bayes","Logistic regression"],[ORANGE,TEAL,INK]):
        ax.plot(x,[r[k] for r in d["scale"]],"o-",label=n,color=c,lw=2)
    ax.set(xlabel="Training reviews (millions)",ylabel="Seconds",ylim=(0,None),xticks=x,
           xticklabels=[f"{v:.3f}" for v in x])
    ax.grid(axis="y",alpha=.2)
    ax.legend(frameon=False,fontsize=9)
    save(fig,"scaling")


if __name__ == "__main__":
    main()
