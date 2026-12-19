# Lenovo Power Control v2.0.1

Lenovo Power Control is a Linux desktop application for monitoring battery charge, capacity and power, and managing charging modes exposed by supported kernel drivers.

This maintenance release improves value presentation, window-state handling and external-power detection. It also updates project identity and licensing information.

## Changes in v2.0.1

- Keep numeric values and identifiers on one line. Truncated text remains available through tooltips and accessible labels.
- Intercept application fullscreen requests while retaining native decorations, resizing and maximizing. Desktop compositor shortcuts may override application behavior.
- Add external-power detection using UPower line-power notifications and a read-only sysfs fallback.
- Show a lightning indicator when external power is confirmed. Conflicting observations are reported in Diagnostics.
- Add links to the developer website, source repository and published releases.
- Adopt the MIT License for original project-owned code and artwork.

## Application features

- GTK4 and libadwaita interface with Overview, Health, Charging and Diagnostics pages.
- UPower D-Bus battery monitoring, device selection and hotplug handling.
- Battery energy, voltage, power rate, charge cycles and time estimates where reported.
- Capacity-based health calculation with the measured ratio shown separately.
- Dynamic discovery of Linux charging modes and the legacy Lenovo IdeaPad Conservation Mode interface.
- Explicit Apply action, PolicyKit authorization, isolated privileged helper, controller validation and hardware-state readback.
- Monitoring remains available when charging controls are unsupported.

## Debian installation

Download the Debian package and `SHA256SUMS` from this release. Verify the package:

```sh
grep '  lenovo-power-control_2.0.1-1_all.deb$' SHA256SUMS | sha256sum -c -
```

Install or upgrade:

```sh
sudo apt install ./lenovo-power-control_2.0.1-1_all.deb
```

Launch as a regular desktop user:

```sh
lenovo-power-control
```

The package upgrades the published v1.4.2 package and the v2.0.0 review package in place. The historical v1.0.0 package used a different package name.

## x86-64 AppImage

The AppImage uses compatible host Python, PyGObject, Cairo, GTK 4, libadwaita and UPower components.

The tested launch method is:

```sh
chmod +x LenovoPowerControl-2.0.1-x86_64.AppImage
./LenovoPowerControl-2.0.1-x86_64.AppImage --appimage-extract-and-run
```

Normal FUSE-mounted execution has not been verified. Charging control requires the trusted host-installed helper and PolicyKit policy supplied by the native package.

## Release artifacts

- [Debian binary package](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/lenovo-power-control_2.0.1-1_all.deb)
- [x86-64 AppImage](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/LenovoPowerControl-2.0.1-x86_64.AppImage)
- [Debian source descriptor](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/lenovo-power-control_2.0.1-1.dsc)
- [Original source archive](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/lenovo-power-control_2.0.1.orig.tar.xz)
- [Debian packaging archive](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/lenovo-power-control_2.0.1-1.debian.tar.xz)
- [AppImage runtime source archive](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/AppImage-runtime-source.tar.xz)
- [SHA-256 manifest](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/SHA256SUMS)
- [Arch PKGBUILD](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/download/v2.0.1/PKGBUILD) — experimental and not validated as a native Arch package.

Download the assets into one directory and run `sha256sum -c SHA256SUMS` to verify the files listed in the manifest.

The AppImage runtime source archive includes source material, patches, notices and rebuild instructions for the bundled AppImage loader. Third-party component licensing is documented in [docs/third-party.md](https://github.com/mrshoaibxbd/lenovo-power-control-linux/blob/main/docs/third-party.md).

## Verification

The reported v2.0.1 validation includes:

- 115 automated tests passed with 92% coverage.
- Debian 12 and Debian 13 CI validation.
- Ubuntu 24.04 and Ubuntu 26.04 CI validation.
- Debian 12 disposable-environment installation, unprivileged launch, upgrades and removal.
- Read-only battery and external-power discovery on Pop!_OS 26.04 using a Lenovo IdeaPad Slim 3 14IRH8.
- AppImage launch in extract-and-run mode.
- Reproducible Debian package build.

## Known limitations

- Physical charging-mode transitions were not tested on the reference laptop.
- Interactive PolicyKit authentication was not verified through a real hardware-control operation.
- Adapter connection changes were exercised with simulated devices; the reference laptop's connected state was verified read-only.
- Hardware capabilities depend on the kernel driver and firmware. No universal charging limit is promised.
- Pop!_OS 24.04, other laptop models and additional compositor environments remain unverified.
- Normal FUSE-mounted AppImage execution and full assistive-technology sessions remain unverified.
- RPM and Arch packaging recipes are experimental. Flatpak and battery history are not included.

## License

Copyright (c) 2026 Md Shoaib Mahmud.

Original project-owned code and artwork are distributed under the MIT License. Third-party components retain their own licenses and notices. The AppImage runtime sources and associated notices are provided separately.

## Project links

- Developer: https://shoaib.bd
- Repository: https://github.com/mrshoaibxbd/lenovo-power-control-linux
- Releases: https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases
