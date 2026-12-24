from pyspark.sql import SparkSession

ROOT = "hdfs://namenode:9000/csci461-reviews"


def session(name="Amazon sentiment"):
    spark = (SparkSession.builder.appName(name).master("spark://reviews-master:7077")
             .config("spark.driver.host", "reviews-driver")
             .config("spark.driver.bindAddress", "0.0.0.0")
             .config("spark.executor.memory", "5g")
             .config("spark.executor.cores", "5")
             .config("spark.cores.max", "10")
             .config("spark.hadoop.dfs.replication", "1")
             .config("spark.sql.shuffle.partitions", "48")
             .config("spark.sql.files.maxPartitionBytes", str(32 * 1024 * 1024))
             .config("spark.sql.adaptive.enabled", "true")
             .config("spark.ui.showConsoleProgress", "false")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def evidence(spark):
    import json
    import urllib.request
    sc = spark.sparkContext
    url = f"{sc.uiWebUrl}/api/v1/applications/{sc.applicationId}/executors"
    with urllib.request.urlopen(url, timeout=10) as response:
        workers = [dict(id=e["id"], cores=e["totalCores"], completed=e["completedTasks"])
                   for e in json.load(response) if e["id"] != "driver"]
    return dict(master=sc.master, version=spark.version, application=sc.applicationId, executors=workers)


if __name__ == "__main__":
    s = session("HDFS and executor check")
    s.range(200000, numPartitions=20).write.mode("overwrite").parquet(ROOT + "/connection-check")
    assert s.read.parquet(ROOT + "/connection-check").count() == 200000
    print(evidence(s))
    s.stop()
