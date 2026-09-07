# SC-500 Cheat Sheet — Night-Before Review

Read this the evening before and the morning of. It is decision tables, not prose.

---

## 1. "Which service?" — keyword → answer

| Keyword in the stem | Answer |
|---|---|
| "without exposing to the public internet", "from on-premises, privately" | **Private endpoint** + private DNS zone |
| "without storing credentials", "minimise administrative effort" (app → Azure resource) | **Managed identity** |
| "same permissions for many resources", "identity must exist before the resource" | **User-assigned** managed identity |
| "temporary elevated access with approval, expires automatically" | **PIM** |
| "phishing-resistant" | CA **authentication strength** (FIDO2 / WHfB / CBA) |
| "revoke access immediately, not in an hour" | **Continuous Access Evaluation** |
| "test the policy without impacting users" | CA **report-only mode** |
| "prevent creation of non-compliant resources" | **Azure Policy — Deny** |
| "fix existing non-compliant resources" | **DeployIfNotExists/Modify + remediation task** |
| "block before deployment, in the pipeline" | **IaC scanning** (MS Security DevOps / GHAS push protection) |
| "single-tenant HSM" | **Managed HSM** |
| "cannot be purged even by an Owner" | **Purge protection** |
| "temporary blob access without the account key" | **User delegation SAS** |
| "revoke an already-issued SAS" | **Stored access policy** (service SAS) / revoke delegation key |
| "second layer of encryption at rest", "must be set at creation" | **Infrastructure encryption** |
| "encrypt the temp disk and the cache" | **Encryption at host** |
| "protect data from the DBA" | **Always Encrypted** (+ secure enclaves for range queries) |
| "mask values in query results for support staff" | **Dynamic Data Masking** |
| "restrict which rows a user sees" | **Row-Level Security** |
| "rules must not change when servers are added" | **Application Security Groups** |
| "decrypt and inspect TLS", "signature-based IDPS" | **Azure Firewall Premium** |
| "block SQL injection / OWASP" | **WAF** (App Gateway or Front Door) |
| "geo-block", "rate limit HTTP" | **WAF custom rule** |
| "volumetric L3/L4 attack, cost protection" | **DDoS Network Protection** |
| "enforce a network rule VNet owners cannot override" | **AVNM security admin rule** |
| "RDP/SSH without a public IP" | **Azure Bastion** |
| "open the port only when needed, with approval" | **JIT VM access** (Defender for Servers **P2**) |
| "File Integrity Monitoring" | Defender for Servers **P2** |
| "apply Azure security to on-prem / AWS servers" | **Azure Arc** |
| "pod-to-pod segmentation" | **Kubernetes network policy** (NSGs can't) |
| "block vulnerable images from being pulled" | ACR **quarantine** + Defender for Containers scanning |
| "which single fix removes the most risk" | **Attack path analysis** (Defender CSPM) |
| "ad-hoc graph question across the estate" | **Cloud security explorer** (Defender CSPM) |
| "assets we don't know we own, internet-facing" | **Defender EASM** |
| "hidden instructions inside an uploaded document" | **Prompt Shields (indirect / XPIA)** |
| "will Copilot overshare HR files?" | **Purview DSPM for AI** — oversharing assessment |
| "jailbreak attempt at runtime, alert the SOC" | **Defender for AI Services** |
| "identity + Conditional Access for an AI agent" | **Entra Agent ID** |
| "if this agent is compromised, what can it reach?" | **Defender XDR blast-radius / attack path** |
| "per-app token quota for a shared model deployment" | **AI Gateway in APIM** — token limit policy |
| "close low-severity incidents automatically" | **Automation rule** (no playbook needed) |
| "act on something outside Sentinel" | **Playbook** (Logic App) |
| "reduce Sentinel cost without losing data" | **Commitment tier**, Basic/Auxiliary tables, **data lake** |

---

## 2. Prevent vs Detect — the split that decides half the exam

| Prevent / enforce | Detect / alert / recommend |
|---|---|
| Azure Policy (Deny) | Azure Policy (Audit) |
| Conditional Access | Entra ID Protection |
| NSG / ASG / Azure Firewall / WAF (Prevention) | WAF (Detection mode), Firewall threat-intel *alert only* |
| Private endpoint, resource firewalls | Defender for Storage / Key Vault / SQL |
| Purge protection, immutable storage, MUA | Defender for Cloud recommendations |
| Foundry content filters set to **block** | Foundry filters set to **annotate**; Defender for AI |
| ACR quarantine, admission control | Registry vulnerability scanning |

If the stem says **must not be able to**, you need a *prevent* control. If it says **must be notified /
identified / reported**, you need a *detect* control. Answering the wrong half is the most common
avoidable error on this exam.

---

## 3. Two-model comparisons worth memorising

**Service endpoint vs private endpoint**
| | Service endpoint | Private endpoint |
|---|---|---|
| IP used | Service keeps its **public IP** | **Private IP in your VNet** |
| Cost | Free | Per-hour + per-GB |
| Reach | Same region, from the VNet only | Cross-region, cross-tenant, **from on-prem** |
| DNS change needed | No | **Yes** — private DNS zone |

**Entra roles vs Azure RBAC**
Directory objects vs Azure resources. Global Admin ≠ Owner. Bridge = "Access management for Azure
resources" toggle → User Access Administrator at root.

**System vs user-assigned managed identity**
1:1 and dies with the resource, vs many:1 and independent lifecycle.

**Defender for Servers P1 vs P2**
P2 = JIT + FIM + adaptive application controls + agentless scanning + 500 MB/day free ingestion.

**Defender CSPM (paid) vs foundational CSPM (free)**
Paid = attack paths, security explorer, agentless scanning, sensitive data discovery, AI-SPM, DevOps,
governance rules, EASM insights.

---

## 4. Numbers to know

| Thing | Value |
|---|---|
| Passing score | **700 / 1000** |
| Exam time | **120 minutes**, ~40–60 questions |
| Key Vault soft delete | 7–90 days, **mandatory** |
| User delegation SAS max lifetime | **7 days** |
| Azure Backup soft delete (default) | **14 days** |
| NSG rule priority range | **100–4096**, lower = evaluated first |
| Default deny-all inbound rule | **65500** |
| Azure Policy evaluation cycle | ~**24 hours** |
| Sentinel free retention (Sentinel-enabled workspace) | **90 days** on many tables |
| Sentinel long-term retention max | up to **12 years** |
| Custom Log Analytics table suffix | `_CL` |
| Custom roles per tenant | 5,000 |
| Entra ID P1 vs P2 line | P1 = CA; **P2 = risk-based CA, Identity Protection, PIM, access reviews** |

---

## 5. Azure Policy effects, one line each

- **Deny** — blocks it now.
- **Audit** — allows it, marks it non-compliant.
- **AuditIfNotExists** — flags a *missing related* resource.
- **DeployIfNotExists** — deploys the missing thing. **Needs a managed identity + remediation task for existing resources.**
- **Modify** — changes properties/tags. Same identity requirement.
- **Append** — adds fields at create time.
- **Disabled** — off.
- **Manual** — attestation.

---

## 6. Order of evaluation, three times over

**Azure Firewall:** Threat intel → **DNAT** → **Network rules** → **Application rules**.
**NSG:** lowest priority number first; **first match wins**; subnet+NIC must *both* allow.
**AVNM:** **Security admin rules → NSG rules.** Admin rules win.
**RBAC:** union of Allow, minus **Deny assignments** (deny always wins).
**Conditional Access:** all matching policies evaluated; **Block wins**.
**WAF:** custom rules (by priority) → managed rule sets.

---

## 7. The AI security block, condensed

| Question being asked | Product |
|---|---|
| What sensitive data can AI surface? Who is using which AI app? | **Purview DSPM for AI** |
| Is someone attacking the model right now? | **Defender for AI Services** |
| Is the prompt/response harmful, jailbroken, ungrounded, or plagiarised? | **Foundry guardrails** (content filters, Prompt Shields, groundedness, protected material) |
| Who is this agent and what may it do? | **Entra Agent ID** + Conditional Access + access reviews |
| If the agent is compromised, what's reachable? | **Defender XDR** attack path / blast radius |
| Runtime control of a Copilot Studio agent's behaviour | **Defender for Cloud Apps** |
| Rate/token/cost control and non-Foundry agent registration | **AI Gateway in APIM** |
| Is my AI *infrastructure* misconfigured or exposed? | **Defender CSPM → AI-SPM** |

Threat vocabulary: direct injection (jailbreak) vs **indirect/XPIA** (hidden in ingested content);
**oversharing** (permissions, not attack); **excessive agency**; **denial-of-wallet**;
**groundedness**.

---

## 8. Exam-day tactics

1. **Read the last sentence of the stem first.** The constraint ("with minimum cost", "without
   modifying the application", "from on-premises") is usually there and eliminates two options instantly.
2. **Yes/No series:** read the scenario fully on screen one. You cannot go back. Expect exactly one Yes.
3. **Case studies:** Requirements tab first, then answer each question against a specific requirement line.
4. **Multi-select:** count the required answers, and treat each option as an independent true/false.
5. **Mark and move** at 3 minutes. Do not let one drag-and-drop cost you five easy items.
6. If two options both technically work, pick the **Microsoft-recommended / most managed / least
   privileged** one. Microsoft always scores its own best practice.
7. When you genuinely don't know: prefer the option that is **more specific to the scenario's layer**
   and **more least-privilege**. Eliminate anything that grants broad standing access.
