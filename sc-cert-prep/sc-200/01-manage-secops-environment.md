# SC-200 Domain 1 — Manage a Security Operations Environment (40–45%)

The biggest domain. This is the engineering work behind the SOC: get the right data in, at the right
cost, with the right permissions, turned into the right detections, with the right automation.

---

## 1. The platform, in one picture

```
        SIGNAL SOURCES                       CORRELATION                OPERATIONS
 ┌─────────────────────────────┐
 │ Defender for Endpoint       │
 │ Defender for Office 365     │
 │ Defender for Identity       │──┐
 │ Defender for Cloud Apps     │  │
 │ Entra ID Protection         │  ├──▶  Microsoft Defender XDR  ──┐
 │ Defender for Cloud          │  │      (cross-product incidents)│
 │ Defender Vulnerability Mgmt │──┘                               │
 └─────────────────────────────┘                                  ▼
 ┌─────────────────────────────┐                        Microsoft Sentinel
 │ Syslog / CEF / firewalls    │───────────────────────▶ (SIEM: custom detections,
 │ AWS, GCP, SaaS, custom apps │                          long retention, SOAR,
 │ Threat intelligence feeds   │                          non-Microsoft data)
 └─────────────────────────────┘                                  │
                                                                  ▼
                                              Unified portal: security.microsoft.com
                                              + Microsoft Security Copilot (embedded)
```

**The dividing line:** Defender XDR correlates **Microsoft** signals natively into incidents. Sentinel
adds **everything else**, plus custom detections, long retention, and automation. They now share one
portal and one incident queue.

---

## 2. Microsoft Defender XDR configuration

### 2.1 The workloads

| Product | Protects | Key signals |
|---|---|---|
| **Defender for Endpoint (MDE)** | Devices | Process, network, file, registry, logon events; EDR detections |
| **Defender for Office 365 (MDO)** | Email and collaboration | Phish/malware verdicts, Safe Links/Safe Attachments, user-reported messages |
| **Defender for Identity (MDI)** | On-prem AD / Entra ID | Lateral movement paths, DCSync, Golden Ticket, reconnaissance |
| **Defender for Cloud Apps (MDCA)** | SaaS apps | Shadow IT discovery, session control, OAuth app governance |
| **Defender Vulnerability Management** | Software/config exposure | CVEs, misconfigurations, exposure score |
| **Defender for Cloud** | Azure/AWS/GCP workloads | Workload alerts, posture |

### 2.2 Settings you're expected to configure

**Alert tuning and suppression**
- **Alert tuning** (formerly alert suppression rules) — create a rule with conditions (file, folder,
  IP, device, command line) that hides or resolves matching alerts. Scope to **a single device** or
  **all devices in the organisation** — that scope choice is examinable.
- **Alert correlation** — Defender XDR automatically groups related alerts into one incident by shared
  entities. You can **manually link/merge incidents** too.
- **Email notifications** — separate configurations for **incidents**, **actions** (remediation
  results), **threat analytics**, and **vulnerabilities**. Each can be scoped by device group,
  severity, and tenant.

**Device groups (MDE)**
- Rank-ordered rules matching device name, domain, tag, or OS. **First matching rule wins.**
- Each group sets an **automation level** and an **Entra group** for RBAC access.

**Automation levels for automated investigation and response (AIR)** — memorise this list:

| Level | Behaviour |
|---|---|
| **Full — remediate threats automatically** | Acts without approval. Recommended default |
| **Semi — require approval for any remediation** | Every action queued for an analyst |
| **Semi — require approval for core folders remediation** | Auto-remediates outside OS core folders; asks for those |
| **Semi — require approval for non-temp folders remediation** | Auto-remediates in temp folders only |
| **No automated response** | Investigation only. Strongly discouraged |

Pending actions live in the **Action center**, which also holds the **history** of completed actions —
that's where you go to **undo** a remediation.

**Advanced features to know:** live response, "allow or block file", custom network indicators, tamper
protection, EDR in block mode, web content filtering, and **device discovery** (standard vs basic).

**Custom detection rules (Defender XDR)** — a saved advanced-hunting KQL query, run on a frequency
(continuous NRT, 1h, 3h, 12h, 24h), that generates alerts **and can take actions** (isolate device,
run AV scan, collect investigation package, disable user, block file, quarantine email). The query
**must return** `Timestamp`, `ReportId`, and an entity column (`DeviceId`, `AccountObjectId`, etc.).
That schema requirement is a favourite question.

### 2.3 Defender XDR RBAC (Unified RBAC)

The modern model replaces per-product permissions with one system at
**security.microsoft.com → Permissions → Microsoft Defender XDR Unified RBAC**:
- Create a **custom role** → choose permissions (Security operations, Security posture, Authorization
  and settings) at **read** or **manage** granularity → assign to Entra groups → scope to **data
  sources** (device groups, users, etc.).
- **Unified RBAC must be activated per workload** (Endpoint, Office 365, Identity, Cloud Apps, Secure
  score) — until you activate it, the legacy model still governs. That activation step is examinable.

---

## 3. Microsoft Sentinel: workspace and access

### 3.1 Workspace design

Sentinel is an offering **on top of a Log Analytics workspace**. Design questions:
- **How many workspaces?** One is usually right. Use multiple for: data residency/sovereignty
  requirements, separate billing/ownership boundaries, or MSSP multi-tenant.
- **Cross-workspace query:** `workspace("prod-ws").SecurityEvent | ...` — and `union` across workspaces.
- **Cross-tenant:** **Azure Lighthouse** delegates access so an MSSP sees many tenants in one view.
- Region choice affects **egress cost** and residency.

### 3.2 RBAC in Sentinel

| Role | Can |
|---|---|
| **Microsoft Sentinel Reader** | View data, incidents, workbooks |
| **Microsoft Sentinel Responder** | Reader + manage incidents (assign, change status, add comments) |
| **Microsoft Sentinel Contributor** | Responder + create/edit analytics rules, workbooks, and other artefacts |
| **Microsoft Sentinel Playbook Operator** | List, view, and **manually run** playbooks |
| **Microsoft Sentinel Automation Contributor** | Lets **Sentinel itself** run playbooks (granted on the playbook resource group) |
| **Logs Analytics Reader/Contributor** | Underlying workspace data access |

Finer-grained options:
- **Resource-context RBAC** — a user who has access to an Azure resource can query *that resource's*
  logs in the workspace without having workspace-wide access. Good for giving app owners their own data.
- **Table-level RBAC** — grant or deny access to specific tables.

> **Exam trap:** Sentinel Responder cannot create analytics rules. Playbook Operator cannot *attach* a
> playbook to an automation rule. Match the verb in the stem to the role.

### 3.3 Data connectors

| Category | Examples | Mechanism |
|---|---|---|
| **Microsoft service-to-service** | Defender XDR, Entra ID, Azure Activity, Defender for Cloud, Office 365 | Native, no agent |
| **Agent-based** | Windows Security Events, Syslog, CEF, custom text logs | **Azure Monitor Agent + data collection rules** |
| **Codeless / API polling** | Many SaaS (Okta, Salesforce, Workday…) | CCP connectors from Content Hub |
| **Custom** | Anything | **Logs Ingestion API** (custom tables end in `_CL`), Logstash, Functions |
| **Threat intelligence** | MDTI, TAXII 2.x servers, TI upload API | Fills `ThreatIntelligenceIndicator` |

**Data collection rules (DCRs)** are the modern collection control point:
- Define **what** to collect (for Windows Security Events: *All events*, *Common*, *Minimal*, or a
  custom **XPath** filter), **where** to send it, and optionally a **transformation**.
- **Ingestion-time transformations** are KQL fragments (`source | where ... | project ...`) that filter
  or reshape data **before it is billed**. The correct answer to "reduce ingestion cost but keep the
  fields we need". They can also route to different tables, and normalise into **ASIM**.
- **CEF/Syslog** collection needs the **AMA on a Linux forwarder** machine that other appliances send to.

**Custom log tables** — create a table ending in `_CL`, define its schema, and send via the Logs
Ingestion API through a DCR + data collection endpoint.

### 3.4 Content hub, solutions and normalisation

- **Content hub** — install *solutions* (packages) per product: connectors + analytics rule templates +
  hunting queries + workbooks + playbooks + parsers. "Deploy prebuilt detections for Palo Alto" →
  install the Palo Alto solution.
- **ASIM (Advanced Security Information Model)** — normalising parsers giving vendor-neutral schemas
  (`_Im_ProcessCreate`, `_Im_Dns`, `_Im_NetworkSession`, `_Im_Authentication`, `_Im_WebSession`). A
  detection written against an ASIM parser works across every vendor that has a parser, which is why
  Microsoft ships many rules that way.
- **Watchlists** — reference data (VIP users, terminated employees, allowlisted IPs, asset criticality).
  Use `_GetWatchlist('HighValueAssets')` in KQL, or the built-in watchlist templates.

---

## 4. Analytics rules

### 4.1 The types (again — this is worth double marks across both exams)

| Type | Use for |
|---|---|
| **Microsoft security** | Turn another Microsoft product's alerts into Sentinel incidents |
| **Scheduled query** | Your KQL, on a schedule. The workhorse |
| **NRT** | ~1 minute latency; single query, limited aggregation |
| **Fusion** | ML multistage attack correlation across products |
| **ML Behavior Analytics** | Microsoft-authored ML (anomalous RDP/SSH logins) |
| **Anomaly** | Tunable ML models; can be run in flight and tuned |
| **Threat intelligence** | Match logs against TI indicators |

### 4.2 Configuring a scheduled rule — every setting is examinable

**General:** name, description, **MITRE ATT&CK tactics and techniques**, severity, status.

**Rule logic:**
- The **KQL query**.
- **Entity mapping** — map query columns to entity types (Account, Host, IP, URL, FileHash, Process,
  Malware, CloudApplication…). **This is what makes the investigation graph work** and what lets
  incidents group by entity. Skipping it is the most common real-world mistake and an exam favourite.
- **Custom details** — surface arbitrary columns onto the alert so an analyst sees them without
  drilling in.
- **Alert details** — dynamically build the alert name/description from query columns.
- **Query scheduling**: run every *N*; look up data from the last *N*. **The lookback should be ≥ the
  frequency**, or you will miss events; overlapping slightly is normal and safe.
- **Alert threshold**: generate an alert when the number of results is greater than *N*.
- **Event grouping**: *Group all events into a single alert* (default) vs *Trigger an alert for each event*
  (max 150 alerts). Choose per-event when each row is separately actionable.
- **Suppression**: stop running the query for *N* hours after an alert fires. Use with care — it
  suppresses real detections too.

**Incident settings:** create incidents from alerts (yes/no), and **alert grouping** — group alerts
into a single incident when they share **all entities / selected entities / all matching properties**,
within a time window (up to 7 days). Optionally reopen a closed incident if a matching alert recurs.

**Automated response:** attach automation rules and playbooks.

### 4.3 Tuning noisy rules — the options, in order of preference
1. Refine the **KQL** (exclude known-good, add a watchlist allowlist join).
2. Raise the **threshold** or change **event grouping**.
3. Use an **automation rule** to auto-close matching incidents (keeps the data, kills the noise).
4. **Suppression** — last resort, because it blinds you for the window.

---

## 5. Automation

### 5.1 Automation rules
Trigger: **when an incident is created**, **when an incident is updated**, or **when an alert is created**.
Conditions on properties (title, severity, tactics, entities, custom details, analytics rule name).
Actions: **change status**, **change severity**, **assign owner**, **add tags**, **run a playbook**.
Ordered by a numeric **order** value; all matching rules run in order.

> Use them for: auto-triage (assign by tactic), auto-close known false positives, standardising
> severity, and as the *trigger layer* in front of playbooks.

### 5.2 Playbooks
Azure **Logic Apps** with a Sentinel trigger:
- **Incident trigger** — receives the whole incident (all alerts, all entities). For orchestration.
- **Alert trigger** — a single alert.
- **Entity trigger** — run manually from an entity in the investigation graph ("enrich this IP").

Common patterns: post to Teams/Slack, create a ServiceNow/Jira ticket and write the ticket ID back to
the incident, look up an IP in VirusTotal, **disable a user in Entra ID**, **isolate a device via
Defender XDR**, block an IP on the firewall, request approval by email before acting.

**Permissions checklist for a playbook that actually works:**
1. **Microsoft Sentinel Automation Contributor** on the playbook's **resource group** (so Sentinel may
   invoke it).
2. The playbook's **managed identity** needs rights on the target system (Entra role/Graph permission
   to disable a user; Sentinel Responder to update the incident).
3. The user attaching it needs **Sentinel Contributor** (or **Playbook Operator** to run it manually).

---

## 6. Data retention, tiers and cost — new emphasis

### 6.1 The tiers

| Tier | Query | Retention | Cost | Use for |
|---|---|---|---|---|
| **Analytics** | Full KQL, used by analytics rules | Interactive 30 d–2 y | Highest | Detection-relevant data |
| **Basic / Auxiliary** | Reduced KQL, 8-day interactive window | then long-term | Low ingestion | Verbose, low-value logs (firewall, proxy, NetFlow) |
| **Data lake** | **Asynchronous KQL jobs**; promotable to Analytics | Years | Lowest | Historical hunting, compliance |
| **Long-term retention / archive** | **Search jobs** or **restore** first | Up to 12 years | Lowest | Legal/regulatory hold |
| **XDR retention** | Defender advanced hunting tables | 30 days default | Included | Native Defender data |

**Search job** — runs an asynchronous KQL search over archived data and writes the results into a new
`*_SRCH` table you can then query normally. **Restore** — rehydrates a table for a time range into
`*_RST` for full interactive query. Know the difference: search job = results table; restore = the
whole table back, briefly, and more expensively.

### 6.2 Cost controls, in the order you should reach for them
1. **Filter at collection** — DCR XPath filters and **ingestion-time transformations**.
2. **Choose the right tier** — put verbose logs in Basic/Auxiliary or the data lake.
3. **Commitment tiers** — commit to 100/200/300+ GB/day for a discount over pay-as-you-go.
4. **Table-level retention** — shorten retention on tables that don't need two years.
5. **Summary rules** — aggregate verbose data into a small summary table on a schedule, keep the
   summary hot and the raw data cheap. (See Domain 3.)
6. Free data: Defender XDR tables via the connector, and 500 MB/day/server with Defender for Servers P2.

### 6.3 SOC optimisation
A Sentinel feature that generates two kinds of recommendation:
- **Coverage optimisations** — "you are ingesting this data but have no detections using it; here are
  rules to add", mapped to MITRE ATT&CK and to threat scenarios.
- **Cost/value optimisations** — "this table costs X per month and is used by no rule, workbook, or
  query; move it to a cheaper tier or stop ingesting it".

> **Exam framing:** "Identify ingested data that provides no detection value" → **SOC optimisation**.
> Not a workbook, not the usage dashboard alone.

### 6.4 Health and audit
- **SentinelHealth** table — connector health, analytics rule run failures, playbook failures.
- **SentinelAudit** table — who changed which rule, when.
- Enable both via Settings → Auditing and health monitoring. "Why did this rule stop producing alerts?"
  → SentinelHealth.

---

## 7. Threat intelligence

- Ingest via **TAXII 2.x** connectors, the **TI upload API**, **Microsoft Defender Threat Intelligence
  (MDTI)** connector, or manual indicator entry.
- Indicators land in `ThreatIntelligenceIndicator`.
- **Threat intelligence analytics rules** match indicators against your logs automatically.
- Indicators have a **confidence** score, a **validity window**, and can be tagged.
- **Threat analytics** (Defender XDR) is different — it is Microsoft's curated **reports** on active
  campaigns, with an exposure assessment telling you how many of your devices are affected and which
  mitigations are missing.

---

## 8. Domain 1 self-check

1. Which automation level auto-remediates everywhere except OS core folders?
2. What three columns must a Defender XDR custom detection query return?
3. Which Sentinel role can create analytics rules — Responder or Contributor?
4. Which mechanism reduces ingestion cost *before billing*?
5. What breaks if you don't configure entity mapping on an analytics rule?
6. Which rule type runs every minute?
7. Search job vs restore — what does each produce?
8. Which feature identifies ingested tables that no detection uses?
9. Which two permissions must exist for a playbook to disable an Entra user?
10. Which table tells you an analytics rule has been failing?

Next: [Domain 2 — Respond to Security Incidents](02-respond-to-incidents.md)
