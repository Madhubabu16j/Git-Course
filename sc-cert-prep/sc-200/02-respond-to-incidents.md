# SC-200 Domain 2 — Respond to Security Incidents (35–40%)

This domain is the analyst's day. The exam tests **the workflow and the order of operations**, not
just which button exists.

---

## 1. The incident lifecycle

```
DETECT → TRIAGE → INVESTIGATE → CONTAIN → ERADICATE → RECOVER → CLOSE → LEARN
```

**The rule that answers most "what should you do first?" questions:**
**Contain before you eradicate. Preserve evidence before you destroy it.**

So: isolate the device (contain) *before* wiping it. Collect the investigation package *before* you
reimage. Suspend the user's sessions and revoke tokens *before* deleting the account. If two options
are both correct actions, the earlier-in-the-chain, less destructive one is the answer to "first".

---

## 2. Triage: is this real?

### 2.1 What the incident queue gives you
Severity, status (New / Active / Resolved), owner, alert count, entity count, **MITRE tactics**,
**incident tags**, service source, and the **evidence and response** tab.

### 2.2 Triage questions to work through
1. **Which entities are involved?** Users, devices, IPs, files, URLs, mailboxes, cloud resources.
2. **Is the pattern consistent with normal behaviour for this entity?** Check the user's sign-in
   history, the device's normal process tree, the mailbox's usual senders.
3. **Is the alert corroborated?** One alert from one product is weak; the same story from MDE + MDI +
   Entra ID Protection is strong. This is exactly what Defender XDR correlation gives you.
4. **What is the blast radius?** Which other identities/devices share the indicator?

### 2.3 Classification when closing
Set both fields; the exam asks about them:
- **Classification:** True positive / **Informational, expected activity** / False positive / Undetermined
- **Determination:** e.g. Malware, Phishing, Compromised account, Unwanted software, Multi-staged
  attack, Security testing, Line-of-business application, Confirmed activity.

> Closing an incident as **Informational — security testing** or **line-of-business application** is
> the right answer when the activity really happened but was authorised. "False positive" means the
> detection was *wrong*, which is a different statement, and it feeds different tuning.

---

## 3. Investigation tools

### 3.1 The incident page
- **Attack story** — a graph of alerts, entities, and the timeline, with the automated investigation
  overlaid. Start here.
- **Alerts** tab — every constituent alert with its own evidence.
- **Assets** tab — devices, users, mailboxes, apps, cloud resources involved.
- **Evidence and Response** tab — files, processes, IPs, URLs, and their verdicts, with the actions
  taken or pending.
- **Summary by Security Copilot** — a natural-language incident summary (embedded Copilot).

### 3.2 Automated investigation and response (AIR)
Defender XDR launches an automated investigation from many alerts:
- Determines a verdict (Malicious / Suspicious / No threats found) per evidence item.
- Proposes or performs remediation depending on the **automation level** of the device group.
- Pending actions sit in the **Action center → Pending**; completed ones in **History**, where they can
  be **undone**.

### 3.3 Advanced hunting during an investigation
The pivot point: take an indicator from the incident and ask "where else?"
```kusto
// Where else did this hash execute in the last 30 days?
DeviceProcessEvents
| where Timestamp > ago(30d)
| where SHA256 == "abc123..."
| summarize FirstSeen = min(Timestamp), LastSeen = max(Timestamp), Count = count()
          by DeviceName, AccountName, FolderPath
| order by FirstSeen asc
```

### 3.4 Microsoft Security Copilot in investigation (new emphasis)
Embedded in the Defender portal:
- **Summarise the incident** into a paragraph an on-call engineer can act on.
- **Analyse a script** — deobfuscate and explain a PowerShell or shell command from the alert.
- **Natural language to KQL** — "show me sign-ins from this IP in the last 7 days" → a query you can run.
- **Guided response** — recommended next actions, with the reasoning.
- **Generate an incident report** for handover or post-incident review.
- **Agents** — e.g. the **phishing triage agent**, which triages user-reported messages autonomously
  and explains its verdict. Recognise "agentic AI investigation" as pointing here.

Copilot operates **within the user's existing permissions** — it cannot surface data the analyst
couldn't already see.

### 3.5 Case management (unified portal)
The unified portal adds **cases**: group multiple incidents into one case, with a case queue,
assignment, tasks, notes, and linked evidence — for campaigns that span many incidents.

---

## 4. Response actions — the full catalogue

Know **which product owns which action**. Questions frequently offer a right action attached to the
wrong product.

### 4.1 Device actions (Defender for Endpoint)

| Action | Effect |
|---|---|
| **Isolate device** | Cuts network connectivity. **Full** isolation blocks everything except the Defender service; **Selective** allows Outlook, Teams, and Skype for Business |
| **Restrict app execution** | Only Microsoft-signed binaries may run (Windows Defender Application Control code integrity policy) |
| **Run antivirus scan** | Quick or full |
| **Collect investigation package** | Forensic bundle: autoruns, installed programs, network connections, prefetch, processes, scheduled tasks, security event log, services, SMB sessions, temp directories, users and groups |
| **Initiate automated investigation** | Kicks off AIR manually |
| **Live response** | Interactive remote shell: `getfile`, `putfile`, `run` a script from the library, `processes`, `connections`, `remediate` |
| **Stop and quarantine file** | Kills the process and quarantines the file everywhere in the org |
| **Add indicator** | Block/allow a file hash, IP, URL/domain, or certificate |
| **Contain device** | For **unmanaged** devices — onboarded devices refuse to communicate with the contained device |

> **Exam trap:** "Prevent the file from executing on any device in the organisation" → **add a file
> hash indicator with the Block action**, not "isolate the device" (which only helps one device) and
> not "run AV scan".

### 4.2 Identity actions (Entra ID / Defender for Identity)
- **Disable the user** / **confirm user compromised** (raises risk to High and feeds Identity Protection)
- **Require the user to sign in again** — **revoke sessions/refresh tokens**
- **Force password reset**
- **Mark user as safe / dismiss risk**
- MDI can also **suspend an on-prem AD account** or force a password change through the sensor
  (needs the configured action account).

> Order matters: **revoke tokens *and* reset the password**. Resetting the password alone leaves
> existing refresh tokens valid until they expire — a favourite exam nuance.

### 4.3 Email actions (Defender for Office 365)
- **Threat Explorer / Real-time detections** — search delivered mail by sender, subject, URL, hash,
  recipient; see the **delivery location** and **delivery action**.
- **Take action → Move to / Delete** — soft delete (recoverable) or **hard delete**; move to junk,
  inbox, or deleted items.
- **Purge from mailboxes** via an approved remediation action.
- **Submissions** — report to Microsoft for reanalysis, which can update the verdict tenant-wide.
- **Tenant Allow/Block List** — block senders, domains, URLs, files.
- **Zero-hour Auto Purge (ZAP)** — retroactively removes mail whose verdict changed *after* delivery.
  If a question says "the message was clean at delivery but is now known to be malicious", ZAP is the
  mechanism.
- **Attack simulation training** — for the "test users' susceptibility" question.

### 4.4 Cloud app actions (Defender for Cloud Apps)
Suspend a user in a connected app, revoke OAuth app consent, apply a session policy (block download,
apply a label, monitor), mark an app as sanctioned/unsanctioned.

### 4.5 Cloud workload actions (Defender for Cloud)
Alerts include **remediation steps**; you can trigger a **workflow automation** (Logic App), enable
**JIT**, or apply a recommendation's **Fix** button/Enforce (Azure Policy).

---

## 5. Multi-stage attack: a worked investigation

> **Incident:** "Multi-stage incident involving Initial access & Credential access on one endpoint",
> severity High, 6 alerts, entities: `jsmith@contoso.com`, `LAPTOP-J5`, `185.x.x.x`, `invoice.docm`.

**Step 1 — Read the attack story.** Timeline shows: email delivered → macro-enabled attachment opened
→ `winword.exe` spawns `powershell.exe` with an encoded command → outbound to 185.x.x.x → LSASS access
by an unusual process → a new sign-in from a foreign IP for the same user.

**Step 2 — Map to ATT&CK.** Phishing (Initial Access) → User Execution → Command and Scripting
Interpreter → C2 → OS Credential Dumping (Credential Access) → Valid Accounts.

**Step 3 — Contain, in this order.**
1. **Isolate LAPTOP-J5** (full isolation) — stops the C2 and lateral movement.
2. **Revoke jsmith's sessions and reset the password**, and **confirm user compromised**.
3. **Block the C2 IP** as a custom network indicator; block the file hash.

**Step 4 — Scope it.** Hunt for the same hash, the same C2 IP, and the same sender across the estate:
```kusto
let c2 = "185.x.x.x";
union DeviceNetworkEvents, DeviceProcessEvents, EmailEvents
| where Timestamp > ago(14d)
| where RemoteIP == c2 or InitiatingProcessSHA256 == "<hash>" or SenderFromAddress == "<sender>"
| summarize Events = count() by Type = $table, DeviceName, AccountUpn = tostring(AccountUpn)
```
And purge the phishing message from every mailbox it reached (Threat Explorer → Take action → hard delete).

**Step 5 — Eradicate and recover.** Remove persistence found by AIR, reimage if credential theft is
confirmed, release the device from isolation once clean.

**Step 6 — Close.** Classification **True positive**, determination **Multi-staged attack**. Then add
a detection or tuning improvement so it's caught earlier next time.

---

## 6. Defender for Cloud alerts in the SOC

Defender for Cloud workload alerts (from Defender for Servers, Storage, Key Vault, Containers,
Databases, AI Services, App Service, Resource Manager) flow into **Defender XDR** and **Sentinel**.
Typical alert families you should recognise:
- **Servers:** suspicious process execution, fileless attack, crypto-mining, reverse shell
- **Storage:** malware upload, access from a Tor exit node, unusual data extraction, anonymous access spike
- **Key Vault:** unusual access pattern, access from a suspicious IP, high volume of secret listings
- **Resource Manager:** exploitation toolkit usage (MicroBurst/PowerZure), suspicious role assignment
- **AI Services:** jailbreak attempt, suspicious model access, denial-of-wallet

Response: **workflow automation** in Defender for Cloud is the Logic App integration point (the
equivalent of a Sentinel playbook, triggered by alerts, recommendations, or compliance changes).

---

## 7. Incident response in Sentinel specifically

- **Incidents** page: filter, bulk-update, assign, tag, comment, add bookmarks as evidence.
- **Investigation graph** — expands entities and their relationships. **Requires entity mapping on the
  analytics rule.** If a question says "the investigation graph is empty / cannot be opened", the
  cause is missing entity mapping (or an incident created from a Microsoft security rule where the
  graph is not available).
- **Entity behaviour (UEBA)** — per-entity pages with a behavioural baseline, peer comparison, and an
  investigation priority score. Requires enabling UEBA and produces the `BehaviorAnalytics` table.
- **Automation rules** for auto-triage; **playbooks** for external actions (see Domain 1).
- **Bi-directional sync** with Defender XDR keeps status, owner, and classification aligned.

---

## 8. Domain 2 self-check

1. Full vs selective device isolation — what still works under selective?
2. What does the investigation package contain, and when would you collect it?
3. You reset a compromised user's password. What else is required, and why?
4. Which mechanism removes mail *after* delivery when the verdict changes?
5. Where do you undo an automated remediation?
6. Which action blocks a file across the whole organisation?
7. When should you classify an incident as "Informational, expected activity"?
8. Why might the Sentinel investigation graph be empty?
9. What is the Defender for Cloud equivalent of a Sentinel playbook?
10. Name three things embedded Security Copilot does on an incident page.

Next: [Domain 3 — Threat Hunting](03-threat-hunting.md)
