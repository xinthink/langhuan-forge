# Archify: verifiable architecture communication

## What this track is

Archify is an agent-native diagram pipeline: an agent writes a typed source,
a CLI validates and renders it, and the reader can follow the source evidence.
This track asks where that pipeline belongs in architecture design reviews,
source-code verification, and delivery review — and where it does not.

## Audience

Mobile-platform architects and engineers who need architecture claims to be
reviewable, diffable, and attached to evidence.

## What you should be able to do

- Explain Archify's three production lines (core skill, `archify-pr`,
  `archify-action`), the artifact chain, and the evidence boundary.
- Pick one of the 10 native diagram types for a question, write source files
  with code evidence, and deliver an interactive HTML artifact.
- Run Code Analysis on a public Android repository and explain why Swift and
  Objective-C have no static coverage yet.
- Draw a cross-module PR change diagram with change marks, while avoiding
  risk or mergeability conclusions.
- Refuse cases that need runtime proof, live monitoring, or unsupported
  evidence.
- Explain every trade-off with a diagram, a source, evidence, and a receipt.

## Scope and sources

- Pinned source: `v3.4.0`, commit `f12ba73`, Apache-2.0.
- The local source clone belongs at `tracks/archify/archify-src`; it is
  gitignored and can be restored with the commands in the repository README.
- Examples use DSH as a harness example; adapt the harness notes to your own.
- Lessons are designed for 10–15 minute sessions, one takeaway at a time.

## Out of scope

- Archify's own contribution process and internal tests.
- Treating a diagram as runtime proof, monitoring, or an automatic risk verdict.
- Deep dives into visual styling, Story, presets, or video export.
- A general comparison of Mermaid, draw.io, PlantUML, and Excalidraw.
- CI drift gates in the opening lessons.

## Lessons

1. [0001 — The graph is the entry; the source is the asset](lessons/0001-source-is-the-asset.html)

Reference: [Archify map](reference/archify-map.html)

Sources and community links: [RESOURCES.md](RESOURCES.md)
