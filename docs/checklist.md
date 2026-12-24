# Submission checklist and rubric audit

**CSCI461 • Fall 2026 • Deadline provided: 25 December 2026 at 23:50 Cairo time**

## Rubric coverage

The following maps evidence to the 25 available marks. The instructor determines the grade. The original course rubric references calendar deadlines; this audit cannot establish eligibility for late phases.

| Criterion | Marks | Evidence in the project |
|---|---:|---|
| Phase 1: idea | 2 | Phase 1 §§1–2: review queue, data volume, reusable audit and scope |
| Objectives | 2 | Phase 1 §3: dated targets and evidence; Phase 3 §4: measured comparison |
| Dataset | 1 | Phase 1 §4, data README, manifest, CSV profile and license discrepancy |
| Phase 2: planning | 2 | Phase 2 §§1–2 and 5: proposed Gantt, milestones, allocation, budget and risks |
| Design | 1 | Phase 2 §3: architecture diagram, resource constraints and stack choices |
| Lifecycle | 1 | Phase 2 §4: data flow, quality controls, storage, privacy and retention |
| Paper part 1 | 1 | Phase 2 §6 and paper introduction and methodology |
| Phase 3: preprocessing | 4 | Phase 3 §§2–3, preprocessing module, quality table, notebook §§5–10 |
| Methodology | 6 | Phase 3 §§3–5, code, executed notebook §§11–17, metrics and scaling |
| Community | 4 | README, CLI, MIT code license, contribution guide, tests, adaptation and ethical limits |
| Paper part 2 | 1 | Paper results, discussion, limitations, conclusion and references |
| **Available** | **25** | **5 + 5 + 15** |

## Technical checks completed

- Verified download hashes, full CSV counts and HDFS storage. Confirmed both executors completed Spark tasks on one machine.
- Ran smoke mode and the full experiment. Reconciled the 3,594,302 training and 398,847 test records and verified zero shared normalized keys.
- Reloaded both pipelines and reproduced all confusion counts in the notebook. Tested the CLI and four regression tests.
- Prepared separate reports, figures, CSV/JSON evidence, diagrams, paper, slides and viva notes. Compiled the paper locally with XeLaTeX-compatible Tectonic and BibTeX.

## Group actions required before submission

1. Confirm course AI-use, collaboration, attribution and late-submission rules. Review the AI-assisted work and revise it where required. Ask the instructor if the rules are unclear.
2. Replace all group, author, institution and contact placeholders in the private copies. Add student IDs only where required. Confirm the final group size and actual contributions; proposed roles are editable planning material.
3. Confirm the group can explain the data exclusions, training-only IDF, classifications and timing conventions. Run the demonstration and review the outputs.
4. Import the Overleaf ZIP, select XeLaTeX and `main.tex`, edit `authors.tex`, recompile and check citations and figures. The paper README explains the course formatting choices.
5. Refresh PDFs and archives after edits. Check that public or shared versions contain no private information or raw reviews. Authorize instructor repository access if required.
6. Verify each phase's upload location and deadline. Upload the approved files, confirm receipt and preserve the submission confirmation. No course submission has been made by the assistant.
