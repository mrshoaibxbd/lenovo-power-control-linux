"""Root entry point. Never import UI or site packages."""

import fcntl
import json
import os
import re
import sys
import time

from .hardware import LEGACY, MODES, discover


def write_once(path, value, inode):
    data = (value + "\n").encode("ascii")
    fd = os.open(path, os.O_WRONLY | os.O_NOFOLLOW)
    try:
        if os.fstat(fd).st_ino != inode:
            raise OSError("Target replaced")
        if os.write(fd, data) != len(data):
            raise OSError("Short write")
    finally:
        os.close(fd)


def transaction(args, scan=discover, write=write_once, progress=lambda _: None):
    if (
        len(args) != 3
        or args[0] != "set-mode"
        or not re.fullmatch("[0-9a-f]{64}", args[1])
        or args[2] not in MODES + LEGACY
    ):
        return {"status": "invalid"}
    _, identifier, mode = args
    before = next((c for c in scan().values() if c.identifier == identifier), None)
    if not before or mode not in before.choices or mode == before.active:
        return {"status": "stale"}
    value = {"Enabled": "1", "Disabled": "0"}.get(mode, mode)
    progress("Applying")
    rejected = False
    try:
        write(before.target, value, before.inode)
    except OSError:
        rejected = True
    progress("Verifying")
    for attempt in range(5):
        if attempt:
            time.sleep(0.15)
        now = scan().get(before.batteries[0])
        if (
            not now
            or now.inode != before.inode
            or now.target != before.target
            or now.batteries != before.batteries
        ):
            return {"status": "disconnected"}
        if not now.error and now.active == mode:
            return {"status": "rejected" if rejected else "verified", "observed": now.active}
    return {"status": "rejected" if rejected else "mismatch", "observed": now.active}


def main():
    def progress(phase):
        try:
            print(json.dumps({"phase": phase}), flush=True)
        except BrokenPipeError:
            pass

    try:
        if os.geteuid() != 0:
            raise PermissionError
        with open("/run/lenovo-power-control.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = transaction(sys.argv[1:], progress=progress)
    except BlockingIOError:
        result = {"status": "busy"}
    except (OSError, RuntimeError, ValueError):
        result = {"status": "unavailable"}
    print(json.dumps(result), flush=True)
    sys.exit(0 if result["status"] == "verified" else 1)
