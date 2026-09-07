# SC-500 Practice — Domain 1: Identity, Access and Governance

12 original questions in Microsoft item styles. Answers and full explanations at the bottom.
**Cover the answers. Write your choice down before scrolling.**

---

### Q1 (single answer)
An Azure Function app must read a connection string from Azure Key Vault. The solution must not store
any credentials in application configuration and must minimise administrative effort.

What should you configure?

- A. A service principal with a client secret stored in app settings
- B. A system-assigned managed identity and a Key Vault RBAC role assignment
- C. A user-assigned managed identity and a Key Vault access policy
- D. A shared access signature for the Key Vault

---

### Q2 (single answer)
Your company requires that all Global Administrators authenticate using phishing-resistant methods
only. Users currently satisfy MFA using the Microsoft Authenticator app with number matching.

What should you implement?

- A. A Conditional Access policy that requires multifactor authentication, scoped to the Global Administrator role
- B. A Conditional Access policy that requires the "Phishing-resistant MFA" authentication strength, scoped to the Global Administrator role
- C. Enable the "Require MFA for administrators" security default
- D. An Identity Protection user risk policy set to High

---

### Q3 (multi-select — choose 2)
You must ensure that a deleted Key Vault secret cannot be permanently removed by anyone, including a
subscription Owner, for 90 days.

Which two settings should you configure? Each correct answer presents part of the solution.

- A. Enable soft delete with a 90-day retention period
- B. Enable purge protection
- C. Apply a CanNotDelete resource lock to the vault
- D. Assign the Key Vault Reader role instead of Key Vault Administrator
- E. Enable the Key Vault firewall

---

### Q4 (single answer)
A DeployIfNotExists policy that configures diagnostic settings on storage accounts has been assigned
at the subscription scope. New storage accounts are compliant, but 40 existing storage accounts
remain non-compliant.

What should you do?

- A. Change the policy effect to Deny
- B. Create a remediation task for the policy assignment
- C. Reassign the policy at the management group scope
- D. Wait 24 hours for the next evaluation cycle

---

### Q5 (yes/no series)
**Scenario:** Contoso uses Azure RBAC for Key Vault authorisation. User1 is assigned the **Contributor**
role on the resource group containing KeyVault1. User1 is not assigned any other role.

Evaluate each statement.

1. User1 can change the network access rules on KeyVault1. **Yes / No**
2. User1 can read the value of a secret stored in KeyVault1. **Yes / No**
3. User1 can delete KeyVault1. **Yes / No**

---

### Q6 (single answer)
Ten virtual machines in a scale set must all be granted the same read access to a single Azure Storage
account. Role assignments must be configured only once, and the identity must survive if an individual
VM is deleted.

What should you use?

- A. A system-assigned managed identity on each VM
- B. A user-assigned managed identity assigned to all VMs
- C. A service principal with a certificate
- D. A shared storage account key stored in Key Vault

---

### Q7 (single answer)
A user has been flagged with a **user risk** of High because their credentials were found in a leaked
credential dump. You must automatically remediate the risk so that the user's risk state is cleared.

What should the Identity Protection policy require?

- A. Multifactor authentication
- B. A compliant device
- C. A secure password change
- D. Block access

---

### Q8 (single answer)
Contoso must ensure that two named engineers can read secrets from a production Key Vault only after
approval from a manager, for a maximum of four hours per elevation, with MFA required at elevation.

What should you implement?

- A. An Entra ID access review on the Key Vault Secrets User role
- B. A custom Azure role with the secret read action, assigned permanently
- C. PIM for Azure resources with an eligible assignment of Key Vault Secrets User, requiring approval and MFA, with a 4-hour maximum duration
- D. A Conditional Access policy with a sign-in frequency of four hours

---

### Q9 (multi-select — choose 3)
You must reduce the risk of illicit consent grant attacks in your tenant while allowing developers to
remain productive.

Which three actions should you take?

- A. Restrict user consent to apps from verified publishers for selected low-impact permissions
- B. Enable the admin consent workflow
- C. Block all application permissions tenant-wide
- D. Enable app governance in Microsoft Defender for Cloud Apps
- E. Require MFA for all users
- F. Disable all enterprise applications

---

### Q10 (single answer)
Your governance team must prevent any subscription owner from removing a network configuration you
deploy, across 60 virtual networks in 12 subscriptions, with the least administrative effort.

What should you use?

- A. An NSG applied to every subnet
- B. Azure Virtual Network Manager security admin rules
- C. A CanNotDelete resource lock on each NSG
- D. An Azure Policy with the Audit effect

---

### Q11 (single answer)
Which statement about a custom Azure role definition is correct?

- A. NotActions creates an explicit deny that overrides other role assignments
- B. Wildcards are permitted in AssignableScopes
- C. NotActions subtracts permissions only from the Actions of the same role definition
- D. A custom role can be assigned at the tenant root without an assignable scope

---

### Q12 (drag-and-drop / ordering)
You must configure a storage account so it is encrypted with a customer-managed key held in Azure Key
Vault. Place the four required actions in the correct order.

Actions available:
1. Assign the storage account's managed identity the *Key Vault Crypto Service Encryption User* role
2. Enable soft delete and purge protection on the key vault
3. Enable a system-assigned managed identity on the storage account
4. Configure the storage account encryption to use a customer-managed key
5. Enable infrastructure encryption on the storage account
6. Rotate the storage account access keys

---
---

## Answers and explanations

### Q1 — **B**
Managed identity removes stored credentials entirely; system-assigned is the minimum-effort choice for
a single resource.
- **A** works but stores a secret and requires you to rotate it — it fails both constraints.
- **C** works functionally, but a user-assigned identity is extra lifecycle management for one app,
  and Microsoft's guidance is RBAC over access policies. On a "minimise effort" stem, B beats C.
- **D** is a distractor: Key Vault does not support SAS.

### Q2 — **B**
Plain "require MFA" is satisfied by Authenticator push, SMS, and voice — none phishing-resistant.
**Authentication strengths** let you demand a specific tier; the built-in *phishing-resistant MFA*
strength permits only FIDO2 keys, Windows Hello for Business, and certificate-based auth.
- **A** is the trap — it is the answer people reach for and it changes nothing here.
- **C** security defaults are all-or-nothing and cannot scope to a role, and cannot mandate a method tier.
- **D** addresses compromise risk, not authentication method strength.

### Q3 — **A and B**
Soft delete makes the object recoverable; **purge protection** is what stops a permanent purge during
the retention window, even by an Owner. Both are needed for the stated outcome.
- **C** a resource lock protects the *vault* resource, not an individual deleted secret from purge.
- **D** reduces who can delete, but the question says "including a subscription Owner".
- **E** the firewall controls network reach, not deletion.

### Q4 — **B**
DeployIfNotExists and Modify only act on *new or updated* resources during evaluation. Existing
resources are marked non-compliant and require an explicit **remediation task** to be brought into line.
- **A** Deny prevents new non-compliant resources; it never fixes existing ones.
- **C** scope is not the problem — the resources are already in scope.
- **D** evaluation will keep reporting them as non-compliant forever; it will not remediate them.

### Q5 — **Yes / No / Yes**
1. **Yes** — network rules are a *management-plane* operation, and Contributor has it.
2. **No** — reading a secret's value is a *data-plane* operation requiring a role such as **Key Vault
   Secrets User**. This management/data-plane split is the single most tested Key Vault fact.
3. **Yes** — Contributor can delete the resource (soft delete would allow recovery).

### Q6 — **B**
"Same permissions for many resources" and "identity survives the resource" are the two defining
properties of a **user-assigned** managed identity. One identity, one role assignment, ten VMs.
- **A** would need ten separate role assignments and each identity dies with its VM.
- **C** reintroduces credential management.
- **D** shared keys grant full account access and are the anti-pattern.

### Q7 — **C**
User risk means "this identity is believed compromised". The only remediation that **clears** the risk
state is a **secure password change** (self-service password reset with MFA).
- **A** MFA remediates *sign-in* risk, not user risk — the risk state persists.
- **B** device compliance is unrelated to credential leakage.
- **D** blocking stops the user working but never clears the risk; an admin would have to dismiss it.

### Q8 — **C**
Every requirement in the stem maps to a PIM setting: eligible (not standing) assignment, require
approval with named approvers, require MFA on activation, maximum activation duration.
- **A** access reviews recertify periodically; they do not gate individual elevations.
- **B** a permanent assignment fails "only after approval" and "maximum four hours".
- **D** sign-in frequency reauthenticates a session; it grants nothing and approves nothing.

### Q9 — **A, B, D**
This is the balanced Microsoft-recommended posture: restrict consent to verified publishers and
low-impact permissions, route everything else through the **admin consent workflow**, and use **app
governance** in Defender for Cloud Apps to detect and automatically disable anomalous OAuth apps.
- **C** blocking all application permissions breaks legitimate daemon apps — the stem requires
  developers stay productive.
- **E** MFA does not stop consent phishing; the attacker never needs the password.
- **F** disabling all enterprise apps breaks the tenant.

### Q10 — **B**
**AVNM security admin rules are evaluated before NSGs and cannot be overridden by the VNet or
subscription owner.** They are also deployed to network groups at scale rather than per-resource.
- **A** an NSG can be edited by the subscription owner — it fails the core requirement.
- **C** a lock on the NSG can be removed by an Owner, and 60 locks is not "least effort".
- **D** Audit reports; it does not prevent.

### Q11 — **C**
`NotActions` subtracts from the `Actions` list **of the same role**. It is not a deny — another role
assignment granting that action still succeeds. Only **deny assignments** override.
- **A** is the classic misconception.
- **B** wildcards are allowed in Actions but **not** in AssignableScopes.
- **D** every role definition requires at least one assignable scope.

### Q12 — **2 → 3 → 1 → 4**
1. **Enable soft delete and purge protection** on the vault — CMK will not be accepted without them.
2. **Enable the system-assigned managed identity** on the storage account, so there is a principal to
   authorise.
3. **Grant that identity *Key Vault Crypto Service Encryption User*** on the vault.
4. **Configure the encryption to use the CMK.**

Options 5 and 6 are distractors: infrastructure encryption is a separate feature that must be selected
at *account creation*, and rotating access keys has nothing to do with CMK.
