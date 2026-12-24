"""Spark-native cleaning. Labels never enter the text representation."""
from pyspark.sql import functions as F
from pyspark.ml.feature import RegexTokenizer, StopWordsRemover, HashingTF, IDF
from pyspark.ml import Pipeline
from pyspark import StorageLevel

SEED = 461
BUCKETS = 65536


def read_raw(spark, root, split):
    df = (spark.read.option("header", True).option("escape", '"').option("mode", "FAILFAST")
          .csv(f"{root}/raw/{split}.csv"))
    if df.columns != ["class_index", "review_title", "review_text"]:
        raise ValueError(f"Unexpected schema: {df.columns}")
    return df


def normalize(col):
    text = F.lower(F.coalesce(col, F.lit("")))
    text = F.regexp_replace(text, r"\\[rn]|<[^>]+>|https?://\S+|&[a-z]+;", " ")
    text = F.regexp_replace(text, r"n['’]t\b", " not")
    return F.trim(F.regexp_replace(text, "[^a-z0-9]+", " "))


def feature_pipeline():
    # Keep polarity reversals, e.g. "not good".
    stop = set(StopWordsRemover.loadDefaultStopWords("english")) - {"no", "not", "nor", "never"}
    return Pipeline(stages=[
        RegexTokenizer(inputCol="text", outputCol="tokens", pattern=r"\s+"),
        StopWordsRemover(inputCol="tokens", outputCol="words", stopWords=sorted(stop)),
        HashingTF(inputCol="words", outputCol="tf", numFeatures=BUCKETS),
        IDF(inputCol="tf", outputCol="features", minDocFreq=2),
    ])


def quality(df):
    def empty(col):
        return F.trim(F.coalesce(F.col(col), F.lit(""))) == ""

    def count_if(cond, name):
        return F.count(F.when(cond, 1)).alias(name)

    return df.agg(
        F.count("*").alias("raw"),
        count_if(empty("review_title"), "missing_title"),
        count_if(empty("review_text"), "missing_body"),
        count_if(empty("class_index"), "missing_label"),
        count_if(~F.coalesce(F.col("class_index").isin("1", "2"), F.lit(False)), "invalid_label"),
        count_if(F.col("class_index") == "1", "negative"),
        count_if(F.col("class_index") == "2", "positive"),
        F.expr("percentile_approx(length(review_text), array(0.25,0.5,0.75,0.95,0.99),10000)").alias("length_quantiles"),
        F.max(F.length("review_text")).alias("max_length"),
    ).first().asDict()


def candidates(df):
    # A body identifies a review even when the title changes.
    valid = (df.filter(F.col("class_index").isin("1", "2"))
             .select((F.col("class_index").cast("double") - 1).alias("label"),
                     normalize(F.col("review_title")).alias("title"),
                     normalize(F.col("review_text")).alias("body"))
             .filter(F.length("body") > 0)
             .select("label", F.sha2("body", 256).alias("key"),
                     F.trim(F.concat_ws(" ", "title", "body")).alias("text")))
    return (valid.groupBy("key").agg(F.min("label").alias("label"), F.max("label").alias("upper"),
                                    F.min("text").alias("text"), F.count("*").alias("copies")))


def prepare(spark, root, split, stats, train_keys=None):
    raw = read_raw(spark, root, split)
    info = quality(raw)
    stats[split] = info
    info["schema"] = raw.schema.simpleString()
    print(split, info, flush=True)
    q1, _, q3, _, _ = info["length_quantiles"]
    fence = q3 + 1.5 * (q3 - q1)
    info["upper_fence"] = fence
    bins = (raw.select(F.length("review_text").alias("n"))
            .groupBy((F.floor(F.col("n") / 50) * 50).alias("start"))
            .agg(F.count("*").alias("nrows"), F.sum((F.col("n") > fence).cast("int")).alias("long")))
    hist = bins.orderBy("start").collect()
    info["histogram"] = [[r.start, r.nrows] for r in hist if r.start is not None]
    info["long_reviews"] = sum(r.long or 0 for r in hist)
    grouped = candidates(raw).persist(StorageLevel.DISK_ONLY)
    info.update(grouped.agg(
        F.sum("copies").alias("valid_nonempty"), F.count("*").alias("distinct_bodies"),
        F.sum((F.col("label") != F.col("upper")).cast("long")).alias("conflicting_bodies")
    ).first().asDict())
    info["extra_copies"] = info["valid_nonempty"] - info["distinct_bodies"]
    info["empty_after_cleaning"] = info["raw"] - info["invalid_label"] - info["valid_nonempty"]
    clean = grouped.where("label = upper").select("key", "label", "text")
    if train_keys is not None:
        # Materialize the grouped split before the cross-split join. Independently
        # measure overlap so the saved row count can be reconciled below.
        stage = f"{root}/audit/test_candidates"
        clean.write.mode("overwrite").parquet(stage)
        clean = spark.read.parquet(stage)
        info["matched_before_filter"] = clean.join(train_keys, "key", "inner").count()
        clean = clean.join(train_keys, "key", "left_anti")
    dest = f"{root}/clean/{split}"
    clean.repartition(48 if split == "train" else 12).write.mode("overwrite").parquet(dest)
    grouped.unpersist()
    saved = spark.read.parquet(dest)
    counts = {int(r.label): r["count"] for r in saved.groupBy("label").count().collect()}
    info.update(kept=sum(counts.values()), kept_negative=counts[0], kept_positive=counts[1])
    info["excluded_overlap"] = info["distinct_bodies"] - info["conflicting_bodies"] - info["kept"]
    if info["excluded_overlap"] != info.get("matched_before_filter", 0):
        raise RuntimeError(f"Unreconciled overlap count: {info}")
    print(split, "retained", info["kept"], flush=True)
    return saved


def top_words(df):
    tokenizer, remover = feature_pipeline().getStages()[:2]
    tokens = remover.transform(tokenizer.transform(df))
    # Use a deterministic fraction for the vocabulary illustration only.
    words = tokens.select("label", F.explode("words").alias("word"))
    from pyspark.sql.window import Window
    order = Window.partitionBy("label").orderBy(F.desc("count"), "word")
    return [r.asDict() for r in words.groupBy("label", "word").count()
            .withColumn("rank", F.row_number().over(order)).filter("rank <= 12")
            .orderBy("label", "rank").collect()]


def fraction(df, percent):
    return df.where(F.pmod(F.xxhash64("key", F.lit(SEED)), F.lit(10000)) < percent * 100)
