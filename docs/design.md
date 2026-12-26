# Design: common Forge, private study

## Why two repositories

The learning system has two kinds of state with different visibility:

- **Common** material is useful to anyone: courses, references, shared assets,
  workflow, templates, the study CLI.
- **Personal** material is useful only to its owner: profile, goals, notes,
  learning records, and progress.

Putting both in one public repository would either leak personal context or
force every learner to fork the whole repository. This design keeps a public
`langhuan-forge` repository for common material and a private overlay repository
(by convention `langhuan-study`) for personal data. The overlay is a data-only
repository; the entry point is always Forge.

## The overlay

The default overlay path is `.study/` inside the Forge checkout. It is
gitignored. The CLI resolves it in this order:

1. `STUDY_OVERLAY` environment variable
2. `overlay` key in `.study.local.json` (also gitignored)
3. `.study/`
4. a sibling `../langhuan-study`

The overlay contains:

```text
profile.md
tracks/<track>/MISSION.md
tracks/<track>/NOTES.md
tracks/<track>/learning-records/*.md
state/sessions/<track>/*.json
archive/                    # created by reset
```

`./study init` creates the skeleton from `templates/` for a new learner. The
learner may keep the overlay local or push it to a private Git repository for
cross-device recovery.

## Progress is an event log

Every completed (or partial) session appends a new JSON file to
`state/sessions/<track>/`. Old events are not edited. Progress is derived:

- completed lessons are the union of events with `"outcome": "completed"`;
- the handoff is the latest event that has a `next` object;
- if no event has `next`, the first uncompleted lesson is used.

An event has this shape:

```json
{
  "schema": 1,
  "track": "otel",
  "at": "2026-12-26T14:00:00+08:00",
  "agent": "dsh",
  "device": "laptop",
  "outcome": "completed",
  "lesson": "0001",
  "record": "learning-records/0001-starting-point.md",
  "next": {"lesson": "0002", "goal": "Trace data model"},
  "profile_hash": "..."
}
```

This avoids a mutable "current progress" file that two devices would overwrite.
Two tracks can advance independently; a later event carries the new handoff.
Keep one active session per track at a time. If two sessions do overlap, the
later timestamp wins for `next`, while completed lessons are a union.

`./study finish` writes an event, and `./study save` commits and pushes the
public and private repositories. `./study pull` brings both up to date before
the next session.

## Why not encryption in the public repository?

Three options were considered for personal progress:

1. manual migration between devices;
2. encrypted files in the public repository, unlocked with a passphrase;
3. a separate private overlay repository.

Manual migration fails the handoff requirement. Encryption inside the public
repo works, but agents must decrypt before use and re-encrypt writes, encrypted
blobs do not merge, key handling has to be repeated on every device, and a
single accidental plaintext commit is hard to undo. A private repository uses
ordinary Git access control, keeps files readable to the agent, and still lets
git rebase and merge work normally.

The recommended primary path is therefore a private overlay repository. An
age-encrypted backup export can be added later as a backup, not as the primary
store.

## Profile changes

`profile.md` changes the context that personal missions depend on. Each session
event stores a profile hash. On resume, if the current hash differs from the
last event's hash, the CLI warns; `AGENTS.md` requires the agent to ask the
learner whether to keep goals, adjust, or reset. `./study reset <track> --yes`
archives the track's personal files and state and creates blank templates; it
never touches public course material. `./study reset --all --yes` does the same
for every track. The profile is kept.

## Source dependencies

`archify-src` and `cursor-plugins` are local upstream checkouts, not
submodules. Their paths are gitignored; `sources.json` records the repository
URL, commit, and any sparse-checkout paths. `./study bootstrap` clones missing
checkouts at the pinned commit and leaves existing checkouts untouched. This
keeps the main repository small while preserving local evidence for lessons.

## Skills boundary

`.agents/skills/study/` is repo-owned and tracked. External skills such as
`teach` are installed via `npx skills` and listed in `skills-lock.json`; their
directories are ignored. The `.gitignore` whitelist is:

```gitignore
.agents/skills/*
!.agents/skills/study/
!.agents/skills/study/**
```

No per-agent instruction files are kept; `AGENTS.md` is the only policy entry.
