# SC-200 — Exam Overview

**Exam title:** Microsoft Security Operations Analyst
**Certification earned:** Microsoft Certified: Security Operations Analyst Associate

---

## 1. Logistics

| Item | Value |
|---|---|
| Duration | 100–120 minutes |
| Questions | Typically 40–60 |
| Passing score | **700 / 1000** (scaled) |
| Cost | USD $165 |
| Prerequisites | None enforced |
| Renewal | Free annual online renewal assessment |

---

## 2. The July 2026 blueprint — the important change

Microsoft **restructured SC-200 in July 2026** from a *product-based* blueprint to a *process-based*
one. This matters for how you study.

**The old shape** (pre-2026): "Mitigate threats using Defender for Endpoint", "…using Defender for
Office 365", "…using Defender for Cloud", "…using Sentinel". You learned each product in isolation.

**The current shape:**

| # | Domain | Weight |
|---|---|---|
| 1 | **Manage a security operations environment** | **40–45%** |
| 2 | Respond to security incidents | 35–40% |
| 3 | Perform threat hunting | 20–25% |

The consequence: you are no longer asked "which blade in Defender for Endpoint?" so much as
"**an analyst is at this point in the workflow — what do they do next, and in which tool?**" Products
appear as instruments inside a process, not as chapters.

**Domain 1 is now the biggest domain at 40–45%.** That is configuration and engineering work —
workspaces, connectors, RBAC, analytics rules, retention tiers, automation, SOC optimisation. Many
candidates under-prepare it because the old exam weighted investigation more heavily. Don't.

### New content in the 2026 revision (high-yield, thinly covered elsewhere)
- **Embedded Microsoft Security Copilot** and **agentic AI investigation** (e.g. the phishing triage agent)
- **Sentinel retention tiers**: Analytics / Data lake / XDR retention, and when to use each
- **KQL jobs in the data lake** and **summary rules**
- **SOC optimisation** recommendations (coverage and cost)
- **Sentinel MCP Server** for notebook-based hunting
- **Sentinel Graph** and the unified security platform portal
- **Case management** in the unified portal

### Where the exam is scoped
The unified portal at **security.microsoft.com** now hosts Defender XDR *and* Microsoft Sentinel.
Expect questions to describe navigation in that unified experience rather than the old Azure portal
Sentinel blade.

---

## 3. What the exam expects you to be able to do

Think of yourself as a **Tier 2 SOC analyst who also owns the platform**:

1. Stand up and tune the environment (connectors, rules, RBAC, cost).
2. Triage an incident queue and decide what is real.
3. Investigate across identity, endpoint, email, cloud apps, and cloud workloads.
4. Take containment actions and automate the repetitive ones.
5. Hunt proactively with KQL when nothing has alerted.

---

## 4. KQL — how much do you actually need?

**A lot, but narrowly.** You will not write a 40-line query on the exam. You will:
- read a query and say what it returns
- pick the correct operator for a described outcome
- spot the bug in a query (wrong table, wrong join direction, missing `summarize` key)
- know which **table** holds which data — this is at least as important as the syntax

Roughly 15–25% of the marks touch KQL. See [`04-kql-cookbook.md`](04-kql-cookbook.md).

**The table-name knowledge is non-negotiable.** If you cannot say which table logs a process creation
on an endpoint (`DeviceProcessEvents`) versus an Entra ID sign-in (`SigninLogs`) versus an email
delivery (`EmailEvents`), you will lose easy marks.

---

## 5. Question styles

The same styles as SC-500 (single answer, multi-select, yes/no series, case study, drag-and-drop),
plus two SC-200 specialities:

**a) "Which action should you perform first?"** — an ordering question in disguise. The answer is
almost always the **least destructive step that preserves evidence**: contain before you eradicate,
and collect before you reset.

**b) Query-completion drag-and-drop** — a KQL query with two or three blanks, and you drag operators
in. Practise reading queries aloud.

---

## 6. Relationship to SC-500

The two exams overlap on Sentinel, Defender for Cloud, and Security Copilot — perhaps 15% of content.
The split in perspective:

| | SC-500 (engineer) | SC-200 (analyst) |
|---|---|---|
| Sentinel | Connect data, design workspace, control cost | Write detections, investigate incidents, hunt |
| Defender for Cloud | Configure plans, posture, compliance | Triage its alerts |
| Copilot | Provision SCUs, manage plugins | Use promptbooks to investigate |

**Doing SC-500 first (your plan) is the right order.** You will arrive at SC-200 already knowing the
platform, and only need to add the analyst workflow and KQL depth.

---

## 7. Official resources

- Microsoft Learn study guide for SC-200 (check it the week you book — it changed in July 2026)
- **Course SC-200T00-A**: *Defend against cyberthreats with Microsoft's security operations platform*
- The **Microsoft Sentinel Training Lab** solution in Content Hub — a pre-populated workspace with
  sample data and guided exercises. This is the single best free hands-on resource for this exam.
- **KQL detective / Must Learn KQL** community resources for query practice
- The MITRE ATT&CK framework — Sentinel maps rules to tactics and techniques and the exam uses the
  vocabulary (Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion,
  Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, Impact)

Next: [Domain 1 — Manage a Security Operations Environment](01-manage-secops-environment.md)
