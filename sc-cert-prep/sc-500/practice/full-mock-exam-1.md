# SC-500 Full Mock Exam 1

**40 questions · 100 minutes · target 78%+ (31/40) before booking.**

Includes one case study, mirroring the real form. Time yourself. Do not look anything up.
Answer key with explanations at the end.

---

## Section 1 — Standalone questions (Q1–Q34)

**Q1.** Which two are true of a user-assigned managed identity? (Choose 2)
A. It is deleted when the resource using it is deleted
B. It can be assigned to multiple resources
C. It can exist before any resource uses it
D. It requires a client secret you must rotate

**Q2.** A Conditional Access policy blocks legacy authentication for all users. What must you do to avoid a tenant lockout?
A. Enable security defaults
B. Exclude emergency access accounts
C. Set the policy to report-only permanently
D. Exclude the Global Administrator role from all policies

**Q3.** Which requires Entra ID P2?
A. Conditional Access requiring MFA
B. Named locations
C. Sign-in risk-based Conditional Access
D. Self-service password reset

**Q4.** You must give an application read access to a single secret in a Key Vault that uses Azure RBAC. What is the least-privileged assignment?
A. Key Vault Administrator at the vault
B. Key Vault Secrets User at the secret scope
C. Contributor at the resource group
D. Reader at the vault

**Q5.** Which Key Vault feature, once enabled, cannot be disabled?
A. Soft delete
B. Purge protection
C. The Key Vault firewall
D. RBAC authorisation

**Q6.** An Azure Policy with the Modify effect is assigned but no tags are being added. What is the most likely cause?
A. The policy needs the Deny effect
B. The assignment's managed identity lacks the required role
C. Policy evaluation only runs monthly
D. Modify cannot add tags

**Q7.** Which lock type prevents starting a virtual machine?
A. CanNotDelete
B. ReadOnly
C. Neither
D. Both

**Q8.** Which SAS can be revoked by removing the signing user's directory permissions?
A. Account SAS
B. Service SAS
C. User delegation SAS
D. All of them

**Q9.** You disable `allowSharedKeyAccess` on a storage account. What breaks?
A. Entra ID authenticated access
B. Access using the storage account keys and service/account SAS
C. Private endpoint connectivity
D. Blob encryption at rest

**Q10.** Which is required for a private endpoint to work correctly? (Choose 2)
A. A private DNS zone linked to the virtual network
B. A service endpoint on the subnet
C. An available private IP in the subnet
D. Public network access enabled on the resource

**Q11.** Which protects Azure SQL data from a database administrator?
A. Transparent Data Encryption
B. Dynamic Data Masking
C. Always Encrypted
D. SQL auditing

**Q12.** Which Azure Firewall SKU provides IDPS?
A. Basic
B. Standard
C. Premium
D. All SKUs

**Q13.** By default, is outbound internet traffic from a VM allowed by NSG rules?
A. Yes, by rule AllowInternetOutBound at priority 65001
B. No, DenyAllOutBound blocks it
C. Only if a public IP is assigned
D. Only with a UDR

**Q14.** Which control cannot be overridden by a subscription owner editing an NSG?
A. An Azure Policy audit rule
B. An AVNM security admin rule
C. A resource lock
D. A service tag

**Q15.** A web app must be geo-blocked from three countries. What do you configure?
A. An NSG rule with a country service tag
B. A WAF custom rule with a geo-match condition
C. Azure Firewall network rule
D. DDoS Network Protection

**Q16.** Which DDoS tier is billed per protected public IP address?
A. Infrastructure protection
B. DDoS Network Protection
C. DDoS IP Protection
D. WAF rate limiting

**Q17.** Which disk encryption option is mutually exclusive with Azure Disk Encryption?
A. Server-side encryption with PMK
B. Encryption at host
C. Infrastructure encryption
D. Double encryption at rest

**Q18.** Which Defender for Servers plan includes agentless malware scanning and adaptive application controls?
A. Plan 1
B. Plan 2
C. Both
D. Neither

**Q19.** Which two are enabled by connecting a server with Azure Arc? (Choose 2)
A. Azure Policy guest configuration
B. Just-in-time VM access
C. Defender for Servers protection
D. Azure Bastion connectivity

**Q20.** Which control filters pod-to-pod traffic inside an AKS cluster?
A. NSG on the node subnet
B. Kubernetes network policy
C. Azure Firewall application rule
D. Azure Policy for AKS

**Q21.** Which ACR SKU is required for private endpoints and content trust?
A. Basic
B. Standard
C. Premium
D. All SKUs

**Q22.** Where do you disable local Kubernetes accounts so that only Entra ID can authenticate to the AKS API server?
A. `disableLocalAccounts` on the cluster
B. A Kubernetes network policy
C. An Azure Policy deny rule on pods
D. The kubelet identity

**Q23.** Which App Service feature injects a Key Vault secret into an app setting without code changes?
A. Easy Auth
B. Key Vault references
C. Access restrictions
D. VNet integration

**Q24.** What does Foundry **groundedness detection** evaluate?
A. Whether the prompt attempts a jailbreak
B. Whether the response is supported by the provided source material
C. Whether the output reproduces copyrighted material
D. Whether the prompt contains PII

**Q25.** A malicious instruction is embedded in a web page the agent browses. This is:
A. Direct prompt injection
B. Indirect prompt injection (XPIA)
C. Model inversion
D. Denial-of-wallet

**Q26.** Which product automatically assigns identities to agents created in Copilot Studio and Foundry?
A. Microsoft Entra Agent ID
B. Microsoft Defender for AI Services
C. Purview DSPM for AI
D. Azure API Management

**Q27.** Which delivers real-time runtime protection for Copilot Studio agents?
A. Microsoft Defender for Cloud Apps
B. Microsoft Defender for Endpoint
C. Azure Policy
D. Foundry evaluations

**Q28.** What does a Copilot response inherit when grounded in a document labelled *Highly Confidential*?
A. Nothing; labels apply only to files
B. The most restrictive sensitivity label of its grounding data
C. A watermark only
D. The label of the user's mailbox

**Q29.** Which two are Defender CSPM features? (Choose 2)
A. Secure score
B. Cloud security explorer
C. AI security posture management
D. MCSB compliance dashboard

**Q30.** Which Sentinel component performs an action in an external system?
A. Automation rule
B. Playbook
C. Watchlist
D. Workbook

**Q31.** Which analytics rule type correlates low-fidelity alerts across products into multistage attack incidents?
A. Scheduled query
B. NRT
C. Fusion
D. Threat intelligence

**Q32.** Which mechanism defines what the Azure Monitor Agent collects?
A. A data collection rule
B. A watchlist
C. A workbook
D. A commitment tier

**Q33.** Which is an outside-in, unauthenticated discovery capability?
A. Defender for Cloud asset inventory
B. Defender EASM
C. Cloud security explorer
D. Sentinel workbooks

**Q34.** What is the Permissions Creep Index?
A. The number of role assignments per user
B. The ratio of permissions granted to permissions actually used
C. The number of privileged roles in the tenant
D. The rate of new role assignments per month

---

## Section 2 — Case study (Q35–Q40)

### Overview
**Fabrikam Health** runs a patient-portal workload in Azure, a data-analytics estate in AWS, and 180
Windows servers in two on-premises data centres. They are launching an internal clinical assistant
built on Microsoft Foundry, grounded in SharePoint clinical documentation.

### Existing environment
- Azure: App Service (patient portal), Azure SQL Database (patient records), a storage account holding
  scanned documents, all in one subscription.
- AWS: one AWS Organization with 22 accounts.
- On-premises: 180 Windows Server 2019/2022 machines, not connected to Azure.
- Entra ID P2 licensing. No PIM configured. Six permanent Global Administrators.
- Microsoft Defender for Cloud is enabled on the free tier only.

### Requirements
1. Patient records must be unreadable by database administrators, and the application must perform
   equality lookups on the patient identifier column.
2. The Azure SQL Database must not be reachable from the public internet.
3. Support engineers must connect to backend VMs without any VM having a public IP address.
4. PCI DSS and HIPAA compliance must be reported for Azure, AWS, and the on-premises servers in a
   single dashboard.
5. The security team must be able to ask ad-hoc questions such as "which internet-exposed resource can
   reach the patient records database?"
6. Before launch, the team must determine whether the clinical assistant could surface HR or finance
   documents that staff should not see.
7. Jailbreak attempts against the clinical assistant must generate alerts that correlate with the
   user's sign-in activity.
8. Global Administrator access must be time-bound and require approval.

---

**Q35.** Which solution satisfies requirement 1?
A. Transparent Data Encryption with a customer-managed key
B. Always Encrypted with randomised encryption
C. Always Encrypted with deterministic encryption
D. Dynamic Data Masking on the patient identifier column

**Q36.** Which two actions satisfy requirement 2? (Choose 2)
A. Create a private endpoint for the Azure SQL logical server
B. Add a server firewall rule for the App Service outbound IP addresses
C. Set public network access to Disabled
D. Enable "Allow Azure services and resources to access this server"

**Q37.** Which satisfies requirement 3?
A. Just-in-time VM access
B. Azure Bastion
C. A site-to-site VPN
D. Azure Firewall DNAT rules

**Q38.** Which three actions are required for requirement 4? (Choose 3)
A. Onboard the 180 on-premises servers with Azure Arc
B. Create a Defender for Cloud connector for the AWS management account with organisation onboarding
C. Assign the PCI DSS and HIPAA standards in Regulatory compliance
D. Deploy Microsoft Sentinel and import AWS CloudTrail
E. Enable Defender EASM

**Q39.** Which two are required for requirements 5? (Choose 2)
A. Enable the Defender CSPM plan
B. Use cloud security explorer
C. Deploy a Sentinel workbook
D. Enable Defender for Storage

**Q40.** Match requirements 6, 7 and 8 to the correct products.
Requirement 6 → ___ Requirement 7 → ___ Requirement 8 → ___
Options: (i) Microsoft Purview DSPM for AI · (ii) Microsoft Defender for AI Services ·
(iii) Privileged Identity Management · (iv) Foundry content filters · (v) Defender EASM

---
---

# Answer Key

| Q | Ans | Q | Ans | Q | Ans | Q | Ans |
|---|---|---|---|---|---|---|---|
| 1 | B, C | 11 | C | 21 | C | 31 | C |
| 2 | B | 12 | C | 22 | A | 32 | A |
| 3 | C | 13 | A | 23 | B | 33 | B |
| 4 | B | 14 | B | 24 | B | 34 | B |
| 5 | B | 15 | B | 25 | B | 35 | C |
| 6 | B | 16 | C | 26 | A | 36 | A, C |
| 7 | B | 17 | B | 27 | A | 37 | B |
| 8 | C | 18 | B | 28 | B | 38 | A, B, C |
| 9 | B | 19 | A, C | 29 | B, C | 39 | A, B |
| 10 | A, C | 20 | B | 30 | B | 40 | 6→(i), 7→(ii), 8→(iii) |

## Explanations for the ones people get wrong

**Q7 — ReadOnly blocks starting a VM.** Starting a VM is a *write* operation
(`.../virtualMachines/start/action`), so ReadOnly blocks it. CanNotDelete does not. This surprises
people every time.

**Q9 — disabling shared key access also kills SAS.** Service SAS and account SAS are *signed with the
account key*, so disabling shared key auth invalidates them. Only **user delegation SAS** (signed with
an Entra credential) keeps working. Entra-authenticated access and encryption are unaffected.

**Q10 — B is wrong and D is wrong.** A service endpoint is a *different* mechanism and is not needed;
adding one alongside a private endpoint is a common misconfiguration. Public network access does not
need to be enabled — you usually disable it.

**Q13 — outbound is allowed by default.** The asymmetry between inbound (denied at 65500) and outbound
(allowed at 65001) is one of the most reliably tested NSG facts.

**Q17 — ADE and encryption at host cannot coexist** on the same VM. If a stem enables one, the other
is unavailable.

**Q19 — JIT is Azure-only.** Arc gives you policy, Defender for Servers, Monitor, and RBAC on a
non-Azure machine, but JIT manipulates Azure NSG/Firewall rules and does not apply. Bastion likewise
connects to Azure VMs.

**Q24 — groundedness ≠ protected material.** Groundedness asks "is this supported by the sources?";
protected-material detection asks "is this verbatim copyrighted content?". Both are Foundry guardrails,
and the exam will offer them as alternatives.

**Q29 — secure score and the MCSB dashboard are free.** The paid line sits at attack paths, security
explorer, agentless scanning, sensitive data discovery, AI-SPM, DevOps posture, and governance rules.

**Q35 — deterministic, not randomised.** Randomised is more secure but makes equality lookups
impossible. The requirement for lookups forces deterministic. (Range queries would force secure enclaves.)

**Q36 — D is the trap.** "Allow Azure services and resources to access this server" opens the server to
**any** Azure resource in **any** tenant. It is the opposite of the requirement. B is also insufficient
alone — App Service outbound IPs are public, so traffic still traverses the internet.

**Q38 — E is a distractor.** EASM discovers unknown internet-facing assets; it contributes nothing to a
unified compliance dashboard. Sentinel (D) gives you logs, not a compliance posture view.

**Q39 — the plan matters.** Cloud security explorer does not exist on the free tier, so enabling
**Defender CSPM** is part of the answer, not an assumption.

**Q40 — three different products, three different questions.** Oversharing before launch is a *data
governance* question (Purview DSPM for AI). Jailbreak alerting correlated with sign-ins is a *runtime
detection* question (Defender for AI Services, whose alerts flow into Defender XDR alongside identity
alerts). Time-bound approved admin access is *identity governance* (PIM). Foundry content filters
would block or annotate the jailbreak but would not raise a correlated SOC alert.

---

## Scoring guide

| Score | Read as |
|---|---|
| 36–40 | Book the exam |
| 31–35 | Passing range. Review misses, retake in 3 days |
| 25–30 | Two more weeks. Rework the domains you lost marks in |
| < 25 | Go back to the concept files; you are pattern-matching product names, not boundaries |
