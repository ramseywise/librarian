---
title: GitHub Actions
tags: [infra, concept]
summary: GitHub's CI/CD platform, introduced through its first-workflow quickstart (a YAML file in .github/workflows, triggered by an event, with jobs and steps run on a runner and read in the Actions tab).
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-docs-github-com-en-actions-quickstart-ed5e00d6.md
---

# GitHub Actions

GitHub describes Actions as "a continuous integration and continuous delivery (CI/CD) platform" that automates build, test and deployment (self-reported, GitHub Docs quickstart, captured 2027-01-02). Typical workflows run tests on every push or deploy merged pull requests to production.

## Workflow files

- Workflow files must be in `.github/workflows` for GitHub to discover them, with a `.yml` or `.yaml` extension. The file name is free.
- The quickstart's demo, `github-actions-demo.yml`, runs on every push. Shortened here, with indentation restored (the capture flattened it):

```yaml
name: GitHub Actions Demo
on: [push]
jobs:
  Explore-GitHub-Actions:
    runs-on: ubuntu-latest
    steps:
      - run: echo "Triggered by a ${{ github.event_name }} event."
      - name: Check out repository code
        uses: actions/checkout@v6
      - name: List files in the repository
        run: ls ${{ github.workspace }}
      - run: echo "This job's status is ${{ job.status }}."
```

`on` names the trigger, `runs-on` the runner, and each step either runs a shell command (`run`) or calls an action (`uses`). Expressions in `${{ }}` read contexts such as `github.actor`, `github.ref`, `github.repository` and `runner.os`.

The demo references `actions/checkout` by the tag `v6`. [[Pin CI Actions to a Commit Hash]] describes a guard that would reject that line.

## Running it and reading results

1. Commit the file, either to the default branch or to a new branch (a pull request is optional). The push triggers the run.
2. Open the repository's **Actions** tab, then the workflow, the run and the job. Each step's log can be expanded.

A missing Actions tab may mean Actions is disabled for the repository.

## Templates

GitHub offers preconfigured workflow templates (CI, deployments, automation, code scanning, Pages), suggests some based on the repository's code, and publishes them in `actions/starter-workflows` (self-reported).

## See Also
- [[Workflow Permissions and Credential Persistence]] — extends (hardening a workflow)
- [[Pin CI Actions to a Commit Hash]] — extends (guarding the `uses:` lines)
- [[CI Guards That Cannot Fail]] — related (checks that pass without testing anything)
