# Private study overlay

This directory is the private side of Langhuan Forge. It contains personal
data: profile, personal mission, notes, learning records, and session state.
It is not part of the public Forge repository.

Start work from the Forge checkout:

```text
./study pull
./study status
./study resume <track>
```

The `study` CLI reads and writes this overlay. Keep changes to personal
context here rather than in `langhuan-forge`.

If you create a private Git repository for this directory, do not add it to
the Forge remotes. A private remote is the recommended way to sync progress
across devices.
