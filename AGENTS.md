# AGENTS.md

This repository is a kit of reusable GitHub Actions workflows and composite
actions that release pipelines call at the kit's major version (`@v1`).
`README.md` says what each one does.

## Rules

- A workflow or action here names no estate, no company, no person, and no
  repository but this one. Examples use `acme`.
- The kit's workflows reach its own actions as
  `orchard-suite/pipelines/actions/<name>@v1`, never by a relative path: a
  relative path would resolve in the caller's checkout. `scripts/check.py`
  fails on any other ref.
- Nothing here runs tests. The caller's check runs on the machine that
  lands, and again as the caller's own witness job.
- Every third-party action is pinned to a version; every tool image to a
  version tag.
- A changed input or output name, or a removed one, is a breaking change:
  commit it as `feat!` and the release cuts a new major version.

## Check

`make check` runs `actionlint` and `python3 scripts/check.py`, then `hedge
audit` where hedge is installed.

## Delivery

Agents push to main. Land with `make land` (`make land BRANCH=<branch>`
from a worktree). Commit as `<type>(pipelines): <description>`. A landed
`feat` or `fix` releases, and the release moves the major tag; never
version or tag by hand.
