import json
import os
import sqlite3
import subprocess
import sys
import uuid
from pathlib import Path
from urllib.parse import quote

CONTAINER = Path.home() / "Library/Containers/com.chabomakers.Antinote/Data"
CANDIDATES = [
    CONTAINER / "Library/Application Support/cd-v1-notes.sqlite",  # current
    CONTAINER / "Documents/notes.sqlite3",  # older releases
]


def log(message):
    print(message, file=sys.stderr, flush=True)


def open_url(action, **params):
    url = "antinote://x-callback-url/" + action
    if params:
        url += "?" + "&".join(f"{k}={quote(v, safe='')}" for k, v in params.items())
    log(f"Opening Antinote: {action}")
    subprocess.run(["open", url], check=True)
    log("Done")


def find_db():
    custom = os.environ.get("db_path", "").strip()
    paths = [Path(custom).expanduser()] if custom else CANDIDATES
    return next((p for p in paths if p.is_file()), None)


def read_notes(db_path, slotted_only):
    log(f"Reading {db_path}")
    db = sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True, timeout=3)
    try:
        core = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ZNOTE'").fetchone()
        table = "ZNOTE" if core else "notes"
        columns = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
        ident, content, modified, slot = (
            ("ZID", "ZCONTENT", "ZLASTMODIFIED", "ZISSLOTTED") if core
            else ("id", "content", "lastModified", "isSlotted"))
        where = [f"{content} IS NOT NULL", f"trim({content}) != ''"]
        for flag in ("ZISPRIVATE", "ZISARCHIVED", "ZSOFTDELETED", "isPrivate", "isArchived", "softDeleted"):
            if flag in columns:
                where.append(f"COALESCE({flag}, 0) = 0")
        for stamp in ("ZDELETEDAT", "deletedAt"):
            if stamp in columns:
                where.append(f"{stamp} IS NULL")
        if slotted_only:
            if slot not in columns:
                raise RuntimeError("This database has no slotted notes column")
            where.append(f"{slot} = 1")
        flag = slot if slot in columns else "0"
        rows = db.execute(f"SELECT {ident}, {content}, {flag} FROM {table} "
                          f"WHERE {' AND '.join(where)} ORDER BY {modified} DESC").fetchall()
    finally:
        db.close()
    return [(str(uuid.UUID(bytes=i)) if isinstance(i, bytes) else str(i), c, bool(s)) for i, c, s in rows]


def item(title, subtitle):
    return {"title": title, "subtitle": subtitle, "valid": False}


def search(query, slotted_only):
    db_path = find_db()
    if not db_path:
        return [item("Antinote database not found", "Set the database path in the workflow configuration")]
    words = query.casefold().split()
    results = []
    for note_id, content, slotted in read_notes(db_path, slotted_only):
        if not all(w in content.casefold() for w in words):
            continue
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        preview = " | ".join(lines[1:])[:90]
        if slotted and not slotted_only:
            preview = "Slotted · " + preview
        results.append({"title": lines[0][:90], "subtitle": preview, "arg": note_id,
                        "text": {"copy": content, "largetype": content}})
    log(f"{len(results)} note(s) matched")
    return results or [item("No matching notes", query)]


def main():
    command = sys.argv[1]
    value = sys.argv[2] if len(sys.argv) > 2 else ""
    if command == "new":
        open_url("createNote", content=value)
    elif command == "pin":
        open_url("togglePin")
    elif command == "open":
        open_url("promoteAndOpen", noteId=value)
    else:
        try:
            items = search(value, command == "slotted")
        except Exception as error:
            log(f"Error: {error}")
            items = [item("Could not read Antinote notes", str(error))]
        print(json.dumps({"items": items}))


if __name__ == "__main__":
    main()
