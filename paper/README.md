# Overleaf instructions

Upload the Overleaf ZIP as a new project. Choose `main.tex` as the main file, **XeLaTeX** as compiler and a current TeX Live release. Use Recompile from scratch to run BibTeX. Inspect the figure placement and check that every citation is resolved. Check the six name and ID pairs in `authors.tex`. Keep the Overleaf project private. Add a course contact only if required. Confirm the group's contribution and AI statement before submitting.

The Fall 2026 rubric, pages 7–8, asks for Overleaf, one-inch margins, double spacing (including captions and references), bottom page numbers, Roman headings and numbered citations. A typical IEEE conference layout uses close-set two-column text, class-defined margins and no printed page numbers. The course copy uses the IEEEtran class in one-column mode, with 11-point Times-style body text, course margins, spacing and pagination. The IEEE bibliography style and figure/table conventions remain. This is a course adaptation, not camera-ready conference formatting.

For local checking, run `tectonic paper/main.tex` from the repository root. Figures are bundled as PDF files. No shell escape or external data is needed by the paper.
