# Mapping to the Software Engineering Rubric

This file connects what the codebase contains to the assessment criteria,
so the team knows what evidence to gather for the report and presentation.

| # | Criterion (weight) | Where it shows up here | What you still need to document |
|---|--------------------|------------------------|---------------------------------|
| 1 | SE fundamentals & SDLC model (20%) | — | In the report, state which SDLC model you followed (e.g. **Iterative/Agile**) and explain each phase. Describe how the layered architecture and incremental commits reflect that model. |
| 2 | Project management & design (25%) | `README.md` architecture diagram; layered module design | Add a Gantt chart / Trello board screenshot, and UML diagrams (use-case, class, sequence for the `/api/predict` flow). |
| 3 | Risk analysis, security & testing (20%) | `tests/test_api.py`; upload validation (type, size, empty checks) in `app/main.py` | Write a risk register (e.g. model unavailable → 503; oversized upload → 413; misclassification risk). Expand tests and include a test report. |
| 4 | Version control & team collaboration (20%) | `.gitignore`, repo structure | Use Git branches + pull requests; ensure **every** team member has commits. Document the branching strategy. |
| 5 | Presentation & ethics (15%) | Disclaimer in UI footer & README | In slides/video: cover the problem, solution, design, testing, and the **ethical** angle (medical AI is decision-support, not a diagnosis; data privacy; bias from a small dataset). |

## Suggested report structure

1. **Problem definition** — who is affected, the impact (e.g. early lung
   cancer screening load on radiologists), why it matters.
2. **SDLC model used** — chosen model and justification.
3. **Requirements** — functional (upload, classify, show confidence) and
   non-functional (response time, file-size limits, usability).
4. **Design** — architecture + UML diagrams.
5. **Development** — stack, how each tool supports each SDLC phase.
6. **Testing** — strategy, test cases, results.
7. **Risk & security analysis** — risk register + mitigations.
8. **Research / trends** — how this fits emerging SE trends (MLOps,
   AI-assisted diagnostics).
9. **Conclusion & team contributions.**

## Ethics talking points

- The tool is **decision-support**, never a substitute for a clinician.
- A ~1,000-image dataset is small; the model may not generalize — be
  transparent about limitations and report per-class performance.
- Patient-data privacy: scans are processed in memory and not stored.
