# SC-200 Practice — Domain 3: Threat Hunting and KQL

14 questions, KQL-heavy — mirroring where the exam actually puts its query items.

---

**Q1.** Which table contains process creation events reported by Microsoft Defender for Endpoint?
A. `SecurityEvent`
B. `DeviceProcessEvents`
C. `DeviceEvents`
D. `AuditLogs`

**Q2.** Which table contains Microsoft Entra ID interactive sign-in events?
A. `IdentityLogonEvents`
B. `SigninLogs`
C. `DeviceLogonEvents`
D. `AuditLogs`

**Q3.** Evaluate: `"malevolent.exe" has "evil"` returns:
A. true
B. false
C. An error
D. true only with `has_cs`

**Q4.** You need the 10 devices with the most network connections. Which is correct?
A. `| take 10`
B. `| top 10 by Connections desc`
C. `| limit 10`
D. `| sample 10`

**Q5.** Which join kind returns devices in the left table that have **no** matching row in the right table?
A. `inner`
B. `leftouter`
C. `leftanti`
D. `leftsemi`

**Q6.** What does this return?
```kusto
DeviceInfo
| where Timestamp > ago(7d)
| summarize arg_max(Timestamp, *) by DeviceId
```
A. The count of devices
B. The most recent complete record for each device
C. The oldest record for each device
D. All records ordered by timestamp

**Q7.** Which operator adds a computed column while keeping all existing columns?
A. `project`
B. `extend`
C. `summarize`
D. `project-keep`

**Q8.** You want to monitor for a specific activity in real time and be notified of matches, **without** creating incidents. What should you use?
A. An NRT analytics rule
B. Livestream
C. A bookmark
D. A workbook

**Q9.** During a hunt you find a suspicious logon row you want to preserve as evidence and attach to an incident. What do you create?
A. A watchlist
B. A bookmark
C. A custom detection rule
D. A notebook

**Q10.** Which requires a Jupyter/Python environment and the MSTICPy library?
A. Livestream
B. Notebooks
C. Summary rules
D. Hunting queries

**Q11.** You must search two years of firewall logs stored in the data lake tier for a newly published indicator. What do you run?
A. An interactive KQL query in the Logs blade
B. A KQL job against the data lake, promoting results to the Analytics tier
C. A summary rule
D. An NRT analytics rule

**Q12.** Which feature aggregates a high-volume table into a small table on a schedule so you can retain queryable insight cheaply?
A. Summary rule
B. Search job
C. Ingestion-time transformation
D. Watchlist

**Q13.** A hunting query reliably surfaces malicious activity with few false positives. What should you do to detect it automatically in future?
A. Save it as a bookmark
B. Create an analytics rule (Sentinel) or a custom detection rule (Defender XDR) from the query
C. Add it to a workbook
D. Run it in livestream permanently

**Q14.** What is wrong with this query?
```kusto
DeviceProcessEvents
| where Timestamp > ago(1d)
| project DeviceName, FileName
| where ProcessCommandLine has "-enc"
| summarize count() by DeviceName
```
A. `summarize` must come before `where`
B. `project` removed `ProcessCommandLine`, so the later `where` fails
C. `has` should be `contains`
D. `ago(1d)` is invalid syntax

---
---

## Answers

**Q1 — B.** `DeviceProcessEvents`. `SecurityEvent` (A) holds Windows events collected by the Azure
Monitor Agent — a different pipeline. `DeviceEvents` (C) is the miscellaneous catch-all (AMSI, WMI,
LSASS access, USB), not process creation.

**Q2 — B.** `SigninLogs` (with `AADNonInteractiveUserSignInLogs` for non-interactive).
`IdentityLogonEvents` (A) is Defender for Identity — on-prem AD and hybrid logons.
`DeviceLogonEvents` (C) is endpoint logons from MDE.

**Q3 — B, false.** `has` matches **whole terms** delimited by non-alphanumeric characters. "evil" is a
substring inside "malevolent" but not a standalone term, so `has` returns false while `contains` would
return true. This exact distinction appears on nearly every SC-200 form.

**Q4 — B.** `top N by Col desc` sorts then takes. `take`/`limit` return an **arbitrary** N rows with no
ordering guarantee — a sample, not the top.

**Q5 — C.** `leftanti` returns left-side rows with no match on the right. It is the standard hunting
join for finding absence: devices that didn't report, processes never seen before, accounts missing
from a baseline.

**Q6 — B.** `arg_max(Timestamp, *)` returns the **entire row** having the maximum timestamp, per
grouping key. It is the idiomatic way to get current state from an append-only event table.

**Q7 — B.** `extend` adds; `project` **replaces** the column set.

**Q8 — B.** **Livestream** runs a query continuously against arriving data and notifies you, without
generating alerts or incidents. An NRT rule (A) would create incidents, which the stem excludes.

**Q9 — B.** A **bookmark** preserves the query, the time range, and the row with your notes and tags,
and can be added to a new or existing incident. Bookmarked entities appear in the investigation graph.

**Q10 — B.** Notebooks run in Azure Machine Learning with **MSTICPy** for ML, graph analysis,
geolocation, and enrichment beyond what KQL can express.

**Q11 — B.** Data lake data is not interactively queryable; you submit an asynchronous **KQL job**, and
you can promote the results into the Analytics tier to join them with hot data and build detections.

**Q12 — A.** A **summary rule** aggregates verbose data on a schedule into a compact summary table, so
you keep long-term queryable insight while the raw data sits in a cheap tier. A search job (B) is a
one-off retrospective search, not a scheduled aggregation.

**Q13 — B.** Promotion from hunt to detection is the whole point of hunting. In Sentinel: *Create
analytics rule* from the hunting query (then add entity mapping, tactics, scheduling). In Defender XDR:
*Create detection rule* from advanced hunting (ensuring `Timestamp`, `ReportId`, and an entity column).

**Q14 — B.** `project DeviceName, FileName` discards every other column, including
`ProcessCommandLine`, so the following `where` references a column that no longer exists. Fix it by
filtering **before** projecting, or by including `ProcessCommandLine` in the `project` list. This
"operator order broke the query" pattern is exactly what the exam's debug items look like.
