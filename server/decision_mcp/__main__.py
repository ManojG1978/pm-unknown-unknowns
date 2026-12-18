import argparse
import asyncio
import os
from pathlib import Path

import uvicorn

from .app import configured_app, run_stdio
from .memory import Journal


def private_path(folder, name):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / name
    for p in (folder, path):
        if p.is_symlink() or (
            p.exists() and (p.stat().st_uid != os.getuid() or p.stat().st_mode & 0o077)
        ):
            raise ValueError("Local journal paths must be owner-only and cannot be symbolic links")
    if path.exists() and not path.is_file():
        raise ValueError("Expected a regular file")
    return path


def local_journal():
    if os.name != "posix":
        raise ValueError("The local journal requires POSIX file permissions")
    home = Path.home()
    db = private_path(home / ".local/share/pm-decision-mcp", "journal.sqlite")
    key = private_path(home / ".config/pm-decision-mcp", "journal.key")
    if not key.exists():
        if db.exists():
            raise ValueError("Restore the original local journal key")
        with key.open("xb") as stream:
            stream.write(os.urandom(32))
    return Journal(db, key.read_bytes())


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description="Run decision tools over HTTP or stdio.")
    parser.add_argument(
        "--stdio", action="store_true", help="Use the client's private process pipes"
    )
    parser.add_argument(
        "--local-journal", action="store_true", help="Enable single-user storage with stdio"
    )
    args = parser.parse_args()
    if args.stdio:
        asyncio.run(run_stdio(local_journal() if args.local_journal else None))
        return
    if args.local_journal:
        parser.error("--local-journal requires --stdio")
    uvicorn.run(
        configured_app(),
        host=os.getenv("PM_BIND", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        access_log=False,
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
