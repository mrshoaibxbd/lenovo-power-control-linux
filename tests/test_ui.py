import os
import subprocess
import time
from dataclasses import replace
from pathlib import Path

import pytest

from lenovo_power_control import application as ui
from lenovo_power_control.hardware import Controller
from lenovo_power_control.upower import parse


class Fake:
    busy = False
    requests = 0

    def __init__(self, *_):
        pass

    def refresh(self):
        pass

    def close(self):
        pass

    def start(self, c, mode, callback):
        self.requests += 1
        self.busy = True
        callback(ui.Phase.AUTH, "")
        if self.result == ui.Phase.SUCCESS:
            self.controllers["BAT1"] = replace(c, active=mode, legacy="Disabled")
        self.busy = False
        callback(self.result, "Simulated result")


def settle():
    end = time.monotonic() + 0.32
    while time.monotonic() < end:
        ui.GLib.MainContext.default().iteration(False)
        time.sleep(0.001)


def capture(name):
    if os.getenv("LPC_SCREENSHOTS"):
        settle()
        subprocess.run(
            ["import", "-window", "root", "-trim", "+repage", f"build/{name}.png"], check=True
        )


@pytest.mark.skipif(ui.Gdk.Display.get_default() is None, reason="Run with xvfb-run")
def test_dashboard(monkeypatch):
    monkeypatch.setattr(ui, "available", lambda: True)
    monkeypatch.setattr(ui, "thresholds", lambda _: {})
    app = ui.Adw.Application(application_id="org.example.PowerTest")
    app.register(None)
    auth = Fake()
    ctrls = {
        "BAT1": Controller(
            ("BAT1",),
            Path("/mock/charge_types"),
            ("Fast", "Standard", "Long_Life"),
            "Long_Life",
            True,
            "Enabled",
        )
    }
    auth.controllers = ctrls
    window = ui.Window(app, Fake, lambda: ctrls, auth, lambda _: "BAT1", read_power=lambda: None)
    window.present()
    window.update([], False)
    assert not window.devices
    b = parse(
        "/battery_BAT1",
        {
            "Type": 2,
            "PowerSupply": True,
            "IsPresent": True,
            "NativePath": "BAT1",
            "Vendor": "Sunwoda",
            "Model": "L23D3PF0",
            "State": 2,
            "Technology": 2,
            "Percentage": 76,
            "Energy": 37.01,
            "EnergyFull": 48.69,
            "EnergyFullDesign": 47,
            "ChargeCycles": 28,
            "Voltage": 12.31,
            "EnergyRate": 9.8,
            "TimeToEmpty": 13500,
        },
    )
    window.update([b], False)
    window.theme(1)
    for name in window.pages:
        window.stack.set_visible_child_name(name)
        assert window.stack.get_visible_child_name() == name
        capture(name)
    window.stack.set_visible_child_name("Overview")
    window.update([replace(b, state="Fully charged", percent=100, energy=b.full, rate=0)], True)
    capture("connected")
    window.update([b], False)
    window.preview()
    settle()
    preview = next(
        w
        for w in ui.Gtk.Window.list_toplevels()
        if w.get_transient_for() == window and w.get_visible()
    )
    preview.response("copy")
    preview.close()
    copied = []
    window.get_clipboard().read_text_async(
        None, lambda clip, res: copied.append(clip.read_text_finish(res))
    )
    settle()
    assert copied and "Battery 1" in copied[0] and "Sunwoda" not in copied[0]
    for name in ("preferences", "about"):
        getattr(window, name)()
        settle()
        capture(name)
        next(
            w
            for w in ui.Gtk.Window.list_toplevels()
            if w.get_transient_for() == window and w.get_visible()
        ).close()
    window.stack.set_visible_child_name("Overview")
    window.theme(2)
    assert ui.Adw.StyleManager.get_default().get_dark()
    capture("dark")
    window.set_default_size(380, 700)
    settle()
    capture("narrow")
    window.stack.set_visible_child_name("Health")
    settle()
    assert window.get_width() <= 400
    capture("narrow-health")
    window.stack.set_visible_child_name("Overview")
    window.get_settings().set_property("gtk-font-name", "Sans 16")
    capture("large")
    window.stack.set_visible_child_name("Charging")
    window.child_focus(ui.Gtk.DirectionType.TAB_FORWARD)
    assert window.get_focus()
    assert not auth.requests
    for status in [ui.Phase.CANCEL, ui.Phase.FAILED, ui.Phase.SUCCESS]:
        auth.result = status
        assert not window.apply.get_sensitive()
        window.radios["Standard"].set_active(True)
        assert window.apply.get_sensitive()
        window.apply.emit("clicked")
        assert window.phase == status and not window.pending
    assert window.current.active == "Standard"
    window.update(None, None)
    assert window.devices and window.notice.get_visible()
    ctrls.clear()
    window.update([b], True)
    assert not window.current
    window.close()
