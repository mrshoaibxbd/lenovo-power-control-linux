# Lenovo Power Control 2.0.1

**Draft for maintainer review.** Confirm the application's redistribution license, metadata terms and bundled runtime obligations before publication. No physical charging changes were tested.

## Changes since the 2.0.0 draft

- A small lightning bolt marks confirmed external power. UPower line-power notifications and a read-only sysfs fallback keep it current. Conflicting reports hide the bolt and appear in Diagnostics.
- Measurements and identifiers stay on one line. Truncated text is available in tooltips. Battery electrical readings remain distinct from adapter output.
- Windows remain decorated, resizable and maximizable. F11 and GTK fullscreen requests are handled in the application. Compositor shortcuts may override this behavior.
- About links to [Md Shoaib Mahmud](https://shoaib.bd), the [repository](https://github.com/mrshoaibxbd/lenovo-power-control-linux) and [published releases](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases).
- PKGBUILD is an untested Arch packaging recipe. It is not a native binary package.

## Highlights

- GTK4 and libadwaita dashboard with Overview, Health, Charging, Diagnostics, appearance preferences and About.
- Event-driven UPower battery selection and hotplug, charge state, energy, voltage, rate, cycle count and available time estimates.
- Capacity-based health capped at 100%, with the measured ratio shown separately.
- Dynamic Linux charge_types discovery, matching charge_type support, legacy IdeaPad Conservation Mode and read-only thresholds where reported.
- Explicit Apply, dedicated PolicyKit action, isolated helper, controller checks, single write and readback. Monitoring works without control support.

## Install or upgrade

Verify the checksum list. Install with `sudo apt install ./lenovo-power-control_2.0.1-1_all.deb`. Open Lenovo Power Control as a regular desktop user. The package upgrades 1.4.2 and the 2.0.0 draft in place. The historical 1.0 package has a different name and is not automatically removed.

## Verification and limitations

Read-only monitoring was checked on Pop!_OS 26.04 with an IdeaPad Slim 3 14IRH8. Package installation, upgrades and removal were tested in Debian 12. Debian 12/13 and Ubuntu 24.04/26.04 container jobs exercise the build and desktop smoke tests. Pop!_OS 24.04 has not been independently verified.

Modes depend on drivers and firmware. Physical writes and interactive authorization were simulated. No universal charging limit is promised. The x86-64 AppImage needs host Python, GTK, Cairo, libadwaita and UPower. Use extract-and-run mode. Full control requires the separately installed trusted host helper and policy. RPM and Arch recipes are experimental. No Flatpak or battery history is included.
