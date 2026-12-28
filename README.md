# Antinote for Alfred

Install: download the latest `.alfredworkflow` from [Releases](../../releases) and open it.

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

## Release

Push a tag such as `v1.0.0`, or run the **Release** action on GitHub and enter the tag.

## Development

`./dev.sh` builds `dist/Antinote.alfredworkflow` and opens it.
`./dev.sh --sync` copies the files into the installed workflow (import it once first).
`./dev.sh --build` only builds the zip.
