import json
from dataclasses import replace

import pytest

from lenovo_power_control import authorization as auth
from lenovo_power_control import hardware as hw
from lenovo_power_control.health import capacity
from lenovo_power_control.privileged import transaction, write_once
from lenovo_power_control.upower import parse


def test_capacity():
    h = capacity(48.69, 47)
    assert h.ratio == pytest.approx(103.59574, abs=0.001)
    assert h.indicator == 100 and h.loss == 0
    assert capacity(40, 50).indicator == 80
    assert capacity(40, 50).loss == 20


@pytest.mark.parametrize(
    "full,design", [(0, 47), (None, 47), (1, None), (-1, 47), (47, 0), (47, -1), (1e308, 1e-300)]
)
def test_missing(full, design):
    assert capacity(full, design) is None


@pytest.mark.parametrize(
    "state,text", [(1, "Charging"), (2, "Discharging"), (4, "Fully charged"), (0, "Unknown")]
)
@pytest.mark.parametrize("cycles,expected", [(-1, None), (None, None), (0, 0), (28, 28)])
def test_battery(state, text, cycles, expected):
    props = {
        "Type": 2,
        "IsPresent": True,
        "PowerSupply": True,
        "ChargeCycles": cycles,
        "State": state,
        "TimeToEmpty": 0,
        "TimeToFull": -1,
        "Percentage": 101,
    }
    b = parse("/battery", props)
    assert b.cycles == expected and b.state == text
    assert b.empty is b.charged is b.percent is b.energy is None
    assert parse("/DisplayDevice", props) is None
    assert parse("/mouse", {**props, "PowerSupply": False}) is None
    assert parse("/removed", {**props, "IsPresent": False}) is None


@pytest.mark.parametrize(
    "text,active",
    [
        ("Fast Standard [Long_Life]", "Long_Life"),
        (" Fast  [Standard] Long Life\n", "Standard"),
        ("[Fast] Standard Long_Life", "Fast"),
        ("Standard [Long Life]", "Long_Life"),
        ("Future [Standard]", "Standard"),
    ],
)
def test_parse(text, active):
    modes, current = hw.parse_modes(text)
    assert current == active and active in modes


@pytest.mark.parametrize(
    "text",
    [
        "",
        "  ",
        "[Fast] [Standard]",
        "Standard",
        "Fast [Fast]",
        "[Fast",
        "Fast]",
        "[]",
        "[[Standard]]",
        "Fast [Long Life] Long_Life",
    ],
)
def test_invalid(text):
    with pytest.raises(ValueError):
        hw.parse_modes(text)


@pytest.fixture
def tree(tmp_path):
    def build(name="BAT0", modern=True, node=None, extension=True):
        p = tmp_path / "devices" / name
        p.mkdir(parents=True)
        (p / "type").write_text("Battery")
        (p / "present").write_text("1")
        link = tmp_path / "class/power_supply" / name
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(p)
        if modern:
            (p / "charge_types").write_text("Fast Standard [Long_Life]")
        if node:
            device = tmp_path / "devices" / node
            device.mkdir(exist_ok=True)
            (device / "conservation_mode").write_text("1")
            driver = tmp_path / "bus/platform/drivers/ideapad_acpi" / node
            driver.parent.mkdir(parents=True, exist_ok=True)
            if not driver.exists():
                driver.symlink_to(device)
            if extension:
                (p / "extensions").mkdir()
                (p / "extensions/ideapad_laptop").symlink_to(device)
        return p

    return build


def test_modern(tree, tmp_path):
    assert not hw.discover(tmp_path)
    p = tree("BAT1")
    assert hw.match_native("BAT1", tmp_path) == hw.match_native(str(p), tmp_path) == "BAT1"
    assert hw.match_native("../BAT1", tmp_path) is None

    def current():
        return hw.discover(tmp_path)["BAT1"]

    assert current().choices == ("Fast", "Standard", "Long_Life")
    assert current().label("Long_Life") == "Long Life"
    (p / "charge_type").write_text("Long Life")
    assert current().target == p / "charge_type"
    (p / "charge_type").write_text("Standard")
    assert not current().choices
    (p / "charge_type").unlink()
    (p / "charge_types").write_text("Future [Standard] Fast")
    assert current().choices == ("Standard", "Fast")
    (p / "charge_types").write_text("[Future] Standard")
    assert not current().choices
    (p / "charge_types").write_text("bad")
    assert not current().choices
    (p / "present").write_text("0")
    assert not hw.discover(tmp_path)


def test_legacy(tree, tmp_path):
    tree(modern=False, node="ACPI42", extension=False)

    def scan():
        return hw.discover(tmp_path)

    c = scan()["BAT0"]
    assert c.active == "Enabled" and c.choices == hw.LEGACY
    assert c.label("Disabled") == "Conservation disabled"
    result = transaction(["set-mode", c.identifier, "Disabled"], scan, write_once)
    assert result == {"status": "verified", "observed": "Disabled"}
    assert c.target.read_text() == "0\n"


def test_shared(tree, tmp_path):
    tree(node="ABC")
    p = tree("BAT1", node="ABC")
    controllers = hw.discover(tmp_path)
    c = controllers["BAT0"]
    assert c is controllers["BAT1"] and c.legacy == "Enabled" and c.choices
    assert c.label(c.active) == "Conservation"
    (p / "charge_types").write_text("[Standard] Long_Life")
    assert not hw.discover(tmp_path)["BAT1"].choices
    (p / "charge_types").unlink()
    assert not hw.discover(tmp_path)["BAT0"].choices
    (p / "extensions/ideapad_laptop").unlink()
    assert all(not c.choices for c in hw.discover(tmp_path).values())


def test_ambiguous(tree, tmp_path):
    tree()
    tree("BAT1")
    assert not hw.discover(tmp_path)["BAT0"].choices


def test_read_only(tree, tmp_path):
    p = tree(modern=False)
    assert not hw.discover(tmp_path)["BAT0"].choices
    (p / "charge_type").write_text("Fast")
    assert not hw.discover(tmp_path)["BAT0"].choices
    (p / "charge_types").symlink_to(p / "type")
    assert not hw.discover(tmp_path)["BAT0"].choices


@pytest.mark.parametrize("case", ["invalid", "missing", "disagree", "permission", "redirect"])
def test_untrusted(tree, tmp_path, case, monkeypatch):
    p = tree(node="LEN")
    if case == "invalid":
        (tmp_path / "devices/LEN/conservation_mode").write_text("3")
    elif case == "missing":
        (tmp_path / "bus/platform/drivers/ideapad_acpi/LEN").unlink()
    elif case == "disagree":
        (tmp_path / "devices/LEN/conservation_mode").write_text("0")
    elif case == "redirect":
        (p / "charge_types").rename(p / "other")
        (p / "charge_types").symlink_to(p / "other")
    else:
        read = hw.read

        def deny(path):
            if path.name == "charge_types":
                raise PermissionError
            return read(path)

        monkeypatch.setattr(hw, "read", deny)
    assert not hw.discover(tmp_path)["BAT0"].choices


@pytest.mark.parametrize(
    "case,expected",
    [
        ("success", "verified"),
        ("partial", "rejected"),
        ("delayed", "verified"),
        ("removed", "disconnected"),
        ("mismatch", "mismatch"),
    ],
)
def test_verification(tree, tmp_path, case, expected, monkeypatch):
    tree(node="LEN")
    c = hw.discover(tmp_path)["BAT0"]
    writes = []
    readings = []

    def scan():
        readings.append(1)
        if writes and case == "removed":
            return {}
        if writes and (case in ("success", "partial") or case == "delayed" and len(readings) > 3):
            return {"BAT0": replace(c, active="Standard")}
        return {"BAT0": c}

    def write(path, value, inode):
        assert inode == c.inode
        writes.append((path, value))
        if case == "partial":
            raise OSError

    monkeypatch.setattr("time.sleep", lambda _: None)
    assert transaction(["set-mode", c.identifier, "Standard"], scan, write)["status"] == expected
    assert writes == [(c.target, "Standard")] and len(readings) >= 2


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["write", "a" * 64, "Fast"],
        ["set-mode", "../../", "Standard"],
        ["set-mode", "b" * 64, "Custom"],
        ["set-mode", "a" * 64, "Fast"],
    ],
)
def test_invalid_request(args):
    assert transaction(args, dict, pytest.fail)["status"] in ("invalid", "stale")


@pytest.mark.parametrize(
    "code,payload,phase",
    [
        (126, "", "CANCEL"),
        (127, "", "FAILED"),
        (-9, "", "UNKNOWN"),
        (1, "null", "UNKNOWN"),
        (0, '{"status":"verified","observed":"Fast"}', "SUCCESS"),
        (0, '{"status":"verified","observed":"Standard"}', "FAILED"),
        (1, json.dumps({"status": "busy"}), "FAILED"),
    ],
)
def test_interpret(code, payload, phase):
    assert auth.interpret(code, payload, "Fast")[0].name == phase


def test_target_replacement(tree, tmp_path):
    p = tree()
    before = hw.discover(tmp_path)["BAT0"]
    (p / "charge_types").rename(p / "original")
    (p / "charge_types").write_text("Fast Standard [Long_Life]")
    after = hw.discover(tmp_path)["BAT0"]
    assert after.identifier != before.identifier
    with pytest.raises(OSError, match="replaced"):
        write_once(after.target, "Standard", before.inode)
    assert after.target.read_text() == "Fast Standard [Long_Life]"
    after.target.chmod(0o444)
    assert not hw.discover(tmp_path)["BAT0"].choices


def test_thresholds(tree, tmp_path):
    p = tree()
    assert not hw.thresholds("Unmapped", tmp_path)
    assert not hw.thresholds("BAT0", tmp_path)
    (p / "charge_control_end_threshold").write_text("85")
    (p / "charge_control_start_threshold").write_text("105")
    assert hw.thresholds("BAT0", tmp_path) == {"Charge end threshold": "85%"}
