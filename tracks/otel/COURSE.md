# OpenTelemetry: end-to-end observability for a mobile platform

## What this track is

OpenTelemetry separates telemetry generation, export, and collection from the
backend that stores and shows it. This track builds an end-to-end mental model
for a mobile platform: app SDKs, instrumentation, OTLP, Collector, backend,
sampling, privacy, and the contracts between teams.

## Audience

Mobile-platform owners, app engineers, backend engineers, and SRE/observability
partners who need one shared plan for tracing and telemetry.

## What you should be able to do

- Draw the App → platform SDK → Collector → backend architecture and explain
  the ownership and replacement cost of every layer.
- Give an SDK and instrumentation plan for native iOS and Android, covering
  API contracts, sampling, offline buffering, and privacy.
- Explain how one request moves from a client span to a server span, and where
  a broken trace is likely to be missing.
- Design a Collector topology and data governance (agent/gateway, sampling,
  redaction, fan-out) with cost and compliance trade-offs.
- Produce a reviewable proposal that aligns app teams, backend, SRE/ops, and
  vendors.

## Scope and sources

- Starts from zero OpenTelemetry knowledge, but assumes general observability
  experience; it does not re-teach monitoring basics.
- Examples use native iOS and Android apps. A commercial APM is used only as a
  comparison, not as a required product.
- Sources are public official documentation and repositories; see
  [RESOURCES.md](RESOURCES.md) for the current map.
- Lessons are designed for 10–15 minute sessions, one takeaway at a time.

## Out of scope

- OpenTelemetry community process and spec-internal implementation details.
- Rewriting application business logic or backend services.
- Commercial APM procurement and contract negotiation.
- A large proof of concept before the design is shaped.

## Lessons

1. [0001 — First draw the map: six layers and three signals](lessons/0001-five-layers-and-three-signals.html)

Reference: [OpenTelemetry map](reference/otel-map.html)
