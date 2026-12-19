# Architecture

The desktop entry launches the system Python application. GTK activation presents one Adw.ApplicationWindow. Its four views share a selected physical device and an observed controller. GSettings stores appearance only.

- **upower.py** watches the well-known system bus name. It asynchronously enumerates devices and reads typed properties. Changes during a snapshot queue one reconciliation. Generation checks discard completions after disconnect. A 30-second reconciliation covers missed notifications.
- **power.py** reconciles typed UPower line observations with read-only Linux supply status. It hides the connected indicator when the sources conflict.
- **health.py** calculates immutable capacity estimates from validated Wh readings.
- **hardware.py** discovers canonical battery and driver relationships. Each controller describes scope, active mode, supported list, actual target and any reason to withhold control.
- **application.py** presents the selected snapshot. Pending selection and the submitted request remain separate from observed hardware. Selection and navigation never submit a request.
- **authorization.py** runs one pkexec operation in a worker. GLib delivers progress and final results to GTK.
- **privileged.py** imports only standard-library and trusted discovery code. It validates, locks, writes once and observes the result. It has no GTK dependency.
- **diagnostics.py** constructs the same selected fields for display and clipboard preview. Logging records operation status without device serials.

No network service, permanent privileged daemon, analytics or battery history database is required.
