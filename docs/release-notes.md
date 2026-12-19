# Lenovo Power Control v2.0.1

Monitor battery charge, capacity and power in a native GTK4 and libadwaita dashboard. This independent project is developed by [Md Shoaib Mahmud](https://shoaib.bd). It is not affiliated with or endorsed by Lenovo.

[Project repository](https://github.com/mrshoaibxbd/lenovo-power-control-linux) · [GitHub Releases](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases) · [MIT License](https://github.com/mrshoaibxbd/lenovo-power-control-linux/blob/v2.0.1/LICENSE)

## Highlights

- Overview, Health, Charging and Diagnostics pages with light, dark and system appearance. Values stay on one line with tooltips for truncated text. The resizable window intercepts F11 and requests windowed mode when GTK reports fullscreen. Compositor shortcuts may override this behavior.
- UPower D-Bus telemetry with battery selection, hotplug, energy, voltage, power rate, cycle count and time estimates where available. The health indicator compares full-charge energy to design capacity and stops at 100%. The raw ratio is shown separately.
- A lightning bolt marks confirmed external power. UPower line-power notifications and a read-only sysfs fallback track the connection. Conflicting reports hide the bolt and appear in Diagnostics. Battery readings do not measure adapter output or wall consumption.
- Dynamic charge_types discovery, matching charge_type support and legacy IdeaPad Conservation Mode fallback. Available policies depend on the laptop, driver and firmware. No universal numeric charging limit is promised.
- Only Apply Changes initiates administrator authentication. The dedicated PolicyKit helper verifies the controller, serializes requests, writes at most once and reads the hardware state back. Monitoring works without charging controls.
- About links to the developer, project and published releases. The application never automatically downloads updates.

## Debian installation and upgrades

Download the Debian package and SHA256SUMS from this release. From the download directory run

```sh
grep '  lenovo-power-control_2.0.1-1_all.deb$' SHA256SUMS | sha256sum -c -
sudo apt install ./lenovo-power-control_2.0.1-1_all.deb
lenovo-power-control
```

Launch as a regular desktop user. This package upgrades 1.4.2 and the 2.0.0 draft in place. The historical 1.0 package has a different name. Remove with `sudo apt remove lenovo-power-control`. Removal leaves charging policies and user settings alone.

## x86-64 AppImage

Requires compatible host Python 3.10+, PyGObject, Cairo, GTK 4.8+, libadwaita 1.2+ and UPower. Charging control requires the trusted host helper and PolicyKit action supplied by the native package. Only extract-and-run was tested. Normal FUSE execution remains unverified.

```sh
chmod +x LenovoPowerControl-2.0.1-x86_64.AppImage
./LenovoPowerControl-2.0.1-x86_64.AppImage --appimage-extract-and-run
```

## Validation and limitations

- Debian 12 and 13, Ubuntu 24.04 and 26.04 containers — automated tests, package build, reproducible source rebuild, installation, graphical smoke test and purge.
- Debian 12 disposable environment — upgrades from v1.4.2 and the v2.0.0 draft.
- Pop!_OS 26.04, IdeaPad Slim 3 14IRH8 — read-only battery and mains detection. Fast, Standard and Long_Life were advertised, with Long_Life active and legacy conservation enabled.
- Charging transitions, adapter changes and authentication outcomes were simulated. Physical mode changes and interactive PolicyKit prompts were not tested. Desktop testing used a virtual display. Other compositors, laptop models and Pop!_OS 24.04 remain unverified.
- PKGBUILD is an untested Arch packaging recipe. No validated RPM, native Arch package or Flatpak is provided.

## Licensing and verification

Copyright (c) 2026 Md Shoaib Mahmud. Original project code and artwork are MIT licensed. Third-party components retain their own terms. The AppImage includes separate notices. AppImage-runtime-source.tar.xz provides the loader, libfuse and squashfuse sources, patches and rebuild instructions. The Debian source package consists of the .dsc, .orig.tar.xz and .debian.tar.xz files.

Download every attached asset into one directory and run `sha256sum -c SHA256SUMS`. The manifest includes RELEASE.md. GitHub-generated source snapshots are separate from the uploaded files. No signature is claimed.
