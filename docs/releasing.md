# Preparing a release

1. Confirm project licensing, attribution, catalog metadata terms, artwork and any bundled runtime obligations. Preserve original MIT notices and the separate licenses of runtime components.
2. Check the application, Meson, AppStream, Debian changelog, RPM and Arch versions. Review release notes and upgrade behavior.
3. Use a clean committed checkout with the quality tools on PATH. Run `tools/release-check`. It runs tests, builds a Debian source and binary package from HEAD, validates metadata, generates a checksummed Arch recipe and assembles dist/v2.0.1/RELEASE.md. No publication occurs.
4. Review lintian output and inspect `dpkg-deb -c dist/v2.0.1/*.deb`. Ensure the root-owned helper retains its isolated interpreter flags. Verify a clean installation, unprivileged GUI launch, upgrade and purge in disposable environments.
5. Confirm matching CI results. Verify `(cd dist/v2.0.1 && sha256sum -c SHA256SUMS)`. If a signing identity is explicitly configured, detach-sign the final checksum list. Do not treat an unsigned list as proof of origin.
6. Check GitHub for existing drafts and tags. Use a draft against the verified commit for review. Publish only after resolving release gates and checking the exact artifact hashes. Never move historical tags.

## Optional x86-64 AppImage

Use verified upstream releases of [appimagetool](https://github.com/AppImage/appimagetool/releases) and the [type-2 runtime](https://github.com/AppImage/type2-runtime/releases). The release tools had these SHA-256 digests. Continuous release assets can change, so verify replacements independently.

```text
e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03  appimagetool-x86_64.AppImage
617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46  runtime-x86_64
```

The build verifies upstream hashes and fetches runtime sources and notices using curl. Set APPIMAGE_SOURCES to a populated cache to build offline. Include AppImage-runtime-source.tar.xz with the image. See [third-party notices](third-party.md).

Export APPIMAGETOOL and RUNTIME as absolute paths to those files. The tool must be executable. Run `tools/release-check` to include the image in SHA256SUMS or `packaging/build-appimage` for an isolated build. Test in extract mode as an ordinary user. Verify that no privileged executable or policy is bundled.
