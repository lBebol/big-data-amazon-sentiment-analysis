# Input contract and rights

The [course-listed Kaggle release](https://www.kaggle.com/datasets/yacharki/amazon-reviews-for-sa-binary-negative-positive-csv) (version 5 at inspection) supplies a 699,808,902-byte ZIP. Run `python3 src/download_data.py` at the repository root with Python 3.11+ and curl. No credentials were required during this run. The downloader also accepts matching files already present here.

| CSV | Bytes | Expected records |
|---|---:|---:|
| train.csv | 1,569,840,766 | 3,600,000 |
| test.csv | 174,340,375 | 400,000 |

Header: `class_index,review_title,review_text`. Class 1 is negative (ratings 1–2), class 2 positive (4–5). Three-star reviews were excluded by the benchmark authors. Internal quotes are doubled and line breaks are represented with escape sequences. The downloader checks SHA-256 against the [mirror revision](https://huggingface.co/datasets/yassiracharki/Amazon_Reviews_Binary_for_Sentiment_Analysis/tree/e959cd04706ff2e6bfe6cce0244d3390f70be4d2). See `results/metrics/source.json` for the measured sizes, digests and retrieval source. The original split is immutable.

Kaggle metadata lists ODC Public Domain Dedication and Licence (PDDL); the mirror advertises Apache 2.0. Matching file checksums establish data identity, not ownership of user-written text. Check the applicable terms for your use, cite Zhang et al. and the distributor, and obtain the files directly. This repository does not redistribute the reviews. Do not publish raw quotes, names, credentials or trained artifacts with unknown rights. Use only approved non-sensitive input in this teaching cluster.
