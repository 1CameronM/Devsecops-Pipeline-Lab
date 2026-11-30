# DevSecOps Pipeline Lab

For this project I built a GitHub Actions pipeline that checks my code for security problems every time I open a pull request or push to `main`. I added flaws on purpose, let the scanners catch them, fixed them, and then set up a rule so bad code can't get merged.

## What's in the pipeline

| Check | Tool | What it looks for |
|---|---|---|
| Secret scanning | Gitleaks | Passwords and API keys left in code |
| Code scanning (SAST) | CodeQL | Risky code like SQL injection |
| Dependency scanning (SCA) | Dependabot | Libraries with known vulnerabilities |
| Container scanning | Trivy | Vulnerabilities inside the Docker image |

Gitleaks, CodeQL, and Trivy all run from [`security.yml`](.github/workflows/security.yml). Dependabot alerts are turned on in the repo settings.

The app itself is a small Python Flask app that runs in Docker. The first version was vulnerable on purpose and I never hosted it anywhere.

## Why I set it up this way

* **Scans run on their own** so security gets checked on every change and not just when someone remembers to do it.
* **Actions are pinned to commit IDs** instead of version tags. In March 2026 attackers pointed version tags on Trivy's GitHub Action to malicious code, so pinning helps protect against that.
* **Least privilege** was the goal for permissions. The workflow only reads code by default, and only the CodeQL job can write security alerts.
* **Gitleaks checks the full history** because a deleted secret can still be sitting in an old commit.
* **Trivy only fails on High and Critical issues that have a fix**, so everything it flags is something I can actually do something about.

## Results

| Scan | Before | After |
|---|---|---|
| CodeQL alerts | 3 | 0 |
| Dependabot alerts | 17 | 0 |
| Trivy High and Critical (fixable) | 85 in Debian packages, plus more in Python packages | Passing |

## Catching a leaked secret

I put a fake API key on a test branch to see what would happen. Gitleaks caught it and failed the pull request, so I closed it without merging. If this was a real key, deleting the branch wouldn't be enough. I'd have to revoke it and make a new one.

![Gitleaks finding](devsecops-screenshots/screenshots/01-gitleaks-finding.png)

## Before the fixes

CodeQL found command injection (Critical), SQL injection (High), and Flask debug mode left on (High).

![CodeQL alerts before](devsecops-screenshots/screenshots/02-codeql-before.png)

Dependabot found 17 alerts from my old versions of Flask, Werkzeug, and requests.

![Dependabot alerts before](devsecops-screenshots/screenshots/03-dependabot-before.png)

Trivy showed that most of the risk was coming from the base image and not my own code, which I thought was one of the most interesting parts.

![Trivy results before](devsecops-screenshots/screenshots/04-trivy-before.png)

## How I fixed it

| Problem | Fix |
|---|---|
| SQL injection | Used a parameterized query |
| Command injection | Only allowed real IP addresses and stopped using the shell |
| Debug mode | Turned it off |
| Old libraries | Upgraded Flask, Werkzeug, and requests |
| Old base image | Moved to `python:3.13-slim` and installed OS security updates |
| Container running as root | Added a non root user |
| Leftover pip finding | Removed pip after installing the libraries |

![All checks passed](devsecops-screenshots/screenshots/05-checks-passed.png)

![CodeQL alerts after](devsecops-screenshots/screenshots/06-codeql-after.png)

![Dependabot alerts after](devsecops-screenshots/screenshots/07-dependabot-after.png)

## Blocking bad code

I added a ruleset on `main` that requires a pull request, requires all three scan jobs to pass, and blocks any CodeQL alert that's High or worse. To test it, I put the SQL injection bug back in on a new branch. CodeQL pointed out the exact line and GitHub wouldn't let me merge it.

![SQL injection flagged](devsecops-screenshots/screenshots/08-sql-injection-flagged.png)

![Merge blocked](devsecops-screenshots/screenshots/09-merge-blocked.png)

## Issues I ran into

* **One Trivy finding wouldn't go away.** It was an old version of `setuptools` (CVE-2025-47273). It turned out to be a trimmed down copy that comes inside pip, and the vulnerable file didn't seem to be in it. The app doesn't need pip to run, so I just removed it.
* **One of my fixes went straight to `main`.** It skipped the pull request completely, which showed me why `main` needs to be protected.
* **A failed check didn't stop me from merging at first.** The scans only warned me. The ruleset is what actually enforces it.
* **A green scan doesn't always mean clean code.** The CodeQL job can pass and still find problems, so I made those alerts block merges too.

## What I learned

* How to build a GitHub Actions workflow with multiple security jobs
* The difference between secret, code, dependency, and container scanning
* How much risk can come from just the base image
* How to trace a finding back and figure out the real risk before fixing it
* Why pinning actions matters for supply chain security
