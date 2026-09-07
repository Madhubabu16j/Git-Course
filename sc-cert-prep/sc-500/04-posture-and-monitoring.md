# SC-500 Domain 4 — Manage and Monitor Security Posture (20–25%)

Three tiers, and knowing which tier a question is about resolves most of the domain:

```
POSTURE      Microsoft Defender for Cloud   →  "What is misconfigured or exposed?"  (CSPM)
PROTECTION   Defender for Cloud workload plans →  "Something is attacking it."      (CWPP)
OPERATIONS   Microsoft Sentinel + Defender XDR →  "Collect, correlate, investigate, respond." (SIEM/XDR)
ASSIST       Microsoft Security Copilot        →  AI-assisted investigation across all of the above
```

---

## 1. Microsoft Defender for Cloud — the two halves

### 1.1 CSPM (posture) — free tier vs Defender CSPM

| Capability | Foundational CSPM (**free**) | **Defender CSPM** (paid) |
|---|---|---|
| Secure score & recommendations | ✔ | ✔ |
| Asset inventory | ✔ | ✔ |
| MCSB compliance dashboard | ✔ | ✔ |
| Multicloud connectors (AWS/GCP) | ✔ | ✔ |
| **Attack path analysis** | ✘ | **✔** |
| **Cloud security explorer** (graph query) | ✘ | **✔** |
| **Agentless vulnerability & secret scanning** | ✘ | ✔ |
| **Sensitive data discovery** (Purview-powered) | ✘ | ✔ |
| **AI security posture management (AI-SPM)** | ✘ | ✔ |
| **DevOps security posture** | ✘ | ✔ |
| **Governance rules** (assign owners & due dates) | ✘ | ✔ |
| **EASM insights** | ✘ | ✔ |

> **Exam shortcut:** if the stem says **attack path**, **cloud security explorer**, **sensitive data
> discovery**, or **AI-SPM**, the answer requires **Defender CSPM**, not the free tier.

### 1.2 Secure score

- Computed from **security controls** (groups of related recommendations), each worth a maximum
  number of points. **A control only awards points when *every* resource in it is healthy** —
  partially completing a control gives partial credit proportional to healthy resources, but the
  control's full value needs all of them.
- Score is `current points / max points`, expressed as a percentage, rolled up across subscriptions.
- **Exempt** a resource (with a justification: *waiver* or *mitigated*) to remove it from scoring.
- **Enforce/Deny** on a recommendation converts it into an Azure Policy `deny` or `DeployIfNotExists`
  — the bridge between "recommendation" and "prevention".

### 1.3 Recommendations, MCSB and custom standards

- The **Microsoft Cloud Security Benchmark (MCSB)** is assigned to every subscription by default and
  is the source of the default recommendations. Control families: Network Security, Identity
  Management, Privileged Access, Data Protection, Asset Management, Logging & Threat Detection,
  Incident Response, Posture & Vulnerability Management, Endpoint Security, Backup & Recovery,
  DevOps Security, Governance & Strategy.
- Add **regulatory standards** (PCI DSS 4.0, ISO 27001, NIST 800-53 R5, CIS, SOC 2, HIPAA) — each is
  a policy initiative; the compliance dashboard renders their policy compliance.
- **Custom standards** and **custom recommendations** (KQL-based over the security graph, for Defender
  CSPM) let you assess your own rules.
- **Governance rules** assign an owner and a **remediation due date** to recommendations, with email
  escalation — the answer to "make teams accountable for their own findings".

### 1.4 Workload protection plans (CWPP) — the full list

| Plan | Protects |
|---|---|
| Defender for **Servers** (P1/P2) | Windows/Linux VMs, Arc machines |
| Defender for **Storage** | Blob/Files/Data Lake — malware scanning, sensitive data exposure |
| Defender for **Databases** | Azure SQL, SQL on VMs, open-source RDBs, Cosmos DB |
| Defender for **Containers** | AKS, ACR, Arc-enabled Kubernetes, EKS, GKE |
| Defender for **App Service** | Web app attacks, web shells, dangling DNS |
| Defender for **Key Vault** | Anomalous vault access |
| Defender for **Resource Manager** | Suspicious control-plane operations, exploitation toolkits |
| Defender for **APIs** | APIM-published APIs |
| Defender for **AI Services** | Foundry / Azure OpenAI runtime threats |
| Defender **CSPM** | The posture capabilities above |

### 1.5 Multicloud connectors

Connect **AWS accounts** and **GCP projects** to Defender for Cloud:
- Authentication is **role-/identity-federation based** (an AWS IAM role with an OIDC trust to
  Microsoft, or a GCP workload identity federation) — **not** long-lived access keys.
- Onboard a **management account / organisation** (AWS Organizations, GCP organisation) to
  auto-onboard members, rather than one account at a time. That's the "at scale" answer.
- Brings AWS/GCP resources into the same **secure score, recommendations, attack paths, and
  compliance dashboards**, and enables Defender for Servers/Containers/Databases on them via Arc.
- **CIEM** (Permissions Management) also spans all three clouds.

### 1.6 Attack path analysis and cloud security explorer

The **cloud security graph** models resources, identities, network exposure, and data sensitivity as
a graph. Two consumers:
- **Attack path analysis** — pre-computed, ranked chains, e.g. *"Internet-exposed VM with a critical
  RCE vulnerability has a managed identity with Contributor on a subscription containing sensitive
  storage."* Fixing one node ("choke point") kills many paths.
- **Cloud security explorer** — you build the query: *"show me all internet-exposed VMs with high
  severity vulnerabilities that can authenticate to a storage account containing sensitive data."*

> **Exam framing:** "Proactively identify which single fix eliminates the most risk" → **attack path
> analysis** (Defender CSPM). "Ad-hoc question about relationships across the estate" → **cloud
> security explorer**.

## 2. Defender EASM — External Attack Surface Management

Answers a different question from everything above: **"what do we own that we don't know about?"**
- Starts from seeds (domains, IP blocks, ASNs, org names) and **recursively discovers** internet-facing
  assets: hosts, domains, IP addresses, SSL certificates, ASNs, pages — including shadow IT and
  forgotten assets in unmanaged subscriptions.
- Reports on expiring/weak certificates, exposed services, CVEs, and OWASP-style findings on
  discovered web assets.
- **It is an outside-in, unauthenticated view.** Defender for Cloud is inside-out and only sees what
  you have onboarded. That contrast is the exam point.
- Data can be exported to Log Analytics/Sentinel for correlation.

## 3. Microsoft Sentinel — for SC-500 depth

SC-500 tests Sentinel as an *engineer* configures it. (SC-200 goes far deeper — see
[`../sc-200/01-manage-secops-environment.md`](../sc-200/01-manage-secops-environment.md).)

### 3.1 Workspace design
- Sentinel runs **on a Log Analytics workspace**. Design decisions: number of workspaces (one is
  usually right; multiple for data residency, regulatory separation, or MSSP tenants), region
  (egress cost), and **RBAC**.
- **Cross-workspace queries**: `workspace("other-ws").SecurityEvent`. **Lighthouse** for cross-tenant.
- Sentinel-specific roles: **Microsoft Sentinel Reader / Responder / Contributor**, plus
  **Playbook Operator** and **Automation Contributor**. All sit on top of Log Analytics roles.
- **Resource-context RBAC** and **table-level RBAC** let you show a team only their own rows/tables.

### 3.2 Data connectors — the categories to recognise

| Type | Examples | Notes |
|---|---|---|
| Native service-to-service | Microsoft Defender XDR, Entra ID logs, Azure Activity, Defender for Cloud, Office 365 | Point-and-click |
| **Azure Monitor Agent (AMA) + Data Collection Rules (DCR)** | Windows Security Events, Syslog, CEF, custom text logs | **DCRs are the modern collection mechanism** — they define what to collect and where to send it |
| **Codeless Connector Platform / API polling** | Many SaaS products | |
| **Logstash / Logs Ingestion API** | Anything custom | Custom tables must end in `_CL` |
| Threat intelligence | TAXII 2.x, TI upload API, MDTI | Populates `ThreatIntelligenceIndicator` |

**Windows Security Events via DCR** is explicitly examinable: you choose a preset (All events /
Common / Minimal) or an **XPath** custom filter, which controls both fidelity and cost.

### 3.3 Analytics rule types

| Type | What it does |
|---|---|
| **Microsoft security** | Auto-creates Sentinel incidents from another Microsoft product's alerts (Defender for Cloud, Defender XDR, Entra ID Protection) |
| **Scheduled query** | Your KQL, on a schedule, with a threshold. The workhorse |
| **NRT (near-real-time)** | Runs every minute, single query, minimal aggregation. For "detect within a minute" |
| **Fusion** | ML correlation of low-fidelity signals across products into a multistage attack incident. On by default |
| **ML Behavior Analytics** | Microsoft-authored ML (e.g. anomalous SSH/RDP login) |
| **Anomaly** | Customisable ML models; can be tuned in flight |
| **Threat intelligence** | Matches your logs against TI indicators |

Key configuration you should know: query scheduling and lookback, **event grouping** (single alert per
result set vs an alert per row), **alert enrichment** (entity mapping, custom details, alert details),
**incident settings** (create incidents; **group related alerts** into one incident by entity within a
time window), and **suppression** (stop running for N hours after a hit).

### 3.4 Automation: automation rules vs playbooks

- **Automation rule** — the trigger and the logic *inside* Sentinel: on incident creation/update or
  alert creation, evaluate conditions, then **change severity, assign an owner, add tags, close the
  incident, or run a playbook**. Ordered by priority; can be used purely to suppress noise without any
  Logic App at all.
- **Playbook** — an **Azure Logic App** workflow (Sentinel incident/alert/entity trigger) that performs
  the action: post to Teams, create a ServiceNow ticket, disable a user in Entra ID, isolate a device
  via Defender XDR, block an IP on the firewall.
- Playbooks need permissions: the **Microsoft Sentinel Automation Contributor** role must be granted
  on the playbook's resource group, and the playbook's own **managed identity** needs rights on
  whatever it acts upon.

> **Exam trap:** "Automatically close informational incidents" → an **automation rule** alone. You do
> not need a playbook. Playbooks are only for acting on things **outside** Sentinel.

### 3.5 Data retention and tiers — memorise the four

| Tier | Query behaviour | Typical use | Cost |
|---|---|---|---|
| **Analytics** | Full KQL, full speed, used by analytics rules | Detection-relevant data | Highest |
| **Basic / Auxiliary** | Reduced KQL (no joins/unions on some), 8-day interactive retention | High-volume, low-value logs (firewall, NetFlow) | Low |
| **Data lake** | Long-term, query via KQL **jobs** (asynchronous), promotable back to Analytics | Historical hunting, compliance | Lowest |
| **Archive / long-term retention** | Not directly queryable; **search jobs** or **restore** required | Compliance retention up to 12 years | Lowest |

Interactive retention is configurable per table (30 days–2 years; 90 days free for Sentinel-enabled
workspaces on many tables), then data rolls to long-term retention. **Commitment tiers** (100 GB/day
etc.) cut ingestion cost versus pay-as-you-go — the answer to "reduce Sentinel cost without losing data".

### 3.6 Workbooks, watchlists, content hub

- **Workbooks** — visualisation only. Not detection.
- **Watchlists** — reference lists (VIP users, terminated employees, approved IP ranges) usable in KQL
  via `_GetWatchlist('name')`. Good for enrichment and for allowlisting in detections.
- **Content hub** — the marketplace of solutions: packaged connectors, analytics rules, workbooks,
  playbooks, and hunting queries per product. "Deploy pre-built detections for AWS" → content hub solution.

## 4. Microsoft Security Copilot

- **Standalone** portal experience plus **embedded** experiences in Defender XDR, Sentinel, Intune,
  Entra, Purview, and Defender for Cloud.
- Billed in **Security Compute Units (SCUs)**, provisioned hourly, with overage settings — capacity
  planning is an engineering task and therefore examinable.
- **Plugins** — Microsoft products, third-party (ServiceNow, Jamf, etc.), custom via **API plugins**
  or **KQL plugins**; plus **Logic Apps** and file uploads as knowledge sources.
- **Promptbooks** — saved, parameterised multi-step prompt sequences (e.g. "incident investigation",
  "script analysis") for repeatable workflows.
- Typical uses on this exam: summarise an incident, explain a malicious PowerShell script, translate
  natural language to KQL, summarise a device's vulnerability posture, and generate an incident report.
- **Agents** in Security Copilot (e.g. phishing triage) automate repetitive analyst work.
- Governance: Copilot honours the **user's existing permissions** — it cannot show a user data they
  could not otherwise access. That fact answers "does Copilot create a data exposure risk?"

## 5. Where alerts flow — get this diagram right

```
Defender for Cloud (Azure/AWS/GCP workload alerts)
Defender for Endpoint / Identity / Office 365 / Cloud Apps
Entra ID Protection
        │
        ▼
Microsoft Defender XDR  ── correlates alerts into INCIDENTS across products
        │
        ▼  (Defender XDR connector — bi-directional sync)
Microsoft Sentinel      ── adds non-Microsoft data, custom detections, long retention, SOAR
```
- Sentinel and Defender XDR are now presented in a **unified portal** (security.microsoft.com).
- The **Defender XDR connector** syncs incidents *and* raw advanced hunting tables into Sentinel, and
  keeps status/ownership in sync in both directions. If a question asks how to see Defender incidents
  in Sentinel with two-way status sync, that connector is the answer.

---

## 6. Worked example

> **Scenario.** Contoso runs Azure, one AWS organisation, and 300 on-prem servers. They need: one
> compliance view against PCI DSS across all three; the ability to ask "which internet-exposed
> machine can reach our crown-jewel database?"; discovery of internet-facing assets nobody registered;
> detection of a compromised admin using SSH from an unusual country; and automatic ticket creation
> in ServiceNow with the ticket ID written back to the incident.

| Requirement | Answer |
|---|---|
| PCI DSS across Azure + AWS + on-prem | **Defender for Cloud**: AWS **organisation connector**, **Azure Arc** for the on-prem servers, then assign the **PCI DSS 4.0 standard** in Regulatory compliance |
| "Which exposed machine can reach the database?" | **Defender CSPM** → **cloud security explorer** (ad hoc) / **attack path analysis** (ranked) |
| Unknown internet-facing assets | **Defender EASM** |
| Unusual-country SSH by an admin | **Sentinel ML Behavior Analytics** rule, or a scheduled analytics rule; the signal arrives via Defender for Servers / Syslog through a **DCR** |
| ServiceNow ticket + write-back | **Automation rule** triggered on incident creation → **playbook** (Logic App) using the ServiceNow connector and the Sentinel *update incident* action |

---

## 7. Domain 4 self-check

1. Name three capabilities that require **Defender CSPM** rather than the free tier.
2. How does a security control award secure score points?
3. Defender for Cloud vs Defender EASM — what is the directional difference?
4. Which connector mechanism collects Windows Security Events, and what controls the filtering?
5. Automation rule or playbook: close low-severity incidents automatically?
6. Which analytics rule type runs every minute?
7. Which retention tier requires an asynchronous KQL job to query?
8. What are SCUs, and what do they meter?
9. How do you onboard 50 AWS accounts with least effort?
10. What keeps incident status in sync between Defender XDR and Sentinel?

Next: [Cheat sheet](05-cheatsheet.md) · [Practice questions](practice/)
