# Phase 1 • Idea, objectives and dataset

**Scalable Sentiment Analysis of Amazon Product Reviews Using Hadoop and Apache Spark**<br>
**Nile University · Faculty of Computer Science**<br>
CSCI461 — Introduction to Big Data · Fall 2026<br>
**Professor:** Dr. Ebrahim Zaghloul AbdAlbaky &nbsp; · &nbsp; **Teaching assistant:** Sama Ayman Zaky

| Student | ID | Student | ID |
|---|---|---|---|
| Abdelrahman Zaky | 231000102 | Zeyad Ahmed | 231000010 |
| Steven Wilson | 231001331 | Abdulsalam Emad | 222000008 |
| Mohamed Abdellatif | 231000119 | Kareem Gamal | 241000245 |

## 1. Why review sentiment matters

Suppose an online shop receives thousands of comments after a product launch. Staff can read a few complaints, but that sample may overrepresent recent or unusually vocal customers. A first pass that flags likely negative comments could help staff plan a review queue. It would still take a person to decide what happened and how to respond.

This project asks how accurately a simple classifier can separate positive and negative review text, and how its computational cost changes as more reviews become available. Four million variable-length documents require repeated scans, token counting, grouping and iterative optimization. They fit on this machine's disk, but processing them as individual Python objects would add overhead. Partitioned storage and Spark let us distribute those operations and measure their cost.

## 2. Proposed solution and scope

Stream the supplied training and test CSVs to HDFS. Use Spark DataFrames to measure missing fields, detect repeated bodies and remove overlaps before evaluation. Compare a majority rule, Multinomial Naive Bayes and Logistic Regression on the same retained test set. Save the transformations with each model so a student can try new text with one command.

The project's contribution is a reproducible comparison that makes the cost of cleaning, duplicate handling and model fitting visible. Its scope is English binary sentiment, offline batches and a small prediction demonstration. It does not infer customer identity, explain the causes of dissatisfaction, classify neutral comments or measure business outcomes.

## 3. Measurable objectives

These are proposed assessment criteria for the 25 December 2026, 23:50 Cairo deadline. They were documented during the recovery effort and were not preregistered. Phase 3 reports the measurements separately.

| Objective | Target | Evidence |
|---|---|---|
| Account for each source record | Read all 4,000,000 expected rows and reconcile exclusions by split | Source checksums and quality table |
| Prevent exact body leakage | Zero shared normalized bodies after cleaning | Independent join of saved Parquet files |
| Classify useful signals | At least one learned model reaches 80% accuracy and 0.80 macro F1 and beats the majority rule | Held-out metrics and confusion matrices |
| Measure scaling | Complete three sizes on fixed hardware, including all eligible training records if feasible | Row counts and timed stages |
| Support reuse | Reload the saved model, score three examples and provide smoke instructions | Executed notebook and CLI |

## 4. Data selection and preparation

The course dataset list includes Y. Acharki's [Kaggle binary Amazon review dataset](https://www.kaggle.com/datasets/yacharki/amazon-reviews-for-sa-binary-negative-positive-csv). Zhang, Zhao and LeCun described the polarity benchmark in *Character-level Convolutional Networks for Text Classification* (NeurIPS, 2015). Its fixed split and large, balanced classes make comparisons straightforward. Balance also means a retailer should check performance at its own complaint rate.

| Source file | Documented reviews | Verified bytes |
|---|---:|---:|
| train.csv | 3,600,000 | 1,569,840,766 |
| test.csv | 400,000 | 174,340,375 |

The CSV header contains `class_index`, `review_title` and `review_text`. Ratings of one or two give class 1 (negative); four or five give class 2 (positive). Three-star reviews are absent. A rating serves as a proxy: a customer may praise the item while criticizing delivery.

Download was possible without credentials. Kaggle lists the ODC Public Domain Dedication and Licence, while the [Hugging Face mirror](https://huggingface.co/datasets/yassiracharki/Amazon_Reviews_Binary_for_Sentiment_Analysis) lists Apache 2.0. Both files match the mirror's published checksums. The project supplies a downloader and aggregate results; redistribution rights for individual reviews remain uncertain.

Preparation must respect quoted commas and doubled quotation marks, handle absent titles, inspect empty bodies and invalid labels, and separate duplicates from conflicting ratings. Keep valid long comments, preserve negation and fit inverse document frequencies only on training text. No source label or numeric rating column enters the feature vector.
