"""Predict a small list of original custom reviews using a saved Spark pipeline."""
import argparse
from pyspark.ml import PipelineModel
from pyspark.ml.functions import vector_to_array
from pyspark.sql import functions as F
from cluster import ROOT, session
from preprocess import normalize

EXAMPLES = ["Excellent quality and easy to use. I love this product!",
            "Stopped working after one day. Terrible waste of money.",
            "The price was great but the battery did not last."]


def predict(spark, texts, mode="full", model="lr"):
    pipeline = PipelineModel.load(f"{ROOT}/{mode}/models/{model}")
    inputs = spark.createDataFrame(list(enumerate(texts)), ["id", "review"])
    cleaned = inputs.withColumn("text", normalize(F.col("review")))
    output = (pipeline.transform(cleaned).orderBy("id")
              .select("review", "prediction", F.size("words").alias("terms"),
                      vector_to_array("probability")[1].alias("positive_score")))
    return [dict(review=r.review, sentiment=("positive" if r.prediction else "negative")
                 if r.terms else "no usable terms", positive_score=r.positive_score if r.terms else None)
            for r in output.collect()]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("reviews", nargs="*")
    p.add_argument("--mode", choices=["smoke", "full"], default="full")
    p.add_argument("--model", choices=["lr", "nb"], default="lr")
    args = p.parse_args()
    s = session("Review demo")
    try:
        for item in predict(s, args.reviews or EXAMPLES, args.mode, args.model):
            print(item)
    finally:
        s.stop()
