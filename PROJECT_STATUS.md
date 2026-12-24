# CSCI461 project status

25 December 2026, Cairo. Phase deadlines in the rubric refer to the course calendar.
No phase submission or individual contribution is assumed.

- Verified Docker, Hadoop 3.2.1, one live DataNode and the course PDFs. Created a separate private repository.
- Decision: separate Spark 3.5.0 services on the existing Docker network; replication 1 for project files only. Keep earlier notebooks and HDFS paths untouched.
- Verified Kaggle CSV bytes against the pinned mirror, Jupyter on localhost:8891, Spark 3.5.0 and an HDFS round trip of 200,000 synthetic **connectivity** records in a separate path. Both executors completed tasks on one computer.
- Corrected the HDFS existence check and scoped interactive input to uploads. Spark smoke run: 10,000 / 2,000 raw, 9,997 / 1,998 retained, LR accuracy 82.83%, NB 77.03%. Four regression tests passed. Full inputs verified in HDFS (replication 1). Next: full model evaluation, documentation, package and audit.
- Pending group details, course AI policy confirmation, group review, Overleaf import and submission.
