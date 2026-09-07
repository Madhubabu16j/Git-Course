# SC-200 Domain 3 — Perform Threat Hunting (20–25%)

Hunting is what you do when **nothing has alerted**. You start from a hypothesis, not from a queue.

---

## 1. What hunting actually is

| | Alert-driven investigation | Threat hunting |
|---|---|---|
| Starts from | A detection that fired | A **hypothesis** |
| Question | "What happened here?" | "If this technique were being used against us, what would it look like — and is it there?" |
| Output | An incident resolution | Either nothing (good), or a **new detection rule** |

**The hunting loop:**
```
Hypothesis → Query the data → Investigate results → Bookmark findings
     ↑                                                     │
     └──── Promote to an analytics rule ◀──────────────────┘
```

A hunt that finds nothing is still successful *if you convert the query into a detection*, so the next
occurrence alerts automatically. The exam likes this: "the hunting query found suspicious activity —
what should you do to detect it in future?" → **create an analytics rule from the hunting query.**

### Framing hypotheses with MITRE ATT&CK
Pick a technique and ask what evidence it would leave:
- **T1059.001 PowerShell** → encoded commands, `-nop -w hidden`, unusual parent processes
- **T1003 OS Credential Dumping** → LSASS access by non-standard processes, `procdump`, `comsvcs.dll`
- **T1078 Valid Accounts** → sign-ins from new countries, impossible travel, dormant accounts waking
- **T1547 Boot/Logon Autostart** → new Run keys, new scheduled tasks, new services
- **T1071 Application Layer C2** → beaconing (regular-interval connections), rare destinations
- **T1567 Exfiltration Over Web Service** → large uploads to file-sharing domains

---

## 2. Hunting in Microsoft Defender XDR (advanced hunting)

**Portal:** security.microsoft.com → Hunting → Advanced hunting. Query language: **KQL** over the
Defender schema (30 days of data by default).

### 2.1 The tables you must know cold

| Table | Contains |
|---|---|
| `DeviceInfo` | Device inventory, OS, onboarding status, public IP |
| `DeviceNetworkInfo` | NICs, IPs, MACs, connected networks |
| `DeviceProcessEvents` | **Process creation** — the single most-used hunting table |
| `DeviceNetworkEvents` | Network connections and listening ports |
| `DeviceFileEvents` | File create/modify/delete/rename |
| `DeviceRegistryEvents` | Registry key/value changes |
| `DeviceLogonEvents` | Logons to devices (type, account, remote device) |
| `DeviceImageLoadEvents` | DLL loads |
| `DeviceEvents` | Miscellaneous security events (AMSI, WMI, screenshot, USB…) |
| `DeviceFileCertificateInfo` | Signing certificates of files |
| `EmailEvents` | Email delivery: sender, recipient, subject, verdicts, delivery location |
| `EmailAttachmentInfo` | Attachments and their hashes |
| `EmailUrlInfo` | URLs inside messages |
| `EmailPostDeliveryEvents` | ZAP and manual remediation after delivery |
| `UrlClickEvents` | Safe Links click-through results |
| `IdentityLogonEvents` | On-prem AD and Entra logons seen by Defender for Identity |
| `IdentityQueryEvents` | AD queries (SAMR, LDAP) — reconnaissance |
| `IdentityDirectoryEvents` | Directory changes (group membership, password changes) |
| `IdentityInfo` | Identity attributes |
| `CloudAppEvents` | Defender for Cloud Apps activity |
| `AlertInfo` / `AlertEvidence` | Alerts and their entities |
| `CloudAuditEvents` | Cloud control-plane audit events |
| `ExposureGraphNodes` / `ExposureGraphEdges` | Exposure Management graph (attack paths) |

**Sentinel-side tables** (Log Analytics): `SigninLogs`, `AADNonInteractiveUserSignInLogs`, `AuditLogs`,
`AzureActivity`, `SecurityEvent` (Windows via AMA), `Syslog`, `CommonSecurityLog` (CEF),
`OfficeActivity`, `SecurityAlert`, `SecurityIncident`, `ThreatIntelligenceIndicator`,
`BehaviorAnalytics` (UEBA), `Heartbeat`, `Watchlist`.

> **The single easiest mark to lose:** picking `SecurityEvent` when the question is about a Defender
> for Endpoint process creation (`DeviceProcessEvents`), or `SigninLogs` when it's an on-prem logon
> (`IdentityLogonEvents` or `SecurityEvent` 4624). Learn the table→source mapping.

### 2.2 Custom detection rules from a hunting query
Once a query proves useful: **Advanced hunting → Create detection rule**.
- Frequency: continuous (NRT), 1h, 3h, 12h, 24h.
- The query **must return** `Timestamp`, `ReportId`, and at least one entity column
  (`DeviceId`, `DeviceName`, `AccountObjectId`, `AccountSid`, `RecipientEmailAddress`, `SHA1`…).
- The rule can take **actions**: isolate device, run AV scan, collect investigation package, restrict
  app execution, block/quarantine file, disable user, force password reset, move/delete email.

---

## 3. Hunting in Microsoft Sentinel

### 3.1 The Hunting page
- **Queries** tab — built-in and custom hunting queries, tagged with MITRE tactics and techniques,
  showing result counts so you can spot what's worth opening.
- **Livestream** — run a query continuously against incoming data and get notified on a hit. The
  answer to "monitor for this activity in real time *without* creating an analytics rule" — useful
  while you're validating a detection idea.
- **Bookmarks** — save interesting rows from any query with your notes and tags. A bookmark preserves
  the query, the time, and the row, and can be **added to an existing or new incident** as evidence.
  Bookmarked entities appear in the investigation graph.
- **Hunts** (the hunt object) — a structured hunt with a hypothesis (Invalidated / Validated /
  Unknown), collaborators, linked bookmarks, and notes. This is how you record hunting as a practice
  rather than an ad-hoc query.

### 3.2 Notebooks
Jupyter notebooks hosted in **Azure Machine Learning**, with the **MSTICPy** library:
- Use when you need what KQL can't do: machine learning, time-series decomposition, graph analysis,
  IP geolocation and WHOIS enrichment, TI lookups across many providers, and rich visualisation.
- Notebooks authenticate to the workspace and query it directly.
- **Sentinel MCP Server (new)** — exposes Sentinel to AI agents and notebook tooling over the Model
  Context Protocol, so a notebook or an agent can query Sentinel data and context conversationally.
  Recognise it as the AI-assisted/agentic hunting integration point.

> **Exam framing:** "Perform machine-learning-based analysis on hunting results using Python" →
> **notebooks**. "Run a query continuously and be notified of matches without creating an incident" →
> **livestream**. "Preserve a suspicious row as evidence for an incident" → **bookmark**.

### 3.3 KQL jobs on the data lake (new)
The **data lake tier** stores high-volume data cheaply but is not interactively queryable. To hunt
across it you submit a **KQL job**:
- Runs **asynchronously** over the lake data.
- Results can be **promoted into the Analytics tier** so you can then query them normally, join them
  with hot data, and build detections on them.
- Use for: year-long retrospective hunts ("has this newly disclosed indicator ever appeared?"),
  compliance investigations, and historical baselining.

### 3.4 Summary rules (new)
A scheduled rule that aggregates a verbose table into a compact **summary table**.
```
Raw: 500 GB/day of proxy logs (cheap tier, hard to query)
     ↓ summary rule, hourly
Summary: per-user, per-domain request counts and byte totals (tiny, Analytics tier)
```
Benefits: hunt and detect over long periods at low cost, and keep the raw data in a cheap tier for
drill-down. **"Retain queryable insight from high-volume logs without keeping them in the Analytics
tier"** → summary rule.

### 3.5 Sentinel Graph
A graph representation of entities and relationships across Sentinel and Defender data, supporting
path-style questions ("how could an attacker get from this exposed asset to that identity?") in the
unified portal. Related to Exposure Management's `ExposureGraph*` tables.

---

## 4. Practical hunting patterns

**Rare process (stack counting).** Frequency analysis is the highest-value hunting technique: the
attacker's tool is, by definition, rare.
```kusto
DeviceProcessEvents
| where Timestamp > ago(30d)
| summarize DeviceCount = dcount(DeviceId), Devices = make_set(DeviceName, 5)
        by FileName, FolderPath
| where DeviceCount <= 3          // rare across the estate
| order by DeviceCount asc
```

**Suspicious PowerShell.**
```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| where FileName in~ ("powershell.exe", "pwsh.exe")
| where ProcessCommandLine has_any ("-enc", "-EncodedCommand", "FromBase64String",
                                    "DownloadString", "-nop", "-w hidden", "IEX")
| project Timestamp, DeviceName, AccountName, InitiatingProcessFileName, ProcessCommandLine
| order by Timestamp desc
```

**Office spawning a shell (classic macro execution).**
```kusto
DeviceProcessEvents
| where Timestamp > ago(7d)
| where InitiatingProcessFileName in~ ("winword.exe","excel.exe","powerpnt.exe","outlook.exe")
| where FileName in~ ("cmd.exe","powershell.exe","wscript.exe","cscript.exe","mshta.exe","rundll32.exe")
| project Timestamp, DeviceName, AccountName, InitiatingProcessFileName, FileName, ProcessCommandLine
```

**LSASS access (credential dumping).**
```kusto
DeviceEvents
| where Timestamp > ago(14d)
| where ActionType == "OpenProcessApiCall"
| where FileName =~ "lsass.exe"
| where InitiatingProcessFileName !in~ ("MsMpEng.exe","csrss.exe","wininit.exe","services.exe")
| project Timestamp, DeviceName, InitiatingProcessFileName, InitiatingProcessCommandLine, AccountName
```

**Beaconing (regular-interval C2).**
```kusto
DeviceNetworkEvents
| where Timestamp > ago(3d) and isnotempty(RemoteIP)
| where RemoteIPType == "Public"
| summarize Times = make_list(Timestamp), Count = count() by DeviceName, RemoteIP, RemoteUrl
| where Count > 50
| mv-apply T = Times to typeof(datetime) on ( order by T asc | extend Delta = datetime_diff('second', T, prev(T)) )
| summarize StdDev = stdev(Delta), AvgInterval = avg(Delta), Count = max(Count) by DeviceName, RemoteIP, RemoteUrl
| where StdDev < 10 and AvgInterval > 30     // very regular = likely automated
| order by StdDev asc
```

**Impossible travel from sign-in logs.**
```kusto
SigninLogs
| where TimeGenerated > ago(7d) and ResultType == 0
| project TimeGenerated, UserPrincipalName, IPAddress, Country = tostring(LocationDetails.countryOrRegion)
| order by UserPrincipalName asc, TimeGenerated asc
| extend PrevCountry = prev(Country), PrevUser = prev(UserPrincipalName), PrevTime = prev(TimeGenerated)
| where UserPrincipalName == PrevUser and Country != PrevCountry
| extend MinutesApart = datetime_diff('minute', TimeGenerated, PrevTime)
| where MinutesApart < 240
| project TimeGenerated, UserPrincipalName, PrevCountry, Country, MinutesApart, IPAddress
```

**Newly created accounts added to privileged groups.**
```kusto
IdentityDirectoryEvents
| where Timestamp > ago(30d)
| where ActionType in ("Group Membership changed", "Account created")
| where AdditionalFields has_any ("Domain Admins", "Enterprise Admins", "Administrators")
| project Timestamp, ActionType, TargetAccountUpn, AccountUpn = AccountDisplayName, AdditionalFields
```

**Matching logs against a watchlist.**
```kusto
let highValue = _GetWatchlist('HighValueAssets') | project SearchKey;
DeviceLogonEvents
| where Timestamp > ago(1d)
| where DeviceName in (highValue)
| where LogonType == "RemoteInteractive"
| summarize Logons = count() by DeviceName, AccountName, RemoteIP
```

---

## 5. From hunt to detection — the promotion path

1. Query proves valuable and the false-positive rate is acceptable.
2. **Sentinel:** Hunting query → *Create analytics rule*; add entity mapping, tactics, scheduling,
   thresholds, incident settings, automation.
   **Defender XDR:** Advanced hunting → *Create detection rule*; ensure `Timestamp` + `ReportId` +
   an entity column; choose frequency and actions.
3. Tune with a watchlist allowlist rather than hardcoded exclusions, so the exception list is
   maintainable.
4. Document the hypothesis and outcome in the **hunt** object.

---

## 6. Domain 3 self-check

1. What distinguishes a hunt from an investigation?
2. Which table holds process creation events from Defender for Endpoint?
3. Which table holds Entra ID interactive sign-ins?
4. Livestream vs analytics rule — when do you use each?
5. What does a bookmark preserve, and where can it be attached?
6. When would you use a notebook instead of KQL?
7. What is a KQL job and which tier does it run against?
8. What problem does a summary rule solve?
9. What three columns must a Defender XDR custom detection return?
10. Why is stack counting (rare-value analysis) so effective?

Next: [KQL Cookbook](04-kql-cookbook.md)
