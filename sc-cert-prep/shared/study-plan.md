# 10-Week Study Plan — SC-500 then SC-200

Built for someone working full-time: **~8–10 hours a week**. SC-500 first (your priority), SC-200
second, taking advantage of the ~15% overlap.

If you have more time per week, compress; the *sequence* matters more than the calendar.

---

## Ground rules

1. **Never read two concept files in a row without doing something hands-on.** Reading feels like
   progress and isn't.
2. **Do the practice questions before you feel ready.** Getting them wrong early is the point — it
   tells you where to read.
3. **Keep an error log.** One line per wrong answer: *what I picked, what was right, why*. Review the
   log every Sunday. This single habit is worth more than any extra reading.
4. **Book the exam at the start of week 5.** A date on the calendar is the forcing function.

---

## Weeks 1–6: SC-500

### Week 1 — Foundations and identity
| Day | Task |
|---|---|
| Mon | `sc-500/00-exam-overview.md`. Skim the whole blueprint. Book nothing yet |
| Tue–Wed | `sc-500/01-identity-access-governance.md` §1–2 (Entra ID, Key Vault) |
| Thu | **Lab:** create a Key Vault, enable RBAC, create a managed identity, read a secret from it. See `lab-guide.md` Lab 1 |
| Fri | `01-identity-access-governance.md` §3–4 (RBAC, Policy) |
| Sat | **Lab:** write and assign a custom Azure Policy with a Deny effect. Lab 2 |
| Sun | `practice/practice-domain-1.md`. Start the error log |

### Week 2 — Storage and databases
| Day | Task |
|---|---|
| Mon–Tue | `sc-500/02-storage-databases-networking.md` Parts A and B |
| Wed | **Lab:** storage account — disable shared key access, create a user delegation SAS, add a private endpoint. Lab 3 |
| Thu | Azure SQL: Entra-only auth, auditing, and read up on Always Encrypted |
| Fri | Review the encryption comparison tables until you can reproduce them from memory |
| Sat | **Lab:** create a private endpoint and break/fix DNS deliberately, so you recognise the symptom |
| Sun | First half of `practice/practice-domain-2.md` |

### Week 3 — Networking
| Day | Task |
|---|---|
| Mon–Tue | `02-storage-databases-networking.md` Part C |
| Wed | **Lab:** NSG + ASG, then use IP flow verify and effective security rules. Lab 4 |
| Thu | **Lab:** deploy Azure Firewall, add a UDR, write an application rule. Lab 5 (watch the cost — delete it same day) |
| Fri | WAF: deploy App Gateway WAF in Detection, review logs, switch to Prevention |
| Sat | Redo all of `practice-domain-2.md`. Target 10/12 |
| Sun | Review the error log. **Book the exam for the end of week 6** |

### Week 4 — Compute, containers, AI
| Day | Task |
|---|---|
| Mon | `sc-500/03-compute-containers-ai.md` Parts A and B |
| Tue | **Lab:** enable encryption at host, Bastion, and JIT on a test VM. Lab 6 |
| Wed | **Lab:** onboard a local VM (or a spare laptop VM) with Azure Arc. Lab 7 |
| Thu–Fri | **`03-compute-containers-ai.md` Part C — the AI block.** Read it twice. This is the highest-yield content on the exam and the least covered elsewhere |
| Sat | **Lab:** deploy a Foundry model, configure a custom content filter, test a jailbreak prompt, enable Defender for AI Services. Lab 8 |
| Sun | `practice/practice-domain-3.md` |

### Week 5 — Posture and monitoring
| Day | Task |
|---|---|
| Mon–Tue | `sc-500/04-posture-and-monitoring.md` |
| Wed | **Lab:** enable Defender CSPM for 30 days, explore attack paths and cloud security explorer. Lab 9 |
| Thu | **Lab:** create a Sentinel workspace, connect Azure Activity, write one scheduled analytics rule with entity mapping. Lab 10 |
| Fri | Add regulatory standards in Defender for Cloud; read the MCSB control families once |
| Sat | `practice/practice-domain-4.md` |
| Sun | Re-read `05-cheatsheet.md`. Rework every error-log entry |

### Week 6 — Consolidation and exam
| Day | Task |
|---|---|
| Mon | **`practice/full-mock-exam-1.md` under exam conditions.** 100 minutes, no notes |
| Tue | Review every miss. Read the corresponding concept section again |
| Wed | Re-do all four domain practice files. Anything below 10/12 → re-read that domain |
| Thu | Cheat sheet only. Do not learn anything new |
| Fri | Light review. Sleep |
| Sat/Sun | **Sit SC-500** |

---

## Weeks 7–10: SC-200

You arrive with Sentinel, Defender for Cloud, and Copilot knowledge from SC-500. What's new is the
**analyst workflow**, the **Defender XDR workloads**, and **KQL depth**.

### Week 7 — Environment and KQL foundations
| Day | Task |
|---|---|
| Mon | `sc-200/00-exam-overview.md` — note the July 2026 restructure |
| Tue–Wed | `sc-200/01-manage-secops-environment.md` |
| Thu | **Lab:** deploy the **Sentinel Training Lab** solution from Content Hub. Lab 11 |
| Fri–Sat | `sc-200/04-kql-cookbook.md` §1–8. Run every query in the demo tenant |
| Sun | `practice/practice-domain-1.md` |

### Week 8 — Response
| Day | Task |
|---|---|
| Mon–Tue | `sc-200/02-respond-to-incidents.md` |
| Wed | **Lab:** work three incidents end-to-end in the MDE demo tenant (aka.ms/mtpdemo). Lab 12 |
| Thu | **Lab:** build an automation rule + a playbook that posts to Teams. Lab 13 |
| Fri | Memorise the response-action-by-product table |
| Sat | `practice/practice-domain-2.md` |
| Sun | Error log. **Book SC-200 for the end of week 10** |

### Week 9 — Hunting and KQL depth
| Day | Task |
|---|---|
| Mon–Tue | `sc-200/03-threat-hunting.md` |
| Wed | `04-kql-cookbook.md` §9–14. Write five queries **from scratch** without looking |
| Thu | **Lab:** run the hunting patterns in §4 of the hunting file; bookmark a result; promote a query to an analytics rule. Lab 14 |
| Fri | Drill the **table → data source** mapping until it's instant. This is pure marks |
| Sat | `practice/practice-domain-3.md` |
| Sun | Review |

### Week 10 — Consolidation and exam
| Day | Task |
|---|---|
| Mon | **`practice/full-mock-exam-1.md` under exam conditions** |
| Tue–Wed | Review misses; re-read weak sections |
| Thu | Redo all three domain practice files |
| Fri | Cheat sheet only |
| Sat/Sun | **Sit SC-200** |

---

## If you only have three weeks for SC-500

Ruthless version:
- **Days 1–4:** all four concept files, once, fast. Don't lab.
- **Day 5:** all four practice files. Expect a bad score. Build the error log.
- **Days 6–12:** re-read only the sections your error log points to. Lab only Key Vault + managed
  identity, private endpoint, and the AI block.
- **Day 13:** mock exam.
- **Days 14–18:** fix misses; redo practice files.
- **Days 19–20:** cheat sheet only.
- **Day 21:** exam.

The AI block and Domain 2 (networking/storage) are non-negotiable even in the compressed plan.

---

## Readiness checklist — do not book until all are true

**SC-500**
- [ ] I score 31+/40 on the mock exam without notes
- [ ] I can reproduce the Azure Policy effects table from memory
- [ ] I can explain service endpoint vs private endpoint in two sentences
- [ ] I can name the right product for all eight rows of the AI security table
- [ ] I know which capabilities need Defender CSPM vs the free tier
- [ ] My error log has no repeated mistakes in the last two sessions

**SC-200**
- [ ] I score 31+/40 on the mock exam without notes
- [ ] I can name the table for any described event within two seconds
- [ ] I can explain `has` vs `contains` and `take` vs `top`
- [ ] I know which response action belongs to which product
- [ ] I can list the analytics rule types and when to use each
- [ ] I know the contain → preserve → remediate → rebuild order cold
