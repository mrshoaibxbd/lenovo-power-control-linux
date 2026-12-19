"""The test service is restricted to a private session bus."""

import os
import time

import pytest
from gi.repository import Gio, GLib

from lenovo_power_control.upower import BUS, PROPS, ROOT, Monitor


def wait(predicate):
    end = time.monotonic() + 4
    while not predicate():
        assert time.monotonic() < end
        GLib.MainContext.default().iteration(False)
        time.sleep(0.002)


@pytest.mark.skipif(not os.getenv("LPC_PRIVATE_BUS"), reason="Use tests/run")
def test_service_restart():
    conn = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    names = [ROOT + "/devices/battery_BAT1", ROOT + "/devices/battery_BAT0"]
    line = ROOT + "/devices/line_power_Dock"
    online = False
    paths = names[:1] + [line]
    events = []
    state = 1
    xml = f"""<node>
    <interface name="{BUS}"><method name="EnumerateDevices"><arg type="ao" direction="out"/></method></interface>
    <interface name="{PROPS}"><method name="GetAll"><arg type="s" direction="in"/><arg type="a{{sv}}" direction="out"/></method></interface>
    </node>"""

    def respond(_conn, _sender, path, _interface, method, _args, invocation):
        if method == "EnumerateDevices":
            invocation.return_value(
                GLib.Variant("(ao)", (paths + [ROOT + "/devices/DisplayDevice"],))
            )
            return
        if path == line:
            data = {"Type": GLib.Variant("u", 1), "Online": GLib.Variant("b", online)}
            invocation.return_value(GLib.Variant("(a{sv})", (data,)))
            return
        data = (
            {"OnBattery": GLib.Variant("b", True)}
            if path == ROOT
            else {
                "PowerSupply": GLib.Variant("b", True),
                "Type": GLib.Variant("u", 2),
                "State": GLib.Variant("u", state),
                "IsPresent": GLib.Variant("b", True),
                "ChargeCycles": GLib.Variant("i", -1),
                "NativePath": GLib.Variant("s", path[-4:]),
            }
        )
        invocation.return_value(GLib.Variant("(a{sv})", (data,)))

    info = Gio.DBusNodeInfo.new_for_xml(xml)
    ids = [
        conn.register_object(path, face, respond, None, None)
        for path in [ROOT, line, *names]
        for face in info.interfaces
    ]

    def start():
        return Gio.bus_own_name_on_connection(conn, BUS, Gio.BusNameOwnerFlags.NONE, None, None)

    owner = start()
    monitor = Monitor(lambda *snapshot: events.append(snapshot), Gio.BusType.SESSION)
    try:
        wait(lambda: events and events[-1][0])
        assert len(events[-1][0]) == 1 and events[-1][1] is False
        for online in (True, False):
            conn.emit_signal(
                None,
                line,
                PROPS,
                "PropertiesChanged",
                GLib.Variant(
                    "(sa{sv}as)", (BUS + ".Device", {"Online": GLib.Variant("b", online)}, [])
                ),
            )
            wait(lambda expected=online: events[-1][1] is expected)
        for state, expected in [(2, "Discharging"), (4, "Fully charged"), (0, "Unknown")]:
            conn.emit_signal(
                None,
                names[0],
                PROPS,
                "PropertiesChanged",
                GLib.Variant(
                    "(sa{sv}as)", (BUS + ".Device", {"State": GLib.Variant("u", state)}, [])
                ),
            )
            wait(lambda expected=expected: events[-1][0][0].state == expected)
        paths.append(names[1])
        conn.emit_signal(None, ROOT, BUS, "DeviceAdded", GLib.Variant("(o)", (names[1],)))
        wait(lambda: len(events[-1][0]) == 2)
        paths.pop(0)
        conn.emit_signal(None, ROOT, BUS, "DeviceRemoved", GLib.Variant("(o)", (names[0],)))
        wait(lambda: len(events[-1][0]) == 1)
        Gio.bus_unown_name(owner)
        wait(lambda: events[-1][0] is None)
        owner = start()
        wait(lambda: events[-1][0])
        assert events[-1][0][0].native == "BAT0"
    finally:
        monitor.close()
        Gio.bus_unown_name(owner)
        for ident in ids:
            conn.unregister_object(ident)
