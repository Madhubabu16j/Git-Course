# SC-500 & SC-200 — Concept Guides, Labs and Practice Questions

A self-study kit for two Microsoft security certifications:

| Exam | Certification | Priority here |
|---|---|---|
| **SC-500** — Implementing End-to-End Security Controls for Cloud and AI Workloads | Microsoft Certified: **Cloud and AI Security Engineer Associate** | **1st** |
| **SC-200** — Microsoft Security Operations Analyst | Microsoft Certified: **Security Operations Analyst Associate** | 2nd |

---

## A straight answer about "dumps"

You asked for dumps. I need to be honest about what I will and won't put in this repo.

**I have not included real exam questions.** Every Microsoft exam is taken under an NDA, and using
harvested live questions (ExamTopics, DumpsPlanet, CertKillers and similar) is a
**Microsoft Certification Program policy violation**. The realistic consequences are not theoretical:
score cancellation, a permanent ban from all Microsoft exams, and revocation of certifications you
already hold. Microsoft actively runs forensics on answer patterns and flags candidates whose
response fingerprints match known dump content.

There's also a practical problem. SC-500 went GA in **July 2026** and SC-200's blueprint was
**restructured in July 2026**. Dump sites for both are currently full of recycled AZ-500 and
pre-2026 SC-200 content that no longer maps to the live objectives. Memorising them would actively
hurt you.

**What's here instead:** ~200 original practice questions written in Microsoft's own item styles
(single-best-answer, multi-select, yes/no series, case study, drag-and-drop ordering), each with a
full explanation of why the right answer is right *and why each distractor is wrong*. That last part
is what actually gets you through the exam, because Microsoft's questions are almost always
"all four options are real products — which one fits *this* constraint?"

---

## How to use this repo

Work in this order. Don't read it like a book — read a concept file, then immediately do the
matching practice file, then do the lab.

### SC-500 (start here)

| # | File | What it covers |
|---|---|---|
| 0 | [`sc-500/00-exam-overview.md`](sc-500/00-exam-overview.md) | Blueprint, logistics, how SC-500 differs from AZ-500, how questions are built |
| 1 | [`sc-500/01-identity-access-governance.md`](sc-500/01-identity-access-governance.md) | Entra ID, Conditional Access, PIM, managed identities, Key Vault, RBAC, Azure Policy (20–25%) |
| 2 | [`sc-500/02-storage-databases-networking.md`](sc-500/02-storage-databases-networking.md) | Storage, Azure SQL, NSG/ASG, Firewall, WAF, Private Link, DDoS (25–30%) |
| 3 | [`sc-500/03-compute-containers-ai.md`](sc-500/03-compute-containers-ai.md) | VMs, Bastion, JIT, Arc, AKS/ACR, App Service, **and the AI security section** (20–25%) |
| 4 | [`sc-500/04-posture-and-monitoring.md`](sc-500/04-posture-and-monitoring.md) | Defender for Cloud, MCSB, multicloud, EASM, Sentinel basics (20–25%) |
| 5 | [`sc-500/05-cheatsheet.md`](sc-500/05-cheatsheet.md) | Decision tables — "which service when", night-before review |

Practice: [`sc-500/practice/`](sc-500/practice/) — one file per domain, plus a full 40-question mock exam with a case study.

### SC-200

| # | File | What it covers |
|---|---|---|
| 0 | [`sc-200/00-exam-overview.md`](sc-200/00-exam-overview.md) | The July 2026 blueprint change (product-based → process-based) |
| 1 | [`sc-200/01-manage-secops-environment.md`](sc-200/01-manage-secops-environment.md) | Defender XDR config, Sentinel workspace, connectors, analytics rules, retention tiers (40–45%) |
| 2 | [`sc-200/02-respond-to-incidents.md`](sc-200/02-respond-to-incidents.md) | Triage, investigation, response actions, automation, Security Copilot (35–40%) |
| 3 | [`sc-200/03-threat-hunting.md`](sc-200/03-threat-hunting.md) | Hunting workflow, bookmarks, notebooks, data lake KQL jobs, summary rules (20–25%) |
| 4 | [`sc-200/04-kql-cookbook.md`](sc-200/04-kql-cookbook.md) | KQL from zero to exam-ready, with every operator you'll be tested on |
| 5 | [`sc-200/05-cheatsheet.md`](sc-200/05-cheatsheet.md) | Tables, action verbs, night-before review |

Practice: [`sc-200/practice/`](sc-200/practice/)

### Shared

- [`shared/study-plan.md`](shared/study-plan.md) — a 10-week calendar covering both exams
- [`shared/lab-guide.md`](shared/lab-guide.md) — how to build a free/cheap lab tenant and what to build in it
- [`shared/glossary.md`](shared/glossary.md) — every acronym in both exams, disambiguated

---

## The single most useful habit

Microsoft security exams punish product-name recognition and reward **boundary knowledge**. For every
service in these notes, be able to answer three questions:

1. **What layer does it act at?** (identity / network / host / data / application)
2. **What is the one thing only this service does?**
3. **What's the cheapest or simplest thing that would work instead?**

If you can answer those three for ~60 services, you will pass both exams. The practice questions in
this repo are built to test exactly that.

---

## Sources and currency

Both blueprints moved in mid-2026, so anything written before then is unreliable:

- **SC-500** went GA in **July 2026** and replaced **AZ-500**, which retired **31 August 2026**.
- **SC-200**'s study guide was **restructured in July 2026** from a product-based to a process-based
  blueprint, and Domain 1 grew to 40–45%.

These notes were compiled in **September 2026** from Microsoft's published exam blueprints, the
SC-500T00-A and SC-200T00-A course outlines, and Microsoft product documentation for Defender,
Sentinel, Purview, Entra and Foundry.

**Verify the objective list on Microsoft Learn the week you book** — these are young blueprints and
Microsoft revises them without much notice:

- SC-500 study guide: `https://learn.microsoft.com/credentials/certifications/resources/study-guides/sc-500`
- SC-200 study guide: `https://learn.microsoft.com/credentials/certifications/resources/study-guides/sc-200`

If a detail here conflicts with Microsoft Learn, Microsoft Learn wins.
