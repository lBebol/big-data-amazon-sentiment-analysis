# Phase 3 • Implementation and evaluation

**Scalable Sentiment Analysis of Amazon Product Reviews Using Hadoop and Apache Spark**<br>
**Nile University · Faculty of Computer Science**<br>
CSCI461 — Introduction to Big Data · Fall 2026<br>
**Professor:** Dr. Ebrahim Zaghloul AbdAlbaky &nbsp; · &nbsp; **Teaching assistant:** Sama Ayman Zaky

| Student | ID | Student | ID |
|---|---|---|---|
| Abdelrahman Zaky | 231000102 | Zeyad Ahmed | 231000010 |
| Steven Wilson | 231001331 | Abdulsalam Emad | 222000008 |
| Mohamed Abdellatif | 231000119 | Kareem Gamal | 241000245 |

## 1. Experimental setup

We processed the full Amazon polarity benchmark and trained on all eligible training rows. Logistic Regression (LR) identified 178,159 of 199,165 negative test reviews. The 21,006 missed negatives show why the proposed review queue would still need human oversight.

| Component | Verified configuration |
|---|---|
| Host | AMD Ryzen AI 7 350, 8 cores / 16 threads, 30 GiB RAM, Linux |
| Runtime | Docker 29.10.2, Compose 5.8.1, Python 3.11.6, Spark 3.5.0 |
| Storage | Hadoop 3.2.1, one NameNode and one DataNode, project replication 1 |
| Compute | Standalone master, two worker containers, five cores and 5 GiB per executor, 4 GiB driver heap request |
| Full application | `app-20261224222808-0005`, 2,238 and 2,331 completed tasks at observation |

The earlier Spark 3.0.0 services remained separate. A compatible Jupyter image supplied all Spark roles. The project used the existing Docker network for HDFS access. We verified a 200,000-row synthetic storage round trip separately from the review experiments. The smoke run used 10,000 training and 2,000 test reviews from the source prefixes. It checked the program and was excluded from the final comparison.

## 2. Ingestion and data quality

The downloader retrieved Kaggle's public ZIP and checked each CSV against the SHA-256 digest of the same file on Hugging Face. `src/ingest_data.py` streamed the files into `hdfs://namenode:9000/csci461-reviews/full/raw`. A filesystem check reported zero missing or corrupt blocks in the project. Spark read `class_index`, `review_title` and `review_text` as strings, checking headers and respecting quoted commas and doubled quotes.

![Source class distribution](../../results/figures/classes.png)

Both original splits were balanced. Source labels 1 and 2 became 0 (negative) and 1 (positive). All labels were valid. No body was missing at ingestion. We treated 87 blank titles as empty strings because the body could still carry sentiment.

![Quality and exclusion audit](../../results/figures/quality.png)

### Cleaning and split integrity

We lowercased text, replaced HTML, URLs, literal escaped line breaks and punctuation with spaces, expanded contracted negation and kept English letters and digits. Normalization removed all usable body content from 13 training rows. This approach is cheap, but it discards emoji, accents and punctuation intensity.

Each normalized body produced a SHA-256 grouping key independent of title and label. Within a split we counted copies, discarded groups with conflicting labels, and retained a deterministic representative for consistent groups. The lexicographically first combined text breaks ties. In the following accounting, extra copies are counted first and each conflicting group then removes one remaining representative.

| Step | Train remaining | Test remaining |
|---|---:|---:|
| Parsed and valid labels | 3,600,000 | 400,000 |
| Nonempty normalized body | 3,599,987 | 400,000 |
| Distinct bodies | 3,594,343 | 399,911 |
| Consistent labels | 3,594,302 | 399,910 |
| Exclude training matches on test side | 3,594,302 | 398,847 |

An initial full attempt stopped before fitting because an independent join still found 907 shared keys. We separated candidate materialization from the filtering join. The corrected run found **1,063** matches among 399,910 eligible test bodies, excluded them, and checked both the row difference and the intersection of the saved splits. The latter was zero. The earlier failure's exact cause was not established. This check controls exact normalized copies; it cannot identify every paraphrase or review from the same customer.

```python
clean = spark.read.parquet(stage)
clean = clean.join(train_keys, "key", "left_anti")
# After writing and reading both cleaned splits:
if train.join(test, "key").count():
    raise ValueError("Train/test leakage")
```

### Length and vocabulary

The approximate training quartiles were 207, 356 and 566 characters. The corresponding test values were 207, 356 and 565. Maximum lengths were 1,010 and 1,009. Neither split exceeded its Q3 + 1.5 × IQR upper fence (1,104.5 and 1,102). We retained valid long reviews.

![Length distribution](../../results/figures/length.png)

The word chart uses 180,631 cleaned training reviews from a deterministic 5% hash selection. This subset was used only to count tokens. “Not” occurred 143,006 times in negative text and 70,077 times in positive text. “Book” ranked second in both classes, illustrating that frequent words can identify a product category.

![Training vocabulary illustration](../../results/figures/words.png)

## 3. Spark methodology

Spark used a 32 MiB file partition target, 48 shuffle partitions and adaptive execution. We persisted grouped candidates on disk for repeated quality checks and wrote separate Parquet outputs. Clean train and test reads used 48 and 12 partitions respectively. Built-in Spark SQL expressions run on executors. Only small aggregates, histograms, top tokens and demonstration outputs reach Python. Materializing cached vectors through `count()` lets the two estimators share feature work. We released cached data between sizes.

RegexTokenizer split on whitespace. StopWordsRemover kept “no”, “not”, “nor” and “never”. HashingTF mapped counts to 65,536 buckets. Hashing avoids collecting a vocabulary but different terms can collide. IDF used `minDocFreq=2` and was fitted only on the relevant training subset. A bucket occurring in at least two documents receives weight TF × log((N+1)/(df+1)); rarer buckets receive zero. These values are nonnegative, as required by Multinomial Naive Bayes.

```python
pipeline = feature_pipeline().fit(subset)
vectors = vectorize(pipeline, subset)
for name, estimator in classifiers().items():
    trained[name] = estimator.fit(vectors)
```

| Method | Parameters and purpose |
|---|---|
| Majority | Training counts: 1,798,498 positive versus 1,795,804 negative. Predict positive; break ties toward negative. |
| Multinomial NB | Smoothing 1.0. Fast class-conditional estimates, using fractional TF–IDF weights as a count approximation. |
| Logistic Regression | L2 strength 0.05, elastic net 0, standardization enabled, tolerance 0.000001, threshold 0.5. Linear discriminative comparison suited to sparse text. |

All LR runs reached the cap of 15 iterations. We did not establish convergence or optimize parameters on the test set. The shared feature stages and each final estimator were saved as a Spark PipelineModel. Normalization is a separate shared function used before the fitted pipeline.

## 4. Test performance

All methods scored the same 398,847 reviews. Accuracy is the correct fraction. Precision, recall and F1 use an unweighted mean of the two class-specific scores. F1 is calculated within each class before averaging. A zero denominator gives zero.

| Model | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Majority | 50.06% | 0.2503 | 0.5000 | 0.3336 |
| Multinomial NB | 82.72% | 0.8274 | 0.8273 | 0.8272 |
| Logistic Regression | 90.08% | 0.9008 | 0.9008 | 0.9008 |

![Accuracy and macro scores](../../results/figures/scores.png)

![Confusion matrices, actual rows and predicted columns](../../results/figures/confusion.png)

LR made 39,576 errors compared with 68,903 for NB. Its accuracy exceeded NB by 7.35 percentage points. Both learned methods passed the 80% accuracy and 0.80 macro F1 targets. The majority rule missed every negative review. LR identified 89.45% of actual negatives and incorrectly flagged 18,570 positive reviews. A pilot should measure both the missed complaints and the extra staff workload.

## 5. Timing and scalability

| Method | Fit or count (s) | Score and aggregate (s) | Cached rows/s |
|---|---:|---:|---:|
| Majority | 1.708 | 0.151 | 2,637,287 |
| NB | 1.293 | 0.508 | 785,426 |
| LR | 5.737 | 0.252 | 1,579,706 |

![Fit and scoring times](../../results/figures/timing.png)

The majority count also materialized the training text. Model fitting started from cached vectors. Prediction includes a Spark action to aggregate confusion counts but excludes the 3.45 seconds to prepare test vectors. These figures cannot be used as end-to-end request latencies.

| Training rows | Negative | Positive | Feature time (s) | NB fit (s) | LR fit (s) |
|---:|---:|---:|---:|---:|---:|
| 360,847 | 179,922 | 180,925 | 6.67 | 1.09 | 3.51 |
| 1,437,928 | 717,618 | 720,310 | 16.37 | 0.71 | 3.48 |
| 3,594,302 | 1,795,804 | 1,798,498 | 40.43 | 1.29 | 5.74 |

![Input-size scaling](../../results/figures/scaling.png)

Hashing each training key with seed 461 produced nested 10%, 40% and 100% selections. IDF was refitted at every size. The full application took 160.31 seconds after session startup, including the 55.98 seconds to prepare both cleaned splits, the vocabulary analysis, three training sizes, evaluation, saving and demonstration. Data download and HDFS upload are excluded.

Feature preparation grew by about 6.06 times for roughly ten times as many records. It took longer than either full model fit. NB fit time fell at the middle size, and LR times for the first two sizes were similar. Each point represents one run, so JVM warm-up, file cache and scheduling could influence the trend. Two executors on one computer establish parallel processing but provide no measure of speedup from adding physical hosts.

## 6. Reuse, impact and limitations

The project provides an MIT-licensed codebase, input checksums, tests, an executed notebook, machine-readable results, prediction instructions and contribution guidance. A researcher could change the duplicate definition and compare the resulting supports. A retailer could manually check a sample of predicted complaints before prioritizing a queue. No deployment or outside adoption is claimed.

The saved LR model assigned a positive score of 0.858 to “Excellent quality and easy to use. I love this product!” and 0.091 to “Stopped working after one day. Terrible waste of money.” It predicted positive (0.651) for “The price was great but the battery did not last.” The last example illustrates lost context in mixed reviews. Scores have not been calibrated.

Historical English reviews, omitted neutral ratings and the original class balance limit generalization. Some normalization choices may disadvantage writers who use other languages. A production workflow would require privacy safeguards, authenticated storage, recent labeled validation data and human review. The project shares aggregate evidence only. Primary references and DOI links appear in the accompanying IEEE-style paper; dataset terms are in `data/README.md`.

**Conclusion.** LR gave the best measured test performance. Its higher fitting cost was smaller than shared feature preparation time. The limitation most relevant to a complaint queue was the remaining 21,006 missed negative reviews. The next useful check is negative recall on recent, locally representative data.
