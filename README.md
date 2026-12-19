# Lenovo Power Control for Linux

Monitor battery charge, power and estimated capacity health in a native GTK4 desktop app. On supported systems, choose a charging policy and check which mode the kernel actually reports afterward.

**[Download v2.0.1](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases/tag/v2.0.1)** · [Release history](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases) · [Hardware support](docs/hardware-support.md) · [Troubleshooting](docs/troubleshooting.md)

![Overview showing 76 percent charge, discharge time and battery health](docs/Overview.png)

| Capacity and cycles | Charging policy |
| --- | --- |
| ![Health page showing measured capacity above design](docs/Health.png) | ![Charging page with three choices and explicit Apply](docs/Charging.png) |

The screenshots show the application running with simulated measurements. [Dark appearance](docs/dark.png) is also available. Preferences can follow the system or select light or dark.

## What you can do

- Switch between physical batteries and see state, energy, voltage, power rate and available time estimates.
- Compare full-charge energy with design energy and check the reported cycle count.
- Review the current charging policy before applying changes. Shared controllers are identified.
- Inspect system and driver details, refresh discovery and preview a diagnostic report before copying it.
- Use the dashboard even without charging controls. If UPower disconnects, a banner identifies the retained readings.

## External power

![Overview with a lightning bolt beside the connected status](docs/connected.png)

A small bolt beside **External power connected** means an external supply reports being online. The battery can be full or charging can be paused while the bolt is visible. The app follows UPower line-power `Online` notifications and checks mains and USB supply `type` and `online` files in Linux sysfs. A disconnected USB-C controller advertising PD capabilities does not count as a connected charger.

When UPower is unavailable, the read-only sysfs check continues every 30 seconds and on Refresh. When the two sources disagree, the bolt disappears and Diagnostics explains the uncertainty. No authentication is needed.

The reference IdeaPad mains device reports connection status only. **Voltage** measures the battery terminals. **Charging power** and **Discharge rate** describe energy entering or leaving the battery. They cannot establish adapter output voltage, current, wattage or total wall consumption. This app displays no estimated adapter measurements.

## Window and releases

The decorated window stays resizable and maximizable. F11 is consumed inside the app, and GTK fullscreen notifications trigger a request to return to windowed mode. A compositor may handle global shortcuts or enforce its own window rules. Fullscreen is never saved.

Use **View Releases** in the menu or About details to open [GitHub Releases](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases). Opening the link is optional. The app makes no automatic update requests or downloads.

## Install the Debian package

Target systems are Debian 12+, Ubuntu 24.04+ and Pop!_OS 24.04+. Check the [validation notes](docs/testing.md) for actual test scope. Driver and firmware support vary independently of distribution version.

From the directory containing the verified Debian artifact and checksum list, run

```sh
grep '  lenovo-power-control_2.0.1-1_all.deb$' SHA256SUMS | sha256sum -c -
sudo apt install ./lenovo-power-control_2.0.1-1_all.deb
lenovo-power-control
```

Open **Lenovo Power Control** from the desktop launcher as your normal user. APT resolves Python 3.10+, PyGObject with Cairo, GTK 4.8+, libadwaita 1.2+, UPower, PolicyKit and GSettings dependencies. A desktop authentication agent is needed for changes.

To uninstall, use `sudo apt remove lenovo-power-control`. Installation and removal leave charging policies and user preferences alone.

### Portable frontend

On x86-64 Linux with the same Python, GTK, libadwaita, Cairo and UPower runtime dependencies, the AppImage runs with

```sh
chmod +x LenovoPowerControl-2.0.1-x86_64.AppImage
./LenovoPowerControl-2.0.1-x86_64.AppImage --appimage-extract-and-run
```

The AppImage relies on the host runtime. Charging requires the trusted native helper and its PolicyKit action installed on the host. See [installation and other formats](docs/installation.md).

## Charging modes

Linux drivers expose controls through sysfs. The application reads the supported list in `charge_types`, prefers a matching `charge_type` for a single mode change when available, and supports the Lenovo IdeaPad driver's legacy `conservation_mode` control. It never writes both interfaces for one request.

On the reference IdeaPad, **Fast** requests rapid charging, **Standard** requests normal charging and **Conservation** selects `Long_Life`. The firmware decides the charging limit. Enabling conservation need not discharge an already full battery. Other hardware can expose different modes. Unsupported configurations stay read-only.

Only **Apply Changes** requests administrator authentication. The installed helper independently checks the target and supported modes, makes at most one write, then reads back the hardware state. [Security design](docs/security.md)

## How health is calculated

Measured capacity ratio is 100 × full-charge energy ÷ design energy. With 48.69 Wh full and 47 Wh design the ratio is 103.6%. The health gauge stops at 100% and estimated loss is 0%. Manufacturing tolerances and firmware estimates can explain the difference. This measurement cannot predict lifespan or establish physical battery safety.

## Development

Use the distribution Python interpreter and GTK introspection packages. See [setup](CONTRIBUTING.md) for dependencies. In a checkout with the tools installed, run

```sh
tests/run --cov=lenovo_power_control --cov-branch
meson setup build/meson --prefix=/usr
meson compile -C build/meson
tools/build-deb
tools/validate
```

The packaging script builds committed HEAD and places the Debian source package, binary package, checksums and Arch build recipe in `dist/v2.0.1/`. See [architecture](docs/architecture.md), [tests](docs/testing.md), [release procedure](docs/releasing.md) and [changelog](CHANGELOG.md).

## Project

Created by **Md Shoaib Mahmud** · [Project repository](https://github.com/mrshoaibxbd/lenovo-power-control-linux) · [Developer website](https://shoaib.bd) · [View Releases](https://github.com/mrshoaibxbd/lenovo-power-control-linux/releases)

## License

Copyright (c) 2026 Md Shoaib Mahmud. The [MIT License](LICENSE) covers original project code and artwork, including the new SVG icon. [Third-party notices](docs/third-party.md) explain the separate terms for external components and AppStream catalog metadata.

This independent project is not affiliated with or endorsed by Lenovo.
