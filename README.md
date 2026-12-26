# Langhuan Forge

**琅嬛工坊** — a shared workshop for learning tracks.

This repository contains the common half of a learning system: course content,
shared lesson assets, the `study` skill, the `study` CLI, templates, and docs.
Your personal context and progress live in a separate **private study overlay**.
Nothing in this public repository is specific to one learner.

## Two repositories, one workflow

| | `langhuan-forge` (this repo) | private study overlay |
|---|---|---|
| Visibility | public | private |
| Contents | courses, shared assets, study skill, CLI, templates, docs | profile, personal mission, notes, learning records, session state |
| Role | daily working directory | data-only personal layer |
| Edits | lessons, references, workflow, common code | personal goals, notes, records, progress |

The overlay is a separate private Git repository. The CLI may keep it at
`.study/` inside this checkout (it is gitignored) or at any path configured by
`STUDY_OVERLAY` / `.study.local.json`; it also discovers a sibling
`../langhuan-study`. Start work from Forge, never from the data-only overlay.

## Start here

```bash
git clone https://github.com/xinthink/langhuan-forge.git
cd langhuan-forge
./study init            # creates the private overlay skeleton in .study/
./study bootstrap       # restores npx skills and pinned local source checkouts
./study resume archify
```

`./study init` creates `.study/profile.md`, per-track missions and notes, and
state directories. Edit the profile, then run a session. To sync the overlay
across devices, create a **private** Git repository for `.study/` and push it;
the public Forge repository must never contain it.

If you already have a private overlay repository, clone it into `.study/`
(or point `STUDY_OVERLAY` at it):

```bash
git clone <your-private-overlay-url> .study
```

## Day to day

```text
./study pull
./study resume <track>
./study finish <track> --outcome completed --lesson 0001 --next-lesson 0002 --goal "..."
./study save -m "study(<track>): complete 0001"
```

An agent working from this repo can do those steps for you when you say
“继续学习” or name a track. `AGENTS.md` is the agent contract, and the
`study` skill is the operational checklist. The `teach` skill supplies the
teaching method.

## Tracks

| Track | Course | What it covers |
|---|---|---|
| `archify` | [Archify](tracks/archify/COURSE.md) | verifiable architecture communication with an agent-native diagram pipeline |
| `loops` | [Loops](tracks/loops/COURSE.md) | loops, graphs, and an agentic SDLC |
| `otel` | [OpenTelemetry](tracks/otel/COURSE.md) | end-to-end observability for a mobile platform |
| `pstack` | [pstack](tracks/pstack/COURSE.md) | the formal-verification loop and its tools |

Course facts, outcomes, and scope are in each `COURSE.md`. Lessons and
references are public; personal direction lives in the overlay's
`MISSION.md`.

## The study CLI

| Command | Use |
|---|---|
| `./study status [--json]` | Show progress across all tracks |
| `./study resume [track] [--json]` | Print the bounded resume card |
| `./study finish <track> ...` | Append an immutable session event |
| `./study check` | Validate structure, links, quizzes, state, and privacy boundary |
| `./study pull` | Pull Forge and the private overlay |
| `./study save [-m ...]` | Check, commit, and push both repositories |
| `./study bootstrap` | Restore npx skills and pinned local source checkouts |
| `./study init [--overlay PATH]` | Create a new private overlay skeleton |
| `./study reset <track> --yes` | Archive and reset personal goals/progress for a track |

Run `./study <command> --help` for exact options. The CLI uses only the Python
standard library.

## Public/private boundary

The public Forge repo must contain only common material. The overlay holds
`profile.md`, per-track `MISSION.md` and `NOTES.md`, `learning-records/`, and
`state/sessions/`. Do not copy the overlay into a public track, and do not
copy public lessons into the overlay as a second copy.

When `profile.md` changes, `./study resume` can detect it through the last
session event's profile hash. The agent should ask whether current goals and
progress still hold. Nothing is reset automatically. A reset archives the
old personal files instead of deleting them.

## Skills and sources

- The repo-owned `study` skill is tracked in `.agents/skills/study/`.
- External skills such as `teach` are dependencies. They are installed with
  `npx skills` and restored from the committed `skills-lock.json`; the skill
  directories themselves are ignored. This checkout pins the `teach` version
  used to build the courses.
- Upstream source checkouts (`tracks/archify/archify-src` and
  `tracks/pstack/cursor-plugins`) are local, gitignored clones pinned in
  `sources.json`. They are not submodules. `./study bootstrap` clones them at
  their pinned commits when missing.
- `.github/` is intentionally absent for now. No workflow exists yet.

## Research notes

- [grill-me and learning: a survey of the packaged mattpocock skills](docs/research/learning-with-grill-me.md)
  — what the 27 packaged skills can and cannot contribute to the learning loop.

## License

MIT. See [LICENSE](LICENSE). Upstream source checkouts keep their own licenses.
