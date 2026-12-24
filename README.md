# Scalable Sentiment Analysis of Amazon Product Reviews Using Hadoop and Apache Spark

**Nile University · Faculty of Computer Science**<br>
CSCI461 — Introduction to Big Data · Fall 2026

This repository tests how well two Spark MLlib models can flag negative Amazon reviews and measures the cost of training them at three data sizes. It includes a reusable pipeline, an [executed notebook](notebooks/amazon_sentiment_analysis.ipynb), [paper](paper/main.pdf), [three reports](docs/) and [rubric audit](docs/checklist.md). For a submission archive, extract `project.zip` first and use its root for all commands.

## Project team

**Professor:** Dr. Ebrahim Zaghloul AbdAlbaky<br>
**Teaching assistant:** Sama Ayman Zaky

| Student | Student ID |
|---|---|
| Abdelrahman Zaky | 231000102 |
| Steven Wilson | 231001331 |
| Mohamed Abdellatif | 231000119 |
| Zeyad Ahmed | 231000010 |
| Abdulsalam Emad | 222000008 |
| Kareem Gamal | 241000245 |

## Measured results

Spark read **4,000,000** records from HDFS. After cleaning, all **3,594,302** eligible training records were used. The test set contained **398,847** records. The pipeline removed 1,063 matching test bodies and verified zero remaining shared normalized body keys.

| Method | Accuracy | Macro precision | Macro recall | Macro F1 | Fit/count (s) | Score (s) |
|---|---:|---:|---:|---:|---:|---:|
| Majority (positive) | 50.06% | 0.2503 | 0.5000 | 0.3336 | 1.708 | 0.151 |
| Multinomial Naive Bayes | 82.72% | 0.8274 | 0.8273 | 0.8272 | 1.293 | 0.508 |
| Logistic Regression | 90.08% | 0.9008 | 0.9008 | 0.9008 | 5.737 | 0.252 |

![Measured confusion matrices](results/figures/confusion.png)

Negative is class 0. Rows show ground truth. The majority count includes reading training text into cache. Model fits used cached features; scoring includes confusion aggregation on cached vectors. Shared full training feature work took 40.43 s. The full experiment took 160.31 s excluding Spark startup, download and ingestion. All timings are single-run observations. See [full JSON](results/metrics/full.json), [CSV tables](results/tables/) and [Phase 3](docs/phase3/phase3.md).

## Reproduce

Use Linux x86-64 with Docker Engine and Compose, Bash, curl, Python 3.11+ and Git. Run as a user with Docker access and a checkout writable by the image's UID 1000. The tested host has 30 GiB RAM, 8 physical cores / 16 threads and ample disk. Reserve approximately 20 GiB disk plus Docker image space and use a similar memory budget. No host PySpark installation is needed. The pinned Jupyter image supplies Python 3.11.6, Spark 3.5.0 and notebook dependencies listed in `requirements.txt`.

Clone the repository:

```bash
git clone https://github.com/lBebol/big-data-amazon-sentiment-analysis.git
cd big-data-amazon-sentiment-analysis
```

### 1. Choose one HDFS environment

**Existing course stack (tested).** Start only the existing NameNode and DataNode if stopped. The project expects a NameNode container called `namenode`, HDFS at `hdfs://namenode:9000` and the Docker network `docker-hadoop-spark-jupyter_default`.

```bash
docker compose -f "$HOME/Downloads/docker-hadoop-spark-jupyter/docker-compose.yml" up -d namenode datanode
docker exec namenode hdfs dfsadmin -report
docker exec namenode hdfs dfsadmin -safemode get
```

**New machine without that stack.** The optional storage file uses separate named volumes and the same pinned Hadoop 3.2.1 images. Its Compose configuration was validated; the benchmark used the course stack. Keep both exports in the shell for subsequent commands.

```bash
docker compose -f compose.hdfs.yaml up -d
export HADOOP_NETWORK=reviews-storage_default
export NAMENODE_CONTAINER=reviews-namenode
docker exec reviews-namenode hdfs dfsadmin -report
docker exec reviews-namenode hdfs dfsadmin -safemode get
```

Wait for a live DataNode and safe mode OFF. Use a trusted local network. The lab uses simple HDFS permissions and one replica. The initial ingestion needs permission to create `/csci461-reviews`. It only changes ownership of newly provisioned project paths. Avoid running two copies against the same namespace.

### 2. Check the cluster and execute the smoke test

```bash
docker compose up -d --scale reviews-worker=2
docker compose ps
docker compose exec -T reviews-driver python src/cluster.py
docker compose exec -T reviews-driver python tests/test_pipeline.py
bash scripts/run.sh smoke
```

`cluster.py` writes and reads 200,000 range records under `connection-check` and reports executor task counts. Two five-core executors run in separate containers on the same physical host. The Spark master is `spark://reviews-master:7077`. The image avoids mixing the older course Spark 3.0.0 services with the Spark 3.5.0 notebook.

Smoke mode fetches the full public ZIP once (about 700 MB), checks the CSVs, and streams only the first 10,000 training and 2,000 test rows to the smoke namespace. Expect 9,997 and 1,998 retained records for this version. Read [data terms and schema](data/README.md) before reuse. No account credentials were needed for this run.

### 3. Run the benchmark

```bash
bash scripts/run.sh full
docker exec "${NAMENODE_CONTAINER:-namenode}" hdfs dfs -du -h /csci461-reviews/full
```

The wrapper runs `src/download_data.py`, `src/ingest_data.py full`, `src/train.py full` and `src/figures.py`. It reuses verified local inputs, checks HDFS input size on reuse, and overwrites project-derived outputs for the selected mode. Preserve previous runs before repeating. Avoid simultaneous notebook training and batch jobs. Full and smoke data, models and metrics have separate paths.

| Location | Contents |
|---|---|
| HDFS `/csci461-reviews/{mode}/raw` | Original split CSVs or smoke prefixes |
| HDFS `.../audit`, `.../clean` | Test candidates and cleaned Parquet files |
| HDFS `.../models/{lr,nb}` | Fitted text stages and classifier |
| `results/metrics/` | Checksums, exclusions, partitions, parameters, timing and predictions |
| `results/tables/`, `results/figures/` | Aggregate CSVs, 300 dpi PNGs and vector PDFs |
| `docs/`, `paper/`, `presentation/` | Phase reports, editable diagram generator in `scripts/`, paper sources, slides and viva |

### 4. Predict and verify

```bash
docker compose exec -T reviews-driver python src/predict.py \
  "Very easy to set up and excellent value." "Terrible product. Broke on day one."
docker compose exec -T reviews-driver python src/predict.py --model nb "I love this book"
docker compose exec -T reviews-driver python src/predict.py --mode smoke "It stopped working"
```

The full LR demo returned **positive (0.844)** and **negative (0.237)**, respectively; numbers are positive-class scores. Punctuation-only text returns `no usable terms`. The CLI is for small, non-sensitive examples. For batches, apply `normalize` and `PipelineModel.transform` directly to Spark DataFrames and write partitioned predictions instead of collecting them.

Open <http://127.0.0.1:8891/lab>. Get the current token locally with `docker compose exec reviews-driver jupyter server list`; keep it private. Use the token with port 8891 on the host. Open `notebooks/amazon_sentiment_analysis.ipynb` and run all cells. The default loads the saved full pipelines and verifies all test confusion counts. Set `RETRAIN=True` only to repeat expensive stages. For noninteractive verification:

```bash
docker compose exec -T reviews-driver jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=900 notebooks/amazon_sentiment_analysis.ipynb
python3 scripts/verify.py
```

`verify.py` also works offline with the checked-in evidence. It reconciles the row totals, matrices, scores, notebook outputs and paper citations. To pause just the project's Spark and Jupyter services, use `docker compose stop` from this directory. Keep all HDFS volumes.

## Method and adaptation

![Lifecycle diagram](docs/diagrams/lifecycle.png)

- `src/preprocess.py` checks labels and titles, normalizes text and groups repeated normalized bodies. A left anti join excludes candidates that match training. An independent join blocks training if overlap remains.
- `src/train.py` hashes training keys with seed 461 for nested 10%, 40% and 100% subsets. Each fits a fresh IDF on train only. The final evaluation compares the training majority, NB (smoothing 1) and LR (15-iteration cap, L2 strength 0.05). The 5% word-count sample is for EDA only.
- `src/evaluate.py` aggregates predictions before moving four counts to Python. Macro scores weight classes equally; undefined ratios use zero. `src/predict.py` applies the same normalization as training. See [scaling measurements](results/tables/scaling.csv).
- To adapt to another dataset, create a separate HDFS namespace, change the input checksums and adapter, map labels explicitly, and decide which fields identify duplicates. Preserve a meaningful holdout, preferably by time or customer when available. Revisit token rules for new languages. Validate changes within training and retrain before testing. Never reuse an IDF from an unrelated dataset.

## Practical limits and contribution

A small store could sample flagged reviews for human inspection. A researcher could test which duplicate or vocabulary rules change recall. These uses are proposals. LR missed 21,006 negatives here. Rating labels, old English reviews, excluded neutral scores, normalization, hash collisions and lost word order limit transfer. Measure false alarms and missed complaints on approved local examples. Avoid automated penalties and sharing raw text. The lab does not provide production-grade access controls or fault tolerance.

See [CONTRIBUTING.md](CONTRIBUTING.md) for branch, test and review practices. The [MIT license](LICENSE) applies to original code. Dataset terms are separate and differ between distributors. No raw review files, personal credentials, trained model directories or customer quotes are included in Git. An AI coding assistant supported implementation, execution and drafting; confirm permitted use, authors and contributions before submission.

## Troubleshooting and document builds

- **No workers:** inspect `docker compose logs reviews-master reviews-worker` and check network membership. Stop any other Spark session using these workers. Do not point this driver at a 3.0.0 master.
- **Input or overlap error:** stop and inspect the source release, HDFS path and `results/metrics` counts. Do not bypass the overlap guard. An interrupted Kaggle transfer falls back to the pinned mirror when possible.
- **Memory pressure:** close other jobs and reduce per-worker cores and executor cores together in `compose.yaml` and `src/cluster.py`. Record hardware changes and report actual training counts. The published experiment used the complete eligible split.
- **Document builds:** use `python3 scripts/diagrams.py` (Matplotlib), `python3 scripts/reports.py` (Python-Markdown and Chromium), and `python3 scripts/slides.py` (python-pptx and Pillow). Export the slides with LibreOffice. Run `docker compose exec -T reviews-driver python scripts/notebook.py` only to regenerate an unexecuted notebook; execute it again afterward. Refresh paper figures from `docs/diagrams` and `results/figures` and follow [paper/README.md](paper/README.md). Report prose and slide explanations describe the recorded run; review them after reruns.
- **Packaging:** in a Git checkout with reviewed files tracked, run `python3 scripts/package.py`. It writes separate Overleaf and project ZIPs plus a combined `submission/CSCI461-submission.zip`. The combined package includes a checklist and discussion materials. For a short demonstration see [viva notes](presentation/viva.md).
