# Phase 2 • Planning, architecture and data lifecycle

**Scalable Sentiment Analysis of Amazon Product Reviews Using Hadoop and Apache Spark**<br>
CSCI461 — Introduction to Big Data | Fall 2026 | [University and group details pending]

## 1. Proposed recovery plan

All three phases were pending at the start. The following allocations describe a compressed plan for 25 December in Cairo. Parallel tasks require group availability. Blocks are estimates, not timesheets. The intended hand-in by 22:00 leaves 110 minutes before the stated 23:50 deadline. Earlier calendar deadlines and any late-work rules must be checked with the instructor.

![Proposed Gantt chart](../diagrams/gantt.png)

**Decision points.** By hour 4, establish the input contract and complete an HDFS smoke run. By hour 7, reconcile split counts and investigate overlap. By hour 11, freeze the experiment outputs. By hour 17, cross-check the paper and notebook against the same metrics. By hour 20, reproduce predictions and check references. Reserve the final block for group approval, Overleaf compilation and submission.

## 2. People, resources and budget

| Proposed lead | Responsibility | Handoff |
|---|---|---|
| A • [name / ID] | Planning, sources, scope, ethics and paper editing | Source list, milestones and risk review |
| B • [name / ID] | Download validation, Docker, HDFS and Spark access | Verified files and executor evidence |
| C • [name / ID] | Cleaning, duplicate rules, EDA and diagrams | Audited Parquet splits and figures |
| D • [name / ID] | Models, timing, evaluation and reusable prediction | Metrics, saved pipelines and CLI |
| All, or extra members | Documentation, peer rerun, accessibility and discussion | Reviewed release and demonstration |

This is an editable proposal. Actual names and contributions must be confirmed by the group. Keep student IDs out of public materials.

The host has an AMD Ryzen AI 7 350 (8 cores, 16 threads), 30 GiB RAM and about 778 GiB free at inspection. Two workers each advertise five cores and 6 GiB. Each executor requests 5 GiB; the driver requests 4 GiB. This leaves capacity for Hadoop, Python, the operating system and JVM overhead. Plan for 20 GiB of temporary disk space or more. Existing equipment, open-source tools and a private GitHub repository give an estimated **0 EGP incremental software and cloud budget**. Electricity, connectivity and student time are unpriced. No paid hosting is planned.

## 3. System design

![Architecture of the single-host Spark and HDFS deployment](../diagrams/architecture.png)

Hadoop 3.2.1 provides an HDFS namespace for raw inputs, cleaned Parquet partitions, audit data and fitted pipelines. A single DataNode makes replication one appropriate for this lab; there is no independent copy on another machine. The input checksums and repeatable download allow recovery. Prior course directories remain separate.

Docker Compose pins one compatible Spark 3.5.0 image across the master, two workers and Jupyter driver. This avoids the existing 3.0.0 master and 3.5.0 Python environment mismatch. Spark standalone allocates executors; YARN is available but unused by the job. PySpark makes DataFrame queries accessible in Python, while built-in operations execute on Spark workers. MLlib keeps tokenization, feature extraction and classification in the same framework. Jupyter provides a readable verification path and the command line supports repeat runs.

More worker hosts could process independent partitions if connected to a correctly secured cluster. Additional DataNodes and replication would be necessary for storage resilience. Shared CPU, disk and networking currently limit independent scaling. Replacing the input adapter or stop-word list permits a different corpus after its labels, language and permissions are validated.

## 4. Data lifecycle and safeguards

![Data lifecycle from acquisition to aggregate evidence](../diagrams/lifecycle.png)

1. Acquire both CSVs directly from the approved source. Validate SHA-256 and preserve their original membership.
2. Store raw files in HDFS. Profile labels, missing fields, lengths and duplication in Spark. Restrict work to the project namespace.
3. Normalize text and resolve duplicates within each split. Remove overlaps on the test side. Verify the saved splits independently.
4. Tokenize, retain negations, remove common stop words and hash counts. Fit IDF on training data at each size and reuse it when scoring.
5. Time two MLlib classifiers and a majority rule. Keep per-class counts to expose missed complaints. Use the test split only for final-size evaluation within the main experiment.
6. Plot aggregated evidence. Save models privately for demonstration. At project close, agree on retention with the owner and review project-only artifacts for removal; preserve unrelated coursework.

Free text can include names or contact details. The local lab lacks production authentication and encryption guarantees. Keep it on a trusted network, use localhost for Jupyter, avoid sensitive inputs, and never share tokens or raw rows. A future deployment would require network isolation, authenticated HDFS access, encryption, retention limits, drift checks and human review. Excluding neutral reviews also limits the population represented.

## 5. Risk register

| Risk | Likelihood / impact | Trigger and response |
|---|---|---|
| Source unavailable or altered | Medium / high | Retry, use the pinned mirror, stop on checksum mismatch |
| Mismatched Spark binaries | High / high | Pin compatible containers; confirm two active executors |
| Duplicate leakage | Medium / high | Reconcile exclusions and block fitting on a nonempty intersection |
| Memory pressure or slow fit | Medium / high | Inspect cache and spill; if needed use a fixed balanced training subset and publish its size |
| Single-node loss | Low / high | Re-download verified input and regenerate derived data |
| Privacy or licensing problem | Medium / high | Keep raw data local, check source terms and inspect notebook outputs |
| Deadline or team availability | High / high | Protect the smoke run and essential reports; reserve review time before optional extensions |
| Writing or AI policy conflict | Medium / high | Disclose assistance, confirm permitted use, review and revise before submission |

## 6. Paper Part 1 • Introduction

Online stores collect more comments than a small team can read promptly. A classifier that flags negative reviews could support prioritization, provided staff understand its errors. This project examines whether a simple text representation is sufficient to outperform a majority decision on the Amazon polarity benchmark, and how the cost of training changes as the number of documents grows.

The benchmark provides 3.6 million training reviews and 400,000 test reviews. We use their titles and bodies while reserving the class index for supervision. HDFS stores the separate inputs, Spark checks data quality and creates sparse vectors, and MLlib fits Logistic Regression and Multinomial Naive Bayes. Our objectives are to account for discarded records, prevent shared normalized bodies across splits, measure macro F1 alongside accuracy and compare training costs at three input sizes. A reusable prediction interface connects this evaluation to a small review-triage demonstration.

The integrated paper includes the cited introduction, system diagram and full methodology. The schedule and role assignments above remain proposals.
