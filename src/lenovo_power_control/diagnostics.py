import platform
from pathlib import Path

from . import VERSION
from .authorization import HELPER, PKEXEC
from .hardware import match_native


def report(devices, controllers, status, last, polkit, match=match_native):
    rows = {
        "Version": VERSION,
        "Distribution": platform.freedesktop_os_release().get("PRETTY_NAME", "Unknown"),
        "Kernel": platform.release(),
        "Architecture": platform.machine(),
        "UPower": status,
        "PolicyKit": polkit if Path(PKEXEC).is_file() else "pkexec missing",
        "Installed helper": "Available" if Path(HELPER).is_file() else "Missing",
        "Last operation": last,
    }
    for i, b in enumerate(devices, 1):
        name = match(b.native)
        prefix = f"Battery {i}"
        rows[prefix] = name or "Unmapped"
        c = controllers.get(name)
        if c:
            rows[prefix + " driver"] = "ideapad_laptop" if c.ideapad else "Not identified"
            rows[prefix + " interface"] = c.target.name if c.target.exists() else "Unavailable"
            rows[prefix + " scope"] = ", ".join(c.batteries)
            rows[prefix + " modes"] = ", ".join(c.modes) or "Unknown"
            rows[prefix + " active"] = c.active
            rows[prefix + " legacy"] = c.legacy or "Not detected"
            if c.error:
                rows[prefix + " issue"] = c.error
    return rows
