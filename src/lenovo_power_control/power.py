"""Read-only system power observations. No electrical measurements."""

from pathlib import Path

EXTERNAL_TYPES = frozenset(
    {
        "Mains",
        "USB",
        "USB_DCP",
        "USB_CDP",
        "USB_ACA",
        "USB_C",
        "USB_PD",
        "USB_PD_DRP",
        "USB_FLOAT",
    }
)


def sysfs_online(directory=Path("/sys/class/power_supply")) -> bool | None:
    offline = False
    try:
        for supply in directory.iterdir():
            try:
                if (supply / "type").read_text().strip() not in EXTERNAL_TYPES:
                    continue
                scope = supply / "scope"
                if scope.exists() and scope.read_text().strip() == "Device":
                    continue
                raw = (supply / "online").read_text().strip()
            except (OSError, UnicodeError):
                continue
            if raw == "1":
                return True
            if raw == "0":
                offline = True
    except OSError:
        return None
    return False if offline else None


def resolve_power(line: bool | None, kernel: bool | None) -> tuple[bool | None, str]:
    if line is None:
        return kernel, "sysfs" if kernel is not None else "Unavailable"
    if kernel is not None and line != kernel:
        return None, "UPower and sysfs disagree"
    return line, "UPower" if kernel is None else "UPower and sysfs"
