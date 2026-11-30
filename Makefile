# `make check` is the gate before a commit. `make land` lands: release-damnit
# runs the config's check on the tree that lands and signs its proof.
# From a worktree: make land BRANCH=<branch>.
SHELL := /bin/bash

.PHONY: check land

check:
	actionlint
	python3 scripts/check.py
	@if command -v hedge >/dev/null; then hedge audit; else echo "check: hedge is not installed here" >&2; fi

land:
	release-damnit land $(BRANCH)
