# Scope of the MIT grant

Md Shoaib Mahmud holds the copyright in the original project material. The MIT grant in LICENSE covers the project's original Python, UI, scripts, packaging, tests, documentation and SVG artwork. The current SVG was drawn for this project. The older misnamed image from 1.4.2 has unverified provenance, is absent from this release and is excluded from this grant.

The screenshots are generated views of the application using sample data. System icons, fonts and toolkit elements depicted in them retain their respective owners' rights. The catalog metadata in the AppStream XML retains its CC0-1.0 declaration. This project is independent of Lenovo. Names and trademarks belong to their respective owners.

## Dependencies

Python, PyGObject, GTK, libadwaita, GLib/Gio, Pango, Cairo, UPower, PolicyKit and Linux are external host software. They are not relicensed or bundled with the application source. The build uses external tools such as Meson, debhelper, Ruff, pytest, GitHub Actions and appimagetool. Debian helper scripts, bytecode and compiled GSettings schemas are generated during builds or installation.

## AppImage runtime

The x86-64 AppImage includes the [type-2 runtime](https://github.com/AppImage/type2-runtime/tree/fedfad51acc2860b2916a1eef32ba4a500ff31ef). The runtime has separate MIT notices and links musl, libfuse, squashfuse, zstd, zlib and mimalloc. See usr/share/doc/lenovo-power-control inside the extracted image for upstream notices, including LGPL 2.1 for the libfuse library. No AppImage runtime is embedded in the Debian package.

The companion AppImage-runtime-source.tar.xz supplies the runtime sources and build scripts, libfuse 3.15.0 sources, the upstream mount.c patch, squashfuse 0.5.2 sources and notices. The loader can be rebuilt and relinked with a modified libfuse. The project imposes no restriction on modification for personal use or reverse engineering for debugging such modifications.

To rebuild the loader, extract runtime.tar.gz, enter the resulting source directory and follow BUILD.md for x86_64. The upstream Docker build uses Alpine 3.21. Set src/runtime/version to the upstream commit URL, then use ARCH=x86_64 bash scripts/docker/build-with-docker.sh. To modify dependencies, substitute the accompanying archives or your modified trees in scripts/common/install-dependencies.sh before its build commands, updating the Docker build context accordingly. The libfuse mount.c patch is applied by that script.

To use an alternative runtime, run the original AppImage with --appimage-extract and use appimagetool --runtime-file /absolute/path/to/runtime-x86_64 squashfs-root replacement.AppImage. The application itself uses host desktop libraries. No privileged helper is embedded.
