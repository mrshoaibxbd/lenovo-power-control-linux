# Contributing

Use a feature branch. Keep changes focused and include regression tests, documentation and changelog entries. Contribute only material you can distribute under the [MIT License](LICENSE). Identify any third-party material and preserve its notices.

## Debian-family setup

```sh
sudo apt install build-essential debhelper dh-python meson ninja-build python3-venv python3-pytest-cov python3-gi-cairo gir1.2-adw-1 gir1.2-gtk-4.0 libglib2.0-bin desktop-file-utils appstream lintian xvfb xauth dbus-x11 fonts-dejavu-core adwaita-icon-theme upower pkexec polkitd
python3 -m venv build/quality
build/quality/bin/pip install ruff==0.17.8
build/quality/bin/ruff check src tests
build/quality/bin/ruff format --check src tests
tests/run --cov=lenovo_power_control --cov-branch
GSETTINGS_SCHEMA_DIR="$PWD/build" PYTHONPATH=src python3 -m lenovo_power_control
```

Use the system Python for the application and tests. The virtual environment is only for Ruff. The test runner compiles schemas in build/. Source runs can detect an installed helper. Never apply changes as part of development tests.

For new hardware, submit a redacted interface description, safe fixture and failure cases. Include kernel version, read-only supported list and driver relationship. Avoid raw machine dumps and serial numbers. See [security reporting](SECURITY.md).
