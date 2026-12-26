# Langhuan Forge — Agent Instructions

This is the only agent instruction file for this repository. Do not add
tool-specific instruction files (`CLAUDE.md`, `GEMINI.md`, `.cursor/rules`,
`.github/copilot-instructions.md`) or copies of these rules.

## Two layers

- **Langhuan Forge** is the public working repository. It holds common course
  content, shared assets, the study skill, the CLI, templates, and docs.
- The **private study overlay** holds personal data. The default location is
  `.study/` inside this checkout (gitignored). The CLI also accepts
  `STUDY_OVERLAY`, `.study.local.json`, and a sibling `../langhuan-study`.
  Never add the overlay to the public repository.
- The overlay contains `profile.md`, `tracks/<id>/MISSION.md`, `NOTES.md`,
  `learning-records/`, and `state/sessions/`. `langhuan-study` is data only;
  the `study` command and skill live in Forge. Work from the Forge root.

## Sources of truth

- `tracks/<id>/COURSE.md`: the generic course description and default scope.
- `tracks/<id>/lessons/` and `reference/`: common course content.
- Overlay `profile.md`, `MISSION.md`, `NOTES.md`, and recent learning records:
  personal context and direction.
- Overlay `state/sessions/`: progress. Do not trust chat memory.

## Session start

1. Run `./study pull` (if the network fails, continue and mention it).
2. Use the track the user names, or the track directory if the working
   directory is inside one. If it is ambiguous, run `./study status` and ask.
3. Run `./study resume <track>` and read every file listed under "Read before
   teaching". Read the learner's profile and personal MISSION as well.
4. Use the `teach` skill installed through npx for pedagogy. Follow the public
   `COURSE.md` and the overlay MISSION; personal direction lives in the overlay.

## Privacy boundary

- Never put any of the following into Forge: real names or email addresses,
  role/identity/background, employer or team details, current vendor or stack,
  private project names, personal learning baselines, home paths, or hostnames.
- Keep public examples generic. If an example needs personal context, keep it
  in the overlay and use it while teaching.
- Never copy overlay files into `tracks/`; never copy public lessons into the
  overlay as a second copy. The overlay holds only personal data and state.
- The ignored source checkouts (`tracks/archify/archify-src`,
  `tracks/pstack/cursor-plugins`) stay ignored. Do not add submodules.
- Do not add `.github/` workflows unless the maintainer asks; CI is deferred.
- `study` is the only tracked `.agents/skills` entry. `teach` and other
  external skills are npx-managed dependencies: `skills-lock.json` is
  committed and `.agents/skills/teach` is ignored. Do not edit the lockfile by
  hand.
- Do not run `npx skills ... --agent '*'` in this repo: it creates many
  agent-specific directories. Use `./study bootstrap` (default agent target is
  `codex`, which maps to `.agents/skills`) or pass a single agent explicitly.

## Teaching standards

- Follow the `teach` skill: one idea per lesson, 10–15 minutes, a tight
  retrieval/feedback loop, a primary source, and a takeaway.
- Reuse `assets/` components; do not duplicate shared CSS/JS inside a track.
- Keep common content generic. Course-specific language, audience, and
  conventions belong in `COURSE.md`; personal context belongs in overlay
  `MISSION.md` and `NOTES.md`.
- When a new lesson is needed, write it under `tracks/<id>/lessons/`, update
  `reference/`, and fix the previous lesson's navigation in the same public
  repo. A lesson may be authored but not yet completed; say so.
- Never present a diagram as runtime proof or a risk verdict. Label unknown or
  unverified facts.
- No emoji as decoration. Use tables, matrices, and compressed prose.
- After changing a lesson or reference, run `./study check` to validate local
  links and quiz JSON.

## Diagram rules

Applies to every diagram, in any notation (Mermaid, PlantUML, Graphviz/DOT,
D2, ASCII/box art, SVG, HTML/table schematics, Excalidraw, and so on):

1. Every piece of text belonging to the figure is English-only: node and edge
   labels, group titles, legends, axis labels, in-figure notes and callouts.
   Keep identifiers, API names, paths, and protocol names verbatim.
2. Do not impose notation-specific mandates; pick the notation that fits.
3. The structure must be correct: closed shapes, attached edges, and no
   overlaps, collisions, or labels running off the canvas.
4. If a parser, linter, or renderer exists, run it and require a clean pass.
   Re-run after any edit to the diagram.
5. In the handoff, state the verification tool/command and result, or say that
   no validator exists.

## End of session

1. Write a learning record in the overlay only when the `teach` rules call for
   one (demonstrated understanding, prior knowledge, corrected misconception,
   or mission change). Do not turn it into a session journal.
2. Update overlay NOTES or MISSION when the learner established something
   durable; do not change MISSION without confirming.
3. Append progress with `./study finish <track> --outcome completed|partial|baseline|direction ...`.
   - `completed` and `partial` require `--lesson`.
   - Pass `--record` with a path relative to the overlay track if a record
     exists.
   - Pass `--next-lesson` and/or `--goal` for the handoff. If omitted, the CLI
     derives the next lesson when possible.
   - Never edit an earlier session JSON file. A correction is a new event.
4. Run `./study save -m "study(<track>): <summary>"`. It checks both repos,
   commits, pulls, and pushes. If offline, the local commit remains; retry
   later.
5. Do not mark a lesson completed without evidence. Use `--outcome partial` or
   no event if the learner has not demonstrated it.

## Profile changes

- `./study resume` warns when `profile.md` changed since the last recorded
  session. Ask the learner whether the current MISSION and next step still
  hold.
- Only reset after an explicit user decision. Use `./study reset <track> --yes`
  (archives personal files and state) or `./study reset --all --yes`. The
  profile is kept; public lessons are never touched.

## Commands

`./study status [--json]`, `./study resume [track] [--json]`,
`./study finish ...`, `./study check`, `./study pull`,
`./study save [-m message]`, `./study bootstrap [--skills-only|--sources-only]`,
`./study init [--overlay PATH]`, `./study reset ...`.

The `study` skill is the operational entry point; this file is the contract.
