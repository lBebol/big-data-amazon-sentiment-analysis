"""Separate smoke and full runs. Persist aggregate evidence after each expensive stage."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from pyspark.sql import functions as F
from pyspark.ml import PipelineModel
from pyspark.ml.classification import LogisticRegression, NaiveBayes
from cluster import ROOT, evidence, session
from evaluate import evaluate
from predict import predict, EXAMPLES
from preprocess import prepare, feature_pipeline, fraction, top_words, BUCKETS, SEED

METRICS = Path(__file__).resolve().parents[1] / "results" / "metrics"


def save(report):
    METRICS.mkdir(parents=True, exist_ok=True)
    dest = METRICS / (report["mode"] + ".json")
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    tmp.replace(dest)


def classifiers():
    return {"nb": NaiveBayes(modelType="multinomial", smoothing=1.0),
            "lr": LogisticRegression(maxIter=15, regParam=0.05, elasticNetParam=0.0,
                                     tol=1e-6, standardization=True)}


def vectorize(pipeline, df):
    vectors = pipeline.transform(df).select("label", "features").cache()
    vectors.count()
    return vectors


def experiment(train, test, pct, root, report):
    subset = fraction(train, pct) if pct < 100 else train
    subset = subset.select("label", "text").cache()
    start = perf_counter()
    counts = {int(r.label): r["count"] for r in subset.groupBy("label").count().collect()}
    majority = int(counts[1] > counts[0])
    baseline_s = perf_counter() - start
    row = dict(percent=pct, n=sum(counts.values()), negative=counts[0], positive=counts[1])
    print("Size", row, flush=True)
    start = perf_counter()
    pipeline = feature_pipeline().fit(subset)
    vectors = vectorize(pipeline, subset)
    row["features_s"] = perf_counter() - start
    subset.unpersist(blocking=True)
    trained = {}
    for name, estimator in classifiers().items():
        start = perf_counter()
        trained[name] = estimator.fit(vectors)
        row[name+"_s"] = perf_counter() - start
        print(name, row[name+"_s"], flush=True)
    row["iterations"] = trained["lr"].summary.totalIterations
    vectors.unpersist(blocking=True)
    report["scale"].append(row)
    save(report)
    if pct < 100:
        return
    start = perf_counter()
    heldout = vectorize(pipeline, test)
    report["test_features_s"] = perf_counter() - start
    results = {"majority": dict(train_s=baseline_s, majority=majority,
                                 **evaluate(heldout, lambda d: d.withColumn("prediction", F.lit(majority))))}
    for name, model in trained.items():
        results[name] = dict(train_s=row[name+"_s"], **evaluate(heldout, model.transform))
        print(name, results[name], flush=True)
        PipelineModel(pipeline.stages + [model]).write().overwrite().save(f"{root}/models/{name}")
    heldout.unpersist()
    report["models"] = results
    save(report)


def run(spark, mode):
    t = perf_counter()
    root = f"{ROOT}/{mode}"
    report = dict(mode=mode, started_utc=datetime.now(timezone.utc).isoformat(), python=sys.version.split()[0],
                  root=root, seed=SEED, buckets=BUCKETS, scale=[], quality={})
    train = prepare(spark, root, "train", report["quality"])
    save(report)
    test = prepare(spark, root, "test", report["quality"], train.select("key"))
    report["prepare_s"] = perf_counter()-t
    report["partitions"] = [df.rdd.getNumPartitions() for df in [train, test]]
    save(report)
    if train.join(test, "key").count():
        raise ValueError("Train/test leakage")
    report["remaining_overlap"] = 0
    sample = fraction(train, 5) if mode == "full" else train
    report["word_sample_n"] = sample.count()
    report["words"] = top_words(sample)
    save(report)
    for pct in ([10, 40, 100] if mode == "full" else [100]):
        experiment(train, test, pct, root, report)
    report["demo"] = predict(spark, EXAMPLES, mode)
    report["cluster"] = evidence(spark)
    report["wall_s"] = perf_counter()-t
    save(report)
    print("Complete", mode, report["wall_s"], report["cluster"], flush=True)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["smoke", "full"])
    args = p.parse_args()
    s = session("Amazon sentiment " + args.mode)
    try:
        run(s, args.mode)
    finally:
        s.stop()
