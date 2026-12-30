#!/usr/bin/env python3
"""Process queued imports serially, waiting for Lidarr's file move to finish."""

import os
import subprocess
import time
import uuid
from pathlib import Path


QUEUE = Path("/beets-queue/queue")
FAILED = Path("/beets-queue/failed")
ALLOWED_ROOTS = (Path("/downloads").resolve(), Path("/music").resolve())


def valid_path(value: str) -> Path:
    path = Path(value).resolve()
    if not any(path == root or root in path.parents for root in ALLOWED_ROOTS):
        raise ValueError(f"Refusing path outside mounted music directories: {path}")
    return path


def main() -> None:
    QUEUE.mkdir(parents=True, exist_ok=True)
    FAILED.mkdir(parents=True, exist_ok=True)
    while True:
        for item_file in sorted(QUEUE.glob("*.??????")):
            claimed = item_file.with_name(f"working-{uuid.uuid4().hex}.txt")
            try:
                item_file.replace(claimed)
                source, path = claimed.read_text(encoding="utf-8").rstrip("\n").split("\t", 1)
                path = valid_path(path)
                if not path.exists():
                    raise FileNotFoundError(path)
                args = [
                    "beet", "-c", "/config/config.yaml", "import", "-q",
                    "--quiet-fallback", "asis",
                ]
                if source == "lidarr":
                    args.append("--nocopy")
                elif source != "slskd":
                    raise ValueError(f"Unknown queue source: {source}")
                subprocess.run([*args, str(path)], check=True, stdin=subprocess.DEVNULL)
                claimed.unlink()
            except Exception as error:
                print(f"beets import failed for {item_file.name}: {error}", flush=True)
                if claimed.exists():
                    claimed.replace(FAILED / claimed.name)
        time.sleep(15)


if __name__ == "__main__":
    main()
