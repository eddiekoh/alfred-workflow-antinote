# Antinote for Alfred

Install: double-click `Antinote.alfredworkflow`.

| Keyword | Action |
|---|---|
| `an [text]` | Create a new note (also a Universal Action on text) |
| `anp` | Pin / unpin Antinote (a hotkey can be assigned) |
| `ans [words]` | Search notes |
| `anl [words]` | Search slotted notes |

Keywords and the database path are set in the workflow configuration.

- Needs `/usr/bin/python3` (Xcode Command Line Tools).
- The database is opened read-only. Private, archived and deleted notes are left out.
- Progress and errors appear in the Alfred debugger.
- The unpacked workflow is in `src/`.
