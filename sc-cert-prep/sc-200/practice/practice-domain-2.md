# SC-200 Practice — Domain 2: Respond to Security Incidents

12 questions.

---

**Q1.** A device is confirmed compromised and communicating with a C2 server. Users must still be able to reach the analyst via Teams for guidance. What should you do?
A. Full isolation
B. Selective isolation
C. Restrict app execution
D. Run a full antivirus scan

**Q2.** You reset a compromised user's password in Microsoft Entra ID. The attacker retains access. Why, and what should you also do?
A. The password reset failed; retry it
B. Existing refresh tokens remain valid — revoke the user's sessions
C. The user must also be removed from all groups
D. Conditional Access must be disabled first

**Q3.** A phishing message was delivered and judged clean, but Microsoft later reclassified the URL as malicious. The message was removed from all mailboxes automatically. What performed the removal?
A. Safe Attachments
B. Zero-hour Auto Purge (ZAP)
C. An automation rule
D. The Tenant Allow/Block List

**Q4.** You must prevent a specific malicious executable from running on any device in the organisation. What should you do?
A. Isolate every affected device
B. Add a file hash indicator with the Block action
C. Run an antivirus scan on all devices
D. Enable restrict app execution on all devices

**Q5.** Which action collects autoruns, scheduled tasks, network connections and the security event log from a compromised device?
A. Live response
B. Collect investigation package
C. Initiate automated investigation
D. Run antivirus scan

**Q6.** An automated investigation quarantined a file that turns out to be a legitimate line-of-business tool. Where do you reverse this?
A. The incident's Alerts tab
B. Action center → History
C. Advanced hunting
D. Alert tuning

**Q7.** A penetration testing team ran an authorised credential-dumping test that generated a High incident. How should the incident be classified and determined?
A. False positive / Not malicious
B. True positive / Multi-staged attack
C. Informational, expected activity / Security testing
D. Undetermined / Not enough data

**Q8.** In Microsoft Sentinel, the investigation graph for an incident is empty. What is the most likely cause?
A. The incident has only one alert
B. Entity mapping is not configured on the analytics rule
C. UEBA is not enabled
D. The workspace retention is too short

**Q9.** (Choose 2) Which two are capabilities of embedded Microsoft Security Copilot in the Defender portal?
A. Summarise an incident in natural language
B. Deobfuscate and explain a malicious PowerShell script
C. Grant an analyst access to data they are not permissioned for
D. Replace the need for analytics rules

**Q10.** Which of these is the Defender for Cloud equivalent of a Sentinel playbook?
A. A recommendation
B. Workflow automation
C. A security initiative
D. An adaptive application control

**Q11.** (Ordering) A user reports a suspicious email; investigation confirms credential theft on their device. Place these four actions in the correct order.
1. Reimage the device
2. Isolate the device
3. Revoke the user's sessions and reset the password
4. Collect the investigation package

**Q12.** Which Defender XDR feature provides curated Microsoft reporting on an active threat campaign, along with your organisation's exposure and missing mitigations?
A. Threat intelligence analytics rules
B. Threat analytics
C. Advanced hunting
D. Secure score

---
---

## Answers

**Q1 — B.** **Selective isolation** blocks network traffic but explicitly allows Outlook, Teams, and
Skype for Business, so the user remains contactable. Full isolation (A) would cut Teams too.
Restrict app execution (C) controls what runs, not network communication.

**Q2 — B.** A password reset does not invalidate already-issued **refresh tokens**; the attacker keeps
working until they expire. You must **revoke sessions** (and ideally mark the user compromised, which
also triggers Continuous Access Evaluation to reject tokens in near real time). This pairing is one of
the most-tested nuances in SC-200.

**Q3 — B.** **ZAP** retroactively removes delivered mail when a verdict changes after delivery. Safe
Attachments (A) detonates at delivery time; the Tenant Allow/Block List (D) prevents future delivery
but does not remove already-delivered mail.

**Q4 — B.** A **custom indicator** on the file hash with the Block action applies org-wide. Isolation
(A) helps one device. AV scan (C) cleans but doesn't prevent re-execution. Restrict app execution (D)
is a per-device, blunt control that blocks all non-Microsoft-signed binaries.

**Q5 — B.** That list is exactly the contents of the **investigation package**. Live response (A) is an
interactive shell you'd use to fetch specific artefacts; the package is the standard bundle.

**Q6 — B.** Completed remediation actions are listed in the **Action center → History**, where they can
be **undone**. Pending actions awaiting approval are in Action center → Pending.

**Q7 — C.** The activity genuinely occurred, so it is not a false positive — the detection was correct.
It was authorised, so the right classification is **Informational, expected activity** with the
determination **Security testing**. Getting this pair right matters because false-positive
classifications feed detection tuning and would degrade the rule.

**Q8 — B.** The investigation graph is built from mapped entities. Without **entity mapping** on the
analytics rule, the alert has no entities to graph. (Incidents from Microsoft security rules use the
originating product's investigation experience instead.)

**Q9 — A and B.** Copilot summarises incidents, analyses and explains scripts, translates natural
language to KQL, provides guided response, and generates reports. It operates strictly **within the
user's existing permissions** (so C is false) and complements rather than replaces detections (D false).

**Q10 — B.** **Workflow automation** in Defender for Cloud triggers a Logic App on alerts,
recommendations, or regulatory compliance changes — the same Logic App engine as a Sentinel playbook.

**Q11 — 2 → 4 → 3 → 1.**
**Isolate** first (contain, stop the bleeding). **Collect the investigation package** next (preserve
evidence while the machine is still in its compromised state). **Revoke sessions and reset the
password** (remove the attacker's identity foothold). **Reimage** last — it is the most destructive
step and destroys the evidence. This contain → preserve → remediate → rebuild order is the single
most reusable pattern in this domain.

**Q12 — B.** **Threat analytics** is Microsoft's curated campaign reporting with an exposure
assessment for your tenant. Threat intelligence analytics rules (A) match IOCs against your logs — a
mechanism, not a report.
