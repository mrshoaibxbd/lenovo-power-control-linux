# Testing

Run `tests/run --cov=lenovo_power_control --cov-branch` with the distribution toolchain in CONTRIBUTING.md. The runner compiles local schemas, uses memory settings, loads the icon, and starts Xvfb and a private D-Bus session. Run the complete wrapper to avoid skipping desktop and bus tests.

The simulated service exercises enumeration, property notifications, hotplug, disappearance and restart. The GTK test injects a fake monitor, controllers and authorization client. The subprocess tests use temporary executables. Hardware writes use temporary fixture files and mock functions. Never invoke the production helper on a real controller in a test.

Coverage goals are 100% for health and mode parsing, 95% for capability selection and authorization handling, and 85% for non-UI code. CI enforces 85% combined branch and statement coverage across the package. Inspect individual modules in the coverage report.

With ImageMagick installed, `LPC_SCREENSHOTS=1 tests/run tests/test_ui.py` records sample screens under build/. Review light and dark themes, narrow widths, large text and keyboard focus. Use a virtual display only.

## Validation scope

- Pop!_OS 26.04 x86-64 on an IdeaPad Slim 3 14IRH8 — read-only live UPower and hardware discovery, Xvfb interface tests, Debian build and AppImage extract-mode launch.
- Debian 12 disposable chroot — APT installation, unprivileged GTK launch, upgrades from 1.4.2 and the 2.0.0 draft and purge. No host sysfs mount.
- GitHub Actions containers — Debian 12 and 13 and Ubuntu 24.04 and 26.04 build, test, install, launch and purge. See the run on the exact commit before promoting an artifact.
- Pop!_OS 24.04, physical charging transitions, interactive authorization, additional laptops, native RPM and Arch packages, FUSE launch, and full assistive-technology sessions remain unverified.

The chroot smoke test uses the installed modules and schema. Run debian/tests/smoke-test as a regular user after installation in a disposable system.

Adapter tests use fake mains, USB and battery supplies and typed D-Bus property changes. Window tests check F11, guarded fullscreen notifications, sizing, truncation and the lightning indicator. Xvfb does not reproduce compositor-wide shortcuts.
