# Viva preparation • Amazon sentiment

CSCI461 | Fall 2026 | Discussion notes based on the recorded experiment

## A short opening

“We tested whether a small team could use review sentiment to prioritize complaints. Spark read four million reviews from HDFS. After quality checks we trained on about 3.59 million and evaluated on 398,847. Logistic Regression reached 90.08% accuracy, but missed 21,006 negative reviews. We would use the predictions to assist a reviewer and would validate them on recent local feedback first.”

## Data and architecture

**1. Does the data fit on one computer? Why use Spark?**<br>
Yes. The CSVs occupy about 1.74 GB in decimal units. The work includes repeated parsing, grouping, shuffling and iterative learning. The project demonstrates partitioning and shared feature computation. We did not benchmark against a single-process implementation.

**2. What does Hadoop actually do?**<br>
HDFS stores both raw files, audit candidates, Parquet splits and fitted pipelines. The NameNode manages metadata, and the DataNode stores blocks. Spark reads these files through HDFS URIs. Its standalone master manages resources; YARN was not used for this job.

**3. How do you know both workers ran tasks?**<br>
The Spark application REST endpoint recorded 2,238 and 2,331 completed tasks at observation. Both executors ran on the same machine, so the result does not demonstrate physical scale-out.

**4. What happens if the DataNode fails?**<br>
The project uses one replica. There is no alternative host for its blocks. Recreate the inputs from the verified download and regenerate the outputs. Production storage needs additional DataNodes and suitable replication.

**5. Why keep the original split?**<br>
It preserves benchmark membership and separates training from evaluation. We report a filtered test set because repeated bodies could inflate results. Direct comparisons with papers using the unfiltered benchmark require care.

**6. How was leakage prevented?**<br>
Within each split, group normalized bodies and exclude contradictory groups. Materialize test candidates, remove 1,063 shared bodies and verify a zero intersection after writing. Fit IDF exclusively on training records. An earlier check caught 907 residual overlaps before fitting; these were not additional exclusions in the final run.

**7. Why were so few records missing but thousands removed?**<br>
Blank titles can be retained. Most exclusions concern repeated bodies. On the training side, 13 normalized to empty, 5,644 were extra copies and 41 conflicting groups lost their final representative.

**8. Why not delete long reviews?**<br>
The largest training body was 1,010 characters, below the 1,104.5 upper fence. Even an unusually long review can contain useful details. Length alone is weak evidence of corruption.

## Modeling and interpretation

**9. Why use HashingTF instead of a learned vocabulary?**<br>
Hashing fixes memory dimensions and needs no global vocabulary fit. Different terms can collide, which also makes individual coefficients harder to interpret.

**10. What does IDF do?**<br>
It downweights buckets present in many training documents. With N documents, the weight is log((N+1)/(df+1)). A bucket in every document gets zero. We also zero buckets with document frequency below two.

**11. Can Multinomial Naive Bayes accept TF–IDF?**<br>
Spark accepts nonnegative input. TF and IDF are nonnegative here. The resulting fractional values approximate counts. Smoothing 1.0 avoids zero estimates for unseen terms; conditional independence is an imperfect assumption.

**12. Why did Logistic Regression do better?**<br>
It estimates weights jointly, which may help when terms are related. The experiment observed a 7.35 percentage point advantage. A separate controlled experiment would be needed to establish the cause.

**13. What does the majority result mean?**<br>
After cleaning, positives slightly outnumbered negatives in training. Predicting positive every time gave 50.06% accuracy and zero negative recall. A near-balanced benchmark makes this a useful basic check.

**14. Why is majority macro F1 about 0.334?**<br>
Its negative F1 is zero. Positive precision is about 0.501 and positive recall is one, giving positive F1 about 0.667. The average is about 0.334. We use zero for undefined ratios.

**15. Explain a cell in the LR matrix.**<br>
Rows are actual, columns predicted, negative first. The top-right 21,006 are actual negatives called positive. In a complaint queue, they would be missed. The bottom-left 18,570 positives would create unnecessary checks.

**16. Why can “not bad” be difficult?**<br>
We keep negation, but unigrams do not record which word it modifies. Bigrams could help. Choose settings using a validation split within training before evaluating a new design.

**17. Did you prove convergence?**<br>
No. LR reached its cap of 15 iterations at each size. More iterations might improve the objective, but this run used a fixed compute budget.

## Performance, reuse and integrity

**18. What took the most time?**<br>
Preparing the two clean splits took 55.98 seconds. At full size training features took 40.43 seconds, LR fitting 5.74 and NB fitting 1.29. These stages operate on different representations.

**19. Why was NB faster at the middle size?**<br>
Short measurements include scheduling overhead and JVM warm-up. One run per size cannot establish the cause. Repeat sizes in randomized order and report medians and variability.

**20. Can you promise 1.58 million predictions per second?**<br>
No. That LR figure divides the test count by the elapsed scoring action on cached vectors. Input processing, model loading, network requests and service overhead would change throughput.

**21. What can other people use?**<br>
The private repository provides a downloader, smoke mode, shared preprocessing, prediction code, tests, documentation and an executed notebook. Access needs owner approval. There is no claim of public adoption.

**22. What would you change for a real store?**<br>
Collect recent approved examples, include neutral or mixed feedback, validate complaint recall and error costs, restrict access to raw text, monitor drift and let staff review difficult cases.

**23. What assistance did the group receive?**<br>
Explain that an AI assistant helped implement, run and draft this project. Describe only the work you personally verified or completed. Confirm the course policy and agree an accurate contribution statement before hand-in.

## Suggested three-minute demonstration

1. Show `results/metrics/full.json`, the HDFS paths and the executor evidence.
2. Open notebook sections 8–10. Explain the duplicate accounting and retained negation.
3. Show sections 14–16. Interpret one confusion cell and describe the three sizes.
4. In a fresh kernel run the setup cells, then section 17 with an original review. If the notebook has already stopped Spark, rerun section 4 first.
5. Finish with one use case, one risk and one improvement.
