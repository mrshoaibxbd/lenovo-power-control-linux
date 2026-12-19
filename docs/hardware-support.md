# Hardware support

The reference IdeaPad Slim 3 14IRH8 exposed a power-supply charging list of `Fast Standard [Long_Life]`. The ideapad_laptop extension pointed at the same ACPI node as the legacy value 1. Read-only discovery and UPower were verified on this laptop. Physical mode changes were deliberately excluded.

UPower devices must be present system power supplies of battery type. DisplayDevice is excluded. A native path must match a canonical sysfs battery or its class entry. Platform device links are discovered under the bound ideapad_acpi driver. No particular ACPI instance or PCI layout is assumed.

The [Linux power supply ABI](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-class-power) defines the bracketed active value. Long Life and Long_Life are normalized. Fast, Standard, Long_Life, Trickle, Adaptive and Bypass can be selected when advertised and validated. Custom and unknown tokens are withheld. The singular attribute alone cannot establish supported alternatives. Numeric start and end thresholds are displayed only when reported in range.

The [IdeaPad driver](https://github.com/torvalds/linux/blob/master/drivers/platform/x86/lenovo/ideapad-laptop.c) can expose modern and legacy views of one policy. A matched legacy attribute is checked for consistency. A single legacy-only laptop may use its sole platform controller. Shared modern interfaces must agree. Ambiguous multi-battery mapping, conflicting observations, malformed lists, read-only attributes and unverified extension links disable changes.

Successful discovery cannot establish firmware acceptance. Different kernels, third-party utilities and firmware settings can change behavior. Only simulated fixtures have exercised control operations.
