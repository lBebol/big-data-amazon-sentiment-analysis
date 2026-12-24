"""Editable figure sources. All Gantt blocks represent proposed time allocations."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parents[1]/"docs/diagrams"
OUT.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, GOLD, LIGHT = "#153653", "#007D73", "#AC481E", "#E6F4F2"
plt.rcParams.update({"font.size":11, "pdf.fonttype":42, "text.color":NAVY})


def export(fig, name):
    for ext in ["pdf", "png"]:
        fig.savefig(OUT/f"{name}.{ext}", dpi=300, bbox_inches="tight", pad_inches=.1)
    plt.close(fig)


def canvas():
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set(xlim=(0, 12), ylim=(0, 6))
    ax.axis("off")
    return fig, ax


def box(ax, x, y, title, detail, color=NAVY):
    ax.add_patch(FancyBboxPatch((x-1.72, y-.71), 3.44, 1.42, boxstyle="round,pad=0.04,rounding_size=0.12",
                                fc=color, ec="none"))
    ax.text(x, y+.22, title, ha="center", va="center", weight="bold", color="white", fontsize=11)
    ax.text(x, y-.28, detail, ha="center", va="center", color="white", fontsize=9.5)


def arrow(ax, start, end, both=False):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="<->" if both else "->", color=NAVY, lw=1.7))


fig, ax = canvas()
box(ax,2,4.9,"Host • Linux","Docker Compose\nPython + curl")
box(ax,6,4.9,"Spark driver","Jupyter or CLI\nPySpark 3.5.0",TEAL)
box(ax,10,4.9,"Standalone master","Resource allocation\n10 task slots")
box(ax,2,1.15,"HDFS • 3.2.1","1 NameNode + 1 DataNode\nRaw / Parquet / models",GOLD)
box(ax,6,1.15,"Executor A","Worker container 1\n5 cores • 5 GiB",TEAL)
box(ax,10,1.15,"Executor B","Worker container 2\n5 cores • 5 GiB",TEAL)
arrow(ax,(3.76,4.9),(4.24,4.9))
arrow(ax,(7.76,4.9),(8.24,4.9),True)
arrow(ax,(2,4.15),(2,1.9))
ax.text(2.15,3.25,"CSV upload",fontsize=10)
arrow(ax,(6,4.15),(6,1.9),True)
arrow(ax,(7.4,4.15),(9.4,1.9),True)
ax.text(6.14,3.65,"Tasks",fontsize=10)
arrow(ax,(10.8,4.15),(10.8,1.9),True)
ax.text(10.92,3.1,"Slots",fontsize=10)
arrow(ax,(4.25,1.15),(3.75,1.15),True)
ax.plot([10,10,2],[.4,.08,.08],lw=1.5,color=NAVY)
arrow(ax,(2,.05),(2,.48),True)
ax.text(4,2.5,"HDFS I/O",fontsize=10,ha="center")
export(fig,"architecture")

fig, ax = canvas()
for x,y,t,b,c in [
    (2,4.7,"1   Acquire","Kaggle • verify SHA-256\nKeep both source splits",NAVY),
    (6,4.7,"2   Store and profile","HDFS CSV • labels\nNulls, lengths, counts",NAVY),
    (10,4.7,"3   Clean","Normalize • deduplicate\nRemove test overlaps",NAVY),
    (10,1.3,"4   Encode","Parquet • tokens • TF\nFit IDF on train only",TEAL),
    (6,1.3,"5   Learn and score","Majority • NB • LR\nTest only at final size",TEAL),
    (2,1.3,"6   Share evidence","Metrics • plots • demo\nKeep raw text private",GOLD)]:
    box(ax,x,y,t,b,c)
for a,b in [((3.76,4.7),(4.24,4.7)),((7.76,4.7),(8.24,4.7)),((10,3.95),(10,2.05)),
            ((8.24,1.3),(7.76,1.3)),((4.24,1.3),(3.76,1.3))]:
    arrow(ax,a,b)
ax.text(4.1,3,"Training learns parameters. Test data measures generalization.",
        ha="center",va="center",size=10,weight="bold")
export(fig,"lifecycle")

fig, ax = plt.subplots(figsize=(10,4.5))
tasks = [("Scope, rights & access",0,2),("HDFS & smoke run",1,3),("Profile & clean",3,4),
         ("Train & measure",6,5),("Reports & diagrams",4,10),("Paper & notebook",11,6),
         ("Independent rerun & viva",17,3),("Check archive & hand in",20,2)]
for i,(task,start,width) in enumerate(tasks):
    ax.barh(i,width,left=start,height=.58,color=[NAVY,TEAL,TEAL,TEAL,NAVY,NAVY,GOLD,GOLD][i])
ax.set(yticks=range(len(tasks)),yticklabels=[t[0] for t in tasks],xticks=range(0,25,2),xlim=(0,24),
       xlabel="Hour in Cairo on 25 December 2026 • proposed allocation",title="Proposed recovery schedule  /  planning estimate")
ax.invert_yaxis()
ax.axvline(23+50/60,color=GOLD,ls="--")
ax.grid(axis="x",alpha=.2)
ax.set_axisbelow(True)
for spine in ax.spines.values():
    spine.set_visible(False)
fig.tight_layout()
export(fig,"gantt")
