# SC-200 Full Mock Exam 1

**40 questions · 100 minutes · target 78%+ (31/40) before booking.** Includes one case study.

---

## Section 1 — Standalone (Q1–Q34)

**Q1.** Which domain carries the greatest weight on the 2026 SC-200 blueprint?
A. Respond to security incidents
B. Manage a security operations environment
C. Perform threat hunting
D. All are equal

**Q2.** Which analytics rule type has approximately one-minute latency?
A. Scheduled query
B. NRT
C. Fusion
D. Anomaly

**Q3.** (Choose 2) Which two require a playbook rather than an automation rule alone?
A. Closing an incident automatically
B. Creating a ServiceNow ticket
C. Assigning an owner to an incident
D. Isolating a device in Defender XDR
E. Changing an incident's severity

**Q4.** Which role allows a user to run playbooks manually but not create analytics rules?
A. Sentinel Reader
B. Sentinel Responder
C. Sentinel Playbook Operator
D. Sentinel Contributor

**Q5.** Which mechanism defines what the Azure Monitor Agent collects from a VM?
A. A watchlist
B. A data collection rule
C. A commitment tier
D. A workbook

**Q6.** How do you reduce the cost of ingesting verbose proxy logs while keeping the fields your detections need?
A. Shorten table retention
B. An ingestion-time transformation in the DCR
C. A search job
D. A higher commitment tier

**Q7.** Which table records analytics rule execution failures?
A. SecurityAlert
B. SentinelHealth
C. SentinelAudit
D. Heartbeat

**Q8.** Which Sentinel capability recommends detections for data you ingest but don't use?
A. Content hub
B. SOC optimisation
C. Workbooks
D. UEBA

**Q9.** What is required for the Sentinel investigation graph to be populated?
A. UEBA enabled
B. Entity mapping on the analytics rule
C. A watchlist
D. Two or more alerts

**Q10.** An MSSP must monitor 30 customer tenants from one console. What do you use?
A. Cross-workspace queries
B. Azure Lighthouse
C. Resource-context RBAC
D. Table-level RBAC

**Q11.** Which normalisation model lets one detection work across many firewall vendors?
A. ASIM
B. CEF
C. MITRE ATT&CK
D. STIX

**Q12.** (Choose 2) Which two belong to Microsoft Defender for Office 365?
A. Zero-hour Auto Purge
B. Device isolation
C. Safe Links
D. Live response

**Q13.** Which isolation mode still permits Microsoft Teams?
A. Full
B. Selective
C. Contain
D. Restrict app execution

**Q14.** After resetting a compromised user's password, what else must you do to end the attacker's access immediately?
A. Delete the account
B. Revoke the user's sessions and refresh tokens
C. Remove all group memberships
D. Disable Conditional Access

**Q15.** Where do you undo an automated remediation?
A. Alert tuning
B. Action center → History
C. Advanced hunting
D. Incident timeline

**Q16.** Which action blocks a file organisation-wide?
A. Stop and quarantine file on one device
B. A custom file hash indicator with the Block action
C. Full device isolation
D. Antivirus scan

**Q17.** An incident results from an authorised red team exercise. Classification?
A. False positive
B. True positive / Malware
C. Informational, expected activity / Security testing
D. Undetermined

**Q18.** Which provides curated Microsoft reports on active campaigns plus your exposure?
A. Threat analytics
B. Threat intelligence indicators
C. Secure score
D. Advanced hunting

**Q19.** `"malevolent" has "evil"` evaluates to:
A. true
B. false
C. error
D. depends on case sensitivity

**Q20.** Which returns the 10 highest values?
A. `take 10`
B. `limit 10`
C. `top 10 by Count desc`
D. `sample 10`

**Q21.** Which join finds rows present on the left but absent on the right?
A. inner
B. leftouter
C. leftanti
D. fullouter

**Q22.** Which operator preserves existing columns while adding a new one?
A. project
B. extend
C. summarize
D. distinct

**Q23.** Which table holds endpoint network connections?
A. DeviceNetworkEvents
B. DeviceNetworkInfo
C. CommonSecurityLog
D. SigninLogs

**Q24.** Which table holds email delivery details?
A. EmailUrlInfo
B. EmailEvents
C. UrlClickEvents
D. OfficeActivity

**Q25.** Which table holds on-premises Active Directory logons observed by Defender for Identity?
A. DeviceLogonEvents
B. SigninLogs
C. IdentityLogonEvents
D. SecurityEvent

**Q26.** `summarize arg_max(Timestamp, *) by DeviceId` returns:
A. A row count per device
B. The latest full record per device
C. The earliest record per device
D. All records sorted

**Q27.** Which lets you monitor a query in real time without creating incidents?
A. NRT rule
B. Livestream
C. Workbook
D. Bookmark

**Q28.** Which preserves a hunting result as incident evidence?
A. Watchlist
B. Bookmark
C. Custom detail
D. Summary rule

**Q29.** Which runs asynchronously against the data lake tier?
A. A KQL job
B. A scheduled analytics rule
C. Livestream
D. A workbook query

**Q30.** Which aggregates verbose logs into a small table on a schedule?
A. Summary rule
B. Search job
C. Restore
D. Watchlist

**Q31.** Which three columns must a Defender XDR custom detection query return?
A. TimeGenerated, AlertId, Severity
B. Timestamp, ReportId, and an entity column
C. Timestamp, Title, Tactics
D. ReportId, DeviceName, Severity

**Q32.** A rule runs every 30 minutes with a 10-minute lookback. What happens?
A. Duplicate alerts
B. A 20-minute detection gap each cycle
C. The rule fails validation
D. Nothing; it is recommended

**Q33.** (Choose 2) Which two are capabilities of embedded Security Copilot?
A. Summarise an incident
B. Explain an obfuscated script
C. Bypass the analyst's permissions
D. Replace analytics rules

**Q34.** Which Defender for Cloud feature triggers a Logic App from an alert?
A. Recommendation
B. Workflow automation
C. Security initiative
D. Secure score

---

## Section 2 — Case study (Q35–Q40)

### Overview
**Northwind Logistics** runs Microsoft 365 E5, Microsoft Sentinel in one workspace, Defender for
Endpoint on 4,000 devices, and Defender for Identity on three domain controllers. Their SOC has six
analysts across two tiers.

### Current issues
1. One analytics rule generates 300 incidents a day, nearly all from an authorised vulnerability
   scanner. Genuine detections from this rule must not be lost.
2. Tier 1 analysts must be able to triage and assign incidents but keep accidentally modifying
   analytics rules.
3. Firewall logs cost £40,000 a month in ingestion. Only three fields are used by detections; the raw
   logs must remain available for retrospective investigation for two years.
4. An analyst wants to check whether an indicator published today has ever appeared in those firewall
   logs at any point in the last two years.
5. A compromised laptop is beaconing to a C2 address. The user must remain reachable on Teams during
   the investigation.
6. The team wants user-reported phishing messages triaged automatically with an explanation of the
   verdict.

---

**Q35.** What should you do about issue 1?
A. Enable suppression on the rule for 24 hours
B. Disable the rule
C. Refine the query to exclude the scanner, or create an automation rule that auto-closes matching incidents
D. Lower the rule severity to Informational

**Q36.** Which role should Tier 1 analysts hold (issue 2)?
A. Microsoft Sentinel Reader
B. Microsoft Sentinel Responder
C. Microsoft Sentinel Contributor
D. Log Analytics Contributor

**Q37.** (Choose 2) Which two address issue 3?
A. An ingestion-time transformation keeping only the required fields in the Analytics tier
B. Routing the raw firewall logs to the data lake tier
C. Deleting the firewall connector
D. Increasing the workspace retention on all tables to two years
E. Creating a workbook

**Q38.** What should the analyst run for issue 4?
A. An interactive query in the Logs blade
B. A KQL job against the data lake, promoting the results
C. A livestream session
D. An NRT analytics rule

**Q39.** What should you do for issue 5?
A. Full isolation
B. Selective isolation
C. Restrict app execution
D. Collect the investigation package only

**Q40.** What addresses issue 6?
A. An automation rule
B. The Microsoft Security Copilot phishing triage agent
C. A hunting query
D. Attack simulation training

---
---

# Answer Key

| Q | Ans | Q | Ans | Q | Ans | Q | Ans |
|---|---|---|---|---|---|---|---|
| 1 | B | 11 | A | 21 | C | 31 | B |
| 2 | B | 12 | A, C | 22 | B | 32 | B |
| 3 | B, D | 13 | B | 23 | A | 33 | A, B |
| 4 | C | 14 | B | 24 | B | 34 | B |
| 5 | B | 15 | B | 25 | C | 35 | C |
| 6 | B | 16 | B | 26 | B | 36 | B |
| 7 | B | 17 | C | 27 | B | 37 | A, B |
| 8 | B | 18 | A | 28 | B | 38 | B |
| 9 | B | 19 | B | 29 | A | 39 | B |
| 10 | B | 20 | C | 30 | A | 40 | B |

## Explanations for the commonly missed ones

**Q3 — automation rule vs playbook.** Anything *inside* Sentinel (status, severity, owner, tags,
closing) is an automation rule. Anything that touches an *external* system — ServiceNow, Teams,
Defender XDR device isolation, a firewall — needs a **playbook**, invoked by an automation rule.

**Q6 — transformation, not retention.** Shortening retention changes how long you store data, not how
much you ingest. Ingestion-time transformations drop rows and columns **before billing**.

**Q9 — entity mapping.** The graph is built from mapped entities. This also explains incident grouping
by entity, which is why the setting matters twice.

**Q19 — `has` is term-based.** "evil" is not a standalone term inside "malevolent", so `has` is false.
`contains` would be true.

**Q25 — three different logon tables.** `DeviceLogonEvents` = endpoint (MDE). `SigninLogs` = Entra ID.
`IdentityLogonEvents` = Defender for Identity, covering on-prem AD. `SecurityEvent` = raw Windows
events via AMA. Confusing these is the most expensive habit in this exam.

**Q32 — lookback must be ≥ frequency.** A 30-minute frequency with a 10-minute lookback leaves a
20-minute blind spot every cycle.

**Q35 — suppression is the trap.** Suppression stops the rule from running, so a genuine detection in
that window is lost. The stem explicitly says genuine detections must not be lost, which rules it out.
Refining the query or auto-closing with an automation rule keeps the rule live.

**Q37 — both halves of the requirement.** The detections need three fields hot (transformation into
the Analytics tier), and the raw data must remain available for two years at reasonable cost (data
lake). One answer alone doesn't satisfy both sentences of the requirement — read for the "and".

**Q39 — selective isolation.** Full isolation would cut Teams, and the stem requires the user stay
reachable. Selective allows Outlook, Teams, and Skype for Business.

**Q40 — the agent, not an automation rule.** "Triaged automatically **with an explanation of the
verdict**" is agentic AI. The Security Copilot **phishing triage agent** does exactly this. An
automation rule can route and tag but cannot reason about a message or explain itself.

---

## Scoring guide

| Score | Read as |
|---|---|
| 36–40 | Book it |
| 31–35 | Passing range; review misses |
| 25–30 | Two more weeks, focus on Domain 1 and KQL |
| < 25 | Back to the concept files, especially the table→source mapping |
