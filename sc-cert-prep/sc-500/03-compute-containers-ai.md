# SC-500 Domain 3 — Secure Compute, Containers, App Platform and AI (20–25%)

This domain has three distinct blocks. The first two are AZ-500 heritage. **The third — security for
AI — is the reason this exam exists**, is the least covered by third-party material, and is where a
few hours of study buys the most marks. Do not skip Part C.

---

## Part A — Virtual machines and hybrid servers

## 1. Disk encryption — three options, three different answers

| Option | What is encrypted | Where the encryption happens | Key |
|---|---|---|---|
| **Server-side encryption (SSE)** — default, always on | Data at rest in Azure Storage | **Storage platform** | Platform-managed (PMK) or **customer-managed (CMK)** via a **disk encryption set** |
| **Azure Disk Encryption (ADE)** | The volume, inside the guest OS | **In the guest** — BitLocker (Windows) / dm-crypt (Linux) | Key Vault key/secret |
| **Encryption at host** | All disk types **plus the temp disk and disk cache** | The **hypervisor host** — data is encrypted before it leaves the host | PMK or CMK |
| **Confidential disk encryption** | OS disk bound to a vTPM, key never in the hypervisor | Confidential VM | CMK optional |

Distinctions that show up as questions:
- **SSE alone does not encrypt the temporary disk or the host cache. Encryption at host does.** If a
  stem mentions the **temp disk** or **cache**, the answer is encryption at host.
- **ADE and encryption at host are mutually exclusive** on the same VM.
- **Double encryption at rest** = platform encryption + CMK encryption at the infrastructure layer,
  configured on the **disk encryption set**.
- CMK needs a **disk encryption set** with a managed identity holding key permissions, and the vault
  needs **soft delete + purge protection**.

## 2. VM platform hardening

- **Trusted launch** (Gen 2 VMs): **Secure Boot** (only signed bootloaders), **vTPM** (measured boot,
  attestation), and **boot integrity monitoring**. Enable at creation; the default for new VMs.
- **Confidential VMs** (AMD SEV-SNP / Intel TDX): memory encrypted with a key the hypervisor never
  holds — protects the workload from the *cloud operator*. The "even Microsoft must not be able to
  read the memory" answer.
- **Azure Attestation** — remotely verifies the platform's boot state / TEE evidence.

## 3. Just-in-Time VM access (JIT)

Provided by **Defender for Servers Plan 2**. On request, Defender writes a temporary allow rule to the
NSG and/or Azure Firewall for a specific port, source IP, and duration, then removes it.
- Requires `Microsoft.Security/locations/jitNetworkAccessPolicies/*` to configure and the
  **initiate** action to request.
- Every request is audited.
- JIT does not help if the port is open by an AVNM security admin rule or a firewall DNAT rule.

## 4. Defender for Servers — the two plans

| | **Plan 1** | **Plan 2** |
|---|---|---|
| Defender for Endpoint integration (EDR/XDR, auto-provisioned) | ✔ | ✔ |
| Licence granularity | Per server, per hour | Per server, per hour |
| **JIT VM access** | ✘ | **✔** |
| **File Integrity Monitoring (FIM)** | ✘ | **✔** |
| **Adaptive application controls** (allowlisting) | ✘ | ✔ |
| **Agentless vulnerability + malware scanning** | limited | **✔** |
| **Free data ingestion** to Log Analytics (500 MB/day) | ✘ | ✔ |
| **Network map / adaptive network hardening** | ✘ | ✔ |

> If a question names **FIM** or **JIT**, the answer is **Plan 2**. This is a reliable shortcut.

**Vulnerability assessment** is now delivered by **Microsoft Defender Vulnerability Management (MDVM)**
— both agent-based (via MDE) and **agentless** (disk snapshot scanning, no agent, no performance
impact, but point-in-time rather than continuous).

## 5. Azure Arc — extending controls to hybrid and multicloud

**Azure Arc-enabled servers** project an on-prem/AWS/GCP machine into Azure Resource Manager as a
first-class resource. Once Arc-connected, that server can receive:
- **Azure Policy** (incl. guest configuration / machine configuration for in-guest settings)
- **Defender for Servers** (and therefore MDE, JIT is Azure-only, FIM, MDVM)
- **Azure Monitor Agent** and data collection rules
- **Update Manager**, **Machine Configuration**, extensions, and **RBAC + tags**

Onboarding: install the **Connected Machine agent** (`azcmagent`) using a service principal or an
onboarding script; the machine then appears under `Microsoft.HybridCompute/machines`.

> **Exam framing:** "Apply the same security policies and Defender protection to 200 on-premises
> servers with the least effort" → **Azure Arc**, then assign policy/Defender at the resource group
> or subscription scope. Not "install the agent manually on each".

---

## Part B — Containers and the application platform

## 6. Azure Kubernetes Service (AKS)

**Identity and access**
- **Entra ID integration** + **Azure RBAC for Kubernetes authorisation** — map Entra users/groups to
  Kubernetes RBAC. Use **Entra-only** (disable local accounts, `disableLocalAccounts = true`) so the
  cluster admin `kubeconfig` cannot be downloaded and used forever.
- **Workload identity** (the current model, replacing pod-managed identity) — federates a Kubernetes
  service account to an Entra workload identity via **OIDC issuer**, so a pod gets a token with no
  stored secret.
- **Managed identity** for the cluster itself (kubelet identity for ACR pull).

**Network**
- **Private cluster** — the API server gets a private endpoint; no public API endpoint at all.
- **Authorised IP ranges** — the middle ground: public API server but only from listed CIDRs.
- **Network policies** (**Azure NPM**, **Calico**, or **Cilium**) — pod-to-pod (east-west)
  segmentation *inside* the cluster. NSGs cannot see pod traffic; this is the only control that can.
- Egress control via UDR to Azure Firewall; AKS publishes the required FQDN allowlist.

**Workload hardening**
- **Azure Policy for AKS** — Gatekeeper/OPA admission control. Built-in initiatives implement the
  **Kubernetes pod security baseline/restricted** standards: no privileged containers, no host
  networking, read-only root filesystem, allowed image registries only.
- Secrets: **Azure Key Vault provider for Secrets Store CSI Driver** mounts vault secrets as files
  rather than putting them in Kubernetes `Secret` objects (which are only base64-encoded).
- **Node image upgrades**, **auto-upgrade channels**, and node OS patching.

## 7. Azure Container Registry (ACR)

- **Disable admin user** (`adminUserEnabled = false`) — it is a shared username/password. Use **Entra
  ID + RBAC roles**: `AcrPull`, `AcrPush`, `AcrDelete`, `AcrImageSigner`.
- **Premium SKU** unlocks: **private endpoint**, **firewall rules**, **customer-managed keys**,
  **content trust / image signing**, **geo-replication**, **repository-scoped tokens**, **quarantine**.
- **Vulnerability scanning** of images at rest via **Defender for Containers** (MDVM engine).
- **Quarantine mode** — a pushed image is invisible to pulls until it is explicitly marked healthy;
  combine with scanning to block vulnerable images from ever being deployed.

## 8. Defender for Containers

Covers AKS, Azure Container Instances, **Arc-enabled Kubernetes** (on-prem, EKS, GKE), and ACR:
- **Registry scanning** — images at rest, continuously rescanned as new CVEs are published.
- **Runtime vulnerability assessment** — what is *actually running*, which is the number that matters.
- **Runtime threat detection** — via the **Defender sensor** (eBPF-based DaemonSet): crypto-mining,
  web shell, reverse shell, suspicious `kubectl exec`, container escape attempts.
- **Kubernetes control-plane detections** — from AKS audit logs, agentless.
- **Gated deployment / admission control**, and **binary drift detection**.
- **Agentless discovery** for Kubernetes — API-based inventory and attack path analysis without a sensor.

## 9. App platform services

| Service | Key security controls |
|---|---|
| **App Service** | Managed identity; **Entra ID authentication ("Easy Auth")** for zero-code auth; **access restrictions** (IP/service tag rules); **private endpoint** for inbound; **VNet integration** for outbound; HTTPS-only, min TLS; **client certificate (mTLS)**; app settings backed by **Key Vault references** (`@Microsoft.KeyVault(SecretUri=...)`) |
| **Azure Functions** | Same as App Service; plus **function access keys** vs Entra auth — prefer Entra; avoid `authLevel: anonymous` |
| **Logic Apps** | Managed identity for connectors; **IP restrictions** on trigger and on run history; **SAS URL regeneration**; Standard SKU supports VNet integration and private endpoints; secure inputs/outputs to hide parameters from run history |
| **API Management (APIM)** | Subscription keys, **OAuth 2.0 / JWT validation policy**, mTLS to backends, **rate limiting and quota policies**, IP filtering, internal-mode VNet deployment, managed identity to backends, **Defender for APIs** |
| **Container Apps** | Managed identity, Dapr, ingress restrictions, VNet integration, secrets from Key Vault |

**Defender for App Service** — detects web shells, dangling DNS (subdomain takeover), suspicious
process execution, and attacks from known-malicious sources.

**Defender for APIs** — inventories APIs published through APIM, scores exposure and sensitive-data
flow, and detects abuse (credential stuffing, data-exfil-shaped traffic, OWASP API Top 10 patterns).

---

## Part C — Security for AI workloads (the new material)

This block is what makes SC-500 different from AZ-500. The mental model:

```
        DISCOVER            PROTECT             GOVERN             DETECT
        ────────            ───────             ──────             ──────
 Data   Purview DSPM        Purview DLP /       Purview            Purview Audit
        for AI              sensitivity labels  Compliance         + Insider Risk
        (oversharing)       (inherited to       policies
                            AI responses)

 Model  Foundry             Foundry             Azure Policy       Defender for
        model catalogue     guardrails &        for AI resources   AI Services
        + evaluations       content filters                        (prompt-injection
                                                                   alerts)

 Agent  Entra Agent ID      Conditional         Agent lifecycle    Defender XDR
        (unified            Access for          / access reviews   blast-radius &
        directory)          agent identities                       attack paths

 Traffic AI Gateway in APIM  Token limits,      Per-consumer       APIM + Defender
                             semantic caching   quotas             telemetry
```

## 10. The threat model — know the vocabulary

| Threat | What it is | Primary control |
|---|---|---|
| **Direct prompt injection (jailbreak)** | The user's own prompt tries to override system instructions | Foundry **Prompt Shields** (jailbreak detection) |
| **Indirect / cross-domain prompt injection (XPIA)** | Malicious instructions hidden in a *document, email, or web page* the model ingests — the user never typed them | **Prompt Shields for documents**, plus grounding-data hygiene |
| **Data oversharing** | The AI faithfully surfaces data the user technically had access to but never should have — SharePoint permission sprawl made searchable | **Purview DSPM for AI** + SharePoint restricted access / sensitivity labels |
| **Sensitive data leakage in prompts** | Users paste secrets/PII into a public LLM | **Purview DLP for AI**, Endpoint DLP, browser extension |
| **Groundedness failure / hallucination** | Confident, wrong output | Foundry **groundedness detection**, evaluations |
| **Excessive agency** | An agent with over-broad permissions takes a damaging action | **Entra Agent ID** + least-privilege + Conditional Access |
| **Model / supply chain risk** | Untrusted model or plugin | Foundry model catalogue, curated models, Defender for Cloud AI recommendations |
| **Wallet / DoS abuse** | Token exhaustion, cost attack | **AI Gateway** token-limit and quota policies |

## 11. Microsoft Foundry guardrails and content filters

Microsoft Foundry (formerly Azure AI Foundry / Azure AI Studio) applies **configurable safety
controls that evaluate both the prompt and the response**.

- **Content filters** across four harm categories — hate, sexual, violence, self-harm — each with a
  severity threshold (safe / low / medium / high). Default filtering is medium; you create a **custom
  content filter configuration** and attach it to a deployment.
- **Prompt Shields** — jailbreak (direct) and **indirect attack (XPIA)** detection.
- **Protected material detection** — for text and for code (flags verbatim copyrighted output).
- **Groundedness detection** — checks the response against supplied source documents; can optionally
  **correct** ungrounded output.
- **Custom blocklists** — your own terms/regex.
- **Annotate vs block** — filters can be set to annotate only (log) or to block. Same
  detect-then-enforce pattern as WAF.
- **Evaluations** — automated safety and quality scoring of a deployment, including **AI Red Teaming
  Agent** runs (PyRIT-based adversarial probing) before go-live.

> **Exam framing:** "A user uploads a PDF containing hidden text instructing the assistant to email
> its context to an external address." That is **indirect prompt injection**, and the control is
> **Prompt Shields for documents**, not a content filter for hate/violence.

## 12. Microsoft Defender for AI Services

The Defender for Cloud plan for AI workloads (Azure OpenAI / Foundry model deployments).
- Enabled per subscription under Defender for Cloud → Environment settings → **AI Services**.
- Requires **user prompt evidence** to be enabled if you want the alert to include the prompt text
  (privacy-sensitive, so it is opt-in).
- Detects, at runtime: **jailbreak attempts**, **suspicious model access** (compromised credentials),
  **data-exfiltration-shaped prompts**, **wallet-abuse / denial-of-wallet**, ASCII-smuggling, and
  access from malicious IPs.
- Alerts land in **Defender for Cloud** and flow to **Defender XDR** and **Sentinel** — meaning an AI
  alert can be correlated with the identity and endpoint alerts for the same user. That correlation
  is the point, and is a likely question.
- **AI security posture management (AI-SPM)** in Defender CSPM: discovers AI resources, models,
  datasets and their exposure, and builds **attack paths** ("internet-exposed Foundry endpoint with
  access to a storage account containing sensitive data").

## 13. Microsoft Purview DSPM for AI

The **discovery and data-governance** half.
- Gives visibility into **AI activity**: which users are prompting which AI apps (Microsoft Copilot,
  Copilot Studio agents, ChatGPT Enterprise, and other third-party/"shadow AI" apps), and whether
  **sensitive data** appears in prompts or responses.
- **Data risk assessments** — the **oversharing** report: which SharePoint sites and files Copilot
  could surface because permissions are too broad, and the remediation steps.
- **Ready-to-use policies** — one-click deployment of: DLP for Copilot-style AI apps, "detect risky
  AI usage" insider risk policies, and retention on AI interactions.
- **Sensitivity label inheritance** — if Copilot grounds a response in a document labelled
  *Confidential*, the generated output **inherits the most restrictive label**, and DLP policies apply
  to it. This is the single most quotable Purview-for-AI fact.
- **Communication compliance** and **eDiscovery/Audit** cover AI prompts and responses as records.

> **Exam framing:** "Determine whether Microsoft 365 Copilot can expose HR salary files to the wider
> organisation, before rolling it out." → **Purview DSPM for AI oversharing assessment**. Not Defender
> for AI (that's runtime attack detection), not a content filter (that's harm categories).

## 14. Microsoft Entra Agent ID

The identity layer for AI agents — treat an agent as a first-class, governable principal.
- Agents created in **Microsoft Copilot Studio** and **Microsoft Foundry** are **automatically
  assigned an Entra Agent ID** and appear in a **unified directory of agent identities**.
- Because they are directory objects, agents get the identity toolchain: **Conditional Access**
  policies targeting agent identities, ownership and lifecycle management, **access reviews**,
  least-privilege role assignment, and audit.
- Agents built **outside** Foundry/Copilot Studio can be brought under governance by registering them
  through the **AI Gateway** (see below).
- **Defender XDR blast-radius analysis / attack paths for agent identities** — answers "if this agent
  is compromised, what can it reach?" by walking the agent's permissions and connections. Recognise
  the phrase *blast radius* as pointing to **Defender XDR**, not Entra.

> **Exam framing:** "An autonomous agent must only access the finance data source, only from a
> compliant corporate network, and its permissions must be recertified quarterly." →
> **Entra Agent ID** (identity) + **Conditional Access** (the conditions) + **access review**
> (recertification).

## 15. Copilot Studio agent runtime protection

Real-time protection for **Copilot Studio** agents is delivered through **Microsoft Defender for Cloud
Apps**: session-level monitoring and control of agent behaviour, anomaly detection, and the ability to
block risky agent actions at runtime. Pair with **Purview DLP** so an agent cannot surface labelled
content to an unauthorised user.

## 16. AI Gateway in Azure API Management

Put APIM in front of model endpoints so AI traffic gets the same treatment as any other API.
- **Token limit policy** — per-consumer TPM caps; prevents denial-of-wallet and noisy neighbours.
- **Token metric / emit-token-metric policy** — per-app, per-user token telemetry for chargeback.
- **Semantic caching** — vector-similarity cache of responses; cuts cost and latency.
- **Load balancing and circuit breaker** across multiple model deployments/regions.
- **Credential manager** — the backend model key is held by APIM, never by the client.
- **Authentication**: validate JWT / Entra ID tokens at the gateway; mTLS to the backend.
- **Content safety policy** — call Azure AI Content Safety inline from the gateway.
- Also the registration point that brings **non-Foundry agents** under **Entra Agent ID** governance.

> **Exam framing:** "Multiple internal apps share one Azure OpenAI deployment. One app's runaway loop
> must not consume the whole quota, and per-app usage must be billable." → **AI Gateway in APIM**:
> token limit policy + emit-token-metric policy.

---

## 17. Domain 3 self-check

1. Which disk encryption option covers the **temp disk** and the **cache**?
2. Which Defender for Servers plan includes FIM and JIT?
3. What does Azure Arc actually give you, in one sentence?
4. NSGs vs Kubernetes network policies — which sees pod-to-pod traffic?
5. How do you stop a vulnerable image in ACR from being pulled at all?
6. Direct vs indirect prompt injection — define each, and name the control.
7. Which product finds **oversharing** before a Copilot rollout?
8. Which product raises a **jailbreak** alert at runtime?
9. Where does the phrase "blast radius" for an agent identity point?
10. What happens to a Copilot response grounded in a *Confidential*-labelled document?

Next: [Domain 4 — Posture and Monitoring](04-posture-and-monitoring.md)
