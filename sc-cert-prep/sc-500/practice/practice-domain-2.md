# SC-500 Practice — Domain 2: Storage, Databases and Networking

12 questions. This is the heaviest domain on the exam — treat a miss here as expensive.

---

### Q1 (single answer)
A partner must be granted read access to a specific blob container for 24 hours. The solution must not
use the storage account keys, and access must be revocable immediately by removing the partner's
directory permissions.

What should you provide?

- A. An account SAS
- B. A service SAS with a stored access policy
- C. A user delegation SAS
- D. The storage account key with an IP restriction

---

### Q2 (single answer)
An on-premises application connected over ExpressRoute must reach an Azure Storage account without any
traffic traversing the public internet.

What should you configure?

- A. A virtual network service endpoint for Microsoft.Storage
- B. A private endpoint and a `privatelink.blob.core.windows.net` private DNS zone
- C. A storage firewall rule allowing the on-premises public IP range
- D. Azure Firewall with an application rule for the storage FQDN

---

### Q3 (yes/no series)
**Scenario:** Storage account SA1 has `allowSharedKeyAccess = false` and the firewall set to "Enabled
from selected virtual networks and IP addresses", with VNet1/Subnet1 added via a service endpoint.

1. An application using the storage account key from Subnet1 can write a blob. **Yes / No**
2. A user with the *Storage Blob Data Contributor* role, connecting from Subnet1, can write a blob. **Yes / No**
3. Azure Backup can write to SA1 without any additional configuration. **Yes / No**

---

### Q4 (single answer)
Requirement: database administrators must be unable to view credit card numbers stored in an Azure SQL
database, and the application must still be able to perform equality lookups on that column.

What should you implement?

- A. Transparent Data Encryption with a customer-managed key
- B. Dynamic Data Masking
- C. Always Encrypted with deterministic encryption
- D. Always Encrypted with randomised encryption

---

### Q5 (single answer)
You review an Azure SQL logical server and find the firewall rule `AllowAllWindowsAzureIps`
(0.0.0.0 – 0.0.0.0) is enabled.

What is the security impact?

- A. Only resources in the same subscription can connect
- B. Only resources in the same virtual network can connect
- C. Any Azure resource in any subscription or tenant can attempt to connect
- D. No impact; it only permits Microsoft management traffic

---

### Q6 (multi-select — choose 2)
A web application behind Azure Front Door must block SQL injection attempts and limit any single client
IP to 100 requests per minute.

Which two should you configure?

- A. A WAF policy in Prevention mode with the Microsoft Default Rule Set
- B. A WAF custom rule of type RateLimitRule
- C. An NSG rule denying traffic above a threshold
- D. Azure Firewall Premium IDPS
- E. DDoS Network Protection

---

### Q7 (single answer)
Outbound traffic from a subnet must be restricted so that only `*.contoso-partner.com` over HTTPS is
permitted, and all TLS traffic must be decrypted and inspected for known exploits.

Which SKU and rule type do you need?

- A. Azure Firewall Standard with a network rule
- B. Azure Firewall Standard with an application rule
- C. Azure Firewall Premium with an application rule and IDPS enabled
- D. An NSG outbound rule using the Internet service tag

---

### Q8 (single answer)
You create a private endpoint for a storage account. Clients in the VNet still resolve
`sa1.blob.core.windows.net` to a public IP address and the connection fails.

What is the most likely cause?

- A. The private endpoint requires an NSG rule
- B. The private DNS zone is not linked to the virtual network
- C. Public network access is still enabled on the storage account
- D. The subnet is missing a service endpoint

---

### Q9 (single answer)
Which storage encryption feature must be enabled when the storage account is created and cannot be
added later?

- A. Customer-managed keys
- B. Infrastructure encryption
- C. Customer-provided keys
- D. Immutable blob storage with time-based retention

---

### Q10 (multi-select — choose 2)
A new subnet hosts application servers. Rules must reference the servers logically so that no rule
changes are needed when servers are added or removed, and rules must not be bypassable by the
subscription owner.

Which two should you use?

- A. Application Security Groups
- B. Azure Virtual Network Manager security admin rules
- C. NSG rules using hardcoded IP addresses
- D. Service tags
- E. Azure Firewall DNAT rules

---

### Q11 (yes/no series)
**Scenario:** NSG1 is attached to Subnet1 and NSG2 is attached to VM1's network interface in Subnet1.
NSG1 allows inbound TCP 443. NSG2 denies inbound TCP 443.

1. Inbound HTTPS traffic reaches VM1. **Yes / No**
2. Outbound internet traffic from VM1 is allowed if neither NSG has custom outbound rules. **Yes / No**
3. Removing NSG2 would allow inbound HTTPS to VM1. **Yes / No**

---

### Q12 (single answer)
Which Azure Firewall rule type is processed first?

- A. Application rules
- B. Network rules
- C. DNAT rules
- D. Rules are processed strictly by priority regardless of type

---
---

## Answers and explanations

### Q1 — **C**
A **user delegation SAS** is signed with an Entra ID credential rather than the account key, and its
validity is bound to the delegation key and the signing identity's permissions — remove the partner's
role assignment or revoke the delegation key and the SAS dies immediately. Max lifetime 7 days, so
24 hours is fine.
- **A/B** both sign with the account key, failing the stated constraint. B's stored access policy does
  give revocability, but only by editing the policy — not by removing directory permissions.
- **D** handing out an account key grants full account access. Never.

### Q2 — **B**
Only a **private endpoint** gives the service a private IP reachable over ExpressRoute/VPN, and the
private DNS zone is mandatory or the name still resolves publicly.
- **A** service endpoints work **only from within the VNet**, not from on-premises, and the service
  keeps its public IP.
- **C** allowing a public IP range still means traffic crosses the internet.
- **D** a firewall application rule controls *egress*; it does not create a private path.

### Q3 — **No / Yes / No**
1. **No** — `allowSharedKeyAccess = false` disables account-key authentication entirely, regardless of
   network position. Two independent gates: network *and* auth.
2. **Yes** — Entra authentication is allowed, and the service endpoint puts Subnet1 in the allowed set.
3. **No** — with the firewall restricted, Azure Backup needs the **"Allow trusted Microsoft services to
   bypass this firewall"** exception (and in some cases a resource instance rule).

### Q4 — **C**
**Always Encrypted** encrypts client-side; the engine (and therefore the DBA) only ever sees ciphertext.
**Deterministic** encryption produces the same ciphertext for the same plaintext, which is what makes
equality lookups possible.
- **A** TDE decrypts transparently for any authorised query — a DBA reads it in plaintext.
- **B** Dynamic Data Masking is presentation-layer only and is inferable; it never protects from a
  privileged user.
- **D** randomised is more secure but **breaks equality lookups**, failing the second requirement.
  (If the stem asked for *range* queries, the answer becomes Always Encrypted **with secure enclaves**.)

### Q5 — **C**
The 0.0.0.0 "Allow Azure services" rule permits any resource with an Azure IP — including VMs in
**other customers' subscriptions and tenants**. It is a standard audit finding.

### Q6 — **A and B**
Managed rule sets (Microsoft DRS or OWASP CRS) handle SQL injection; **rate limiting is a WAF custom
rule**, evaluated before managed rules.
- **C** NSGs have no concept of request rate — they are L3/L4 and stateless about HTTP.
- **D** IDPS is signature-based network inspection, not HTTP rate limiting, and Front Door traffic
  doesn't pass through your firewall.
- **E** DDoS covers L3/L4 volumetric attacks, not per-client HTTP rate limits.

### Q7 — **C**
FQDN filtering for HTTP/S requires an **application rule**. TLS decryption and signature-based
**IDPS** require **Premium**. Both halves of the stem force Premium + application rule.
- **A** network rules cannot do wildcard FQDN filtering for HTTPS.
- **B** Standard has no TLS inspection or IDPS.
- **D** the Internet service tag is a blunt allow/deny; NSGs cannot filter by FQDN.

### Q8 — **B**
"Resolves to the public IP" is **always** a DNS problem. The `privatelink.blob.core.windows.net` zone
must exist, contain the A record, and be **linked to the VNet**.
- **A** NSGs affect traffic, not name resolution.
- **C** leaving public access enabled doesn't force public resolution; DNS decides.
- **D** service endpoints are a different mechanism entirely and are not required for private endpoints.

### Q9 — **B**
**Infrastructure encryption** (the second, platform-level layer of encryption at rest) is a
create-time-only property.
- **A** CMK can be enabled or changed at any time.
- **C** CPK is supplied per request.
- **D** immutability policies can be added to existing containers.

### Q10 — **A and B**
**ASGs** let rules reference a logical group of NICs so membership changes need no rule edits.
**AVNM security admin rules** are evaluated before NSGs and cannot be overridden by resource owners.
- **C** is exactly what the stem forbids.
- **D** service tags name *Microsoft* services, not your servers.
- **E** DNAT is for inbound publishing.

### Q11 — **No / Yes / Yes**
1. **No** — for inbound, the subnet NSG is evaluated first, then the NIC NSG. **Both must allow.**
   NSG2's deny wins.
2. **Yes** — the default rule `AllowInternetOutBound` (priority 65001) permits outbound internet unless
   you explicitly deny it. This asymmetry (inbound denied by default, outbound allowed) is heavily tested.
3. **Yes** — with only NSG1 remaining, its allow rule applies.

### Q12 — **C**
Azure Firewall processes **DNAT → network rules → application rules**, with threat intelligence
filtering ahead of all of them. Priority orders rule *collections within* a type; it does not reorder
the types.
