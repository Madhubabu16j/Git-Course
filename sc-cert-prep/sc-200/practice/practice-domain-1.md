# SC-200 Practice — Domain 1: Manage a Security Operations Environment

12 questions. This domain is 40–45% of the exam.

---

**Q1.** Which Defender for Endpoint automation level remediates threats automatically everywhere except operating-system core folders?
A. Full — remediate threats automatically
B. Semi — require approval for any remediation
C. Semi — require approval for core folders remediation
D. No automated response

**Q2.** A Defender XDR custom detection rule fails to save. Which three columns must the query return?
A. `Timestamp`, `ReportId`, and an entity column
B. `TimeGenerated`, `AlertId`, `DeviceName`
C. `Timestamp`, `Severity`, `Tactics`
D. `ReportId`, `Title`, `Description`

**Q3.** An analyst must be able to assign incidents, change their status, and add comments, but must not be able to create or modify analytics rules. Which role?
A. Microsoft Sentinel Reader
B. Microsoft Sentinel Responder
C. Microsoft Sentinel Contributor
D. Microsoft Sentinel Playbook Operator

**Q4.** You must collect Windows Security Events from 300 VMs but ingest only event IDs 4624, 4625 and 4672 to control cost. What do you configure?
A. A basic logs table
B. A data collection rule with a custom XPath query
C. A workspace retention policy of 30 days
D. A summary rule

**Q5.** Which mechanism filters or reshapes data *before* it is billed?
A. Table-level retention
B. Ingestion-time transformation in a DCR
C. A commitment tier
D. An archive policy

**Q6.** (Choose 2) A playbook must disable a compromised user in Microsoft Entra ID when a Sentinel incident is created. Which two are required?
A. Microsoft Sentinel Automation Contributor on the playbook's resource group
B. The playbook's managed identity granted permission to modify users in Entra ID
C. Microsoft Sentinel Reader on the workspace
D. A watchlist of privileged users
E. An NRT analytics rule

**Q7.** An analytics rule runs every 15 minutes with a lookback of 5 minutes. What is the consequence?
A. Duplicate alerts for the same events
B. Events occurring outside the 5-minute window are never evaluated
C. The rule cannot create incidents
D. Nothing; this is the recommended configuration

**Q8.** Which Sentinel feature identifies ingested tables that no analytics rule, workbook, or saved query uses?
A. SOC optimisation
B. Content hub
C. SentinelHealth
D. Workspace usage and estimated costs

**Q9.** Which table would you query to find out why an analytics rule stopped producing alerts?
A. SecurityAlert
B. SentinelAudit
C. SentinelHealth
D. Heartbeat

**Q10.** A noisy analytics rule fires 200 false positives a day from one known-good application. You must eliminate the noise without losing visibility into genuine detections from the same rule. What is the best approach?
A. Enable suppression for 24 hours after each alert
B. Disable the analytics rule
C. Refine the KQL to exclude the known-good application, or auto-close matching incidents with an automation rule
D. Lower the rule's severity to Informational

**Q11.** (Choose 2) Which two are true about Microsoft Defender XDR Unified RBAC?
A. It must be activated per workload before it governs that workload
B. It replaces the need for Entra ID roles entirely
C. Custom roles can be scoped to specific data sources such as device groups
D. It only applies to Microsoft Defender for Endpoint

**Q12.** Which analytics rule type should you use to create Sentinel incidents from Microsoft Defender for Cloud alerts?
A. Scheduled query rule
B. Microsoft security rule
C. Fusion
D. Threat intelligence

---
---

## Answers

**Q1 — C.** The four semi-automated levels differ only by *which folders* require approval. "Core
folders" means OS directories; everything outside them is auto-remediated. Memorise the ladder — the
exam distinguishes between these options, not between automated and manual.

**Q2 — A.** A Defender XDR custom detection query must return `Timestamp`, `ReportId`, and at least one
entity column (`DeviceId`, `DeviceName`, `AccountObjectId`, `AccountSid`, `RecipientEmailAddress`,
`SHA1`, etc.) so the alert can be tied to an entity and deduplicated. `TimeGenerated` is the Log
Analytics column name, not the Defender schema's.

**Q3 — B.** Responder = manage incidents. Contributor adds the ability to create and edit rules, which
the stem forbids. Reader cannot manage incidents at all.

**Q4 — B.** Filtering happens in the **data collection rule**, via a preset or a custom **XPath** query.
Only collection-time filtering actually reduces ingestion volume — retention (C) and tier changes
affect what you pay per GB or how long you keep it, not how much arrives.

**Q5 — B.** Ingestion-time transformations run in the DCR pipeline before data lands in the workspace,
so filtered-out rows are never billed. They can also reshape, drop columns, and route to a different
table. This is the "cut cost without losing what we need" answer.

**Q6 — A and B.** Two separate layers: Sentinel must be permitted to *invoke* the Logic App
(**Automation Contributor** on its resource group) and the playbook must be permitted to *act* (its
managed identity needs directory rights). Candidates routinely give only one of these.

**Q7 — B.** The lookback must be **greater than or equal to** the frequency. With a 15-minute frequency
and a 5-minute lookback, 10 minutes of every cycle is never inspected — a silent detection gap. A
lookback slightly larger than the frequency (causing some overlap) is normal and safe.

**Q8 — A.** SOC optimisation produces both **coverage** recommendations (data with no detections) and
**cost/value** recommendations (tables costing money with no consumers). The usage and estimated costs
page (D) shows spend but doesn't tell you whether anything uses the data.

**Q9 — C.** `SentinelHealth` records analytics rule run failures, connector health, and playbook
failures. `SentinelAudit` records *who changed what* — the answer to a different question.

**Q10 — C.** Refining the query, or auto-closing with an automation rule, removes the noise while the
rule keeps running and keeps detecting. **Suppression (A) is the trap:** it stops the rule from running
for the window, so a genuine detection during those 24 hours is missed entirely.

**Q11 — A and C.** Unified RBAC has to be explicitly activated per workload (Endpoint, Office 365,
Identity, Cloud Apps, Secure score); until then the legacy per-product model applies. Roles can be
scoped to data sources. It does **not** replace Entra roles (B), and it spans all Defender workloads,
not just MDE (D).

**Q12 — B.** The **Microsoft security** rule type exists precisely to convert another Microsoft
product's alerts into Sentinel incidents, with filters on severity and alert name. Writing a scheduled
query against `SecurityAlert` would work but is more effort and is not the intended mechanism.
