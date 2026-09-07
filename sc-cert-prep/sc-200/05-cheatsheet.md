# SC-200 Cheat Sheet — Night-Before Review

---

## 1. Keyword → answer

| Stem says | Answer |
|---|---|
| "detect within one minute" | **NRT analytics rule** |
| "correlate low-fidelity signals into a multistage attack" | **Fusion** |
| "create incidents from Defender for Cloud alerts" | **Microsoft security** analytics rule |
| "close informational incidents automatically" | **Automation rule** (no playbook) |
| "create a ServiceNow ticket / disable a user / isolate a device automatically" | **Playbook** (Logic App) via an automation rule |
| "reduce ingestion cost, keep required fields" | **DCR ingestion-time transformation** / XPath filter |
| "keep high-volume logs cheaply but still queryable long-term" | **Data lake tier + KQL jobs** |
| "retain a queryable summary of verbose logs" | **Summary rule** |
| "query archived data asynchronously and get a results table" | **Search job** (`*_SRCH`) |
| "make an archived table fully interactive again" | **Restore** (`*_RST`) |
| "find ingested data no detection uses" | **SOC optimisation** |
| "why did this rule stop alerting?" | **SentinelHealth** table |
| "who changed this analytics rule?" | **SentinelAudit** table |
| "monitor for activity in real time without creating an incident" | **Livestream** |
| "preserve a query result as evidence on an incident" | **Bookmark** |
| "machine learning / Python analysis of hunt results" | **Notebook** (MSTICPy) |
| "AI agents / MCP-based hunting integration" | **Sentinel MCP Server** |
| "vendor-neutral detection across many firewall products" | **ASIM parser** |
| "reference list of VIP users to use in queries" | **Watchlist** |
| "prebuilt connectors + rules for a product" | **Content hub solution** |
| "the investigation graph is empty" | Missing **entity mapping** on the rule |
| "an MSSP must see many tenants" | **Azure Lighthouse** |
| "app owner should see only their resource's logs" | **Resource-context RBAC** |
| "block a file across the whole organisation" | **Custom indicator** (file hash, Block) |
| "remove mail after delivery when the verdict changes" | **ZAP** |
| "prevent all non-Microsoft-signed apps running on a device" | **Restrict app execution** |
| "gather forensic artefacts before reimaging" | **Collect investigation package** |
| "attacker still has valid tokens after a password reset" | **Revoke sessions / refresh tokens** |
| "undo an automated remediation" | **Action center → History** |
| "curated report on an active campaign + our exposure" | **Threat analytics** (Defender XDR) |
| "match our logs against IOC feeds automatically" | **Threat intelligence analytics rule** |
| "per-entity behavioural baseline and priority score" | **UEBA** (`BehaviorAnalytics`) |
| "summarise this incident / explain this script" | **Embedded Security Copilot** |
| "autonomously triage user-reported phishing" | **Security Copilot phishing triage agent** |

---

## 2. Table → data source

| Data | Table |
|---|---|
| Endpoint process creation | `DeviceProcessEvents` |
| Endpoint network connections | `DeviceNetworkEvents` |
| Endpoint file activity | `DeviceFileEvents` |
| Endpoint registry | `DeviceRegistryEvents` |
| Endpoint logons | `DeviceLogonEvents` |
| Misc endpoint security events (AMSI, WMI, LSASS access) | `DeviceEvents` |
| Email delivery | `EmailEvents` |
| Email attachments / URLs | `EmailAttachmentInfo` / `EmailUrlInfo` |
| Safe Links clicks | `UrlClickEvents` |
| Post-delivery actions (ZAP) | `EmailPostDeliveryEvents` |
| On-prem AD / MDI logons | `IdentityLogonEvents` |
| AD reconnaissance queries | `IdentityQueryEvents` |
| Directory changes | `IdentityDirectoryEvents` |
| SaaS app activity | `CloudAppEvents` |
| **Entra ID interactive sign-ins** | `SigninLogs` |
| Entra ID directory audit | `AuditLogs` |
| Azure control plane | `AzureActivity` |
| Windows events via AMA | `SecurityEvent` |
| Syslog / CEF | `Syslog` / `CommonSecurityLog` |
| M365 workload activity | `OfficeActivity` |
| Alerts / incidents in Sentinel | `SecurityAlert` / `SecurityIncident` |
| Threat intel indicators | `ThreatIntelligenceIndicator` |
| UEBA | `BehaviorAnalytics` |
| Agent connectivity | `Heartbeat` |
| Custom | `<Name>_CL` |

---

## 3. KQL quick reference

| Need | Operator |
|---|---|
| Filter | `where` |
| Whole-word match (fast) | `has`, `has_any`, `has_all` |
| Substring match (slow) | `contains` |
| Case-insensitive equality | `=~` |
| Add a column | `extend` |
| Choose columns | `project`, `project-away`, `project-rename` |
| Aggregate | `summarize ... by ...` |
| Unique count | `dcount()` |
| Latest full row per key | `arg_max(Time, *)` |
| Time buckets | `bin(Timestamp, 1h)` |
| Combine rows | `union` |
| Combine columns | `join` |
| Find absence | `join kind=leftanti` |
| Highest N | `top N by Col desc` |
| Sample N | `take N` |
| Expand an array | `mv-expand` |
| Compare to previous row | `order by ...` then `prev()` |
| Variables | `let x = ...;` |
| Chart | `render timechart` |

**`has` vs `contains`:** `"malevolent" has "evil"` → false. `"malevolent" contains "evil"` → true.
**`take` vs `top`:** `take` samples; `top` sorts first.
**Join performance:** smaller table on the left.

---

## 4. Analytics rule types

| Type | Latency | Purpose |
|---|---|---|
| Microsoft security | Immediate | Mirror another Microsoft product's alerts |
| Scheduled query | Minutes–hours | Custom KQL detections |
| **NRT** | **~1 minute** | Low-latency detections |
| Fusion | Hours | ML multistage correlation |
| ML Behavior Analytics | Scheduled | Microsoft ML (anomalous SSH/RDP) |
| Anomaly | Scheduled | Tunable ML |
| Threat intelligence | Scheduled | IOC matching |

**Rule config checklist:** query · **entity mapping** · custom details · alert details · frequency ≤
lookback · threshold · event grouping · incident creation · alert grouping · suppression · automation.

---

## 5. Roles

**Sentinel:** Reader (view) < Responder (manage incidents) < Contributor (create rules).
**Playbook Operator** runs playbooks manually. **Automation Contributor** lets *Sentinel* run them
(granted on the playbook's resource group).

**Defender XDR Unified RBAC:** custom roles with read/manage permissions across Security operations,
Security posture, and Authorization & settings, scoped to data sources. **Must be activated per
workload** before it takes effect.

---

## 6. Response actions by product

| Product | Actions |
|---|---|
| **MDE** | Isolate (full/selective), restrict app execution, AV scan, collect investigation package, live response, stop and quarantine file, add indicator, contain unmanaged device |
| **Entra / MDI** | Disable user, revoke sessions, force password reset, confirm compromised, mark safe |
| **MDO** | Soft/hard delete, move to junk/inbox, purge, submit to Microsoft, Tenant Allow/Block List, ZAP |
| **MDCA** | Suspend user in app, revoke OAuth consent, session policy, sanction/unsanction |
| **Defender for Cloud** | Recommendation Fix/Enforce, workflow automation, JIT |

---

## 7. Retention tiers

| Tier | Query method | Cost |
|---|---|---|
| Analytics | Full KQL, used by rules | Highest |
| Basic / Auxiliary | Reduced KQL, 8-day interactive | Low |
| Data lake | **KQL jobs** (async), promotable | Lowest |
| Archive / long-term | **Search job** or **restore** | Lowest |
| XDR retention | Advanced hunting, 30 days default | Included |

Cost levers, in order: filter at collection → right tier → commitment tier → table retention →
summary rules.

---

## 8. Automation levels (MDE device groups)

Full (auto) · Semi — all remediation needs approval · Semi — core folders need approval ·
Semi — non-temp folders need approval · No automated response.

Pending actions and undo live in the **Action center**.

---

## 9. Exam-day tactics

1. **"What should you do first?"** → the least destructive step that preserves evidence. Contain
   before eradicate; collect before wipe; revoke tokens before you assume a password reset is enough.
2. **Yes/No series** → read the whole scenario on screen one. You cannot go back.
3. **KQL completion** → identify the *intent* first (filter? aggregate? find absence?), then pick the
   operator. Check what columns later pipes need before choosing `project`.
4. **Product-mismatch distractors** → a correct-sounding action attached to the wrong product is the
   most common wrong answer in this exam. "ZAP" is MDO only; "isolate" is MDE only.
5. **Mark and move** at 3 minutes.
6. When two answers both work, prefer the one that **keeps the data** (automation rule auto-close)
   over the one that **blinds you** (suppression).
