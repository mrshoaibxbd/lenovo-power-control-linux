# Installation

Verify the package against a trusted checksum list and install with `sudo apt install ./lenovo-power-control_2.0.1-1_all.deb`. Open the desktop launcher in your own session. The package installs Python modules, a launcher, a scalable icon, AppStream metadata, a settings schema, an isolated helper and PolicyKit policy. APT supplies dependencies.

The published 1.4.2 Debian binary identifies itself as lenovo-power-control. The 2.0.0 draft uses the same package name. APT upgrades either version in place and removes its obsolete launcher. The historical 1.0 package uses the generic name power-control. Verify ownership of any such installation before considering removal. No generic conflict or replacement is declared.

Remove with `sudo apt remove lenovo-power-control` or purge its system files with `sudo apt purge lenovo-power-control`. Neither command should reset the battery mode or erase per-user settings.

## Other formats

The x86-64 AppImage packages the frontend and schema. Use the host distribution's Python 3.10+, PyGObject, Cairo, GTK4, libadwaita and UPower. After verifying checksums, make the image executable and use the extract-and-run command in the README. The trusted host component currently comes with the native application package.

The RPM spec and Arch recipe are unvalidated packaging inputs. For a local RPM test put the orig.tar.xz file in the RPM sources directory and run `rpmbuild -ba packaging/lenovo-power-control.spec` on Fedora or openSUSE with its build dependencies. Confirm distribution macro behavior, runtime dependency names, helper isolation flags and PolicyKit policy before distribution.

The Debian build generates dist/v2.0.1/PKGBUILD with the exact source hash. In a clean Arch build environment, copy that file and the matching orig.tar.xz into a directory, then run `makepkg --verifysource` and `makepkg -s` as an unprivileged builder. The release URL requires a published asset if the archive is absent locally. No AUR publication is configured.

Flatpak is deferred until a host service can provide a narrow authorization boundary.
