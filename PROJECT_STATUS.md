# CSCI461 project status

25 December 2026, Cairo. Phase deadlines in the rubric refer to the course calendar.
No phase submission or individual contribution is assumed.

- Verified Docker, Hadoop 3.2.1, one live DataNode and the course PDFs. Created a separate private repository.
- Decision: separate Spark 3.5.0 services on the existing Docker network; replication 1 for project files only. Keep earlier notebooks and HDFS paths untouched.
- Verified Kaggle CSV bytes against the pinned mirror, Jupyter on localhost:8891, Spark 3.5.0 and an HDFS round trip of 200,000 synthetic **connectivity** records in a separate path. Both executors completed tasks on one computer.
- Corrected the HDFS existence check and uploaded the smoke inputs. Next: evaluate the smoke run, train, document, package and audit.
- Pending group details, course AI policy confirmation, group review, Overleaf import and submission.
