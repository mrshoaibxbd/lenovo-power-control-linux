"""Read-only discovery. Only kernel-generated identifiers enter target paths."""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

SYS = Path("/sys")
MODES = ("Fast", "Standard", "Long_Life", "Trickle", "Adaptive", "Bypass")
LEGACY = ("Enabled", "Disabled")


def normalize(value: str) -> str:
    return re.sub(r"\bLong\s+Life\b", "Long_Life", value.strip())


def parse_modes(value: str) -> tuple[tuple[str, ...], str]:
    modes = []
    active = []
    for token in normalize(value).split():
        if token.startswith("[") and token.endswith("]"):
            token = token[1:-1]
            active.append(token)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", token) or token in modes:
            raise ValueError("Invalid charging mode list")
        modes.append(token)
    if len(active) != 1:
        raise ValueError("Expected one active mode")
    return tuple(modes), active[0]


@dataclass(frozen=True)
class Controller:
    batteries: tuple[str, ...]
    target: Path
    modes: tuple[str, ...]
    active: str
    ideapad: bool
    legacy: str = ""
    error: str = ""
    inode: int | None = None

    @property
    def choices(self):
        allowed = LEGACY if self.target.name == "conservation_mode" else MODES
        if self.error or self.active not in allowed:
            return ()
        return tuple(m for m in self.modes if m in allowed)

    @property
    def identifier(self):
        # Bind a request to the topology, capabilities and observed state.
        return hashlib.sha256(repr(self).encode()).hexdigest()

    def label(self, mode):
        if mode in LEGACY:
            return "Conservation " + mode.lower()
        if self.ideapad and mode == "Long_Life":
            return "Conservation"
        return mode.replace("_", " ")


def read(path):
    return path.read_text(encoding="ascii").strip()


def supplies(root):
    devices = root / "devices"
    result = {}
    for link in (root / "class/power_supply").glob("*"):
        try:
            p = link.resolve(strict=True)
            if (
                p.is_relative_to(devices)
                and p.name == link.name
                and read(p / "type") == "Battery"
                and (not (p / "present").exists() or read(p / "present") == "1")
            ):
                result[link.name] = p
        except (OSError, RuntimeError, ValueError):
            continue
    return result


def match_native(native, root=SYS):
    for name, path in supplies(root).items():
        if native in (name, str(path), str(root / "class/power_supply" / name)):
            return name
    return None


def discover(root=SYS) -> dict[str, Controller]:
    driver = root / "bus/platform/drivers/ideapad_acpi"
    nodes = set()
    for link in driver.glob("*"):
        if link.is_symlink() and link.name != "module":
            node = link.resolve()
            if node.is_relative_to(root / "devices") and node.is_dir():
                nodes.add(node)
    batteries = supplies(root)
    groups = {}
    for name, p in sorted(batteries.items()):
        ext = p / "extensions/ideapad_laptop"
        mapped = ext.resolve() if ext.is_symlink() else None
        if (
            mapped is None
            and len(batteries) == 1
            and len(nodes) == 1
            and not (p / "charge_types").exists()
        ):
            mapped = next(iter(nodes))
        groups.setdefault(mapped, []).append(name)
    result = {}
    for node, names in groups.items():
        modern = [batteries[n] for n in names if (batteries[n] / "charge_types").exists()]
        legacy = node / "conservation_mode" if node in nodes else None
        inode = None
        error = ""
        if node is not None and node not in nodes:
            error = "Unverified platform controller"
        elif node is None and (len(batteries) > 1 or len(nodes) > 1):
            error = "Ambiguous battery controller"
        elif node and None in groups:
            error = "Incomplete controller mapping"
        target = (modern[0] if modern else batteries[names[0]]) / "charge_types"
        active = "Unknown"
        modes = ()
        cross = ""
        try:
            if legacy and legacy.exists():
                cross = {"0": "Disabled", "1": "Enabled"}.get(read(legacy), "Unknown")
            if modern:
                if len(modern) != len(names):
                    error = "Incomplete shared charging interfaces"
                modes, active = parse_modes(read(target))
                for battery in modern:
                    if parse_modes(read(battery / "charge_types")) != (modes, active):
                        error = "Conflicting shared modes"
                    single = battery / "charge_type"
                    if single.exists():
                        if normalize(read(single)) != active:
                            error = "Charging interfaces disagree"
                        if battery == modern[0]:
                            target = single
                if cross and (
                    cross == "Unknown" or (cross == "Enabled") != (active == "Long_Life")
                ):
                    error = "Conservation state disagrees"
                if active not in MODES:
                    error = "Unrecognized active mode"
            elif any((batteries[n] / "charge_type").exists() for n in names):
                target = batteries[names[0]] / "charge_type"
                active = normalize(read(target))
                error = "No supported mode list"
            elif cross and cross != "Unknown":
                target = legacy
                modes, active = LEGACY, cross
            else:
                error = error or "No supported charging interface"
            if target.is_symlink() or not target.resolve().is_relative_to(root / "devices"):
                error = "Invalid charging interface"
            elif not error:
                inode = target.stat().st_ino
                if not target.stat().st_mode & 0o200:
                    error = "Read-only charging interface"
        except (ValueError, OSError, RuntimeError) as exc:
            error = f"Cannot read charging interface ({type(exc).__name__})"
        controller = Controller(
            tuple(sorted(names)), target, modes, active, node in nodes, cross, error, inode
        )
        for name in names:
            result[name] = controller
    return result


def thresholds(native, root=SYS):
    """Numeric thresholds are independent read-only observations."""
    name = match_native(native, root)
    if not name:
        return {}
    result = {}
    for side in ("start", "end"):
        path = root / "class/power_supply" / name / f"charge_control_{side}_threshold"
        try:
            n = int(read(path))
        except (OSError, ValueError):
            continue
        if 0 <= n <= 100:
            result[f"Charge {side} threshold"] = f"{n}%"
    return result
