# pstack and formal verification: the verification loop

## What this track is

pstack turns formal verification into a reusable skill loop: notice a promise
worth proving, choose the right tool, create a project-level verification
skill, maintain the model when code changes, and translate the result into a
diagram a person can read.

This is not a TLA+ syntax course. It is a study of a reusable engineering
mechanism for keeping promises under change.

## Audience

Software architects and knowledge workers designing skill libraries and agent
workflows. No prior formal verification experience is required.

## What you should be able to do

- Explain the `1 / 22 / 36 / 24 / 2` structure of pstack and why formal
  verification is not part of the automatic `/poteto-mode` routing.
- Choose a tool from the problem type: an event-interleaving model checker, a
  verifier over real code, a proof over all sizes, or generated-input testing.
- Audit a project-level `verify-*` skill: properties, bounds, commands, sync
  commit, and whether it can actually fail.
- Explain the boundaries of create, maintain, and statechart skills; separate
  drift from a bug.
- Decide when formal verification is worth trying and when to refuse it.
- Explain the guarantee boundary: a model or bounded check is not the whole
  system.

## Scope and sources

- Pinned official source: `cursor/plugins` commit `3f7f415`, pstack
  `v0.15.51`, MIT. pstack lives in the `pstack/` subdirectory of that
  repository; there is no separate official repository.
- The local clone belongs at `tracks/pstack/cursor-plugins` and is ignored by
  git; see the repository README for restore commands.
- Harness examples use DSH; pstack's slash names are used as capability
  labels, not as a claim that a skill is installed in the current session.
- Start from official sources; see [RESOURCES.md](RESOURCES.md).

## Out of scope

- Making pstack part of a daily workflow or installing the full suite.
- Mastering Lean 4 proofs or TLA+ syntax; only the proof audit and trust
  boundary are in scope.
- Full runtime-verification implementation details.
- Cursor-only features: cloud agents, Projects, and Automations.
- Deep dives into `/arena`, `/swarm`, or `/interrogate`.

## Lessons

1. [0001 — pstack in one page](lessons/0001-pstack-in-one-page.html)
2. [0002 — Ask about the property before choosing the tool](lessons/0002-question-chooses-the-tool.html)

Reference: [pstack map](reference/pstack-map.html) · [formal tools](reference/formal-tools.html)
