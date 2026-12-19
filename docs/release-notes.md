# Lenovo Power Control v2.0.2

A maintenance release focused on predictable window geometry and more
stable auxiliary dialogs.

## Changes in v2.0.2

- Set the main application window's default size to 640 x 768.
- Disable resizing of the main application window.
- Reject application-window maximize requests.
- Give Preferences a compact 420 x 250 default size.
- Prevent Preferences and About dialogs from being resized or maximized.
- Keep auxiliary dialogs transient and modal relative to the main window.
- Add regression tests for dialog geometry protection.

## Compatibility and scope

This release does not change battery telemetry, charging-mode discovery,
PolicyKit authorization, privileged helper behavior, or hardware-control
operations.

The existing appearance preferences continue to support System, Light
and Dark modes through libadwaita.

Under Wayland, the desktop compositor controls exact window placement.

## Verification

The pre-release test run reported:

- 116 tests passed.
- 92.05% total branch coverage (85% required).
- Python source compilation passed.
- Git whitespace validation passed.

The test run reported deprecation warnings from existing PyGObject,
GLib, GTK and libadwaita APIs. These were warnings, not test failures.

A fresh release validation is required before publication.

## Debian installation

Download the Debian package and SHA256SUMS from the v2.0.2 GitHub release.

Verify downloaded files with:

    sha256sum -c SHA256SUMS

Install or upgrade with:

    sudo apt install ./lenovo-power-control_2.0.2-1_all.deb

Launch as a regular desktop user:

    lenovo-power-control

## AppImage availability

A v2.0.2 AppImage is not provided in this release because the
AppImage build tool and runtime were unavailable during release
preparation.

The previously published v2.0.1 AppImage remains available only
from the v2.0.1 release.

## Packaging status

The Debian package is the primary native distribution format.
Arch and RPM packaging recipes remain experimental and are not claimed
as tested native packages.

## License

Copyright (c) 2026 Md Shoaib Mahmud.

Original project-owned code and artwork are distributed under the MIT License.
Third-party components retain their own licenses and notices.
