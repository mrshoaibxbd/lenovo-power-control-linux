import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from lenovo_power_control import application as ui
from lenovo_power_control.power import resolve_power, sysfs_online
from lenovo_power_control.upower import Monitor, line_online, parse


def supply(root, name, kind, raw):
    path = root / name
    path.mkdir()
    (path / "type").write_text(kind)
    if raw is not None:
        (path / "online").write_text(raw)
    return path


@pytest.mark.parametrize(
    "kind,raw,expected",
    [
        ("Mains", "1", True),
        ("Mains", "0", False),
        ("USB", "1", True),
        ("USB", "0", False),
        ("USB_PD", "1", True),
        ("USB_C", "1", True),
        ("Battery", "1", None),
        ("Mains", None, None),
        ("Mains", "yes", None),
        ("USB", "-1", None),
        ("Unknown", "1", None),
    ],
)
def test_supply(tmp_path, kind, raw, expected):
    supply(tmp_path, "BAT0" if kind == "Battery" else "ADP0", kind, raw)
    assert sysfs_online(tmp_path) is expected


def test_sources(tmp_path):
    usb = supply(tmp_path, "ucsi-source-psy-USBC000:001", "USB", "0")
    (usb / "usb_type").write_text("[C] PD PD_PPS")
    assert sysfs_online(tmp_path) is False
    supply(tmp_path, "barrel", "Mains", "1")
    assert sysfs_online(tmp_path) is True
    (tmp_path / "barrel/scope").write_text("Device")
    assert sysfs_online(tmp_path) is False
    assert sysfs_online(tmp_path / "absent") is None


@pytest.mark.parametrize(
    "line,kernel,expected",
    [
        (None, None, None),
        (True, None, True),
        (False, None, False),
        (None, True, True),
        (None, False, False),
        (True, False, None),
        (False, True, None),
        (True, True, True),
        (False, False, False),
    ],
)
def test_resolve(line, kernel, expected):
    result, source = resolve_power(line, kernel)
    assert result is expected
    if line is not None and kernel is not None and line != kernel:
        assert "disagree" in source


def test_reconcile_disconnected():
    monitor = SimpleNamespace(conn=None, callback=Mock())
    assert Monitor.refresh(monitor)
    monitor.callback.assert_called_once_with(None, None)


def test_reject_fullscreen():
    w = SimpleNamespace(is_fullscreen=lambda: True, leaving_fullscreen=False)
    w.unfullscreen = Mock(side_effect=lambda: ui.reject_fullscreen(w, None))
    ui.reject_fullscreen(w, None)
    ui.reject_fullscreen(w, None)
    w.unfullscreen.assert_called_once()
    w.is_fullscreen = lambda: False
    ui.reject_fullscreen(w, None)
    assert not w.leaving_fullscreen
    assert ui.block_fullscreen_key(None, ui.Gdk.KEY_F11, 0, 0)
    assert not ui.block_fullscreen_key(None, ui.Gdk.KEY_F10, 0, 0)


def test_about(monkeypatch):
    opener = Mock()
    monkeypatch.setattr(ui.Gtk, "show_uri", opener)
    dialog = Mock()
    constructor = Mock(return_value=dialog)
    monkeypatch.setattr(ui.Adw, "AboutWindow", constructor)
    ui.Window.about(None)
    assert constructor.call_args.kwargs["website"] == "https://shoaib.bd"
    assert constructor.call_args.kwargs["developer_name"] == "Md Shoaib Mahmud"
    dialog.set_resizable.assert_called_once_with(False)
    dialog.connect.assert_called_once_with("notify::maximized", ui.reject_maximize)
    repo = "https://github.com/mrshoaibxbd/lenovo-power-control-linux"
    dialog.add_link.assert_any_call("View Releases", repo + "/releases")
    dialog.add_link.assert_any_call("Project repository", repo)
    opener.assert_not_called()
    ui.Window.releases(None)
    opener.assert_called_once_with(None, repo + "/releases", ui.Gdk.CURRENT_TIME)
    metadata = ET.parse(next(Path("data").glob("*.metainfo.xml")))
    assert metadata.findtext("url[@type='homepage']") == "https://shoaib.bd"
    assert metadata.findtext("url[@type='vcs-browser']") == repo


def test_dialog_geometry_protection():
    dialog = Mock()
    ui.protect_dialog_geometry(dialog)
    dialog.set_resizable.assert_called_once_with(False)
    dialog.connect.assert_called_once_with("notify::maximized", ui.reject_maximize)


display = pytest.mark.skipif(ui.Gdk.Display.get_default() is None, reason="Use tests/run")


@display
@pytest.mark.parametrize(
    "text",
    [
        "28",
        "103.6%",
        "48.69 Wh",
        "12.786 V",
        "0.00 W",
        "Lithium-polymer",
        "L23D3PF0",
        "BAT0",
        "7.2.15-76070215-generic",
        "x" * 120,
    ],
)
def test_values(text):
    widget = ui.value_label(text)
    assert not widget.get_wrap() and widget.get_single_line_mode()
    assert widget.get_xalign() == 1
    assert widget.get_ellipsize() == ui.Pango.EllipsizeMode.END
    assert widget.get_has_tooltip() and widget.get_text() == text
    widget.allocate(90, 32, -1, None)
    assert widget.get_layout().get_line_count() == 1
    if len(text) > 100:
        assert widget.get_layout().is_ellipsized()
        tooltip = Mock()
        assert ui.value_tooltip(widget, 0, 0, False, tooltip)
        tooltip.set_text.assert_called_once_with(text)
    elif text == "28":
        assert not ui.value_tooltip(widget, 0, 0, False, Mock())


@display
def test_power_window():
    app = ui.Adw.Application(application_id="org.example.AdapterTest")
    app.register(None)
    kernel = True
    monitor = Mock()
    window = ui.Window(app, monitor, dict, match=lambda _: None, read_power=lambda: kernel)
    window.present()
    assert window.get_decorated() and not window.get_resizable() and not window.is_fullscreen()
    assert window.get_default_size() == (640, 768)
    assert not window.lookup_action("fullscreen")
    device = parse("/test", {"Type": 2, "IsPresent": True, "PowerSupply": True})

    def indicator():
        return window.pages["Overview"].get_first_child().get_first_child().get_first_child()

    window.update([device], True)
    bolt = indicator()
    assert bolt.get_accessible_role() == ui.Gtk.AccessibleRole.IMG
    assert bolt.get_tooltip_text() == "External power connected"
    for theme in [1, 2, 0]:
        window.theme(theme)
        assert indicator().get_visible()
    window.update([device], False)
    assert window.online is None and "disagree" in window.rows["Power detection"]
    assert isinstance(indicator(), ui.Gtk.Label)
    kernel = False
    window.update([device], False)
    assert window.online is False and isinstance(indicator(), ui.Gtk.Label)
    kernel = True
    window.update(None, None)
    assert window.online is True and window.power_source == "sysfs"
    assert indicator().get_tooltip_text() == ui.CONNECTED
    window.close()


@pytest.mark.parametrize("bad", [None, 0, 1, "yes", "0"])
def test_line_online(bad):
    assert line_online({"Type": 1, "Online": bad}) is None
    assert line_online({"Type": 1}) is None
    assert line_online({"Type": 2, "Online": True}) is None
    assert line_online({"Type": 1, "Online": False}, True) is True
    assert line_online({"Type": 1, "Online": True}, False) is True
