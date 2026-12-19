import enum
import json
import os
import subprocess
from contextlib import suppress
from pathlib import Path
from threading import Thread

from gi.repository import GLib

HELPER = "/usr/libexec/lenovo-power-control/lenovo-power-control-helper"
PKEXEC = "/usr/bin/pkexec"


class Phase(enum.Enum):
    LOADING = "Loading"
    READY = "Ready"
    PENDING = "Selection changed"
    AUTH = "Awaiting authentication"
    APPLY = "Applying"
    VERIFY = "Verifying"
    SUCCESS = "Verified"
    CANCEL = "Cancelled"
    FAILED = "Failed"
    UNKNOWN = "State unknown"


MESSAGES = {
    "invalid": "Invalid request.",
    "stale": "Controller or modes changed. Review the current settings.",
    "busy": "Another change is in progress.",
    "unavailable": "Hardware or helper unavailable.",
    "disconnected": "Controller disconnected.",
    "rejected": "The driver rejected the write.",
    "mismatch": "Hardware did not confirm the requested mode.",
}


def available():
    return all(Path(p).is_file() and os.access(p, os.X_OK) for p in (HELPER, PKEXEC))


def interpret(code, output, mode):
    if code == 126:
        return Phase.CANCEL, "Authentication cancelled."
    if code == 127:
        return (
            Phase.FAILED,
            "Authorization denied or unavailable. Check the desktop authentication agent.",
        )
    try:
        result = json.loads(output)
        if code == 0 and result.get("status") == "verified" and result.get("observed") == mode:
            return Phase.SUCCESS, "Confirmed by hardware."
        return Phase.FAILED, MESSAGES.get(result.get("status"), "Unexpected helper response.")
    except (ValueError, AttributeError, TypeError):
        return Phase.UNKNOWN, "Helper stopped without a valid result."


class Authorization:
    """Keep the UI responsive even when an elevated child cannot be signalled."""

    timeout_ms = 90000
    busy = False

    def start(self, controller, mode, callback):
        if self.busy or mode not in controller.choices or mode == controller.active:
            return
        self.busy = True
        callback(Phase.AUTH, "")

        expired = False
        proc = None

        def expire():
            nonlocal expired
            expired = True
            if proc is not None:
                with suppress(OSError):
                    proc.kill()
            callback(Phase.UNKNOWN, "Timed out. Waiting for the helper to exit.")
            return False

        timer = GLib.timeout_add(self.timeout_ms, expire)

        def progress(phase):
            if not expired:
                callback(phase, "")

        def finish(phase, message):
            if not expired:
                GLib.source_remove(timer)
            self.busy = False
            callback(phase, message)

        def run():
            nonlocal proc
            try:
                with subprocess.Popen(
                    [
                        PKEXEC,
                        "--disable-internal-agent",
                        HELPER,
                        "set-mode",
                        controller.identifier,
                        mode,
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    text=True,
                ) as proc:
                    last = ""
                    for line in proc.stdout:
                        last = line
                        if line.strip() in ('{"phase": "Applying"}', '{"phase": "Verifying"}'):
                            GLib.idle_add(progress, Phase(json.loads(line)["phase"]))
                    result = interpret(proc.wait(), last, mode)
            except (OSError, ValueError):
                result = (Phase.FAILED, "Cannot start PolicyKit or the installed helper.")
            GLib.idle_add(finish, *result)

        Thread(target=run, daemon=True).start()
