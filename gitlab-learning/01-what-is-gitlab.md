# 01 — What is GitLab?

## 1. First, Git vs GitLab (the most common confusion)

| | **Git** | **GitLab** |
|---|---|---|
| What is it? | A **tool** (software) that tracks changes to files | A **website / platform** that hosts Git repositories |
| Where does it run? | On your computer (command line: `git commit`, `git push`) | In the cloud (gitlab.com) or on a company's own server |
| Who made it? | Linus Torvalds, 2005 | GitLab Inc., 2011 |
| Needs internet? | No | Yes (it is a server) |

**Simple way to remember:**
- **Git** = the engine (version control).
- **GitLab** = the garage where you park your Git repositories, *plus* tools for teams:
  code review, issue tracking, CI/CD pipelines, security scanning, deployments.

You use **Git** on your machine, and you **push** your work to **GitLab** so it is
stored in the cloud and shared with your team.

## 2. You already know Azure DevOps (ADO) — here is the mapping

GitLab is very similar to ADO. Almost every ADO feature has a GitLab equivalent:

| Azure DevOps (ADO) | GitLab | GitHub (for reference) |
|---|---|---|
| Organization | Group (top-level) | Organization |
| Project | Group / Subgroup | — |
| Repos (Azure Repos) | Project (Repository) | Repository |
| Pull Request (PR) | **Merge Request (MR)** | Pull Request |
| Boards / Work Items | Issues, Issue Boards, Epics | Issues, Projects |
| Pipelines (`azure-pipelines.yml`) | CI/CD Pipelines (`.gitlab-ci.yml`) | Actions (`.github/workflows/*.yml`) |
| Agents (self-hosted / Microsoft-hosted) | **Runners** (self-managed / GitLab-hosted) | Runners |
| Stages / Jobs | Stages / Jobs | Jobs / Steps |
| Variable groups / Library | CI/CD Variables | Secrets / Variables |
| Environments / Releases | Environments / Releases | Environments / Releases |
| Artifacts (feeds) | Package Registry / Container Registry | Packages |
| Wiki | Wiki | Wiki |
| Branch policies | Protected branches, MR approval rules | Branch protection rules |

> Biggest naming difference: **ADO / GitHub say "Pull Request", GitLab says "Merge Request" (MR).**
> They mean the same thing: "please review and merge my branch into main".

## 3. What GitLab gives you (the "DevOps in one place" idea)

GitLab markets itself as a **single application for the whole DevOps lifecycle**:

1. **Plan** – Issues, boards, milestones, epics
2. **Code** – Git repositories, branches, Merge Requests, code review
3. **Build** – CI pipelines (`.gitlab-ci.yml`)
4. **Test** – automated tests run in pipelines
5. **Secure** – SAST, dependency scanning, secret detection (some on paid tiers)
6. **Release / Deploy** – CD to environments (Kubernetes, VMs, cloud)
7. **Monitor** – environment status, incidents

## 4. Ways to use GitLab

| Option | Description |
|---|---|
| **GitLab.com (SaaS)** | Hosted by GitLab in the cloud. Just sign up. Free tier available. |
| **GitLab Self-Managed** | Your company installs GitLab on its own servers (common in enterprises). |
| **GitLab Dedicated** | Single-tenant SaaS for large/regulated companies. |

Tiers: **Free**, **Premium**, **Ultimate** (paid tiers add advanced approvals, security scanning, etc.).

## 5. Key GitLab terms

- **Project** – a repository plus its issues, MRs, pipelines, wiki.
- **Group / Subgroup** – folders that hold projects and manage permissions.
- **Merge Request (MR)** – request to merge one branch into another.
- **Pipeline** – a run of CI/CD jobs, defined in `.gitlab-ci.yml` at the repo root.
- **Stage** – a group of jobs that run in parallel (e.g. `build`, `test`, `deploy`).
- **Job** – a single task (e.g. run unit tests).
- **Runner** – the machine/agent that executes jobs.
- **Protected branch** – branch that only certain roles can push/merge to.
- **Roles** – Guest, Reporter, Developer, Maintainer, Owner.

## 6. Tiny pipeline example (compare with ADO YAML)

```yaml
# .gitlab-ci.yml
stages:
  - build
  - test

build-job:
  stage: build
  script:
    - echo "Building the app..."

test-job:
  stage: test
  script:
    - echo "Running tests..."
```

The ADO equivalent would be `azure-pipelines.yml` with `stages:` → `jobs:` → `steps:`.
GitLab is a little flatter: each job directly has a `script:`.

## 7. Everyday Git commands work the same with GitLab

```bash
git clone https://gitlab.com/<your-user>/<project>.git
git checkout -b feature/my-change
git add .
git commit -m "My change"
git push -u origin feature/my-change
# then open a Merge Request in the GitLab web UI
```

## 8. Summary in one line

**Git** tracks your code; **GitLab** stores it in the cloud and adds everything a
team needs (reviews, pipelines, issues) — very much like **Azure DevOps**, with
"Pull Request" renamed to "**Merge Request**" and "Agent" renamed to "**Runner**".
