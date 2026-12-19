# Troubleshooting

| Symptom | What to check |
| --- | --- |
| No battery | Check whether UPower detects a present system battery using `upower -e`. Peripheral batteries are excluded. |
| Last known readings | UPower is disconnected or a snapshot failed. Reconnection triggers discovery. Use Diagnostics → Refresh. |
| Health unavailable | Both full and design energy must be positive. Unknown cycles or time estimates can also be absent. |
| Monitoring only | Check detected interfaces, controller mapping and modes. Kernel or firmware support may be missing. |
| Apply unavailable | Choose a different mode and check the native helper, PolicyKit and live telemetry. |
| Authorization unavailable | Use an active local desktop with a PolicyKit authentication agent. Cancellation does not require a retry. |
| State unknown or mismatch | Refresh and inspect the actual mode. Other power tools can change it. Do not assume the previous setting remains active. |
| Conservation active at full charge | A firmware limit may affect subsequent charging without forcing immediate discharge. |
| Appearance ignores preferences | User GTK stylesheets, including desktop-generated CSS, can override application styling. |
| Source launch cannot find settings | Compile the schema and set GSETTINGS_SCHEMA_DIR as described in CONTRIBUTING.md. |

Use Diagnostics → Copy diagnostics to preview the report. Review it before sharing. Never include credentials or raw battery serials.
