# Lenovo Power Control for Linux

Lenovo Power Control is a Linux desktop application for monitoring battery information and managing charging modes on compatible Lenovo laptops.

The application uses UPower for battery telemetry and Linux power-supply interfaces for charging-mode discovery. Hardware controls are exposed only when the running kernel and firmware provide a supported interface.

Project: [GitHub repository](https://github.com/mrshoaibxbd/lenovo-power-control-linux)  
Latest release: [v2.0.1](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/latest)  
Developer: [Md Shoaib Mahmud](https://shoaib.bd)

## Features

- Battery percentage, charging state and power-source status.
- Battery manufacturer, model and technology.
- Current energy, full-charge capacity and design capacity.
- Battery voltage and reported power rate.
- Charge-cycle count and time estimates when available.
- Capacity-based health calculation.
- Dynamic discovery of supported charging modes.
- Lenovo Conservation Mode support through the legacy driver interface.
- External power connection indicator.
- Hardware and system diagnostics.
- System, light and dark appearance preferences.

The application remains useful for monitoring on systems that do not expose supported charging controls.

## Battery health

The application calculates the measured capacity ratio from the values reported by UPower:

`Capacity ratio = (Full-charge energy / Design energy) × 100`

The displayed health indicator is capped at 100%. Estimated capacity loss is calculated as the positive difference between 100% and the measured ratio.

A measured ratio above 100% can result from battery manufacturing tolerances and firmware estimates. It does not establish the battery's complete physical condition or predict its remaining lifespan.

## Charging-mode support

Charging capabilities are discovered at runtime. The application does not assume that every Lenovo laptop exposes the same controls.

Where supported, the Linux `charge_types` interface provides the available charging modes and identifies the active mode. A matching `charge_type` attribute is used for a mode change when available. The legacy Lenovo IdeaPad `conservation_mode` interface is supported as a fallback.

Available modes depend on the laptop, kernel driver and firmware. Modes such as Fast, Standard and Long_Life are shown only when supported and validated by discovery.

On the reference IdeaPad, Long_Life corresponds to the firmware's conservation charging policy. The firmware determines the charging limit; the application does not promise a universal 80% threshold.

Only an explicit **Apply Changes** action requests administrator authentication. The GUI runs as the regular desktop user. A dedicated helper uses PolicyKit to authorize and validate a supported operation, then reads the hardware state back.

Physical charging-mode transitions and interactive administrator authentication have not yet been verified on the reference laptop. See [hardware support](docs/hardware-support.md) and [testing](docs/testing.md).

## External power

A lightning indicator is shown when an external power source is confirmed through UPower or the read-only Linux power-supply interface.

The indicator reports connection status. It does not represent adapter output voltage, current or wattage. Battery voltage and battery power rate are battery-side measurements and must not be interpreted as adapter output.

## Requirements

The native Debian package declares its runtime dependencies. The application requires:

- Linux with a supported desktop session.
- Python 3.10 or later.
- PyGObject.
- GTK 4.8 or later.
- libadwaita 1.2 or later.
- UPower.
- PolicyKit and a desktop authentication agent for charging-mode changes.

Hardware-control availability is independent of the desktop toolkit and depends on the kernel driver and firmware.

## Installation

Download `lenovo-power-control_2.0.1-1_all.deb` and `SHA256SUMS` from the [v2.0.1 release](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/tag/v2.0.1).

Verify the Debian package:

```sh
grep '  lenovo-power-control_2.0.1-1_all.deb$' SHA256SUMS | sha256sum -c -
```

Install or upgrade:

```sh
sudo apt install ./lenovo-power-control_2.0.1-1_all.deb
```

Launch from the desktop application menu or run:

```sh
lenovo-power-control
```

Run the application as your regular desktop user. Administrator authentication is requested only when applying a supported charging-mode change.

To remove the application:

```sh
sudo apt remove lenovo-power-control
```

Package removal does not reset battery charging policies or delete per-user preferences.

## AppImage

The x86-64 AppImage provides a portable frontend but uses compatible host components, including Python, PyGObject, Cairo, GTK 4, libadwaita and UPower.

The validated launch method is extract-and-run:

```sh
chmod +x LenovoPowerControl-2.0.1-x86_64.AppImage
./LenovoPowerControl-2.0.1-x86_64.AppImage --appimage-extract-and-run
```

Normal FUSE-mounted execution has not been verified.

Full charging control requires the trusted host-installed helper and PolicyKit policy supplied by the native package. The AppImage does not embed or elevate a privileged helper.

## Compatibility and validation

The v2.0.1 release was validated through the following checks:

| Environment | Validation |
| --- | --- |
| Pop!_OS 26.04, IdeaPad Slim 3 14IRH8 | Read-only live battery and external-power discovery; AppImage extract-and-run |
| Debian 12 | Package installation, unprivileged launch, upgrades and removal in a disposable environment |
| Debian 13 | CI build, tests and package validation |
| Ubuntu 24.04 | CI build, tests and package validation |
| Ubuntu 26.04 | CI build, tests and package validation |

The automated suite completed with 115 passing tests and 92% coverage.

The following remain unverified:

- Physical charging-mode transitions.
- Interactive PolicyKit authentication in a real desktop session.
- Pop!_OS 24.04.
- Other laptop models and firmware combinations.
- Compositor-wide fullscreen shortcuts.
- Normal FUSE-mounted AppImage execution.
- Native RPM and Arch package installation.
- Full assistive-technology sessions.

The RPM specification and Arch PKGBUILD are experimental packaging inputs, not validated native packages. Flatpak support is not implemented.

## Security

Battery monitoring and hardware discovery are read-only and do not require administrator privileges.

Charging-mode changes use an application-specific PolicyKit action and a dedicated helper. The helper independently validates the controller and supported mode, performs a single requested write and verifies the observed state.

The application does not run its graphical interface as root, use a general-purpose privileged shell, or change charging settings during installation, startup or removal.

See [security documentation](docs/security.md).

## Development

Use the distribution Python interpreter and matching GTK introspection packages.

Development setup and dependencies are documented in [CONTRIBUTING.md](CONTRIBUTING.md).

Run the test suite:

```sh
tests/run --cov=lenovo_power_control --cov-branch
```

Build and validate:

```sh
meson setup build/meson --prefix=/usr
meson compile -C build/meson
tools/build-deb
tools/validate
```

Additional documentation:

- [Architecture](docs/architecture.md)
- [Hardware support](docs/hardware-support.md)
- [Installation](docs/installation.md)
- [Testing](docs/testing.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Third-party notices](docs/third-party.md)
- [Changelog](CHANGELOG.md)

## License

Original project-owned source code, documentation, scripts, packaging files and original application artwork are distributed under the MIT License. See [LICENSE](LICENSE).

Third-party libraries, tools, runtime components and catalog metadata retain their respective licenses and notices. See [third-party notices](docs/third-party.md).

Lenovo Power Control is an independent project and is not affiliated with or endorsed by Lenovo. Product names and trademarks belong to their respective owners.

## Project

Developer: [Md Shoaib Mahmud](https://shoaib.bd)  
Repository: [mrshoaibxbd/lenovo-power-control-linux](https://github.com/mrshoaibxbd/lenovo-power-control-linux)  
Releases: [GitHub Releases](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases)
