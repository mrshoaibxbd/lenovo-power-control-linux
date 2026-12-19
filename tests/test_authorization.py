import time

import pytest
from gi.repository import GLib

from lenovo_power_control import authorization as auth
from lenovo_power_control.hardware import Controller


@pytest.mark.parametrize("mode", ["missing", "timeout", "success", "no-agent"])
def test_subprocess(tmp_path, monkeypatch, mode):
    exe = tmp_path / "fake"
    if mode != "missing":
        exe.write_text(
            "#!/usr/bin/python3\n"
            + {
                "timeout": "import time;time.sleep(5)",
                "success": """import json,sys
assert sys.argv[1:4]==["--disable-internal-agent","/mock","set-mode"]
for step in ["Applying","Verifying"]:
    print(json.dumps({"phase":step}))
print(json.dumps({"status":"verified","observed":"Fast"}))
""",
                "no-agent": "raise SystemExit(127)",
            }[mode]
        )
        exe.chmod(0o700)
    monkeypatch.setattr(auth, "PKEXEC", str(exe))
    monkeypatch.setattr(auth, "HELPER", "/mock")
    assert not auth.available()
    a = auth.Authorization()
    if mode == "timeout":
        a.timeout_ms = 100
    c = Controller(("BAT1",), tmp_path, ("Standard", "Fast"), "Standard", False)
    phases = []

    def record(phase, message):
        phases.append(phase.name)

    for choice in ("Standard", "Invalid", "Fast", "Fast"):
        a.start(c, choice, record)
    end = time.monotonic() + 3
    while a.busy:
        assert time.monotonic() < end
        GLib.MainContext.default().iteration(False)
        time.sleep(0.002)
    assert phases.count("AUTH") == 1
    if mode == "success":
        assert phases == ["AUTH", "APPLY", "VERIFY", "SUCCESS"]
    elif mode == "timeout":
        assert "UNKNOWN" in phases
    else:
        assert phases[-1] == "FAILED"
