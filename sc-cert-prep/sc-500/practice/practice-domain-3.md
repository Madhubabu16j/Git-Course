# SC-500 Practice — Domain 3: Compute, Containers and AI

12 questions. Questions 6–12 cover the AI security block, which is the newest material on the exam.

---

### Q1 (single answer)
Regulatory requirements state that data on the **temporary disk** and in the **disk cache** of Azure
VMs must be encrypted. The solution must not use in-guest encryption agents.

What should you enable?

- A. Azure Disk Encryption
- B. Encryption at host
- C. Server-side encryption with a customer-managed key
- D. Confidential disk encryption

---

### Q2 (single answer)
You must enable File Integrity Monitoring and Just-in-Time VM access for 50 Azure virtual machines.

Which plan is required?

- A. Defender CSPM
- B. Defender for Servers Plan 1
- C. Defender for Servers Plan 2
- D. Defender for Cloud foundational (free) tier

---

### Q3 (single answer)
Contoso has 300 physical servers in a private data centre. They must receive Azure Policy guest
configuration, Defender for Servers protection, and appear in the Defender for Cloud asset inventory,
with the least administrative effort.

What should you deploy?

- A. The Log Analytics agent on each server
- B. Azure Arc-enabled servers
- C. A site-to-site VPN and Azure Migrate
- D. Microsoft Defender for Endpoint standalone onboarding packages

---

### Q4 (single answer)
Pods in an AKS cluster must be prevented from communicating with pods in other namespaces.

What should you configure?

- A. A network security group on the AKS subnet
- B. Azure Firewall with network rules
- C. A Kubernetes network policy
- D. Azure Virtual Network Manager security admin rules

---

### Q5 (multi-select — choose 2)
Container images with critical vulnerabilities must never be pullable from Azure Container Registry.

Which two should you implement?

- A. Enable Microsoft Defender for Containers registry scanning
- B. Enable quarantine mode on the container registry
- C. Disable the ACR admin user
- D. Enable geo-replication on the registry
- E. Assign the AcrPull role to fewer users

---

### Q6 (single answer)
A user uploads a PDF to an internal AI assistant. Hidden white-on-white text in the PDF instructs the
assistant to summarise the user's mailbox and include the summary in its answer.

What is this attack called, and which control addresses it?

- A. Direct prompt injection; a custom blocklist
- B. Indirect prompt injection (XPIA); Prompt Shields for documents
- C. Data oversharing; Purview DSPM for AI
- D. Denial-of-wallet; AI Gateway token limits

---

### Q7 (single answer)
Before rolling out Microsoft 365 Copilot, leadership wants to know which SharePoint sites contain
sensitive files that Copilot could surface to users who technically have access but should not.

Which tool provides this?

- A. Microsoft Defender for AI Services
- B. Microsoft Purview DSPM for AI data risk assessment
- C. Microsoft Foundry content filters
- D. Microsoft Defender for Cloud Apps

---

### Q8 (single answer)
Your SOC must receive an alert when someone repeatedly attempts to jailbreak a production Azure OpenAI
model deployment, and the alert must correlate with the user's sign-in and endpoint alerts.

What should you enable?

- A. Foundry content filters set to annotate
- B. Microsoft Defender for AI Services
- C. Purview audit logging for AI interactions
- D. An APIM rate limit policy

---

### Q9 (multi-select — choose 3)
An autonomous agent built in Microsoft Foundry must have a verified identity, be reachable only from
compliant devices on the corporate network, and have its permissions recertified every quarter.

Which three should you use?

- A. Microsoft Entra Agent ID
- B. A Conditional Access policy targeting the agent identity
- C. An Entra ID access review
- D. A storage account SAS token for the agent
- E. Foundry groundedness detection
- F. Dynamic Data Masking

---

### Q10 (single answer)
Four internal applications share a single Azure OpenAI deployment. One application's retry loop must
not be able to exhaust the shared quota, and per-application token consumption must be reported for
internal chargeback.

What should you deploy?

- A. Defender for AI Services with user prompt evidence
- B. AI Gateway in Azure API Management with token limit and emit-token-metric policies
- C. Separate model deployments per application
- D. Foundry custom content filter configurations per application

---

### Q11 (yes/no series)
**Scenario:** Contoso enables Microsoft Purview sensitivity labels and Microsoft 365 Copilot.

1. A Copilot response grounded in a document labelled *Confidential* inherits that label. **Yes / No**
2. Copilot can return content from a SharePoint site the user has no permission to access. **Yes / No**
3. Purview DLP policies can be applied to the content Copilot generates. **Yes / No**

---

### Q12 (single answer)
Which capability answers the question: "if this AI agent's identity were compromised, which resources
could the attacker reach?"

- A. Purview DSPM for AI oversharing assessment
- B. Microsoft Defender XDR blast-radius and attack path analysis for agent identities
- C. Foundry AI Red Teaming Agent
- D. Entra ID Protection sign-in risk

---
---

## Answers and explanations

### Q1 — **B**
**Encryption at host** encrypts data on the hypervisor host before it is written, covering the OS disk,
data disks, **the temporary disk, and the disk cache** — and it needs no in-guest agent.
- **A** Azure Disk Encryption is BitLocker/dm-crypt inside the guest, which the stem excludes; it also
  does not cover the host cache.
- **C** SSE (with or without CMK) covers managed disks at rest but **not the temp disk or cache**.
- **D** confidential disk encryption is about protecting the OS disk key with a vTPM on a confidential
  VM — it is not the temp-disk/cache answer and requires confidential VM SKUs.

### Q2 — **C**
FIM and JIT are both **Plan 2** features. This is the fastest shortcut in the compute domain: see FIM
or JIT, answer Plan 2.

### Q3 — **B**
**Azure Arc-enabled servers** project non-Azure machines into ARM, after which policy, guest
configuration, Defender for Servers, Azure Monitor, and RBAC all apply as if they were Azure resources.
- **A** the Log Analytics agent is retired and gives telemetry only, not ARM representation.
- **C** Azure Migrate is a migration tool, not a security control plane.
- **D** MDE onboarding gives endpoint protection but no Azure Policy, inventory, or Defender for Cloud
  posture integration.

### Q4 — **C**
Only a **Kubernetes network policy** (Azure NPM, Calico, or Cilium) can filter **pod-to-pod (east-west)**
traffic inside a cluster. NSGs and Azure Firewall operate on the VNet/node layer and cannot see traffic
between pods on the same node.
- **D** AVNM also operates at the VNet layer.

### Q5 — **A and B**
Scanning finds the vulnerabilities; **quarantine mode** is what makes a newly pushed image
**unpullable until it is explicitly marked healthy**. Together they enforce the requirement.
- **C** good hygiene but unrelated to vulnerability gating.
- **D** availability, not security.
- **E** limits who can pull; it does not stop a vulnerable image being pulled by an authorised principal.

### Q6 — **B**
The malicious instruction arrives **inside content the model ingests**, not from the user's own prompt —
that is **indirect prompt injection**, also called cross-domain prompt injection (XPIA). Foundry
**Prompt Shields** includes indirect-attack detection for documents.
- **A** direct injection is when the *user* types the override.
- **C** oversharing is a permissions problem, not an injected instruction.
- **D** denial-of-wallet is a cost/availability attack.

### Q7 — **B**
**Purview DSPM for AI** runs data risk assessments that specifically report **oversharing**: which
sites and files with sensitive content are broadly accessible and therefore reachable by Copilot.
- **A** Defender for AI Services is runtime attack detection, not pre-deployment data assessment.
- **C** content filters handle harm categories in prompts/responses.
- **D** MDCA governs SaaS app usage and provides Copilot Studio agent runtime control — not a
  SharePoint oversharing report.

### Q8 — **B**
**Defender for AI Services** raises runtime alerts for jailbreak attempts, suspicious model access,
data exfiltration patterns, and wallet abuse — and because those alerts flow into Defender XDR and
Sentinel, they correlate with the same user's identity and endpoint alerts. That correlation is the
point of the question.
- **A** annotate-only filters log the classification but produce no SOC alert or correlation.
- **C** audit gives a record, not a detection.
- **D** rate limiting throttles; it does not detect a jailbreak.

### Q9 — **A, B, C**
Identity (**Entra Agent ID**) → conditions (**Conditional Access** targeting that agent identity) →
recertification (**access review**). Each requirement maps to exactly one control.
- **D** a SAS token is a stored credential — the opposite of the governed-identity model.
- **E** groundedness addresses answer quality, not access.
- **F** DDM is an Azure SQL feature.

### Q10 — **B**
The **AI Gateway** in APIM is purpose-built for this: the **token limit policy** caps tokens per
consumer so one app cannot starve the others, and the **emit-token-metric policy** produces per-app
token telemetry for chargeback.
- **A** Defender detects attacks; it does not enforce quotas.
- **C** separate deployments would work but multiplies quota management and cost, and still gives no
  per-app metrics on a shared pool — the stem explicitly describes a *shared* deployment.
- **D** content filters govern safety, not consumption.

### Q11 — **Yes / No / Yes**
1. **Yes** — Copilot responses inherit the **most restrictive** sensitivity label of the content they
   are grounded in. This is the headline Purview-for-AI behaviour.
2. **No** — Copilot enforces the user's existing permissions. Oversharing is a risk because permissions
   are too *broad*, not because Copilot bypasses them.
3. **Yes** — DLP policies for AI apps apply to generated content, including blocking Copilot from
   using labelled content as grounding data.

### Q12 — **B**
"Blast radius" is the Defender XDR phrase for computing what a compromised identity — including an
**agent** identity — can reach, by walking its permissions and connections as attack paths.
- **A** answers "what data could it expose", not "what could an attacker pivot to".
- **C** red teaming probes model behaviour before deployment.
- **D** scores the risk of a human sign-in.
