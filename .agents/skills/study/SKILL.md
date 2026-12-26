---
name: study
description: Resume, teach, and record progress in the Langhuan Forge learning repo. Use when the user says continue or resume learning, asks where they left off, picks a learning track, or wants to finish a lesson and update progress.
---

# Study workflow

`AGENTS.md` is the contract. This skill is the short operational checklist for
a study session.

1. Run `./study pull` (best effort if offline), then `./study status` if the
   track is not named. Run `./study resume <track>` when it is named.
2. Read the files in the resume card's "Read before teaching" list: the public
   COURSE/RESOURCES/next lesson, the private profile/MISSION/NOTES, and the
   most recent learning records.
3. Teach according to the `teach` skill. Keep personal context in the overlay;
   put common lesson and reference changes in `tracks/<id>/`.
4. At the end, write a learning record in the overlay when the `teach` rules
   call for one. Then run `./study finish <track> ...` with the outcome,
   lesson/record if any, and the concrete next lesson or goal.
5. Run `./study save -m "..."` to check, commit, and push both repositories.

Never copy personal overlay data into Forge, never edit old session events,
and never reset goals or progress without the learner's explicit decision.
