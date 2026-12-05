#!/usr/bin/env python3
"""
AuraOS 2.0 Frosted-Glass Desktop Widgets
Renders minimalist macOS/iOS-style Calendar, Analog+Digital Clock, System Pill,
and Center Hero Clock directly on the desktop layer (click-through, ~18 MB RAM).
"""

import calendar
import datetime
import math
import os
import cairo
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

DAYS_DE_SHORT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
DAYS_DE_FULL = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONTHS_DE = [
    "", "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
]


def draw_rounded_rect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def draw_glass_card(cr, x, y, w, h, r=20, alpha=0.76):
    # Soft outer shadow
    draw_rounded_rect(cr, x, y + 4, w, h, r)
    cr.set_source_rgba(0, 0, 0, 0.28)
    cr.fill()

    # Frosted dark glass body
    draw_rounded_rect(cr, x, y, w, h, r)
    grad = cairo.LinearGradient(x, y, x, y + h)
    grad.add_color_stop_rgba(0, 0.13, 0.13, 0.15, alpha)
    grad.add_color_stop_rgba(1, 0.08, 0.08, 0.10, alpha + 0.06)
    cr.set_source(grad)
    cr.fill_preserve()

    # Crisp glass rim highlight
    cr.set_source_rgba(1.0, 1.0, 1.0, 0.16)
    cr.set_line_width(1.2)
    cr.stroke()


def get_ram_percent():
    try:
        info = {}
        with open("/proc/meminfo", "r") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    info[parts[0].rstrip(":")] = int(parts[1])
        total = info.get("MemTotal", 1)
        avail = info.get("MemAvailable", 0)
        used = total - avail
        return int((used / total) * 100), round(used / 1048576, 1), round(total / 1048576, 1)
    except Exception:
        return 0, 0.0, 0.0


def get_battery_text():
    for bat in ("BAT0", "BAT1"):
        cap_path = f"/sys/class/power_supply/{bat}/capacity"
        if os.path.exists(cap_path):
            try:
                with open(cap_path) as f:
                    return f"Akku {f.read().strip()}%"
            except Exception:
                pass
    return "Netzbetrieb"


class AuraDesktopWidgets(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("AuraOS Widgets")
        self.set_decorated(False)
        self.set_app_paintable(True)
        self.set_accept_focus(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.DESKTOP)
        self.set_keep_below(True)
        self.stick()

        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.set_visual(visual)

        self.resize_to_monitor()
        screen.connect("size-changed", lambda *_: self.resize_to_monitor())
        self.connect("draw", self.on_draw)
        self.connect("realize", self.on_realize)

        GLib.timeout_add(1000, self.on_tick)

    def resize_to_monitor(self):
        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        geo = monitor.get_geometry()
        self.move(geo.x, geo.y)
        self.resize(geo.width, geo.height)

    def on_realize(self, _widget):
        # Make window 100% click-through so desktop clicks pass right through
        gdk_win = self.get_window()
        if gdk_win:
            gdk_win.input_shape_combine_region(cairo.Region(), 0, 0)

    def on_tick(self):
        self.queue_draw()
        return True

    def on_draw(self, _widget, cr):
        alloc = self.get_allocation()
        W, H = alloc.width, alloc.height

        # Clear completely transparent
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)

        now = datetime.datetime.now()

        # --- LEFT COLUMN WIDGETS (matching reference aesthetic) ---
        lx = 28
        ly = 48
        card_w = 276

        # 1. CALENDAR WIDGET
        cal_h = 132
        draw_glass_card(cr, lx, ly, card_w, cal_h, r=20, alpha=0.78)
        self.draw_calendar_widget(cr, lx, ly, card_w, cal_h, now)

        # 2. ANALOG + DIGITAL CLOCK WIDGET
        clk_y = ly + cal_h + 14
        clk_h = 104
        draw_glass_card(cr, lx, clk_y, card_w, clk_h, r=20, alpha=0.78)
        self.draw_clock_widget(cr, lx, clk_y, card_w, clk_h, now)

        # 3. MINIMAL SYSTEM STATUS PILL
        sys_y = clk_y + clk_h + 14
        sys_h = 56
        draw_glass_card(cr, lx, sys_y, card_w, sys_h, r=18, alpha=0.68)
        self.draw_system_widget(cr, lx, sys_y, card_w, sys_h)

        # --- CENTER HERO CLOCK (minimal monochrome macOS/iOS centerpiece) ---
        if W >= 900:
            self.draw_center_hero(cr, W, H, now)

        return False

    def draw_calendar_widget(self, cr, x, y, w, h, now):
        # Big Day + Weekday on left
        cr.select_font_face("Cantarell", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(28)
        cr.set_source_rgba(1, 1, 1, 0.95)
        day_str = f"{now.day:02d}"
        cr.move_to(x + 18, y + 42)
        cr.show_text(day_str)

        cr.set_font_size(16)
        cr.set_source_rgba(0.78, 0.78, 0.82, 0.92)
        cr.move_to(x + 62, y + 40)
        cr.show_text(DAYS_DE_SHORT[now.weekday()])

        # Month label below day
        cr.set_font_size(11)
        cr.set_source_rgba(0.65, 0.65, 0.70, 0.85)
        cr.move_to(x + 18, y + 64)
        cr.show_text(MONTHS_DE[now.month])

        # Mini Calendar Grid on right
        gx = x + 114
        gy = y + 24
        col_w = 21
        row_h = 15

        cr.set_font_size(9.5)
        cr.set_source_rgba(0.65, 0.65, 0.70, 0.9)
        for i, d_lbl in enumerate(["M", "D", "M", "D", "F", "S", "S"]):
            cr.move_to(gx + i * col_w + 4, gy)
            cr.show_text(d_lbl)

        cal = calendar.Calendar(firstweekday=0)
        weeks = cal.monthdayscalendar(now.year, now.month)
        cr.set_font_size(9.5)
        for r_idx, week in enumerate(weeks[:6]):
            for c_idx, day_num in enumerate(week):
                if day_num == 0:
                    continue
                cx = gx + c_idx * col_w
                cy = gy + (r_idx + 1) * row_h + 2
                if day_num == now.day:
                    cr.arc(cx + 7.5, cy - 3.2, 7.5, 0, 2 * math.pi)
                    cr.set_source_rgba(1, 1, 1, 0.92)
                    cr.fill()
                    cr.set_source_rgba(0.08, 0.08, 0.10, 1.0)
                else:
                    cr.set_source_rgba(0.92, 0.92, 0.95, 0.88)
                txt = f"{day_num:2d}"
                cr.move_to(cx + 1, cy)
                cr.show_text(txt)

    def draw_clock_widget(self, cr, x, y, w, h, now):
        # White Analog Clock Face on left
        cx = x + 54
        cy = y + h / 2
        radius = 36

        cr.arc(cx, cy, radius, 0, 2 * math.pi)
        cr.set_source_rgba(0.96, 0.96, 0.98, 0.98)
        cr.fill()

        # Hour ticks
        cr.set_source_rgba(0.15, 0.15, 0.18, 0.85)
        for i in range(12):
            ang = i * (math.pi / 6) - math.pi / 2
            inner = radius - (6 if i % 3 == 0 else 4)
            outer = radius - 2
            cr.set_line_width(1.6 if i % 3 == 0 else 1.0)
            cr.move_to(cx + inner * math.cos(ang), cy + inner * math.sin(ang))
            cr.line_to(cx + outer * math.cos(ang), cy + outer * math.sin(ang))
            cr.stroke()

        # Hour hand
        hr_ang = ((now.hour % 12) + now.minute / 60.0) * (math.pi / 6) - math.pi / 2
        cr.set_source_rgba(0.08, 0.08, 0.10, 1.0)
        cr.set_line_width(3.0)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(cx, cy)
        cr.line_to(cx + (radius * 0.50) * math.cos(hr_ang), cy + (radius * 0.50) * math.sin(hr_ang))
        cr.stroke()

        # Minute hand
        min_ang = (now.minute + now.second / 60.0) * (math.pi / 30) - math.pi / 2
        cr.set_line_width(2.2)
        cr.move_to(cx, cy)
        cr.line_to(cx + (radius * 0.72) * math.cos(min_ang), cy + (radius * 0.72) * math.sin(min_ang))
        cr.stroke()

        # Second hand (subtle accent)
        sec_ang = now.second * (math.pi / 30) - math.pi / 2
        cr.set_source_rgba(0.85, 0.25, 0.25, 0.9)
        cr.set_line_width(1.0)
        cr.move_to(cx, cy)
        cr.line_to(cx + (radius * 0.76) * math.cos(sec_ang), cy + (radius * 0.76) * math.sin(sec_ang))
        cr.stroke()

        # Center dot
        cr.arc(cx, cy, 2.5, 0, 2 * math.pi)
        cr.set_source_rgba(0.08, 0.08, 0.10, 1.0)
        cr.fill()

        # Digital time on right
        cr.select_font_face("Cantarell", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(38)
        cr.set_source_rgba(1, 1, 1, 0.94)
        cr.move_to(x + 112, y + h / 2 + 13)
        cr.show_text(now.strftime("%H:%M"))

    def draw_system_widget(self, cr, x, y, w, h):
        pct, used_gb, total_gb = get_ram_percent()
        bat = get_battery_text()

        cr.select_font_face("Cantarell", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(11.5)
        cr.set_source_rgba(0.95, 0.95, 0.97, 0.92)
        cr.move_to(x + 18, y + 24)
        cr.show_text(f"RAM  {used_gb:.1f} / {total_gb:.1f} GB ({pct}%)")

        cr.set_font_size(10.5)
        cr.set_source_rgba(0.72, 0.72, 0.76, 0.88)
        cr.move_to(x + 18, y + 43)
        cr.show_text(f"AuraOS 2.0  •  {bat}")

    def draw_center_hero(self, cr, W, H, now):
        time_str = now.strftime("%H:%M")
        date_str = f"{DAYS_DE_FULL[now.weekday()]}, {now.day}. {MONTHS_DE[now.month]}"

        # Hero Time
        cr.select_font_face("Cantarell", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(64)
        ext = cr.text_extents(time_str)
        tx = (W - ext.width) / 2
        ty = H * 0.42

        # Soft shadow for crisp contrast on monochrome silk
        cr.set_source_rgba(0, 0, 0, 0.30)
        cr.move_to(tx, ty + 2)
        cr.show_text(time_str)

        cr.set_source_rgba(1, 1, 1, 0.95)
        cr.move_to(tx, ty)
        cr.show_text(time_str)

        # Hero Date
        cr.set_font_size(15)
        dext = cr.text_extents(date_str)
        dx = (W - dext.width) / 2
        dy = ty + 28

        cr.set_source_rgba(0, 0, 0, 0.28)
        cr.move_to(dx, dy + 1)
        cr.show_text(date_str)

        cr.set_source_rgba(0.96, 0.96, 0.98, 0.90)
        cr.move_to(dx, dy)
        cr.show_text(date_str)


if __name__ == "__main__":
    win = AuraDesktopWidgets()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
