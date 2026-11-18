# 02 — How Easy Is GitLab to Learn? And What Are Jenkins and Ansible?

## 1. How easily can you learn GitLab?

**Short answer: easily, because you already know Azure DevOps (ADO).**
About 70–80% of what you learned in ADO carries over. You are mostly learning
new *names* for things you already understand.

| Your background | Rough time to be comfortable |
|---|---|
| Knows Git + ADO (you) | **1–2 weeks** of practice for daily use |
| Knows Git only | 2–4 weeks |
| New to Git and DevOps | 1–2 months |

### Suggested 2-week plan

| Days | Topic | Hands-on task |
|---|---|---|
| 1–2 | Git basics refresher | clone, branch, commit, push, merge |
| 3 | GitLab basics | Create a free gitlab.com account, a **private** project, push code |
| 4–5 | Merge Requests | Create a branch, open an MR, review it, merge it |
| 6 | Issues & Boards | Create issues, link them to MRs (like ADO Work Items) |
| 7–9 | CI/CD pipelines | Write `.gitlab-ci.yml` with build → test → deploy stages |
| 10 | Runners | Understand shared runners vs your own (like ADO agents) |
| 11 | Variables & secrets | Use CI/CD variables (like ADO Variable Groups) |
| 12–14 | Mini project | Build a small app pipeline end-to-end |

**Tip:** The fastest way to learn is to take a pipeline you know from ADO and
rewrite it in GitLab.

---

## 2. What is Jenkins?

**Jenkins** is a free, open-source **CI/CD automation server**. It builds, tests
and deploys code automatically.

- It **only does CI/CD**. It does not store code or track work.
  Your code lives in GitLab, GitHub or ADO, and Jenkins pulls it from there.
- You install and maintain it on your own server (on-premises or a cloud VM).
- Pipelines are written in a `Jenkinsfile` (Groovy language).
- It has **1,800+ plugins**, which makes it very flexible but also harder to maintain.
- It's very common in older or large enterprises, which is why people mention it a lot.

### Jenkins vs GitLab CI vs ADO Pipelines

| | Jenkins | GitLab CI/CD | ADO Pipelines |
|---|---|---|---|
| Type | Separate CI/CD tool | Built into GitLab | Built into ADO |
| Hosting | You host it yourself | Cloud or self-hosted | Cloud or self-hosted |
| Pipeline file | `Jenkinsfile` (Groovy) | `.gitlab-ci.yml` (YAML) | `azure-pipelines.yml` (YAML) |
| Worker machines | Agents (nodes) | Runners | Agents |
| Setup effort | High (plugins, upgrades) | Low | Low |
| Learning difficulty | Medium–High | Easy–Medium | Easy–Medium (you know it) |

### Tiny Jenkinsfile example
```groovy
pipeline {
  agent any
  stages {
    stage('Build') { steps { echo 'Building...' } }
    stage('Test')  { steps { echo 'Testing...'  } }
  }
}
```

---

## 3. What is Ansible?

**Ansible** is a **configuration management / automation** tool from Red Hat.
It does **not** build code. It **sets up and configures servers**: installs
software, copies files, restarts services and deploys apps to many machines at once.

- **Agentless:** it connects to servers over **SSH** (Linux) or WinRM (Windows).
  You don't need to install anything on the target servers.
- Instructions are written in **YAML** files called **Playbooks**.
- The list of servers is called the **Inventory**.
- It's easy to read, so it's one of the easiest DevOps tools to start with.

### Tiny Ansible playbook example
```yaml
- name: Install and start nginx
  hosts: webservers
  become: true
  tasks:
    - name: Install nginx
      apt:
        name: nginx
        state: present
    - name: Start nginx
      service:
        name: nginx
        state: started
```

---

## 4. How they fit together (the big picture)

```
 Developer
    │  git push
    ▼
 GitLab / GitHub / ADO  ──────►  stores code, Merge Requests, issues
    │  triggers pipeline
    ▼
 GitLab CI  *or*  Jenkins  ───►  build + test (CI)
    │  deploy step calls
    ▼
 Ansible  ────────────────────►  configures servers & deploys the app (CD)
    ▼
 Servers / Cloud (VMs, Kubernetes, AWS, Azure)
```

| Tool | One-line role |
|---|---|
| **Git** | Tracks code changes on your machine |
| **GitLab** | Stores code in the cloud and adds team features, including CI/CD |
| **Jenkins** | A separate CI/CD engine, often used instead of GitLab CI |
| **Ansible** | Configures servers and deploys apps |

> In many companies you'll see **GitLab (code) + Jenkins (pipelines) + Ansible (deployment)**.
> In newer setups, **GitLab CI replaces Jenkins**, but Ansible is still used for server setup.

## 5. Recommended learning order for you

1. **GitLab** (closest to ADO, so quick wins) — 1–2 weeks
2. **Ansible** (simple YAML, very useful) — 1–2 weeks
3. **Jenkins** (learn it if your job or interviews need it) — 2–3 weeks
