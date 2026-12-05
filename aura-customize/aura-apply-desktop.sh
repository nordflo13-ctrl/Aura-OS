#!/usr/bin/env bash
# AuraOS 2.0 — Ensures clean macOS/iOS desktop look applies on EVERY monitor & VM!
sleep 2

WALLPAPER="/usr/share/backgrounds/auraos/aura-silk.jpg"

# 1. Hide ALL ugly desktop icons (clean macOS/iPhone homescreen)
xfconf-query -c xfce4-desktop -p /desktop-icons/style -n -t int -s 0 2>/dev/null || true

# 2. Apply Aura Silk wallpaper to EVERY detected monitor
for prop in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep -E "last-image$"); do
    xfconf-query -c xfce4-desktop -p "$prop" -s "$WALLPAPER" 2>/dev/null || true
done
for prop in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep -E "image-style$"); do
    xfconf-query -c xfce4-desktop -p "$prop" -s 5 2>/dev/null || true
done

# 3. Apply clean WhiteSur Dark theme, icons & macOS left window buttons
xfconf-query -c xsettings -p /Net/ThemeName -n -t string -s "WhiteSur-Dark" 2>/dev/null || true
xfconf-query -c xsettings -p /Net/IconThemeName -n -t string -s "WhiteSur-dark" 2>/dev/null || true
xfconf-query -c xsettings -p /Gtk/FontName -n -t string -s "Cantarell 10" 2>/dev/null || true
xfconf-query -c xfwm4 -p /general/theme -n -t string -s "WhiteSur-Dark" 2>/dev/null || true
xfconf-query -c xfwm4 -p /general/button_layout -n -t string -s "CHM|" 2>/dev/null || true
xfconf-query -c xfwm4 -p /general/use_compositing -n -t bool -s false 2>/dev/null || true

# 4. Apply Frosted Glass Plank Dock Theme
gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ theme "'AuraGlass'" 2>/dev/null || true
gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ icon-size 44 2>/dev/null || true
gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ zoom-enabled true 2>/dev/null || true
gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ zoom-percent 135 2>/dev/null || true

# 5. Ensure Picom & Aura Widgets are running
pgrep -x picom >/dev/null || picom --config "$HOME/.config/picom/picom.conf" -b 2>/dev/null || true
sleep 1
pgrep -f aura-widgets >/dev/null || /usr/local/bin/aura-widgets &
