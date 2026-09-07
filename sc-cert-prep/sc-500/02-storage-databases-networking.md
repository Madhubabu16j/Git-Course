# SC-500 Domain 2 — Secure Storage, Databases, and Networking (25–30%)

The heaviest domain. The recurring question shape is: **"which layer solves this?"** — a firewall
rule, a private connection, an encryption choice, or a detection plan. Get the layer right and the
option list collapses.

---

## Part A — Storage

## 1. Azure Storage access control: four ways in

| Method | What it is | Revocable? | Recommendation |
|---|---|---|---|
| **Storage account keys** | Two 512-bit keys granting **full** access to everything in the account | Only by rotating both | Avoid. Never in code. |
| **Shared Access Signature (SAS)** | A signed URL granting scoped, time-limited access | Depends on type (see below) | For external/partner access |
| **Microsoft Entra ID + Azure RBAC** | Identity-based, per-container/blob | Yes, instantly | **Preferred.** Supports PIM, CA, audit |
| **Anonymous public read** | No auth at all | n/a | Disable unless it's a public website |

### 1.1 SAS types — a guaranteed exam item

| SAS type | Signed with | Scope | Revocation |
|---|---|---|---|
| **Service SAS** | Account key | One service (blob/file/queue/table) | Rotate the key, or use a stored access policy |
| **Account SAS** | Account key | Multiple services, plus account-level ops | Rotate the key |
| **User delegation SAS** | An **Entra ID credential** (not the account key) | Blob only | **Revoke the user's permissions, or revoke the delegation key** |

> **Exam answer to memorise:** "Grant temporary blob access **without using the storage account key**"
> → **user delegation SAS**. It is the most secure SAS because it is bound to an Entra identity and
> its lifetime is capped by the delegation key (max 7 days).

**Stored access policy** — a server-side policy on a container that a service SAS references. It is
the *only* way to change or revoke an already-issued service SAS without rotating account keys.
"Revoke a SAS that has already been distributed" → stored access policy (or, for user delegation,
revoke the delegation key).

**Hardening switches you should be able to name:**
- `allowSharedKeyAccess = false` — **disable account key auth entirely**, forcing Entra ID. The
  strongest single control.
- `allowBlobPublicAccess = false` — kill anonymous access.
- **SAS expiry policy** — enforce a maximum SAS lifetime (e.g. 8 hours) and flag violations.
- `minimumTlsVersion = TLS1_2`, `supportsHttpsTrafficOnly = true`.
- `allowCrossTenantReplication = false` — stop object replication exfiltrating to another tenant.

### 1.2 Storage networking

Default is **"Enabled from all networks"**. Options:

1. **Firewall + selected virtual networks / IP ranges** — allow specific VNet subnets (via **service
   endpoints**) or public IPs. Traffic still traverses the Azure backbone but the resource keeps a
   **public IP and public DNS name**.
2. **Private endpoint (Private Link)** — a **private IP from your VNet** is assigned to the storage
   account. DNS resolves `mystorage.blob.core.windows.net` to that private IP via a
   **Private DNS zone** (`privatelink.blob.core.windows.net`). Traffic never touches the internet.
3. **Disabled public network access** — only private endpoints work.

> **The distinction the exam tests constantly:**
> - **Service endpoint** — extends your VNet identity to the service; the service is still on a public
>   IP; free; regional; source is the VNet's private IP.
> - **Private endpoint** — brings the service *into* your VNet on a private IP; costs money; works
>   cross-region, cross-tenant, and **from on-premises over ExpressRoute/VPN**.
>
> "Must be accessible from the on-premises network without traversing the internet" → **private
> endpoint**. A service endpoint cannot do this.

**Trusted Microsoft services bypass** — when the firewall is locked down, this checkbox (plus, for
some services, a resource instance rule) lets Azure Backup, Defender, Event Grid, Log Analytics,
Azure Monitor, and similar keep working. If a question says "after locking down the firewall, backups
started failing", this is the fix.

### 1.3 Storage encryption

- **At rest:** always on, **Storage Service Encryption**, AES-256, cannot be disabled.
- **Microsoft-managed keys (MMK)** — default, zero effort.
- **Customer-managed keys (CMK)** — your key in Key Vault/Managed HSM. Requires the storage account
  to have a managed identity with *Key Vault Crypto Service Encryption User*, and the vault must have
  **soft delete + purge protection**. Gives you the ability to **revoke access to your own data** by
  disabling the key.
- **Customer-provided keys (CPK)** — supplied per-request in the API call, blob only.
- **Infrastructure encryption** — a *second* layer of encryption (double encryption at rest). Must be
  chosen **at account creation** and cannot be added later. Highly examinable.
- **In transit:** HTTPS enforced; SMB 3.x encryption for Azure Files.
- **Immutable storage** — WORM. **Time-based retention** or **legal hold**, at container or version
  scope. A **locked** time-based policy cannot be shortened or removed — the compliance/ransomware answer.

### 1.4 Microsoft Defender for Storage

- Per-storage-account or per-subscription plan.
- Detects: **malware upload** (near-real-time scanning of uploaded blobs, powered by Microsoft
  Defender Antivirus), **sensitive data exposure** (via Purview sensitive data discovery),
  suspicious access patterns, anonymous access spikes, access from Tor/unusual locations, and
  suspicious data-exfiltration volumes.
- **Malware scanning must be explicitly enabled** and has a per-GB cost with a configurable monthly cap.
- Remember: Defender **detects**; the storage firewall **prevents**.

---

## Part B — Databases

## 2. Azure SQL security, layer by layer

Think of five layers. Exam questions almost always name one.

### 2.1 Network layer
- **Server-level firewall rules** (apply to all databases) and **database-level firewall rules**.
- **"Allow Azure services and resources to access this server"** = `0.0.0.0` rule. It permits **any**
  Azure resource in **any subscription, including other tenants**. Treat it as a finding — a classic
  "identify the misconfiguration" item.
- **VNet service endpoints** or, better, **private endpoint**.
- **Public network access: Disabled** for private-only.
- **Connection policy:** *Redirect* (lower latency, client connects to the node directly — requires
  ports 11000–11999 open) vs *Proxy* (all traffic via the gateway on 1433). Private endpoint forces Proxy.

### 2.2 Authentication layer
- SQL authentication (username/password) — avoid.
- **Microsoft Entra authentication** — set an **Entra admin** on the logical server; supports MFA,
  Conditional Access, managed identities.
- **Entra-only authentication** — disables SQL auth outright. The hardening answer.
- Contained database users mapped to Entra identities: `CREATE USER [app-mi] FROM EXTERNAL PROVIDER;`

### 2.3 Authorisation layer
- Database roles (`db_datareader`, `db_datawriter`, custom roles), `GRANT`/`DENY`.
- **Row-Level Security (RLS)** — a predicate function limits which *rows* a principal sees.
  Filter predicates (silently filter reads) vs block predicates (stop writes).
- **Dynamic Data Masking (DDM)** — masks values in the *result set* for non-privileged users. It is a
  **presentation-layer** control only: a determined user can still infer values with `WHERE` clauses.
  Never the answer to "protect data at rest" or "prevent an admin from seeing data".

### 2.4 Encryption layer

| Feature | Protects against | Key detail |
|---|---|---|
| **Transparent Data Encryption (TDE)** | Theft of the physical files/backups | **On by default**; encrypts data *at rest* only. Data is plaintext in memory and to any authorised query |
| **TDE with CMK / BYOK** | Microsoft-side access; gives you a kill switch | Key in Key Vault; server needs a managed identity |
| **Always Encrypted** | The **DBA and the cloud operator** — data is encrypted client-side | Keys never reach the engine. **Deterministic** encryption allows equality lookups; **randomised** is more secure but no lookups |
| **Always Encrypted with secure enclaves** | Same, but allows richer queries | Enclave permits range comparisons, `LIKE`, and in-place encryption |
| **TLS in transit** | Network interception | `Encrypt=True; TrustServerCertificate=False` |

> **Exam trap:** "Data must not be visible to database administrators." → **Always Encrypted**. TDE
> does nothing here — a DBA queries decrypted data all day. If the question adds "and the application
> must still run range queries" → **Always Encrypted with secure enclaves**.

### 2.5 Detection and audit layer
- **SQL Auditing** → destination Log Analytics workspace, Event Hub, or Storage. Server-level auditing
  covers all databases; enable at server level for consistency.
- **Microsoft Defender for SQL / Defender for Databases**:
  - **SQL vulnerability assessment** — a rules-based scan with a baseline you can accept per rule.
  - **Advanced Threat Protection** — alerts on SQL injection, brute force, anomalous access
    location/principal, unusual data extraction.
- Defender for Databases also covers **Azure SQL MI, SQL on VMs (via the Arc/SQL IaaS extension),
  open-source relational DBs (MySQL/PostgreSQL/MariaDB), and Cosmos DB**.

### 2.6 Cosmos DB quick notes
- Disable key-based auth: `disableLocalAuth = true`, then use **Entra ID + Cosmos DB data-plane RBAC**.
- Firewall + private endpoint, same model as storage.
- **Always Encrypted** exists for Cosmos DB too.

---

## Part C — Networking

## 3. The layered model

```
Internet
   │
[ DDoS Protection ]        ← volumetric, always-on at L3/L4
   │
[ Azure Front Door / App Gateway + WAF ]   ← L7: OWASP rules, bot protection, TLS termination
   │
[ Azure Firewall ]         ← L3/L4/L7 FQDN, IDPS, TLS inspection, egress control
   │
[ NSG / ASG ]              ← L3/L4 stateful ACLs on subnet & NIC
   │
[ Private Endpoint ]       ← removes the PaaS public path entirely
   │
Workload
```

## 4. NSGs and ASGs

**Rule structure:** priority (100–4096, **lower number evaluated first**), source, source port,
destination, destination port, protocol, direction, action. **First match wins; evaluation stops.**

**Default rules (cannot be deleted, can be overridden with a higher-priority rule):**

| Priority | Inbound | Effect |
|---|---|---|
| 65000 | AllowVnetInBound | VNet ↔ VNet allowed |
| 65001 | AllowAzureLoadBalancerInBound | Health probes allowed |
| 65500 | DenyAllInBound | Everything else denied |

| Priority | Outbound | Effect |
|---|---|---|
| 65000 | AllowVnetOutBound | |
| 65001 | AllowInternetOutBound | **Outbound internet is allowed by default** |
| 65500 | DenyAllOutBound | |

> Two facts that generate questions: **inbound from the internet is denied by default; outbound to the
> internet is allowed by default.** Egress control therefore requires deliberate action (Azure
> Firewall + UDR, or a deny-all outbound NSG rule with explicit allows).

**Where NSGs attach:** subnet and/or NIC. If both, **inbound** is evaluated subnet → NIC and
**outbound** NIC → subnet; traffic must be allowed by **both**.

**Service tags** — Microsoft-maintained IP groups (`Internet`, `VirtualNetwork`, `AzureLoadBalancer`,
`Storage`, `Sql`, `AzureActiveDirectory`, `AzureCloud`), optionally regional (`Storage.WestEurope`).
Use them instead of hardcoding IPs.

**Application Security Groups (ASGs)** — a logical label you attach to NICs, then reference as a
source/destination. Lets you write "allow ASG-Web → ASG-App on 443" without knowing any IPs, and the
rule keeps working as VMs are added. The answer to "rules must not need updating when servers are
added". Both NICs must be in the same VNet.

**Troubleshooting tools you must name:**
- **Effective security rules** (on the NIC) — shows the merged NSG rule set actually applied.
- **Network Watcher → IP flow verify** — "would this specific packet be allowed?" and which rule decided.
- **Network Watcher → Next hop**, **Connection troubleshoot**, **NSG flow logs / VNet flow logs**
  (→ **Traffic Analytics** for visualisation).

## 5. Azure Firewall

A stateful, managed, **scalable** network firewall with a static public IP.

| | **Basic** | **Standard** | **Premium** |
|---|---|---|---|
| Throughput | up to 250 Mbps | ~30 Gbps | ~100 Gbps |
| Network + application rules | ✔ | ✔ | ✔ |
| Threat intelligence filtering | Alert only | Alert / **Alert and deny** | Alert and deny |
| **TLS inspection** | ✘ | ✘ | **✔** |
| **IDPS** (signature-based intrusion detection/prevention) | ✘ | ✘ | **✔** |
| **URL filtering** (full path, not just FQDN) | ✘ | ✘ | ✔ |
| **Web categories** | ✘ | Coarse (FQDN) | Fine-grained |

> **Exam trap:** "must decrypt and inspect outbound TLS" or "must detect exploit attempts by
> signature" → **Azure Firewall Premium**. Nothing else in the list does it.

**Rule collection groups → rule collections → rules**, processed in this order regardless of priority:
**DNAT rules → Network rules → Application rules.** Threat intelligence filtering is evaluated
*before* all of them.

- **DNAT** — inbound publishing (translate a public IP:port to a private one).
- **Network rules** — L3/L4 by IP, service tag, or FQDN tag.
- **Application rules** — L7 by **FQDN** and protocol (`http`, `https`, `mssql`), with wildcards
  (`*.microsoft.com`). Only application rules can filter by FQDN for HTTP/S.
- **Azure Firewall Manager** — central policy management across hubs; policies inherit
  (parent policy → child policy), which is the "consistent rules across regions" answer.
- Getting traffic *to* the firewall requires a **User Defined Route** (`0.0.0.0/0` → next hop the
  firewall's private IP) on the workload subnets. Forgetting the UDR is a classic "why isn't it
  filtering?" item.

## 6. Web Application Firewall (WAF)

WAF is **L7** and only understands HTTP/S. It lives on:

| Host | Scope | Use when |
|---|---|---|
| **Azure Application Gateway** | Regional | Single-region app, need path-based routing/mTLS |
| **Azure Front Door** | **Global, edge** | Multi-region, global users, want filtering at the edge before traffic enters Azure |
| **Azure CDN** | Edge | Static content |

- **Managed rule sets**: OWASP **Core Rule Set (CRS)** and the **Microsoft Default Rule Set (DRS)**;
  plus the **Bot Manager** ruleset (good/bad/unknown bots).
- **Modes: Detection** (log only) and **Prevention** (block). Always deploy in Detection first, tune
  false positives with **exclusions**, then switch to Prevention. This two-step is examinable.
- **Custom rules** — match on IP, geo-location, size, request header/body/URI, with rate limiting.
  Custom rules are evaluated **before** managed rules, by priority.
- **Geo-filtering** and **rate limiting** are WAF custom-rule features, not NSG features.

> **Exam trap:** "Block SQL injection against a web app" → WAF. "Block traffic from a specific IP to a
> VM on port 3389" → NSG. "Block outbound access to all FQDNs except `*.contoso.com`" → Azure
> Firewall application rule. Each control has exactly one natural job.

## 7. DDoS Protection

| Tier | Cost | Covers |
|---|---|---|
| **Infrastructure protection** (default) | Free | Platform-level only, protects Azure not you |
| **DDoS Network Protection** | Per-tenant monthly + per-VNet | All public IPs in protected VNets, adaptive tuning, attack telemetry, **cost protection**, DDoS Rapid Response team |
| **DDoS IP Protection** | Per protected public IP | Same features, billed per IP — cheaper for a few IPs |

DDoS handles **L3/L4 volumetric and protocol** attacks. **L7 application-layer** attacks (HTTP flood,
Slowloris) need **WAF rate limiting**. Questions often pair the two.

## 8. Private Link and DNS

- **Private endpoint** = a NIC in your subnet with a private IP, mapped to a specific PaaS resource
  and **sub-resource** (`blob`, `file`, `table`, `sqlServer`, `vault`…). One endpoint per sub-resource.
- **Private DNS zone** — must exist and be linked to the VNet, or the FQDN still resolves to the public
  IP and everything breaks. Zone names follow `privatelink.<service>.<suffix>`:
  `privatelink.blob.core.windows.net`, `privatelink.vaultcore.azure.net`,
  `privatelink.database.windows.net`. **"It resolves to the public IP" is always a DNS problem.**
- **Private Link Service** — publish *your own* load-balanced service to consumers privately.
- **NSGs now apply to private endpoints** (with private endpoint network policies enabled).
- **Microsoft Entra Private Access** (part of Global Secure Access / the Entra Suite) — ZTNA
  replacement for VPN: publishes internal apps to remote users with Conditional Access applied per
  app, no inbound firewall opening. Pairs with **Entra Internet Access** (SWG) for outbound.

## 9. Azure Virtual Network Manager (AVNM)

The "at scale" networking answer.
- **Network groups** — static or **dynamic** membership (Azure Policy conditions on VNets).
- **Connectivity configurations** — hub-and-spoke or **mesh**, deployed to many VNets at once.
- **Security admin rules** — **evaluated *before* NSGs and cannot be overridden by a VNet owner.**
  This is the key exam fact: a subscription owner can edit their NSG but cannot bypass an AVNM
  security admin rule. The answer to "enforce a network rule across all VNets that teams cannot undo".
- Configurations must be explicitly **deployed** to regions.

## 10. Secure remote access to VMs — the three-way choice

| Option | How | Choose when |
|---|---|---|
| **Azure Bastion** | Managed jump service; RDP/SSH **over TLS in the portal**; no public IP on the VM; no agent | Default answer for "connect without exposing RDP/SSH". Standard/Premium SKUs add native client, IP-based connection, shareable links, session recording |
| **Just-in-Time (JIT) VM access** | Defender for Cloud opens the NSG/Firewall port **for a requested time window, from a requested source IP**, with approval and audit | The VM has a public IP that must occasionally be reachable; "reduce the attack surface but keep the option" |
| **Private-only + VPN/ExpressRoute** | No public path at all | Full on-prem integration |

Bastion and JIT are complementary, not alternatives — a question can want both.

---

## 11. Worked example — layering the controls

> **Scenario.** A public web app on App Service must: be reachable globally with SQL-injection
> filtering at the edge; reach its Azure SQL database over a private path only; allow admins to
> troubleshoot the backend VMs without any public IP; block all outbound traffic except to
> `*.contoso-partner.com`; and detect exfiltration attempts against the storage account.

| Requirement | Control |
|---|---|
| Global edge + SQLi filtering | **Azure Front Door with WAF** (Prevention mode, Microsoft DRS) |
| Private path to SQL | **Private endpoint** on the SQL server + `privatelink.database.windows.net` private DNS zone; **public network access disabled**; App Service **VNet integration** |
| Admin access to VMs, no public IP | **Azure Bastion** |
| Egress allowlist by FQDN | **Azure Firewall application rule** allowing `*.contoso-partner.com`, plus a **UDR** `0.0.0.0/0` → firewall private IP |
| Detect storage exfiltration | **Defender for Storage** |

Notice: five requirements, five *different* services, no overlap. That is the design of this domain.

---

## 12. Domain 2 self-check

1. Which SAS type does not use the storage account key?
2. Service endpoint or private endpoint for access from on-premises — and why?
3. Which storage encryption option must be chosen at account creation?
4. TDE vs Always Encrypted — which protects data from a DBA?
5. Is outbound internet from a VM allowed by default?
6. Which Azure Firewall SKU does TLS inspection and IDPS?
7. Where do WAF custom rules sit relative to managed rules?
8. What overrides an NSG and cannot be changed by the VNet owner?
9. A private endpoint is created but clients still hit the public IP. What's wrong?
10. Which DDoS tier is billed per public IP?

Next: [Domain 3 — Compute, Containers and AI](03-compute-containers-ai.md)
