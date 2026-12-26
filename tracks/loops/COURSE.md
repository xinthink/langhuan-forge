# Agentic SDLC: loops and graphs

## What this track is

A team-scale agentic SDLC is more than one prompt: work moves through loops
with completion conditions, verification signals, budgets, and ledgers, and
the loops are connected by edges. This track builds the vocabulary, design
judgment, cost model, and governance for that system.

## Audience

Engineers and architects who want to design an agentic software lifecycle
that can survive a design review, not just a demo.

## What you should be able to do

- Break an existing development process into a chain of loops, each with a
  testable completion condition, verification signal, budget, and ledger.
- Decide whether a transition should be a declared graph edge or left to the
  model, and name the cost of that choice.
- Draw an Org Graph and a Work Graph, identify non-idempotent nodes, and find
  failure branches nobody has walked.
- Estimate speed, token spend, and how many parallel agents review bandwidth
  can actually absorb.
- Build a minimal runnable loop on the current harness and say where it breaks.

## Scope and sources

- Starts with a vocabulary and decision rules; hands-on exercises come before
  theory-heavy sections.
- Examples use DSH as the harness; where a harness lacks a public contract,
  label the observation with version and date.
- Lessons are designed for 10–15 minute sessions, one takeaway at a time.
- Public sources, discussions, and gaps: [RESOURCES.md](RESOURCES.md).

## Out of scope

- Prompt-engineering basics (few-shot, chain-of-thought).
- Framework API tutorials for LangGraph, CrewAI, and similar tools.
- Model selection, price comparisons, and inference infrastructure.
- Memory-system and RAG implementation details.
- A survey of multi-agent papers unless a conclusion changes a design decision.

## Lessons

1. [0001 — A loop is the atom; a graph is the wiring](lessons/0001-loop-is-the-atom.html)

Reference: [Loop and graph map](reference/loop-graph-map.html)
