"""Build an editable, 16:9 discussion deck from the full experiment."""
import json
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE

base = Path(__file__).resolve().parents[1]
d = json.loads((base/"results/metrics/full.json").read_text())
m = d["models"]
q = d["quality"]
p = Presentation()
p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)
navy, teal, pale, white, grey = "143451", "00796F", "EAF5F4", "FFFFFF", "496375"


def rgb(s):
    return RGBColor.from_string(s)


def bar(x,y,w,h,color):
    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *map(Inches,(x,y,w,h)))
    r.fill.solid()
    r.fill.fore_color.rgb = rgb(color)
    r.line.fill.background()


def text(x,y,w,h,value,size,colour=navy,bold=False):
    frame = slide.shapes.add_textbox(*map(Inches,(x,y,w,h))).text_frame
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.word_wrap = True
    frame.margin_top = frame.margin_bottom = frame.margin_left = frame.margin_right = 0
    frame.text = value
    for par in frame.paragraphs:
        par.font.name = "Liberation Sans"
        par.font.size = Pt(size)
        par.font.bold = bold
        par.font.color.rgb = rgb(colour)
        par.space_after = Pt(6)


def new(section,title):
    global slide
    slide = p.slides.add_slide(p.slide_layouts[6])
    bar(0,0,13.333,.09,teal)
    text(.63,.36,11,.3,"CSCI461     /     "+section.upper(),13,teal,True)
    text(.63,.82,12.3,.8,title,29,navy,True)
    text(12.08,6.97,.8,.32,f"{len(p.slides):02d}",13,grey,True)


def image(path,x=.58,y=1.67,w=8.0,h=4.64):
    file = base / (path+".png")
    iw,ih=Image.open(file).size
    scale=min(w/iw,h/ih)
    a,b=iw*scale,ih*scale
    slide.shapes.add_picture(str(file), *map(Inches,(x+(w-a)/2,y+(h-b)/2,a,b)))


def notes(items):
    bar(8.9,1.76,3.8,4.82,pale)
    for i,(head,body) in enumerate(items):
        y=2.01+i*1.52
        text(9.12,y,3.4,.42,head,17,teal,True)
        text(9.12,y+.42,3.35,1.03,body,15)


def footer(s):
    text(.65,6.94,11.3,.36,s,12,grey)


slide=p.slides.add_slide(p.slide_layouts[6])
bar(0,0,13.333,7.5,navy)
text(.7,.44,12,.4,"NILE UNIVERSITY     /     FACULTY OF COMPUTER SCIENCE",15,"8AE5D0",True)
text(.7,.95,12,.4,"CSCI461   •   Introduction to Big Data   /   Fall 2026",15,white)
text(.7,1.56,12.2,2.7,"Scalable Sentiment Analysis of\nAmazon Product Reviews Using\nHadoop and Apache Spark",38,white,True)
bar(.7,4.27,11.9,.03,"54D6BE")
team = [('Abdelrahman Zaky', '231000102'), ('Steven Wilson', '231001331'), ('Mohamed Abdellatif', '231000119'), ('Zeyad Ahmed', '231000010'), ('Abdulsalam Emad', '222000008'), ('Kareem Gamal', '241000245')]
for i,(name,student_id) in enumerate(team):
    x,y=.72+6.05*(i//3),4.56+.51*(i%3)
    text(x,y,3.58,.43,name,17,white,True)
    text(x+3.65,y,2.05,.43,student_id,16,"8AE5D0")
text(.72,6.63,6.4,.5,"Professor: Dr. Ebrahim Zaghloul AbdAlbaky",15,white)
text(6.77,6.63,5.9,.5,"Teaching assistant: Sama Ayman Zaky",15,white)

new("Question and data","What does the benchmark measure?")
image("results/figures/classes")
notes([("4 million reviews","3.6 million training rows and 400,000 test rows."),
       ("Rating as a label","1–2 stars: negative. 4–5 stars: positive. No neutral class."),
       ("Working targets","80% accuracy, 0.80 macro F1 and zero shared body keys.")])
footer("Source: Zhang, Zhao & LeCun (2015); Kaggle DOI 10.34740/KAGGLE/DSV/5339021.")

new("Architecture","Two Spark workers share one physical host")
image("docs/diagrams/architecture")
notes([("Shared storage","HDFS keeps the source CSVs, Parquet files and fitted models."),
       ("10 task slots","Both executors completed work. Each requested 5 GiB."),
       ("One DataNode","Replication is one. This setup has a single point of failure.")])
footer("Ryzen AI 7 350  /  30 GiB RAM  /  Spark 3.5.0  /  Hadoop 3.2.1")

new("Data quality","The first overlap check stopped the run")
image("results/figures/quality")
notes([("907 keys remained","The first attempted filter failed the independent check."),
       ("1,063 matches","We saved candidates first, counted matches and filtered test rows."),
       ("Zero remaining","A fresh join verified the saved splits before fitting.")])
footer(f"Retained: {q['train']['kept']:,} training reviews and {q['test']['kept']:,} test reviews.")

new("Method","From review text to comparable predictions")
image("docs/diagrams/lifecycle")
notes([("Preserve negation","Keep words like “not” when removing common terms."),
       ("Sparse vectors","65,536 buckets. Fit IDF on training documents only."),
       ("Three decisions","Positive majority, smoothed Naive Bayes and L2 Logistic Regression.")])
footer("The same nonnegative TF–IDF features feed both learned models.")

new("Held-out results","Logistic Regression had the strongest scores")
image("results/figures/scores")
notes([(f"{m[k]['accuracy']:.2%} accuracy",f"{n}\nMacro F1: {m[k]['f1']:.4f}") for k,n in
       [("majority","Majority rule"),("nb","Multinomial Naive Bayes"),("lr","Logistic Regression")]])
footer("Each class has equal weight in macro F1. All three methods scored the same test records.")

new("Errors","What would a complaint queue miss?")
image("results/figures/confusion")
notes([("21,006 missed","Negative reviews that LR predicted as positive."),
       ("18,570 extra checks","Positive reviews that LR would send to the complaint queue."),
       ("Human review","Measure the local cost of both error types before use.")])
footer("The executed notebook reloaded both pipelines and reproduced every confusion count.")

new("Scalability","Feature preparation cost more than fitting")
image("results/figures/scaling")
notes([("40.43 seconds","Prepare and cache features at the largest training size."),
       ("5.74 vs 1.29 seconds","Fit LR versus NB on those cached feature vectors."),
       ("One pass per size","Warm-up and caching affect the comparison. No multi-host claim.")])
footer("Fixed resources; nested 10%, 40% and 100% hash selections. Seed: 461.")

new("Demonstration","Mixed feedback exposes a limitation")
bar(.65,1.85,12,1.75,pale)
text(.95,2.21,11.5,1.1,"“"+d["demo"][2]["review"]+"”",27,navy,True)
text(.75,4.04,11.8,.7,f"LR prediction: positive     /     score: {d['demo'][2]['positive_score']:.3f}",24,teal,True)
text(.75,4.95,11.6,1.5,"The battery complaint still deserves attention. Unigrams lose word order, and the benchmark excludes neutral reviews. Validate on recent local feedback before a pilot.",21)
footer("Live demo: notebook section 17 or src/predict.py. This example was written for the demonstration.")

new("Conclusion","What another team can reuse")
for i,(head,body) in enumerate([
    ("01   Reproduce","Verify CSV checksums and HDFS connectivity, then run the smoke test and full experiment."),
    ("02   Adapt","Use the shared preprocessing and prediction interface. Check label meaning, language and rights first."),
    ("03   Validate","Measure complaint recall on local data. Repeat timings with more hosts before drawing scaling conclusions.")]):
    x=.65+i*4.12
    bar(x,2,3.81,3.8,pale)
    text(x+.22,2.35,3.4,.65,head,21,teal,True)
    text(x+.22,3.18,3.35,2.45,body,18)
footer("Course repository • MIT code • dataset terms separate • no external deployment claimed")
p.save(base/"presentation/CSCI461.pptx")
