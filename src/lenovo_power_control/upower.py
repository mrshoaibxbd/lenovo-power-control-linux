"""Coalesce UPower signals into one asynchronous, consistent snapshot."""

import math
from dataclasses import dataclass

from gi.repository import Gio, GLib

BUS = "org.freedesktop.UPower"
ROOT = "/org/freedesktop/UPower"
DEVICE = BUS + ".Device"
PROPS = "org.freedesktop.DBus.Properties"
STATES = {
    1: "Charging",
    2: "Discharging",
    3: "Empty",
    4: "Fully charged",
    5: "Pending charge",
    6: "Pending discharge",
}
TECH = {
    1: "Lithium-ion",
    2: "Lithium-polymer",
    3: "Lithium iron phosphate",
    4: "Lead acid",
    5: "Nickel cadmium",
    6: "Nickel metal hydride",
}


@dataclass(frozen=True)
class Battery:
    path: str
    native: str
    vendor: str
    model: str
    technology: str
    state: str
    percent: float | None
    energy: float | None
    full: float | None
    design: float | None
    voltage: float | None
    rate: float | None
    cycles: int | None
    empty: int | None
    charged: int | None
    present: bool = True


def parse(path, p):
    if (
        path.endswith("/DisplayDevice")
        or p.get("Type") != 2
        or not p.get("PowerSupply")
        or not p.get("IsPresent")
    ):
        return None

    def number(key, positive=False):
        n = p.get(key)
        if isinstance(n, (int, float)) and math.isfinite(n) and n >= 0 and (n or not positive):
            return n

    percent = number("Percentage")
    return Battery(
        path,
        p.get("NativePath", ""),
        p.get("Vendor") or "Unknown",
        p.get("Model") or "Unknown",
        TECH.get(p.get("Technology"), "Unknown"),
        STATES.get(p.get("State"), "Unknown"),
        percent if percent is not None and percent <= 100 else None,
        number("Energy"),
        number("EnergyFull", True),
        number("EnergyFullDesign", True),
        number("Voltage", True),
        number("EnergyRate"),
        number("ChargeCycles"),
        number("TimeToEmpty", True),
        number("TimeToFull", True),
    )


def line_online(props, previous=None):
    """A single confirmed online line supply is sufficient."""
    reading = props.get("Online")
    if props.get("Type") == 1 and isinstance(reading, bool):
        return previous or reading
    return previous


class Monitor:
    def __init__(self, callback, bus=Gio.BusType.SYSTEM):
        self.callback = callback
        self.conn = None
        self.subs = []
        self.generation = 0
        self.pending = False
        self.busy = False
        self.watch = Gio.bus_watch_name(
            bus, BUS, Gio.BusNameWatcherFlags.AUTO_START, self.connected, self.lost
        )
        self.timer = GLib.timeout_add_seconds(30, self.refresh)

    def clear(self):
        self.generation += 1
        for sub in self.subs:
            self.conn.signal_unsubscribe(sub)
        self.subs.clear()
        self.conn = None
        self.busy = False

    def close(self):
        self.clear()
        Gio.bus_unwatch_name(self.watch)
        GLib.source_remove(self.timer)

    def lost(self, *args):
        self.clear()
        self.callback(None, None)

    def connected(self, conn, name, owner):
        self.clear()
        self.conn = conn
        for interface in (BUS, PROPS):
            self.subs.append(
                conn.signal_subscribe(
                    BUS,
                    interface,
                    None,
                    None,
                    None,
                    Gio.DBusSignalFlags.NONE,
                    lambda *_: self.refresh(),
                )
            )
        self.refresh()

    def refresh(self):
        if not self.conn:
            self.callback(None, None)
            return True
        if self.busy:
            self.pending = True
            return True
        self.busy = True
        self.pending = False
        generation = self.generation
        batteries = []
        online = None

        def finish(ok):
            self.busy = False
            self.callback(batteries if ok else None, online if ok else None)
            if self.pending:
                self.refresh()

        def call(path, interface, method, args, next_step):
            def done(conn, result):
                if generation != self.generation:
                    return
                try:
                    data = conn.call_finish(result).unpack()[0]
                except GLib.Error:
                    finish(False)
                    return
                next_step(data)

            self.conn.call(
                BUS, path, interface, method, args, None, Gio.DBusCallFlags.NONE, 5000, None, done
            )

        def enumerated(paths):
            todo = (p for p in paths if not p.endswith("/DisplayDevice"))

            def advance():
                path = next(todo, None)
                if not path:
                    finish(True)
                    return

                def receive(props):
                    nonlocal online
                    if props.get("Type") == 1:
                        online = line_online(props, online)
                    elif battery := parse(path, props):
                        batteries.append(battery)
                    advance()

                call(
                    path,
                    PROPS,
                    "GetAll",
                    GLib.Variant("(s)", (DEVICE,)),
                    receive,
                )

            advance()

        call(ROOT, BUS, "EnumerateDevices", None, enumerated)
        return True
