# SC-500 Domain 1 — Manage Identity, Access, and Governance (20–25%)

Everything in Azure security starts here. If an attacker owns the identity, no network control saves
you. This domain is about **who can do what, where, and for how long**.

---

## 1. Microsoft Entra ID — the security-relevant parts

### 1.1 The identity types, and why the distinction matters

| Type | What it is | Credential | Typical exam use |
|---|---|---|---|
| **User** | A human | Password + MFA / passwordless | Conditional Access targets |
| **Group** | Collection; security groups can be assigned to roles | — | Role-assignable groups for PIM |
| **Service principal** | An app's identity in *your* tenant | Client secret or certificate | Legacy automation, CI/CD |
| **Managed identity** | A service principal Azure creates and rotates for you | **None you handle** | The right answer to "no stored credentials" |
| **Workload identity** | Umbrella term for SP + managed identity | — | Workload Identity Premium licensing |
| **Entra Agent ID** | Identity for an **AI agent** (Foundry / Copilot Studio) | Managed automatically | New in SC-500 — see Domain 3 |

**Managed identity: system-assigned vs user-assigned** — a guaranteed exam question.

| | System-assigned | User-assigned |
|---|---|---|
| Lifecycle | Tied to one resource; deleted with it | Standalone Azure resource; survives |
| Cardinality | 1 resource : 1 identity | 1 identity : many resources |
| Choose when | A single app needs access; simplest | **Many** resources need the *same* permissions, or the identity must exist *before* the resource (e.g. pre-authorising ACR pull for a VMSS) |

> **Exam trap:** "Ten VMs in a scale set must all read the same Key Vault secret, and role assignments
> must be configured once." → **User-assigned**. If you pick system-assigned you'd need ten role
> assignments. Conversely, "one Logic App, minimum effort" → **system-assigned**.

### 1.2 Authentication strength: MFA and passwordless

Methods, from weakest to strongest:

1. SMS / voice call — phishable, avoid; Microsoft is retiring it as a primary method
2. Microsoft Authenticator push with **number matching** (now on by default)
3. OATH TOTP hardware/software tokens
4. **Passwordless**: Windows Hello for Business, Microsoft Authenticator passwordless sign-in, FIDO2 security keys
5. **Certificate-based authentication (CBA)** — smartcard/PIV, for high-assurance environments

**Authentication strengths** is the Conditional Access control that lets you *require a specific
tier*, e.g. "phishing-resistant MFA" (FIDO2, Windows Hello for Business, or CBA only).

> **Exam trap:** "Global Administrators must use phishing-resistant MFA." Do **not** answer "require
> MFA" — plain MFA allows SMS. The answer is a Conditional Access policy with the built-in
> **phishing-resistant MFA authentication strength**, scoped to the directory role.

### 1.3 Conditional Access — the policy engine

Conditional Access (CA) is an **if-then** engine evaluated at every token request.

```
IF   Assignments  (users/groups/roles, target resources, network, device platform,
                   client app, device state, user/sign-in risk, authentication flow)
THEN Access controls
       Block  — OR —
       Grant with: require MFA / authentication strength / compliant device /
                   Entra hybrid joined / approved client app / app protection policy /
                   terms of use / password change
     Session controls: sign-in frequency, persistent browser, Conditional Access App
                       Control (MDCA proxy), token protection, disable resilience defaults
```

**Rules of evaluation you must know:**
- All policies that match are evaluated. **Block always wins** over any Grant.
- Multiple grant controls can be combined with **"Require all"** (AND) or **"Require one"** (OR).
- CA runs **after** first-factor authentication succeeds. It cannot stop a password from being validated.
- CA requires **Entra ID P1**. Risk-based CA (user risk / sign-in risk) requires **P2**.
- **Report-only mode** logs what *would* have happened without enforcing — the correct answer to "test
  the policy without impacting users".
- **Emergency access ("break-glass") accounts must be excluded** from every CA policy. This is
  examinable: locking yourself out of the tenant with a CA policy is the classic failure.

**Continuous Access Evaluation (CAE)** — normally an access token is valid ~60–90 minutes, so a
disabled user keeps access until it expires. CAE lets Entra ID push critical events (account
disabled, password reset, admin-initiated revoke, detected risk, IP location change) to supporting
resource providers (Exchange, SharePoint, Teams, Graph) which then **reject the token in near real
time**. If a question says "revoke access immediately / within minutes, not an hour" → CAE.

### 1.4 Identity Protection (Entra ID P2)

Two risk signals, and they mean different things:

| | **User risk** | **Sign-in risk** |
|---|---|---|
| Question answered | "Is this identity compromised?" | "Is *this particular sign-in* the real user?" |
| Example detections | Leaked credentials found in a dump, Entra threat intel | Impossible travel, anonymous IP/Tor, unfamiliar sign-in properties, malware-linked IP, password spray |
| Standard remediation | **Require secure password change** | **Require MFA** |

> **Exam trap:** Remediating *user* risk with MFA does not clear the risk state — the user must change
> their password. Remediating *sign-in* risk with a password change is overkill. Match the pair.

### 1.5 Privileged Identity Management (PIM) — Entra ID P2

PIM converts **standing** privilege into **just-in-time, time-bound, approved, audited** privilege.

Key concepts:
- **Eligible** vs **Active** assignment. Eligible = the user must *activate* to use the role.
- Activation settings per role: max duration, **require MFA on activation**, **require justification**,
  **require approval** (with named approvers), require ticket number, require **Conditional Access
  authentication context**.
- **Access reviews** — periodic recertification of who still needs a role.
- **Alerts** — e.g. "too many Global Administrators", "roles assigned outside of PIM".
- PIM covers **Entra roles**, **Azure resource roles (RBAC)**, and **PIM for Groups** (making group
  membership/ownership itself eligible — the way you do JIT for anything that can be group-driven).

> **Exam trap:** "A user must approve each elevation and the elevation must expire after 4 hours"
> → PIM with approval + max activation duration. Not an access review (that's periodic
> recertification, not per-elevation), and not a custom RBAC role (that changes *what*, not *when*).

### 1.6 Enterprise apps, app registrations and consent

- **App registration** = the application *definition* (lives in the home tenant).
- **Enterprise application** = the **service principal**, the app's local instance in *your* tenant.
  Multi-tenant apps have one registration and many service principals.
- **Delegated permissions** — the app acts *as the signed-in user*; effective access is the
  intersection of app permission and user permission.
- **Application permissions** — the app acts *as itself*, with no user. Always require admin consent.
- **Illicit consent grant attack**: a user is phished into consenting to a malicious OAuth app which
  then reads their mail via a refresh token — no password needed, and MFA doesn't stop it.

**Controls, in order of strength:**
1. **Disable user consent entirely** (admins consent for all apps)
2. **Consent to apps from verified publishers, for selected low-impact permissions** ← the balanced
   answer Microsoft usually wants
3. **Admin consent workflow** — users request, admins approve, with an audit trail
4. **App governance** in Microsoft Defender for Cloud Apps — detects and auto-disables anomalous OAuth apps

### 1.7 Entra ID Governance (add-on licence)

- **Entitlement management** — access packages bundling groups, apps, and SharePoint sites with a
  request/approval workflow and automatic expiry. The right answer for **guest/partner lifecycle**.
- **Access reviews** — recurring recertification, can auto-remove non-responders.
- **Lifecycle workflows** — joiner/mover/leaver automation.

---

## 2. Azure Key Vault

### 2.1 What goes in it

| Object | Contents | Notes |
|---|---|---|
| **Secret** | Any string ≤25 KB | Connection strings, passwords, API keys |
| **Key** | Asymmetric/symmetric key material | Can be **non-exportable**; used for CMK encryption, signing |
| **Certificate** | An X.509 cert + its private key | Auto-enrolment/renewal with integrated CAs (DigiCert, GlobalSign) |

### 2.2 Tiers and HSM options — an exam favourite

| Option | Key protection | FIPS level | Use when |
|---|---|---|---|
| Key Vault **Standard** | Software-protected, shared hardware | FIPS 140-2 **Level 1** | Dev/test, secrets |
| Key Vault **Premium** | **HSM**-backed keys, shared HSM | FIPS 140-2 **Level 3** | Production CMK, regulatory need for HSM |
| **Managed HSM** | Single-tenant, **dedicated** HSM pool | FIPS 140-2 Level 3 | Strict compliance, sole ownership of key material, high key throughput |
| **Azure Dedicated HSM / Payment HSM** | Bare-metal HSM appliance you administer | Level 3 | Lift-and-shift of legacy PKCS#11 apps, PCI PIN |

> **Exam trap:** "Keys must be protected by a **single-tenant** HSM that Microsoft cannot access."
> → **Managed HSM**, not Key Vault Premium (Premium's HSM is multi-tenant).

### 2.3 Two permission models — know both

| | **Access policies** (legacy) | **Azure RBAC** (recommended) |
|---|---|---|
| Scope granularity | Whole vault only | Management group → subscription → RG → **vault → individual secret/key** |
| Where managed | On the vault | Azure RBAC, unified with everything else |
| PIM support | No | **Yes** |
| Roles | 3 permission sets (keys/secrets/certs) | Key Vault Administrator, Key Vault Secrets User, Key Vault Crypto Officer, Key Vault Reader… |

Microsoft's guidance is RBAC. If a question mentions PIM on a vault, per-secret scope, or
"consistent with other Azure resources", the answer is RBAC.

> **Critical distinction:** the **data plane** (read the secret's value) and the **management plane**
> (change the vault's firewall) are separate. An Owner on the vault can *modify* it but **cannot read
> a secret** unless they also hold a data-plane role. This is a favourite yes/no item.

### 2.4 Protection features

- **Soft delete** — deleted objects recoverable for 7–90 days. **Now mandatory and cannot be disabled.**
- **Purge protection** — during the retention window, deleted objects **cannot be permanently purged**,
  not even by an Owner. Once enabled it **cannot be turned off**. Required for CMK scenarios and for
  ransomware resistance. Know that irreversibility.
- **Key Vault firewall** — default is "allow public access from all networks". Harden to selected
  networks + private endpoint. **"Allow trusted Microsoft services to bypass this firewall"** is the
  checkbox that lets Defender, Backup, ADF etc. keep working.
- **Key rotation policy** — automatic rotation of keys on a schedule, with near-expiry Event Grid events.
- **Defender for Key Vault** — detection plane: alerts on unusual access patterns, access from a Tor
  exit node, a suspicious volume of secret listings, or access by an identity that has never touched
  the vault. Detection, *not* prevention.

---

## 3. Azure RBAC and Entra roles

### 3.1 Two role systems, one exam confusion

| | **Entra ID roles** | **Azure RBAC roles** |
|---|---|---|
| Control what? | The **directory**: users, groups, apps, CA policies | **Azure resources**: VMs, storage, vaults |
| Scope | Tenant (and administrative units) | Management group / subscription / RG / resource |
| Examples | Global Administrator, User Administrator, Security Reader, Application Administrator | Owner, Contributor, Reader, User Access Administrator |
| Managed in | Entra admin centre | Azure portal → IAM |

**The bridge:** a Global Administrator has *no* Azure resource access by default. They can toggle
**"Access management for Azure resources"** in Entra properties to grant themselves **User Access
Administrator at root (/)**, then assign themselves anything. Know this — it's both an exam item and
a real privilege-escalation path you should monitor.

### 3.2 How an RBAC decision is made

```
Effective permission = union of all Allow role assignments at all inherited scopes
                       MINUS anything matched by a Deny assignment
```
- Role assignments are **additive** and **inherit downward**.
- **Deny assignments always win** over Allow. You cannot create them directly in the portal — they
  come from **Azure Blueprints (deprecated)** or **managed applications**.
- **Azure RBAC does not apply to the data plane by default** for every service — e.g. a storage
  Contributor can rotate keys and thereby reach data, but reading a blob under Entra auth needs
  **Storage Blob Data Reader**. Management-plane vs data-plane again.

### 3.3 Custom roles

Built from `Actions`, `NotActions`, `DataActions`, `NotDataActions`, plus `AssignableScopes`.

```jsonc
{
  "Name": "VM Operator - No Delete",
  "IsCustom": true,
  "Description": "Start, stop and restart VMs but never delete them.",
  "Actions": [
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Compute/virtualMachines/deallocate/action",
    "Microsoft.Compute/virtualMachines/read"
  ],
  "NotActions": [],
  "AssignableScopes": [ "/subscriptions/00000000-0000-0000-0000-000000000000" ]
}
```
Rules worth memorising:
- `NotActions` is **not a deny** — it subtracts from the `Actions` in *this* role only. Another role
  assignment can still grant it.
- Wildcards are allowed in `Actions` but **not** in `AssignableScopes`.
- Max 5,000 custom roles per tenant; a role must have at least one assignable scope.

### 3.4 Remediating over-privilege

The exam expects you to name the tool:
- **Defender for Cloud / Permissions Management (CIEM)** — computes the **Permissions Creep Index
  (PCI)**: granted permissions vs permissions actually *used*, across Azure, AWS and GCP. Generates
  right-sized roles.
- **Entra ID access reviews** — recertify membership.
- **PIM** — remove standing access and make it eligible instead.

### 3.5 Resource locks

| Lock | Blocks | Still allowed |
|---|---|---|
| **ReadOnly** | Any write and any delete | Read operations |
| **CanNotDelete** (Delete) | Delete | Read and write |

- Applied at subscription / RG / resource; **inherits downward**; the **most restrictive lock wins**.
- Locks apply to **management-plane** operations only — a ReadOnly lock on a storage account does not
  stop someone writing a blob.
- Managing locks requires `Microsoft.Authorization/locks/*` — held by **Owner** and **User Access
  Administrator**, not Contributor.
- Watch for side effects: ReadOnly on an RG containing a VM blocks starting the VM (start is a write).

---

## 4. Governance: Azure Policy and compliance

### 4.1 Policy effects — memorise this table

| Effect | When it acts | What it does |
|---|---|---|
| **Deny** | At deployment | Blocks the create/update outright |
| **Audit** | At deployment + on scan | Allows it, flags non-compliant |
| **AuditIfNotExists** | On scan | Flags when a *related* resource is missing (e.g. no diagnostic setting) |
| **DeployIfNotExists (DINE)** | On scan / deployment | **Deploys** the missing related resource. Needs a **managed identity** on the assignment |
| **Modify** | At deployment | Adds/updates/removes properties or tags on the resource. Needs a managed identity |
| **Append** | At deployment | Adds fields to the request |
| **Disabled** | — | Turns the rule off without unassigning |
| **Manual** | — | Attestation-based for non-technical controls |

> **Exam trap #1:** DeployIfNotExists and Modify **do not act retroactively on their own**. Existing
> non-compliant resources need a **remediation task** to be created. If a question says "existing
> resources must also be brought into compliance", the answer includes *creating a remediation task*.
>
> **Exam trap #2:** DINE and Modify assignments **require a managed identity with sufficient RBAC**.
> "The policy is assigned but nothing is deploying" → the assignment's identity lacks the role.

### 4.2 Structure

```
Policy definition  →  Initiative (policy set)  →  Assignment (at a scope, with parameters & exclusions)
```
- Assign at **management group** for tenant-wide reach — this is the "at scale" answer.
- **Exemptions** (with expiry and a category of Waiver or Mitigated) are the supported way to carve out
  an exception; **exclusions** (scope-based) are blunter.
- Compliance evaluation runs every **24 hours**, or on demand.

**Example custom definition — deny public blob access:**
```json
{
  "properties": {
    "displayName": "Deny storage accounts that allow public blob access",
    "mode": "Indexed",
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "type", "equals": "Microsoft.Storage/storageAccounts" },
          { "field": "Microsoft.Storage/storageAccounts/allowBlobPublicAccess", "equals": "true" }
        ]
      },
      "then": { "effect": "deny" }
    }
  }
}
```

### 4.3 Regulatory compliance in Defender for Cloud

- The **Microsoft Cloud Security Benchmark (MCSB)** is applied by default to every subscription.
- You can add standards: ISO 27001, PCI DSS 4.0, NIST SP 800-53, CIS, SOC 2, and local ones.
- Standards are implemented as **policy initiatives**; the compliance dashboard is a rendering of
  policy compliance data, which is why Policy and Defender for Cloud are the same topic in disguise.
- **Custom standards** let you group your own initiatives into a named compliance view.

### 4.4 Azure Backup security (in scope for governance)

- **Soft delete** on Recovery Services vaults — deleted backups retained 14 days (now configurable,
  and can be made **always-on/immutable**).
- **Immutable vaults** — lock the vault so retention can only be extended, never shortened. The
  ransomware answer.
- **Multi-user authorisation (MUA)** using a **Resource Guard** — a destructive operation (disable
  soft delete, reduce retention, delete backup data) requires approval from a second identity that
  holds access to the Resource Guard, typically in a *different* subscription/tenant. This is the
  "prevent a compromised backup admin from destroying backups" answer.
- **Cross-region restore**, and encryption with **customer-managed keys**.

### 4.5 Securing infrastructure as code (new emphasis)

- **Defender for Cloud DevOps security** — connect Azure DevOps, GitHub, and GitLab; surfaces IaC
  misconfigurations, exposed secrets, and code vulnerabilities in the Defender for Cloud portal, and
  maps a running resource back to the repo and pipeline that created it.
- **Microsoft Security DevOps** GitHub Action / Azure DevOps extension — runs template analysers
  (**Template Analyzer** for ARM/Bicep, **Terrascan** for Terraform), Trivy, and secret scanning in CI.
- **GitHub Advanced Security** — secret scanning with **push protection** (blocks the commit),
  CodeQL, and Dependabot.
- Principle: **shift left**. Azure Policy blocks at deploy time; IaC scanning blocks at *commit* time.
  A question asking to stop a misconfiguration "before deployment / in the pipeline" wants the latter.

---

## 5. Worked example — tying the domain together

> **Scenario.** A payments team needs to run a nightly Azure Function that reads a database password
> from Key Vault. Requirements: no credentials in code or config; the vault must not be reachable
> from the internet; only two named engineers may read the secret, and only after approval, for a
> maximum of two hours; the secret must survive accidental deletion by an Owner; and any anomalous
> access must raise an alert.

| Requirement | Control |
|---|---|
| No credentials in code | **System-assigned managed identity** on the Function App |
| Function can read the secret | Assign **Key Vault Secrets User** to that identity, **scoped to the single secret** |
| Vault not internet-reachable | Key Vault firewall → **Disable public access** + **private endpoint** in the Function's VNet (Function on a Premium/ASE plan with VNet integration) |
| Two engineers, approval, 2-hour cap | **PIM for Azure resources**: eligible assignment of *Key Vault Secrets User*, require approval, require MFA, max duration 2 h |
| Survives deletion by an Owner | **Purge protection** enabled (plus soft delete, which is now mandatory) |
| Alert on anomalous access | **Defender for Key Vault**, plus diagnostic settings → Log Analytics for hunting |

Note how each requirement maps to exactly one control, and none of them substitute for another. That
is precisely how SC-500 case studies are scored.

---

## 6. Domain 1 self-check

Answer out loud before moving on:

1. Which needs Entra ID P2: Conditional Access, or risk-based Conditional Access?
2. A Contributor on a Key Vault using RBAC — can they read a secret?
3. Which policy effect needs a managed identity, and why?
4. A user is flagged for leaked credentials. What remediation clears the risk?
5. Your CA policy blocks legacy authentication tenant-wide. What must you exclude?
6. Which HSM option is single-tenant?
7. What does `NotActions` do — and what doesn't it do?
8. How does a Global Administrator gain access to Azure resources?

Next: [Domain 2 — Storage, Databases and Networking](02-storage-databases-networking.md)
