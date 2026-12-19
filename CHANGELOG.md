# Changelog

## 2.0.1 — 2026-12-19

- Adopt the MIT License for original project code and artwork.

- Keep measurements, identifiers and diagnostic values on one line. Truncated values retain their original text for tooltips and accessibility.
- Show a lightning bolt for confirmed external power and report source disagreements in Diagnostics.
- Keep normal resizing and maximizing while rejecting fullscreen requests.
- Link to the developer website, source repository and GitHub Releases from About.
- Separate review artifacts by version to preserve earlier drafts.

## 2.0.0 — unpublished draft

### Added

- Battery selection, power estimates, charge cycles, measured capacity ratio and estimated loss.
- Verified charging policies for supported power-supply devices and a legacy Lenovo fallback.
- Diagnostics with preview, native appearance preferences and an original SVG icon.
- Debian source packaging, automated package checks and optional distribution recipes.

### Changed

- Replaced GTK3 and the always-on-top window with GTK4, libadwaita and adaptive navigation.
- Replaced polling subprocesses with asynchronous UPower D-Bus snapshots and notifications.
- Preserved the v1.4.2 Debian package name and executable.

### Fixed

- Removed fixed battery, PCI and ACPI identifiers and working-directory resource assumptions.
- Distinguished stale, unavailable and zero readings. Stopped treating all helper failures as cancelled authentication.

### Security

- Replaced the privileged shell with a dedicated PolicyKit helper, explicit Apply, serialized writes and readback.
- Kept monitoring, upgrades and removal independent of hardware changes.

## 1.4.2 — 2026-04-25

Moved from Tkinter to GTK3 and added UPower telemetry and a hardware switch.

## 1.0.0 — 2026-02-23

Initial Conservation Mode utility and Debian package under the historical power-control name.
