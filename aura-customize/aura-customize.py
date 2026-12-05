#!/usr/bin/env python3
"""
Aura Customize — iPhone-style Personalization & Control Center for AuraOS
Lightweight native GTK3 app (zero Electron bloat).
"""

import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

WALLPAPER_DIR = "/usr/share/backgrounds/auraos"


def run_cmd(cmd):
    try:
        subprocess.run(cmd, shell=True, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def get_cmd_output(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""


class AuraCustomizeWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Aura Customize")
        self.set_default_size(640, 520)
        self.set_border_width(0)
        self.set_position(Gtk.WindowPosition.CENTER)

        # Apply clean macOS/iOS CSS styling
        css = b"""
        window {
            background-color: #1c1c1e;
            color: #f5f5f7;
            font-family: Inter, sans-serif;
        }
        .header-title {
            font-size: 20px;
            font-weight: 700;
            color: #ffffff;
        }
        .header-sub {
            font-size: 12px;
            color: #98989f;
        }
        .card {
            background-color: #2c2c2e;
            border-radius: 14px;
            padding: 14px;
            margin: 6px 0;
        }
        .section-label {
            font-size: 13px;
            font-weight: 600;
            color: #aeaeb2;
            margin-bottom: 6px;
        }
        button.pill {
            border-radius: 10px;
            padding: 8px 14px;
            font-weight: 600;
        }
        button.accent-btn {
            background-image: none;
            background-color: #0a84ff;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 8px 16px;
            font-weight: 600;
        }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(outer)

        # Header
        header_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        header_box.set_margin_top(18)
        header_box.set_margin_bottom(12)
        header_box.set_margin_start(22)
        header_box.set_margin_end(22)

        title = Gtk.Label(label="Aura Customize", xalign=0)
        title.get_style_context().add_class("header-title")
        subtitle = Gtk.Label(label="macOS-Look & iPhone-Anpassungen — leichtgewichtig für deinen Laptop", xalign=0)
        subtitle.get_style_context().add_class("header-sub")
        header_box.pack_start(title, False, False, 0)
        header_box.pack_start(subtitle, False, False, 0)
        outer.pack_start(header_box, False, False, 0)

        # Notebook (Tabs)
        notebook = Gtk.Notebook()
        notebook.set_margin_start(18)
        notebook.set_margin_end(18)
        notebook.set_margin_bottom(18)
        outer.pack_start(notebook, True, True, 0)

        notebook.append_page(self.build_appearance_tab(), Gtk.Label(label="Design & Icons"))
        notebook.append_page(self.build_dock_tab(), Gtk.Label(label="Dock & Effekte"))
        notebook.append_page(self.build_focus_tab(), Gtk.Label(label="Fokus & Gaming"))
        notebook.append_page(self.build_apps_tab(), Gtk.Label(label="Apps & System"))

    def make_card(self, title_text):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card.get_style_context().add_class("card")
        lbl = Gtk.Label(label=title_text, xalign=0)
        lbl.get_style_context().add_class("section-label")
        card.pack_start(lbl, False, False, 0)
        return card

    # --- TAB 1: DESIGN & WALLPAPER ---
    def build_appearance_tab(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_border_width(14)

        # Light / Dark Mode
        mode_card = self.make_card("Erscheinungsbild (Light / Dark Mode)")
        btn_row = Gtk.Box(spacing=10)
        dark_btn = Gtk.Button(label="Dark Mode (Clean)")
        dark_btn.get_style_context().add_class("pill")
        dark_btn.connect("clicked", lambda _: self.set_theme(dark=True))

        light_btn = Gtk.Button(label="Light Mode (Hell)")
        light_btn.get_style_context().add_class("pill")
        light_btn.connect("clicked", lambda _: self.set_theme(dark=False))

        btn_row.pack_start(dark_btn, True, True, 0)
        btn_row.pack_start(light_btn, True, True, 0)
        mode_card.pack_start(btn_row, False, False, 0)
        box.pack_start(mode_card, False, False, 0)

        # Wallpaper Picker
        wp_card = self.make_card("Hintergrundbild & Lockscreen")
        wp_row = Gtk.Box(spacing=8)
        presets = [
            ("Aura Silk (Clean)", os.path.join(WALLPAPER_DIR, "aura-silk.jpg")),
            ("Aura Dark", os.path.join(WALLPAPER_DIR, "aura-dark.svg")),
            ("Aura Light", os.path.join(WALLPAPER_DIR, "aura-light.svg")),
            ("Aura Sunset", os.path.join(WALLPAPER_DIR, "aura-sunset.svg")),
        ]
        for label, path in presets:
            b = Gtk.Button(label=label)
            b.get_style_context().add_class("pill")
            b.connect("clicked", lambda _, p=path: self.set_wallpaper(p))
            wp_row.pack_start(b, True, True, 0)
        wp_card.pack_start(wp_row, False, False, 0)

        custom_wp_btn = Gtk.Button(label="Eigenes Bild auswählen...")
        custom_wp_btn.get_style_context().add_class("pill")
        custom_wp_btn.connect("clicked", self.choose_custom_wallpaper)
        wp_card.pack_start(custom_wp_btn, False, False, 0)
        box.pack_start(wp_card, False, False, 0)

        # Window Buttons Layout
        win_card = self.make_card("Fenster-Buttons")
        win_row = Gtk.Box(spacing=10)
        mac_btn = Gtk.Button(label="macOS (Links: Ampel)")
        mac_btn.connect("clicked", lambda _: self.set_window_buttons("CHM|", "close,minimize,maximize:"))
        win_btn = Gtk.Button(label="Klassisch (Rechts)")
        win_btn.connect("clicked", lambda _: self.set_window_buttons("|HMC", ":minimize,maximize,close"))
        win_row.pack_start(mac_btn, True, True, 0)
        win_row.pack_start(win_btn, True, True, 0)
        win_card.pack_start(win_row, False, False, 0)
        box.pack_start(win_card, False, False, 0)

        return box

    # --- TAB 2: DOCK & EFFEKTE ---
    def build_dock_tab(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_border_width(14)

        dock_card = self.make_card("Dock-Größe (Plank)")
        size_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 28, 64, 2)
        size_scale.set_value(42)
        size_scale.connect("value-changed", self.on_dock_size_changed)
        dock_card.pack_start(size_scale, False, False, 0)

        zoom_row = Gtk.Box(spacing=10)
        zoom_lbl = Gtk.Label(label="Dock-Vergrößerung (macOS Zoom-Effekt)", xalign=0)
        zoom_switch = Gtk.Switch()
        zoom_switch.set_active(True)
        zoom_switch.connect("state-set", self.on_dock_zoom_toggled)
        zoom_row.pack_start(zoom_lbl, True, True, 0)
        zoom_row.pack_end(zoom_switch, False, False, 0)
        dock_card.pack_start(zoom_row, False, False, 0)

        hide_row = Gtk.Box(spacing=10)
        hide_lbl = Gtk.Label(label="Dock automatisch ausblenden", xalign=0)
        hide_switch = Gtk.Switch()
        hide_switch.set_active(False)
        hide_switch.connect("state-set", self.on_dock_hide_toggled)
        hide_row.pack_start(hide_lbl, True, True, 0)
        hide_row.pack_end(hide_switch, False, False, 0)
        dock_card.pack_start(hide_row, False, False, 0)
        box.pack_start(dock_card, False, False, 0)

        fx_card = self.make_card("Visuelle Effekte (für schwächere Laptops)")
        fx_row = Gtk.Box(spacing=10)
        fx_lbl = Gtk.Label(label="Abgerundete Fenster & Schatten (Picom)", xalign=0)
        fx_switch = Gtk.Switch()
        fx_switch.set_active(bool(get_cmd_output("pgrep -x picom")))
        fx_switch.connect("state-set", self.on_compositor_toggled)
        fx_row.pack_start(fx_lbl, True, True, 0)
        fx_row.pack_end(fx_switch, False, False, 0)
        fx_card.pack_start(fx_row, False, False, 0)

        w_row = Gtk.Box(spacing=10)
        w_lbl = Gtk.Label(label="Homescreen-Widgets (Kalender, Uhr & Status)", xalign=0)
        w_switch = Gtk.Switch()
        w_switch.set_active(bool(get_cmd_output("pgrep -f aura-widgets")))
        w_switch.connect("state-set", self.on_widgets_toggled)
        w_row.pack_start(w_lbl, True, True, 0)
        w_row.pack_end(w_switch, False, False, 0)
        fx_card.pack_start(w_row, False, False, 0)
        box.pack_start(fx_card, False, False, 0)

        return box

    # --- TAB 3: FOKUS & GAMING ---
    def build_focus_tab(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_border_width(14)

        focus_card = self.make_card("iPhone-Fokus-Modi")

        dnd_row = Gtk.Box(spacing=10)
        dnd_lbl = Gtk.Label(label="Nicht stören (Benachrichtigungen stumm)", xalign=0)
        dnd_switch = Gtk.Switch()
        dnd_switch.connect("state-set", self.on_dnd_toggled)
        dnd_row.pack_start(dnd_lbl, True, True, 0)
        dnd_row.pack_end(dnd_switch, False, False, 0)
        focus_card.pack_start(dnd_row, False, False, 0)

        gaming_row = Gtk.Box(spacing=10)
        gaming_lbl = Gtk.Label(label="Gaming-Modus (Effekte aus + max. Leistung)", xalign=0)
        gaming_switch = Gtk.Switch()
        gaming_switch.connect("state-set", self.on_gaming_toggled)
        gaming_row.pack_start(gaming_lbl, True, True, 0)
        gaming_row.pack_end(gaming_switch, False, False, 0)
        focus_card.pack_start(gaming_row, False, False, 0)

        box.pack_start(focus_card, False, False, 0)

        tip_card = self.make_card("Tipp für Steam auf schwächeren Laptops")
        tip_lbl = Gtk.Label(
            label="Aktiviere in Steam unter Einstellungen → Kompatibilität „Steam Play für alle anderen Titel“.\n"
                  "Startoption für mehr FPS:  gamemoderun %command%",
            xalign=0,
        )
        tip_lbl.set_line_wrap(True)
        tip_card.pack_start(tip_lbl, False, False, 0)
        box.pack_start(tip_card, False, False, 0)

        return box

    # --- TAB 4: APPS & SYSTEM ---
    def build_apps_tab(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_border_width(14)

        apps_card = self.make_card("Schnellstart & Apps")
        grid = Gtk.Grid(column_spacing=10, row_spacing=10)

        steam_btn = Gtk.Button(label="Steam starten")
        steam_btn.get_style_context().add_class("accent-btn")
        steam_btn.connect("clicked", lambda _: subprocess.Popen(["steam"]))

        discord_btn = Gtk.Button(label="Discord starten")
        discord_btn.get_style_context().add_class("accent-btn")
        discord_btn.connect("clicked", lambda _: subprocess.Popen(["discord"]))

        settings_btn = Gtk.Button(label="Systemeinstellungen")
        settings_btn.connect("clicked", lambda _: subprocess.Popen(["xfce4-settings-manager"]))

        lock_btn = Gtk.Button(label="Lockscreen-Einstellungen")
        lock_btn.connect("clicked", lambda _: subprocess.Popen(["pkexec", "lightdm-gtk-greeter-settings"]))

        grid.attach(steam_btn, 0, 0, 1, 1)
        grid.attach(discord_btn, 1, 0, 1, 1)
        grid.attach(settings_btn, 0, 1, 1, 1)
        grid.attach(lock_btn, 1, 1, 1, 1)
        apps_card.pack_start(grid, False, False, 0)
        box.pack_start(apps_card, False, False, 0)

        info_card = self.make_card("System-Status")
        ram_info = get_cmd_output("free -h | awk '/Mem:/ {print $3 \" / \" $2}'")
        info_lbl = Gtk.Label(label=f"AuraOS 1.0 (Debian + XFCE)  •  RAM genutzt: {ram_info or 'n/a'}", xalign=0)
        info_card.pack_start(info_lbl, False, False, 0)
        box.pack_start(info_card, False, False, 0)

        return box

    # --- ACTIONS ---
    def set_theme(self, dark=True):
        gtk_theme = "WhiteSur-Dark" if dark else "WhiteSur-Light"
        icon_theme = "WhiteSur-dark" if dark else "WhiteSur"
        run_cmd(f"xfconf-query -c xsettings -p /Net/ThemeName -s '{gtk_theme}'")
        run_cmd(f"xfconf-query -c xfwm4 -p /general/theme -s '{gtk_theme}'")
        run_cmd(f"xfconf-query -c xsettings -p /Net/IconThemeName -s '{icon_theme}'")
        run_cmd(f"xfconf-query -c xfce4-panel -p /panels/dark-mode -s {'true' if dark else 'false'}")

    def set_wallpaper(self, path):
        if not os.path.exists(path):
            return
        props = get_cmd_output("xfconf-query -c xfce4-desktop -l | grep last-image").splitlines()
        for prop in props:
            run_cmd(f"xfconf-query -c xfce4-desktop -p '{prop}' -s '{path}'")

    def choose_custom_wallpaper(self, _widget):
        dialog = Gtk.FileChooserDialog(
            title="Hintergrundbild auswählen",
            parent=self,
            action=Gtk.FileChooserAction.OPEN,
        )
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        if dialog.run() == Gtk.ResponseType.OK:
            self.set_wallpaper(dialog.get_filename())
        dialog.destroy()

    def set_window_buttons(self, xfwm_layout, gtk_layout):
        run_cmd(f"xfconf-query -c xfwm4 -p /general/button_layout -s '{xfwm_layout}'")
        run_cmd(f"xfconf-query -c xsettings -p /Gtk/DecorationLayout -s '{gtk_layout}'")

    def on_dock_size_changed(self, scale):
        size = int(scale.get_value())
        run_cmd(f"gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ icon-size {size}")

    def on_dock_zoom_toggled(self, _switch, state):
        run_cmd(
            f"gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ zoom-enabled {'true' if state else 'false'}"
        )

    def on_dock_hide_toggled(self, _switch, state):
        mode = "'intelligent'" if state else "'none'"
        run_cmd(f"gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ hide-mode {mode}")

    def on_compositor_toggled(self, _switch, state):
        if state:
            run_cmd('picom --config "$HOME/.config/picom/picom.conf" -b')
        else:
            run_cmd("pkill -x picom")

    def on_widgets_toggled(self, _switch, state):
        if state:
            subprocess.Popen(["/usr/local/bin/aura-widgets"])
        else:
            run_cmd("pkill -f aura-widgets")

    def on_dnd_toggled(self, _switch, state):
        run_cmd(f"xfconf-query -c xfce4-notifyd -p /do-not-disturb -n -t bool -s {'true' if state else 'false'}")

    def on_gaming_toggled(self, _switch, state):
        if state:
            run_cmd("pkill -x picom")
            run_cmd("xfconf-query -c xfce4-notifyd -p /do-not-disturb -n -t bool -s true")
        else:
            run_cmd('picom --config "$HOME/.config/picom/picom.conf" -b')
            run_cmd("xfconf-query -c xfce4-notifyd -p /do-not-disturb -n -t bool -s false")


if __name__ == "__main__":
    win = AuraCustomizeWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
