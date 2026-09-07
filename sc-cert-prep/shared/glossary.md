# Glossary — SC-500 and SC-200

Acronyms and terms, with the disambiguation that actually matters.

---

## Identity

| Term | Meaning |
|---|---|
| **CA** | **Conditional Access** — the if-then policy engine at token issuance. (Not "certificate authority" in this context) |
| **CAE** | Continuous Access Evaluation — near-real-time token revocation on critical events |
| **CBA** | Certificate-Based Authentication — smartcard/PIV; counts as phishing-resistant |
| **Entra Agent ID** | Directory identity for an AI agent from Foundry or Copilot Studio |
| **FIDO2** | Phishing-resistant hardware security key standard |
| **PIM** | Privileged Identity Management — just-in-time, time-bound, approved role activation |
| **SP / Service principal** | An application's identity instance in a tenant |
| **Managed identity** | A service principal Azure creates and rotates for you. System-assigned (1:1, dies with the resource) or user-assigned (many:1, independent) |
| **WHfB** | Windows Hello for Business — phishing-resistant passwordless |
| **Sign-in risk** | "Is this sign-in the real user?" → remediate with MFA |
| **User risk** | "Is this identity compromised?" → remediate with a password change |

## Authorisation and governance

| Term | Meaning |
|---|---|
| **RBAC** | Role-Based Access Control. **Azure RBAC** governs resources; **Entra roles** govern the directory |
| **CIEM** | Cloud Infrastructure Entitlement Management — Permissions Management; produces the **PCI** |
| **PCI (in CIEM)** | **Permissions Creep Index** — granted vs used permissions. (Not PCI DSS) |
| **DINE** | DeployIfNotExists — an Azure Policy effect that deploys a missing resource; needs a managed identity and a remediation task |
| **MUA** | Multi-User Authorisation — a second approver (via a Resource Guard) for destructive backup operations |
| **IaC** | Infrastructure as Code — Bicep, ARM, Terraform |
| **GHAS** | GitHub Advanced Security — secret scanning with push protection, CodeQL, Dependabot |

## Data protection

| Term | Meaning |
|---|---|
| **SSE** | Storage Service Encryption — always-on encryption at rest |
| **CMK / BYOK** | Customer-Managed Key — your key in Key Vault or Managed HSM |
| **CPK** | Customer-Provided Key — supplied per request |
| **Infrastructure encryption** | A second layer of at-rest encryption. **Create-time only** |
| **SAS** | Shared Access Signature. Service / Account (key-signed) vs **User delegation** (Entra-signed) |
| **Stored access policy** | Server-side policy allowing a service SAS to be revoked |
| **TDE** | Transparent Data Encryption — at rest; does *not* hide data from a DBA |
| **Always Encrypted** | Client-side encryption; hides data from the DBA. Deterministic (equality lookups) vs randomised (no lookups); secure enclaves add range queries |
| **DDM** | Dynamic Data Masking — presentation layer only, inferable, not a real security boundary |
| **RLS** | Row-Level Security |
| **WORM** | Write Once Read Many — immutable storage with time-based retention or legal hold |
| **DSPM** | Data Security Posture Management (Purview) |
| **DLP** | Data Loss Prevention |

## Network

| Term | Meaning |
|---|---|
| **NSG / ASG** | Network Security Group (L3/L4 ACL) / Application Security Group (logical NIC label) |
| **Service endpoint** | Extends VNet identity to a PaaS service; the service keeps its **public IP** |
| **Private endpoint / Private Link** | A **private IP in your VNet** for a PaaS service. Needs a private DNS zone |
| **UDR** | User Defined Route — how you force traffic to Azure Firewall |
| **DNAT** | Destination NAT — inbound publishing on Azure Firewall |
| **IDPS** | Intrusion Detection and Prevention System — **Azure Firewall Premium only** |
| **WAF** | Web Application Firewall — L7, on App Gateway, Front Door, or CDN |
| **CRS / DRS** | OWASP Core Rule Set / Microsoft Default Rule Set |
| **AVNM** | Azure Virtual Network Manager — **security admin rules override NSGs** |
| **ZTNA** | Zero Trust Network Access — Microsoft Entra Private Access |
| **EASM** | External Attack Surface Management — outside-in discovery of unknown internet-facing assets |

## Compute and containers

| Term | Meaning |
|---|---|
| **ADE** | Azure Disk Encryption — in-guest BitLocker/dm-crypt. Excludes host cache and temp disk |
| **Encryption at host** | Host-level encryption covering OS, data, **temp disk and cache** |
| **JIT** | Just-in-Time VM access — Defender for Servers **Plan 2** |
| **FIM** | File Integrity Monitoring — Defender for Servers **Plan 2** |
| **MDVM** | Microsoft Defender Vulnerability Management |
| **Arc** | Azure Arc — projects non-Azure machines into Azure Resource Manager |
| **AKS / ACR** | Azure Kubernetes Service / Azure Container Registry |
| **Network policy** | Kubernetes pod-to-pod filtering (Azure NPM, Calico, Cilium). NSGs cannot do this |
| **APIM** | Azure API Management |
| **Trusted launch** | Secure Boot + vTPM + boot integrity monitoring |
| **Confidential VM** | Memory encrypted from the hypervisor (AMD SEV-SNP / Intel TDX) |

## AI security

| Term | Meaning |
|---|---|
| **Direct prompt injection / jailbreak** | The **user's own prompt** tries to override system instructions |
| **Indirect prompt injection / XPIA** | Malicious instructions hidden in **content the model ingests** (document, web page, email) |
| **Prompt Shields** | Foundry guardrail detecting direct and indirect injection |
| **Groundedness detection** | Is the response supported by the supplied sources? |
| **Protected material detection** | Is the output verbatim copyrighted text or code? |
| **Oversharing** | AI surfaces data the user technically can access but shouldn't — a **permissions** problem |
| **Excessive agency** | An agent with over-broad permissions taking damaging actions |
| **Denial-of-wallet** | Cost-exhaustion attack via token consumption |
| **AI Gateway** | APIM in front of model endpoints: token limits, metrics, semantic caching, load balancing |
| **AI-SPM** | AI Security Posture Management in Defender CSPM |
| **Blast radius** | What a compromised identity (including an agent) can reach — **Defender XDR** |
| **MCP** | Model Context Protocol — how the Sentinel MCP Server exposes data to AI agents/notebooks |

## Security operations

| Term | Meaning |
|---|---|
| **XDR** | Extended Detection and Response — Microsoft Defender XDR correlates Microsoft signals into incidents |
| **SIEM** | Security Information and Event Management — Microsoft Sentinel |
| **SOAR** | Security Orchestration, Automation and Response — automation rules + playbooks |
| **CSPM / CWPP** | Cloud Security Posture Management (what's misconfigured) / Cloud Workload Protection Platform (what's attacking) |
| **MDE / MDO / MDI / MDCA** | Defender for Endpoint / Office 365 / Identity / Cloud Apps |
| **AIR** | Automated Investigation and Response |
| **ZAP** | Zero-hour Auto Purge — removes delivered mail when the verdict changes |
| **DCR / DCE** | Data Collection Rule / Data Collection Endpoint |
| **ASIM** | Advanced Security Information Model — vendor-neutral normalising parsers |
| **UEBA** | User and Entity Behavior Analytics → `BehaviorAnalytics` table |
| **NRT** | Near-Real-Time analytics rule (~1 minute) |
| **Fusion** | ML correlation of low-fidelity signals into multistage attack incidents |
| **KQL** | Kusto Query Language |
| **KQL job** | Asynchronous query against the **data lake** tier |
| **Summary rule** | Scheduled aggregation of a verbose table into a small one |
| **Search job / Restore** | Async search producing a `*_SRCH` table / rehydration producing a `*_RST` table |
| **SOC optimisation** | Coverage and cost/value recommendations for your Sentinel data |
| **Bookmark / Livestream / Hunt** | Preserve a result / monitor a query in real time / a structured hypothesis-driven investigation |
| **SCU** | Security Compute Unit — Security Copilot's provisioned hourly capacity unit |
| **MCSB** | Microsoft Cloud Security Benchmark — the default standard in Defender for Cloud |
| **Threat analytics** | Curated Microsoft campaign reports + your exposure. Different from TI indicators |
| **MITRE ATT&CK** | Tactic/technique taxonomy used throughout Sentinel and Defender |

---

## Five pairs people mix up

1. **Service endpoint vs private endpoint** — public IP vs private IP; VNet-only vs works from on-prem.
2. **TDE vs Always Encrypted** — protects against media theft vs protects against the DBA.
3. **Automation rule vs playbook** — acts inside Sentinel vs acts on an external system.
4. **Defender for AI Services vs Purview DSPM for AI** — runtime attack detection vs data governance
   and oversharing discovery.
5. **Threat analytics vs threat intelligence** — curated campaign reporting vs IOC feeds matched
   against your logs.
