import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
import logging
import os
import sys
from pathlib import Path

from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango

from . import APP_ID, NAME, VERSION
from .authorization import Authorization, Phase, available
from .diagnostics import report
from .hardware import discover, match_native, thresholds
from .health import capacity
from .power import resolve_power, sysfs_online
from .upower import Monitor

URL = "https://github.com/mrshoaibxbd/lenovo-power-control-linux"
WEBSITE = "https://shoaib.bd"
LINKS = {"Project repository": URL, "View Releases": URL + "/releases"}
CONNECTED = "External power connected"
DESCRIPTIONS = {
    "Fast": "Request rapid charging when operating conditions allow.",
    "Standard": "Use the normal charging policy.",
    "Long_Life": "Use the firmware’s long-life charging policy. The limit depends on the laptop.",
    "Enabled": "Let the firmware limit charging to conserve battery capacity.",
    "Disabled": "Turn off the conservation policy.",
    "Trickle": "Request low-current charging.",
    "Adaptive": "Let the controller adapt its charging policy.",
    "Bypass": "Request the controller’s bypass policy.",
}
THEMES = (Adw.ColorScheme.DEFAULT, Adw.ColorScheme.FORCE_LIGHT, Adw.ColorScheme.FORCE_DARK)


def label(text, *classes):
    return Gtk.Label(
        label=text, wrap=True, justify=Gtk.Justification.CENTER, css_classes=list(classes)
    )


def column(spacing=12, *classes):
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing, css_classes=list(classes))


def value(n, unit="", digits=1):
    return "Unavailable" if n is None else f"{n:.{digits}f}{unit}"


def duration(b):
    secs = b.empty if b.state == "Discharging" else b.charged if b.state == "Charging" else None
    if not secs:
        return ""
    hours, minutes = divmod(max(1, round(secs / 60)), 60)
    return f"{hours} h {minutes:02} min " + (
        "remaining" if b.state == "Discharging" else "until full"
    )


def value_label(text, *classes):
    detail = Gtk.Label(
        label=text,
        xalign=1,
        single_line_mode=True,
        wrap=False,
        ellipsize=Pango.EllipsizeMode.END,
        has_tooltip=True,
        css_classes=list(classes),
    )
    detail.update_property([Gtk.AccessibleProperty.LABEL], [text])
    detail.connect("query-tooltip", value_tooltip)
    return detail


def value_tooltip(widget, _x, _y, _keyboard, tooltip):
    if not widget.get_layout().is_ellipsized():
        return False
    tooltip.set_text(widget.get_text())
    return True


def power_heading(online):
    row = Gtk.Box(spacing=6, halign=Gtk.Align.CENTER)
    if online is True:
        bolt = Gtk.DrawingArea(
            content_width=16,
            content_height=18,
            valign=Gtk.Align.CENTER,
            tooltip_text=CONNECTED,
            accessible_role=Gtk.AccessibleRole.IMG,
        )
        bolt.update_property([Gtk.AccessibleProperty.LABEL], [CONNECTED])
        bolt.set_draw_func(draw_bolt)
        row.append(bolt)
    row.append(
        label(
            {True: CONNECTED, False: "On battery", None: "Power source unknown"}[online], "heading"
        )
    )
    return row


def draw_bolt(widget, cr, _width, _height):
    color = widget.get_style_context().get_color()
    cr.set_source_rgba(color.red, color.green, color.blue, color.alpha)
    cr.move_to(10, 1)
    for point in [(2, 10), (7, 10), (6, 17), (14, 7), (9, 7)]:
        cr.line_to(*point)
    cr.close_path()
    cr.fill()


def block_fullscreen_key(_controller, keyval, _keycode, _state):
    return keyval == Gdk.KEY_F11


def reject_maximize(window, _spec):
    if window.is_maximized():
        window.unmaximize()


def protect_dialog_geometry(window):
    window.set_resizable(False)
    window.connect("notify::maximized", reject_maximize)


def reject_fullscreen(window, _spec):
    if not window.is_fullscreen():
        window.leaving_fullscreen = False
    elif not window.leaving_fullscreen:
        window.leaving_fullscreen = True
        window.unfullscreen()


def group(title, items):
    section = Adw.PreferencesGroup(title=title)
    for key, text in items.items():
        row = Adw.ActionRow(title=GLib.markup_escape_text(key))
        detail = value_label(text, "dim-label")
        detail.set_width_chars(min(11, len(text) + 2))
        detail.set_hexpand(True)
        row.add_suffix(detail)
        section.add(row)
    return section


def gauge(percent):
    widget = Gtk.DrawingArea(content_height=48, content_width=150, hexpand=True)

    def draw(area, cr, width, height):
        w = min(width - 20, 360)
        cr.translate((width - w) / 2, 4)
        for i in range(24):
            x = i * w / 24
            cr.set_line_width(max(2, w / 24 - 4))
            cr.set_line_cap(1)
            fill = 0 if percent is None else max(0, min(1, percent * 0.24 - i))
            for amount in (0, fill):
                if amount:
                    cr.set_source_rgb(
                        0.04 + 0.16 * i / 24, 0.68 - 0.21 * i / 24, 0.55 + 0.42 * i / 24
                    )
                else:
                    color = area.get_style_context().get_color()
                    cr.set_source_rgba(color.red, color.green, color.blue, 0.13)
                cr.move_to(x, 32)
                cr.line_to(x, 32 - 24 * (amount or 1))
                cr.stroke()

    widget.set_draw_func(draw)
    return widget


def hero(title, percent, caption):
    box = column(6, "hero")
    box.append(label(title, "heading") if isinstance(title, str) else title)
    box.append(label(value(percent, "%", 0) if percent is not None else "—", "reading"))
    box.append(gauge(percent))
    box.append(label(caption, "title-3"))
    return box


class Window(Adw.ApplicationWindow):
    def __init__(
        self,
        app,
        monitor=Monitor,
        scan=discover,
        auth=None,
        match=match_native,
        read_power=sysfs_online,
    ):
        super().__init__(
            application=app,
            title=NAME,
            default_width=640,
            default_height=768,
        )
        self.set_resizable(False)
        self.connect("notify::maximized", reject_maximize)
        self.leaving_fullscreen = False
        self.connect("notify::fullscreened", reject_fullscreen)
        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", block_fullscreen_key)
        self.add_controller(keys)
        self.read_power = read_power
        self.power_source = "Checking"
        self.scan = scan
        self.match = match
        self.switching = False
        self.auth = auth or Authorization()
        self.devices = []
        self.controllers = {}
        self.pending = None
        self.current = None
        self.online = None
        self.status = "Connecting"
        self.last = "No change requested"
        self.phase = Phase.LOADING
        self.polkit = "Checking"
        self.settings = Gio.Settings.new(APP_ID)
        self.theme(self.settings.get_enum("appearance"))
        provider = Gtk.CssProvider()
        provider.load_from_path(str(Path(__file__).with_name("style.css")))
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        outer = column(0)
        self.set_content(outer)
        self.stack = Adw.ViewStack(vexpand=True)
        self.pages = {}
        for title, icon in [
            ("Overview", "battery-good-symbolic"),
            ("Health", "emblem-favorite-symbolic"),
            ("Charging", "battery-full-charging-symbolic"),
            ("Diagnostics", "utilities-system-monitor-symbolic"),
        ]:
            page = column(20)
            for side in ("start", "end", "top", "bottom"):
                getattr(page, "set_margin_" + side)(18)
            scroll = Gtk.ScrolledWindow(
                hscrollbar_policy=Gtk.PolicyType.NEVER,
                child=Adw.Clamp(maximum_size=690, tightening_threshold=490, child=page),
            )
            self.pages[title] = page
            self.stack.add_titled_with_icon(scroll, title, title, icon)
        header = Adw.HeaderBar()
        title = Adw.ViewSwitcherTitle(stack=self.stack, title=NAME)
        header.set_title_widget(title)
        menu = Gio.Menu()
        for name, callback in [
            ("Preferences", self.preferences),
            ("View Releases", self.releases),
            ("About", self.about),
        ]:
            action = Gio.SimpleAction.new(name.lower().replace(" ", "-"), None)
            action.connect("activate", lambda *_, cb=callback: cb())
            self.add_action(action)
            menu.append(name, "win." + action.get_name())
        header.pack_end(
            Gtk.MenuButton(
                icon_name="open-menu-symbolic", menu_model=menu, tooltip_text="Main menu"
            )
        )
        outer.append(header)
        self.selector = Gtk.DropDown(
            halign=Gtk.Align.CENTER, tooltip_text="Select battery", visible=False
        )
        self.selector.connect("notify::selected", self.selected)
        outer.append(self.selector)
        self.notice = label("Connecting to UPower…", "heading")
        outer.append(self.notice)
        outer.append(self.stack)
        bar = Adw.ViewSwitcherBar(stack=self.stack)
        title.bind_property("title-visible", bar, "reveal", 2)
        outer.append(bar)
        self.watch = Gio.bus_watch_name(
            Gio.BusType.SYSTEM,
            "org.freedesktop.PolicyKit1",
            Gio.BusNameWatcherFlags.NONE,
            lambda *_: self.policy("Running"),
            lambda *_: self.policy("Inactive or unavailable"),
        )
        self.monitor = monitor(self.update)
        self.connect("close-request", self.close_window)
        self.render()

    def close_window(self, *_):
        if self.auth.busy and self.phase != Phase.UNKNOWN:
            return True
        self.monitor.close()
        Gio.bus_unwatch_name(self.watch)
        return False

    def policy(self, state):
        self.polkit = state
        self.diagnostics()

    def theme(self, index):
        Adw.StyleManager.get_default().set_color_scheme(THEMES[index])

    def preferences(self):
        dialog = Adw.PreferencesWindow(
            transient_for=self,
            modal=True,
            title="Preferences",
            default_width=420,
            default_height=250,
        )
        protect_dialog_geometry(dialog)
        page = Adw.PreferencesPage()
        section = Adw.PreferencesGroup(title="Appearance")
        row = Adw.ComboRow(
            title="Color scheme",
            model=Gtk.StringList.new(["System", "Light", "Dark"]),
            selected=self.settings.get_enum("appearance"),
        )

        def change(*_):
            self.settings.set_enum("appearance", row.get_selected())
            self.theme(row.get_selected())

        row.connect("notify::selected", change)
        section.add(row)
        page.add(section)
        dialog.add(page)
        dialog.present()

    def releases(self):
        Gtk.show_uri(self, LINKS["View Releases"], Gdk.CURRENT_TIME)

    def about(self):
        dialog = Adw.AboutWindow(
            transient_for=self,
            modal=True,
            application_name=NAME,
            application_icon=APP_ID,
            developer_name="Md Shoaib Mahmud",
            version=VERSION,
            website=WEBSITE,
            issue_url=URL + "/issues",
            license_type=Gtk.License.MIT_X11,
            copyright="Copyright (c) 2026 Md Shoaib Mahmud",
            comments="Independent battery monitoring and charging controls for Linux.",
        )
        protect_dialog_geometry(dialog)
        for title, uri in LINKS.items():
            dialog.add_link(title, uri)
        dialog.add_acknowledgement_section(
            "Built with", ["GTK", "libadwaita", "UPower", "PyGObject"]
        )
        dialog.present()

    def selected(self, *_):
        if not self.switching:
            self.pending = None
            self.phase = Phase.READY
            self.render()

    def update(self, devices, online):
        self.online, self.power_source = resolve_power(online, self.read_power())
        if devices is not None:
            self.status = "Connected"
            if [b.path for b in devices] != [b.path for b in self.devices]:
                self.switching = True
                previous = self.selector.get_selected()
                selected = self.devices[previous].path if previous < len(self.devices) else None
                self.selector.set_model(
                    Gtk.StringList.new([Path(b.native or b.path).name for b in devices])
                )
                for index, battery in enumerate(devices):
                    if battery.path == selected:
                        self.selector.set_selected(index)
                self.selector.set_visible(len(devices) > 1)
                self.switching = False
                self.pending = None
            self.devices = devices
        else:
            self.status = "Unavailable"
        if self.phase == Phase.LOADING:
            self.phase = Phase.READY
        self.render()

    def clear(self, name):
        page = self.pages[name]
        while child := page.get_first_child():
            page.remove(child)
        return page

    def render(self):
        try:
            self.controllers = self.scan()
        except (OSError, RuntimeError, ValueError):
            self.controllers = {}
        connected = self.status == "Connected"
        self.notice.set_visible(not connected)
        self.notice.set_label(
            "Connecting to UPower…"
            if self.status == "Connecting"
            else "UPower unavailable · Showing last known readings"
            if self.devices
            else "UPower unavailable"
        )
        self.diagnostics()
        index = self.selector.get_selected()
        b = self.devices[index] if index < len(self.devices) else None
        c = self.controllers.get(self.match(b.native)) if b else None
        if self.current != c and not self.auth.busy:
            self.pending = None
            if self.phase == Phase.PENDING:
                self.phase = Phase.READY
        if self.phase == Phase.SUCCESS and (
            not c or c.error or (c.batteries, c.active) != self.request
        ):
            self.phase = Phase.UNKNOWN
            self.last = "The charging state changed since verification. Review the current mode."
            self.diagnostics()
        self.current = c
        if not b:
            self.charge_view = None
            for name in ["Overview", "Health", "Charging"]:
                page = self.clear(name)
                if name == "Overview" and self.online is True:
                    page.append(power_heading(self.online))
                page.append(
                    Adw.StatusPage(
                        title="No battery detected" if connected else self.status,
                        icon_name="battery-missing-symbolic",
                        description="Waiting for a system battery. See Diagnostics for connection details.",
                    )
                )
            return
        h = capacity(b.full, b.design)
        overview = self.clear("Overview")
        panel = hero(power_heading(self.online), b.percent, b.state)
        if estimate := duration(b):
            panel.append(label(estimate))
        mode = c.label(c.active) if c and not c.error else "Unavailable"
        badge = label("Charging mode  ·  " + mode, "pill-label")
        badge.set_halign(Gtk.Align.CENTER)
        panel.append(badge)
        overview.append(panel)
        metrics = Gtk.FlowBox(
            selection_mode=Gtk.SelectionMode.NONE,
            homogeneous=True,
            min_children_per_line=1,
            max_children_per_line=3,
            column_spacing=8,
            row_spacing=8,
        )
        for key, number in [
            ("Battery health", value(h.indicator if h else None, "%", 0)),
            ("Full capacity", value(b.full, " Wh", 2)),
            ("Charge cycles", value(b.cycles, "", 0)),
        ]:
            tile = column(5, "card", "metric")
            reading = value_label(number, "figure")
            reading.set_xalign(0.5)
            reading.set_width_chars(min(8, len(number) + 1))
            tile.append(reading)
            tile.append(label(key, "dim-label"))
            metrics.append(tile)
        overview.append(metrics)
        overview.append(
            group(
                "Battery details",
                {
                    "Battery": b.vendor + " · " + b.model,
                    "Stored energy": value(b.energy, " Wh", 2),
                    **thresholds(b.native),
                    "Voltage": value(b.voltage, " V", 3),
                    {"Charging": "Charging power", "Discharging": "Discharge rate"}.get(
                        b.state, "Battery power"
                    ): value(b.rate, " W", 2),
                },
            )
        )
        health = self.clear("Health")
        health.append(
            hero(
                "Estimated capacity health",
                h.indicator if h else None,
                "At or above design capacity"
                if h and h.ratio >= 100
                else "Of original design capacity"
                if h
                else "Capacity data unavailable",
            )
        )
        health.append(
            group(
                "Capacity and use",
                {
                    "Measured capacity ratio": value(h.ratio if h else None, "%"),
                    "Full-charge capacity": value(b.full, " Wh", 2),
                    "Original design capacity": value(b.design, " Wh", 2),
                    "Estimated capacity loss": value(h.loss if h else None, "%"),
                    "Charge cycles": value(b.cycles, "", 0),
                    "Technology": b.technology,
                },
            )
        )
        health.append(
            label(
                "The ratio compares full-charge energy with design energy. Manufacturing tolerances and firmware estimates can put it above 100%. Health is capped at 100% and does not predict lifespan.",
                "dim-label",
            )
        )
        view = (c, connected, self.phase, self.auth.busy, available(), self.last)
        if getattr(self, "charge_view", None) != view:
            self.charge_view = view
            self.charging(connected)

    def charging(self, connected):
        page = self.clear("Charging")
        c = self.current
        if not c or len(c.choices) < 2:
            if self.phase in (Phase.FAILED, Phase.CANCEL, Phase.UNKNOWN):
                page.append(label(self.last, "heading"))
            page.append(
                Adw.StatusPage(
                    icon_name="battery-symbolic",
                    title="Monitoring only",
                    description=(c.error or "No alternative modes")
                    if c
                    else "No verified charging controller for this battery.",
                )
            )
            return
        panel = column(8, "hero")
        panel.append(label("Current charging mode", "heading"))
        panel.append(label(c.label(c.active), "title-1"))
        panel.append(
            label(
                "Shared by " + ", ".join(c.batteries) if len(c.batteries) > 1 else c.target.name,
                "dim-label",
            )
        )
        page.append(panel)
        ready = connected and available()
        if c.legacy and c.target.name != "conservation_mode":
            page.append(
                label(
                    "The legacy Conservation Mode control can reflect this same policy.",
                    "dim-label",
                )
            )
        choices = Adw.PreferencesGroup(
            title="Choose a charging policy", sensitive=ready and not self.auth.busy
        )
        page.append(choices)
        first = None
        self.radios = {}
        for mode in c.choices:
            row = Adw.ActionRow(title=c.label(mode), subtitle=DESCRIPTIONS[mode])
            radio = Gtk.CheckButton(valign=Gtk.Align.CENTER)
            if first:
                radio.set_group(first)
            else:
                first = radio
            radio.set_active(mode == (self.pending or c.active))
            radio.update_property([Gtk.AccessibleProperty.LABEL], [c.label(mode)])
            radio.connect("toggled", self.choose, mode)
            row.add_prefix(radio)
            row.set_activatable_widget(radio)
            choices.add(row)
            self.radios[mode] = radio
        self.feedback = label(
            self.phase.value
            + (
                " · " + self.last
                if self.phase in (Phase.FAILED, Phase.SUCCESS, Phase.UNKNOWN, Phase.CANCEL)
                else ""
            ),
            "heading",
        )
        page.append(self.feedback)
        if self.auth.busy:
            page.append(Gtk.Spinner(spinning=True))
        self.apply = Gtk.Button(
            label="Apply Changes",
            css_classes=["suggested-action", "pill"],
            halign=Gtk.Align.CENTER,
            sensitive=bool(
                ready and not self.auth.busy and self.pending and self.pending != c.active
            ),
        )
        self.apply.connect("clicked", self.submit)
        page.append(self.apply)
        page.append(
            label(
                "Administrator authentication is required."
                if ready
                else "Reconnect UPower and install the native helper and PolicyKit to enable changes.",
                "dim-label",
            )
        )

    def choose(self, radio, mode):
        if radio.get_active():
            self.pending = mode if self.current.active != mode else None
            self.phase = Phase.PENDING if self.pending else Phase.READY
            self.feedback.set_label(self.phase.value)
            self.charge_view = None
            self.apply.set_sensitive(bool(self.pending))

    def submit(self, *_):
        if self.pending and self.current and self.status == "Connected":
            self.request = (self.current.batteries, self.pending)
            self.auth.start(self.current, self.pending, self.operation)

    def operation(self, phase, message):
        self.phase = phase
        if message:
            self.last = message
        self.selector.set_sensitive(not self.auth.busy)
        if not self.auth.busy:
            self.pending = None
            self.last = f"{self.request[1]} · {message}"
            logging.getLogger(__name__).info("event=charging result=%s", phase.name)
        self.render()

    def refresh(self, *_):
        self.monitor.refresh()
        self.render()

    def diagnostics(self):
        rows = report(
            self.devices, self.controllers, self.status, self.last, self.polkit, self.match
        )
        rows["External power"] = {True: "Connected", False: "Disconnected", None: "Unknown"}[
            self.online
        ]
        rows["Power detection"] = self.power_source
        if getattr(self, "rows", None) == rows:
            return
        self.rows = rows
        page = self.clear("Diagnostics")
        buttons = Gtk.Box(spacing=10, halign=Gtk.Align.CENTER)
        for text, callback in [("Refresh", self.refresh), ("Copy diagnostics", self.preview)]:
            button = Gtk.Button(label=text)
            button.connect("clicked", callback)
            buttons.append(button)
        page.append(buttons)
        page.append(group("System and charging support", self.rows))

    def preview(self, *_):
        text = "\n".join(f"{k}: {v}" for k, v in self.rows.items())
        preview = Gtk.ScrolledWindow(
            min_content_height=230,
            hscrollbar_policy=Gtk.PolicyType.NEVER,
            child=group("", self.rows),
        )
        dialog = Adw.MessageDialog(
            transient_for=self, heading="Copy diagnostics?", extra_child=preview
        )
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("copy", "Copy")
        dialog.connect(
            "response", lambda _, r: self.get_clipboard().set(text) if r == "copy" else None
        )
        dialog.present()


def main():
    if os.geteuid() == 0:
        print("Start Lenovo Power Control as a regular desktop user.", file=sys.stderr)
        return 1
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    app = Adw.Application(application_id=APP_ID)

    def activate(app):
        (app.get_active_window() or Window(app)).present()

    app.connect("activate", activate)
    return app.run(None)
