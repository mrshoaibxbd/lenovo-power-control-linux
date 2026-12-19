# Security reporting

Report suspected vulnerabilities privately to the maintainer through GitHub private vulnerability reporting if enabled, or through the contact information on the maintainer's profile. Avoid public disclosures containing sensitive data. Include affected versions, expected behavior and a minimal simulation where possible.

The charging helper is the security boundary. Do not grant broad device permissions, run the dashboard as root or install a helper from a user-writable directory. See [the security model](docs/security.md). The historical shell-based implementation is superseded by this review build. No security support lifetime is currently promised.
