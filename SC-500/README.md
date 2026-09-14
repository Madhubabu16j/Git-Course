# SC-500 Study Guide

Study material for **Exam SC-500: Implementing End-to-End Security Controls for
Cloud and AI Workloads** (Microsoft Certified: Cloud and AI Security Engineer
Associate).

| File | Description |
| --- | --- |
| `SC-500-Study-Guide.pdf` | The guide, ready to read or print (39 pages, A4). |
| `SC-500-Practice-Exams.pdf` | Two full-length practice exams, 100 questions (32 pages, A4). |
| `*.html` | Sources. Edit these, then regenerate the PDFs. |

## Contents

1. Exam mechanics and domain weightings
2. How to use the guide, plus a six-week study plan
3. Domain 1 — Manage identity, access, and governance (20–25%)
4. Domain 2 — Secure storage, databases, and networking (25–30%)
5. Domain 3 — Secure compute, including AI workloads (20–25%)
6. Domain 4 — Manage and monitor security posture (20–25%)
7. Quick-reference decision tables ("requirement → correct service")
8. 60 original practice questions with worked explanations
9. Exam-day strategy
10. Resources

## Practice Exam Pack

Two timed 50-question exams in the real exam formats — multiple choice,
multi-select, yes/no series, drag-and-drop ordering, hot-area, and two case
studies (Contoso Financial, Fabrikam Health AI). Full answer keys explain why
each distractor fails.

Sit them timed, on paper, 100 minutes each. Score below 70% means go back to the
study guide; 85%+ on both means book the exam.

## Regenerating the PDF

Any Chromium/Chrome install can render it:

```bash
for f in SC-500-Study-Guide SC-500-Practice-Exams; do
  chrome --headless --disable-gpu --no-pdf-header-footer \
    --print-to-pdf="$f.pdf" file://"$PWD/$f.html"
done
```

## Notes

- The guide is built from Microsoft's **published Skills Measured outline**. It
  contains **no exam dumps** — every practice question was written from the
  objectives.
- Microsoft revises the Skills Measured document periodically. Download the
  current version from the official SC-500 study guide page on Microsoft Learn
  and diff it against Section 3 before sitting the exam.
- Not affiliated with or endorsed by Microsoft.
