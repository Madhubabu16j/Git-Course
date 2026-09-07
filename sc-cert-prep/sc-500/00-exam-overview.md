# SC-500 — Exam Overview

**Exam title:** Implementing End-to-End Security Controls for Cloud and AI Workloads
**Certification earned:** Microsoft Certified: Cloud and AI Security Engineer Associate
**Status:** Generally available since **July 2026**. It is the successor to AZ-500.

---

## 1. Logistics

| Item | Value |
|---|---|
| Duration | 120 minutes (seat time ~140 min with the NDA, instructions, and survey) |
| Questions | Typically 40–60 |
| Passing score | **700 / 1000** — this is a *scaled* score, not a percentage. It is not "70% correct". |
| Cost | USD $165 (India pricing is lower; check your local Pearson VUE storefront) |
| Delivery | Pearson VUE, test centre or online proctored |
| Prerequisites | None enforced. Realistically you need working Azure knowledge. |
| Retake rule | 24 hours after a first failure; 14 days between subsequent attempts; 5 attempts per 12 months |
| Renewal | Free unproctored online renewal assessment each year, from 6 months before expiry |

**On the scaled score:** Microsoft scales because item difficulty varies between forms. You cannot
compute "how many can I get wrong". Assume you need roughly 75–80% correct on a normal form. Also,
**there is no per-section pass requirement** — a weak domain can be offset by a strong one. But since
all four SC-500 domains are weighted 20–30%, there is nowhere to hide.

---

## 2. The blueprint (skills measured)

| # | Domain | Weight |
|---|---|---|
| 1 | Manage identity, access, and governance | 20–25% |
| 2 | **Secure storage, databases, and networking** | **25–30%** |
| 3 | Secure compute (incl. containers, app platform, and **AI workloads**) | 20–25% |
| 4 | Manage and monitor security posture | 20–25% |

Domain 2 is the heaviest single block. If your study time is short, weight it accordingly — but note
that Domain 3's AI subsection is the newest and least well covered by third-party material, so it is
where a small amount of study buys the most marks.

---

## 3. If you know AZ-500: what actually changed

SC-500 is **not** a rebadge. Roughly 65–70% of AZ-500 content survives; the rest is new.

**Carried over largely intact**
- Entra ID hardening, Conditional Access, PIM, MFA/passwordless
- Azure RBAC, custom roles, resource locks, Azure Policy
- Key Vault (keys/secrets/certs, firewall, soft delete & purge protection)
- Storage account security, Azure SQL security, encryption
- NSG/ASG, Azure Firewall, WAF, private endpoints, DDoS
- VM hardening: disk encryption, Bastion, JIT
- Defender for Cloud and Sentinel fundamentals

**New in SC-500 (and the highest-yield study for you)**
- **Security for AI** as a first-class topic: Microsoft Foundry guardrails, Defender for AI Services,
  Purview DSPM for AI, AI Gateway in API Management, **Entra Agent ID**, Copilot Studio agent
  runtime protection, and blast-radius / attack-path analysis for agent identities in Defender XDR
- **Microsoft Security Copilot** as an operator tool, not just a name to recognise
- Heavier **multicloud** emphasis (AWS and GCP connectors in Defender for Cloud)
- **Defender EASM** (External Attack Surface Management)
- **Purview Data Security Posture Management** appearing on an engineering exam, not just SC-401
- Modern networking: **Azure Virtual Network Manager**, **Microsoft Entra Private Access**, Virtual WAN
- Securing **infrastructure as code** (Bicep/Terraform pipelines, secret scanning, policy-as-code)

**Removed / de-emphasised**
- Deep classic-VM and legacy Azure AD Connect topics
- Standalone "Azure Blueprints" (deprecated in favour of Azure Deployment Environments / Policy)

> **AZ-500 holders:** there is no transition exam, no equivalency credit, and no discount. AZ-500 and
> the Azure Security Engineer Associate credential both retired **31 August 2026**. SC-500 is a
> separate, full-price credential.

---

## 4. How Microsoft builds SC-500 questions

Recognising the item pattern is worth real marks. You will see:

**a) Single best answer.** All four options are genuine Azure services. Exactly one satisfies a
constraint buried in the stem — usually *cost*, *"without exposing to the public internet"*,
*"with minimum administrative effort"*, or *"without changing the application"*.

> *Example:* "You must allow an Azure Function to read a secret from Key Vault. The solution must
> minimise administrative effort and must not store credentials." → **System-assigned managed
> identity + Key Vault RBAC role assignment.** A service principal with a client secret works too,
> but "minimise administrative effort / no stored credentials" eliminates it.

**b) Multi-select ("Select all that apply", usually pick 2 or 3).** No partial credit on most forms —
treat these as several true/false questions that all must be right.

**c) Yes/No series.** Three consecutive screens, the *same* scenario, three different proposed
solutions. You cannot go back once you advance. **Read the full scenario slowly on the first screen.**
Often exactly one of the three is "Yes".

**d) Case study.** A multi-tab scenario (Overview / Existing Environment / Requirements / Planned
Changes) with 4–6 questions. **Read the Requirements tab first**, then skim the rest for the specific
detail each question needs. Case studies usually appear at the very start or very end of the form —
if they appear first, you may not be able to return to them.

**e) Drag-and-drop / ordering.** "Which four actions, in sequence?" from a list of seven. The
distractors are usually real steps in the *wrong order* or steps from a *different* procedure.

**f) Interactive lab (possible).** SC-500 is listed as possibly containing interactive components.
Budget time: if you get one, it can consume 20+ minutes.

### Time management
120 minutes ÷ 50 questions ≈ 2.4 min each. In practice: 60–90 seconds for knowledge recall, and bank
the surplus for case studies. **Mark and move** — never spend more than 3 minutes on a first pass.

---

## 5. The four sentences that decide a lot of SC-500 questions

Memorise these framings; they resolve a surprising share of the form.

1. **"Without exposing to the public internet"** → private endpoint / Private Link. Not a firewall
   rule, not a service endpoint (a service endpoint still uses public IP space).
2. **"Without storing credentials" / "minimise administrative effort"** → managed identity
   (system-assigned unless the resource must be shared, then user-assigned).
3. **"Detect" / "alert on" / "recommend"** → Defender for Cloud or Sentinel. **"Block" / "prevent" /
   "enforce"** → Azure Policy (deny), Conditional Access, NSG/Firewall, or a Key Vault firewall.
4. **"Across subscriptions" / "at scale"** → management group scope, Azure Policy assignment at
   management group, or Azure Virtual Network Manager. Not per-resource configuration.

---

## 6. Official preparation resources

- Microsoft Learn study guide for SC-500 (the authoritative objective list — check it the week you
  book, the blueprint is young and still moving)
- **Course SC-500T00-A**: *Implement end-to-end security controls for cloud and AI workloads* — the
  instructor-led course; its module list mirrors the blueprint almost exactly
- Microsoft Learn's **Implement Security for AI** learning path — directly maps to Domain 3's AI block
- Microsoft Applied Skills (free, hands-on) that overlap: *Secure storage for Azure Files and Blob*,
  *Configure secure access to workloads with Azure networking*
- Microsoft Cloud Security Benchmark (MCSB) documentation — read the control families once; it is the
  backbone of Defender for Cloud recommendations and is directly examinable

Next: [Domain 1 — Identity, Access and Governance](01-identity-access-governance.md)
