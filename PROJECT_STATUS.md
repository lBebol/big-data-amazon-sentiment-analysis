# CSCI461 project status

25 December 2026, Cairo. Phase deadlines in the rubric refer to the course calendar.
No phase submission or individual contribution is assumed.

- Verified Docker, Hadoop 3.2.1, one live DataNode and the course PDFs. Created a separate private repository.
- Decision: separate Spark 3.5.0 services on the existing Docker network; replication 1 for project files only. Keep earlier notebooks and HDFS paths untouched.
- Verified Kaggle CSV bytes against the pinned mirror, Jupyter on localhost:8891, Spark 3.5.0 and an HDFS round trip of 200,000 synthetic **connectivity** records in a separate path. Both executors completed tasks on one computer.
- Corrected the HDFS existence check and scoped interactive input to uploads. Initial Spark smoke run: 10,000 / 2,000 raw, 9,997 / 1,998 retained, LR accuracy 82.83%, NB 77.03%. Four regression tests passed. Full inputs verified in HDFS (replication 1).
- First full attempt stopped before fitting: 907 matches remained after the intended filter. Materialized test candidates separately, counted 1,063 shared bodies before filtering, reconciled exclusions and verified zero remaining. The original execution-plan issue was not conclusively diagnosed.
- Completed the full run (application app-20261224222808-0005). Read 4,000,000 rows. Trained on 3,594,302; evaluated on 398,847. Accuracy: majority 50.06%, NB 82.72%, LR 90.08%. Fit at three sizes; wall time 160.31 s excluding startup, acquisition and upload. See results/metrics/full.json.
- Updated CSV export for the test-only overlap field. Repeated smoke mode after the change to the split audit. Identical smoke confusion counts. HDFS checksums matched both source CSVs and the full project filesystem check was healthy.
- Reloaded saved pipelines for a second test-set evaluation in the notebook. All 16 code cells executed, and all three confusion matrices reproduced exactly. CLI checked positive, negative and punctuation-only examples. Four tests passed. Python emitted socket resource warnings during Spark test teardown.
- Produced three standalone reports, architecture and lifecycle graphics, proposed Gantt chart, editable presentation, viva notes and the 25-mark evidence map. Compiled the nine-page paper locally with Tectonic and BibTeX. The 183-word abstract, ten bibliography entries and figure dependencies passed the offline audit. IEEEtran's initial font selection produces substitution warnings; the generated PDF embeds TeX Gyre Termes body fonts.
- `scripts/verify.py` checks recorded evidence. `scripts/package.py` builds and tests the Overleaf, source and submission ZIPs under the ignored `submission/` directory. The benchmark used the existing Hadoop services. Optional fresh-computer storage Compose configuration has been syntax-checked only.

## Remaining group actions

The README and course materials include all six students, their IDs, the university, faculty and teaching staff. Confirm actual contributions, permitted AI use and calendar rules for missing phases. Review the AI-assisted drafts, import `overleaf.zip` into Overleaf with XeLaTeX, inspect the output and submit the approved materials. No university submission or upload to Overleaf has been made. See `docs/checklist.pdf`.
