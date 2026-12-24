"""Build the notebook source. Execute separately with nbconvert inside reviews-driver."""
from pathlib import Path
import nbformat as nb
from textwrap import dedent

doc = nb.v4.new_notebook(metadata={"kernelspec": {"name":"python3","display_name":"Python 3","language":"python"}})


def md(text):
    doc.cells.append(nb.v4.new_markdown_cell(dedent(text).strip()))


def code(text):
    doc.cells.append(nb.v4.new_code_cell(dedent(text).strip()))


md("""
# Scalable Sentiment Analysis of Amazon Product Reviews Using Hadoop and Apache Spark
**Nile University · Faculty of Computer Science**<br>
CSCI461 — Introduction to Big Data · Fall 2026<br>
**Professor:** Dr. Ebrahim Zaghloul AbdAlbaky &nbsp; · &nbsp; **Teaching assistant:** Sama Ayman Zaky

| Student | ID | Student | ID |
|---|---|---|---|
| Abdelrahman Zaky | 231000102 | Zeyad Ahmed | 231000010 |
| Steven Wilson | 231001331 | Abdulsalam Emad | 222000008 |
| Mohamed Abdellatif | 231000119 | Kareem Gamal | 241000245 |

## 1. Introduction
How can a small retailer find negative feedback in a large review archive? This notebook follows a review from HDFS to a predicted label. It reads the project outputs and independently scores the held-out records using the saved pipelines.

## 2. Problem and objectives
Predict negative (0) or positive (1) sentiment from the title and body. The project targets 80% accuracy, 0.80 macro F1, zero matching normalized bodies across retained splits and three training sizes on a fixed cluster. These are project targets, not guarantees.

## 3. Environment configuration
Use `bash scripts/run.sh smoke` then `bash scripts/run.sh full` in the repository before this demonstration. Open the notebook inside `reviews-driver`. The original benchmark is described by Zhang, Zhao and LeCun (2015); source links and licensing cautions are in `data/README.md`.
""")
code("""
import json, sys
from pathlib import Path
from PIL import Image
from IPython.display import display
import pandas as pd
import pyspark
from pyspark.sql import functions as F
from pyspark.ml import PipelineModel
from cluster import ROOT, session, evidence
from preprocess import read_raw, quality, normalize, candidates, feature_pipeline
from train import run, classifiers
from evaluate import evaluate
from predict import predict, EXAMPLES
base = Path('/project')
root = ROOT + '/full'
def chart(name):
    image = Image.open(base / 'results/figures' / (name + '.png'))
    image.thumbnail((940, 520))
    display(image)
print('Python', sys.version.split()[0], 'Spark', pyspark.__version__)
""")
md("""
## 4. Spark initialization
Two workers share one host. The Spark master allocates the executors, while the driver schedules tasks. The Spark UI evidence at the end shows which executors actually completed work.
""")
code("""
spark = session("CSCI461 review demonstration")
print(spark.sparkContext.master, spark.sparkContext.defaultParallelism)
""")
md("""
## 5. HDFS connectivity and ingestion
The host downloader verifies checksums and `src/ingest_data.py full` streams the two files into separate HDFS paths. Read them with explicit CSV escape rules. Set `RETRAIN=True` only to repeat the entire experiment and replace this project's derived artifacts. Regenerate figures after retraining.
""")
code("""
raw = {s: read_raw(spark, root, s) for s in ('train','test')}
for name, frame in raw.items():
    print(name, frame.inputFiles(), frame.rdd.getNumPartitions(), 'input partitions')
RETRAIN = False
report = run(spark, 'full') if RETRAIN else json.loads((base/'results/metrics/full.json').read_text())
if RETRAIN:
    from figures import main
    main()
q = report['quality']
""")
md("""
## 6. Dataset description
Scores 1–2 map to source class 1 and scores 4–5 to class 2. The benchmark excludes three-star reviews. Reading all columns as strings lets us check malformed class labels before conversion.
""")
code("""
raw['train'].printSchema()
for split, df in raw.items():
    profile = quality(df)
    assert profile['raw'] == q[split]['raw']
    print(split, profile)
""")
md("""
## 7. Exploratory analysis
Compare class prevalence and review lengths. We count words on a deterministic 5% hash subset of the cleaned training data. Frequent words describe topics as well as opinions, so occurrence alone is weak evidence of sentiment.
""")
code("""
print('Training records in vocabulary chart:', report['word_sample_n'])
for key in ['classes','length','words']:
    chart(key)
""")
md("""
## 8. Data quality
The upper length fence is Q3 + 1.5 × IQR. We retain long reviews because length alone gives no evidence that a review is invalid. Extra copies count repeated normalized bodies beyond the first; conflicting groups are then dropped.
""")
code("""
chart('quality')
display(pd.read_csv(base/'results/tables/quality.csv').set_index('split').T)
""")
md("""
## 9. Cleaning and leakage control
Strip URLs, tags and punctuation, normalize case, expand contracted negation, and keep digits. A blank title is allowed. Each split is grouped by the normalized body fingerprint. Within a consistent group we choose the lexicographically first combined text. The test side excludes matches to cleaned training keys. No test label controls a training decision.
""")
code("""
example = spark.createDataFrame([('2', None, '<b>Great</b> value!'), ('1','Bad', "It isn’t useful."),
                                 ('1', 'Bad', 'It ISN’T useful!')], raw['train'].columns)
candidates(example).select('text','label','copies').show(truncate=False)
train, test = [spark.read.parquet(root+'/clean/'+s) for s in ('train','test')]
assert train.join(test,'key').limit(1).count() == 0
print('Verified no remaining exact body overlap.')
""")
md("""
## 10. Feature engineering
HashingTF maps token counts into 65,536 dimensions. Each IDF model was fitted on its own training subset. A rare bucket in fewer than two training documents receives zero weight. The resulting sparse TF–IDF features are nonnegative. Only the example below uses manually written text.
""")
code("""
lr_pipe = PipelineModel.load(root + '/models/lr')
stages = lr_pipe.stages
print([type(s).__name__ for s in stages], stages[2].getNumFeatures())
sample = example.select(normalize(F.col('review_text')).alias('text'))
for r in PipelineModel(stages[:-1]).transform(sample).select('words','features').collect():
    print(r.words, r.features.numNonzeros(), 'nonzero weights')
""")
md("""
## 11. Majority baseline
Select the larger training class (tie → negative). A constant prediction can look acceptable on skewed data, so we also report macro F1 and class-specific errors.
""")
code("""
counts = {int(r.label): r['count'] for r in train.groupBy('label').count().collect()}
majority = int(counts[1] > counts[0])
live = {'majority': evaluate(test, lambda df: df.withColumn('prediction', F.lit(majority)))}
print(counts, 'majority:', majority, live['majority']['matrix'])
""")
md("""
## 12. Logistic Regression
The linear classifier learns a signed weight for each bucket. L2 regularization limits the influence of individual weights. This verification includes text processing, whereas the original experiment timed scoring on cached vectors.
""")
code("""
lr = stages[-1]
print('maxIter', lr.getMaxIter(), 'regularization', lr.getRegParam(), 'iterations used', report['scale'][-1]['iterations'])
live['lr'] = evaluate(test, lr_pipe.transform)
print(live['lr']['matrix'])
""")
md("""
## 13. Multinomial Naive Bayes
The model combines class priors with term evidence under a conditional independence assumption. Smoothing reduces sensitivity to unseen terms. TF–IDF supplies fractional weights in place of literal token counts.
""")
code("""
nb_pipe = PipelineModel.load(root + '/models/nb')
nb_model = nb_pipe.stages[-1]
print(nb_model.getModelType(), nb_model.getSmoothing())
live['nb'] = evaluate(test, nb_pipe.transform)
print(live['nb']['matrix'])
""")
md("""
## 14. Evaluation
Rows are true labels, columns predicted labels; negative comes first. Precision, recall and F1 are calculated separately for each class then averaged equally. Undefined ratios count as zero.
""")
code("""
for name, result in live.items():
    assert result['matrix'] == report['models'][name]['matrix']
    assert result['n'] == q['test']['kept']
print('All three confusion matrices reproduced.')
chart('confusion')
""")
md("""
## 15. Comparing performance
These times come from the original full run. The majority fit includes materializing training text and counting labels. MLlib fit times exclude shared feature preparation. Prediction includes aggregation and a Spark action. Timings vary with resource contention.
""")
code("""
display(pd.read_csv(base/'results/tables/performance.csv').round(4))
chart('scores')
chart('timing')
""")
md("""
## 16. Scalability
Run nested hash fractions of 10%, 40% and 100% with the same two workers. Each size learns its own IDF. This single pass measures sensitivity to input size. JVM warm-up and cache state can affect the smallest run.
""")
code("""
display(pd.DataFrame(report['scale']).round(3))
chart('scaling')
print(evidence(spark))
""")
md("""
## 17. Custom predictions
Change the list to try new text. The positive score is a model output, not a validated confidence guarantee. Mixed opinions are especially difficult for unordered word counts.
""")
code("""
display(pd.DataFrame(predict(spark, EXAMPLES)))
""")
md("""
## 18. Ethics and limitations
The labels reflect historical ratings, with no neutral class. English normalization omits many characters and can disadvantage other languages. Exact matching cannot rule out paraphrases. Never use a label to sanction a reviewer or employee. Protect raw text and review errors with a human before acting on a complaint.

## 19. Conclusion
Compare the strongest measured macro F1 with the baseline. We can describe the cost on this machine; additional hosts and repeated measurements would be needed to estimate horizontal speedup.
""")
code("""
best = max(live, key=lambda k: live[k]['f1'])
print(f"{best}: macro F1 {live[best]['f1']:.4f}, accuracy {live[best]['accuracy']:.2%}")
print(f"Baseline: {live['majority']['f1']:.4f} macro F1. Test reviews: {q['test']['kept']:,}.")
spark.stop()
""")
path = Path(__file__).resolve().parents[1]/"notebooks/amazon_sentiment_analysis.ipynb"
path.parent.mkdir(exist_ok=True)
nb.write(doc, path)
