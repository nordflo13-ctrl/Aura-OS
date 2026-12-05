#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# AuraOS 1.0 ISO Builder (Debian 12 Bookworm + Lightweight XFCE macOS/iOS Style)
# ==============================================================================

if [[ "${EUID}" -ne 0 ]]; then
  echo "Bitte mit sudo ausführen: sudo ./build-iso.sh"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="${SCRIPT_DIR}/build"
OUT_DIR="${SCRIPT_DIR}/output"
ISO_NAME="AuraOS-1.0-amd64.iso"

echo "==> [1/6] Installiere Build-Werkzeuge (live-build)..."
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y live-build debootstrap debian-archive-keyring squashfs-tools xorriso syslinux-utils isolinux git curl ca-certificates

echo "==> [2/6] Bereite Build-Verzeichnis vor..."
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}" "${OUT_DIR}"
cd "${BUILD_DIR}"

echo "==> [3/6] Konfiguriere Debian 12 Live-System..."
lb config \
  --mode debian \
  --distribution bookworm \
  --architectures amd64 \
  --archive-areas "main contrib non-free non-free-firmware" \
  --mirror-bootstrap "http://deb.debian.org/debian/" \
  --mirror-chroot "http://deb.debian.org/debian/" \
  --mirror-binary "http://deb.debian.org/debian/" \
  --mirror-chroot-security "http://security.debian.org/debian-security/" \
  --mirror-binary-security "http://security.debian.org/debian-security/" \
  --keyring-packages debian-archive-keyring \
  --debian-installer none \
  --iso-application "AuraOS 1.0" \
  --iso-publisher "AuraOS" \
  --iso-volume "AURAOS_1_0" \
  --bootappend-live "boot=live components quiet splash locales=de_DE.UTF-8 keyboard-layouts=de" \
  --binary-images iso-hybrid \
  --memtest none \
  --win32-loader false \
  --apt-recommends true

echo "==> [4/6] Definiere leichtgewichtige Paketliste..."
mkdir -p config/package-lists
cat <<'EOF' > config/package-lists/auraos.list.chroot
# Basis & Desktop (extrem leichtgewichtig: ~450-550 MB RAM)
xfce4
xfce4-whiskermenu-plugin
xfce4-pulseaudio-plugin
xfce4-power-manager
xfce4-notifyd
xfce4-screenshooter
xfce4-terminal
thunar
thunar-archive-plugin
file-roller
lightdm
lightdm-gtk-greeter
lightdm-gtk-greeter-settings

# macOS Look & iPhone-Anpassungen
plank
rofi
picom
fonts-cantarell
fonts-roboto
fonts-jetbrains-mono
python3-gi
python3-cairo
gir1.2-gtk-3.0
gtk2-engines-murrine
gnome-themes-extra
libxml2-utils
librsvg2-bin
sassc
curl
git
wget
ca-certificates

# Audio, Netzwerk & Laptop-Treiber
pipewire-audio
wireplumber
network-manager-gnome
blueman
firmware-linux-free
firmware-iwlwifi
firmware-realtek
firmware-misc-nonfree

# Alltag & Gaming-Grundlage
firefox-esr
gamemode
mesa-vulkan-drivers
libgl1-mesa-dri

# Grafischer Installer (Calamares) & Live-Tools
calamares
calamares-settings-debian
sudo
xdg-user-dirs
EOF

echo "==> [5/6] Kopiere AuraOS-Konfigurationen, Wallpaper & Aura Customize..."
mkdir -p config/includes.chroot/etc/skel
mkdir -p config/includes.chroot/usr/share/backgrounds/auraos
mkdir -p config/includes.chroot/usr/local/bin
mkdir -p config/includes.chroot/usr/share/applications
mkdir -p config/includes.chroot/etc/lightdm
mkdir -p config/includes.chroot/etc/dconf/db/local.d
mkdir -p config/includes.chroot/etc/dconf/profile
mkdir -p config/includes.chroot/usr/share/plank/themes/AuraGlass

cp -r "${SCRIPT_DIR}/config/skel/." config/includes.chroot/etc/skel/
cp -r "${SCRIPT_DIR}/config/wallpapers/." config/includes.chroot/usr/share/backgrounds/auraos/
cp "${SCRIPT_DIR}/config/system/lightdm-gtk-greeter.conf" config/includes.chroot/etc/lightdm/lightdm-gtk-greeter.conf
cp "${SCRIPT_DIR}/config/system/plank-themes/AuraGlass/dock.theme" config/includes.chroot/usr/share/plank/themes/AuraGlass/dock.theme

cp "${SCRIPT_DIR}/aura-customize/aura-customize.py" config/includes.chroot/usr/local/bin/aura-customize
cp "${SCRIPT_DIR}/aura-customize/aura-widgets.py" config/includes.chroot/usr/local/bin/aura-widgets
cp "${SCRIPT_DIR}/aura-customize/aura-apply-desktop.sh" config/includes.chroot/usr/local/bin/aura-apply-desktop
chmod +x config/includes.chroot/usr/local/bin/aura-customize
chmod +x config/includes.chroot/usr/local/bin/aura-widgets
chmod +x config/includes.chroot/usr/local/bin/aura-apply-desktop
cp "${SCRIPT_DIR}/aura-customize/aura-customize.desktop" config/includes.chroot/usr/share/applications/aura-customize.desktop

# Standard-Plank-Dock-Icons (macOS-Dock)
mkdir -p config/includes.chroot/etc/skel/.config/plank/dock1/launchers
cat <<'EOF' > config/includes.chroot/etc/skel/.config/plank/dock1/launchers/thunar.dockitem
[PlankDockItemPreferences]
Launcher=file:///usr/share/applications/thunar.desktop
EOF
cat <<'EOF' > config/includes.chroot/etc/skel/.config/plank/dock1/launchers/firefox-esr.dockitem
[PlankDockItemPreferences]
Launcher=file:///usr/share/applications/firefox-esr.desktop
EOF
cat <<'EOF' > config/includes.chroot/etc/skel/.config/plank/dock1/launchers/steam.dockitem
[PlankDockItemPreferences]
Launcher=file:///usr/share/applications/steam.desktop
EOF
cat <<'EOF' > config/includes.chroot/etc/skel/.config/plank/dock1/launchers/discord.dockitem
[PlankDockItemPreferences]
Launcher=file:///usr/share/applications/discord.desktop
EOF
cat <<'EOF' > config/includes.chroot/etc/skel/.config/plank/dock1/launchers/aura-customize.dockitem
[PlankDockItemPreferences]
Launcher=file:///usr/share/applications/aura-customize.desktop
EOF
cat <<'EOF' > config/includes.chroot/etc/skel/.config/plank/dock1/launchers/xfce4-terminal.dockitem
[PlankDockItemPreferences]
Launcher=file:///usr/share/applications/xfce4-terminal.desktop
EOF

# Plank Standard-Einstellungen via dconf (Zoom an, Clean Theme, 42px)
cat <<'EOF' > config/includes.chroot/etc/dconf/profile/user
user-db:user
system-db:local
EOF

cat <<'EOF' > config/includes.chroot/etc/dconf/db/local.d/01-auraos-plank
[net/launchpad/plank/docks/dock1]
icon-size=44
zoom-enabled=true
zoom-percent=135
hide-mode='none'
position='bottom'
theme='AuraGlass'
dock-items=['thunar.dockitem', 'firefox-esr.dockitem', 'steam.dockitem', 'discord.dockitem', 'aura-customize.dockitem', 'xfce4-terminal.dockitem']
EOF

# Chroot-Hook: WhiteSur macOS Themes, Steam (32-Bit) & Discord installieren
mkdir -p config/hooks/live
cat <<'EOF' > config/hooks/live/0100-auraos-setup.hook.chroot
#!/usr/bin/env bash
set -e

echo "[AuraOS Hook] Aktiviere 32-Bit-Architektur für Steam..."
dpkg --add-architecture i386
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y steam-installer libgl1-mesa-dri:i386 mesa-vulkan-drivers:i386 || true

echo "[AuraOS Hook] Installiere Discord..."
curl -fsSL "https://discord.com/api/download?platform=linux&format=deb" -o /tmp/discord.deb || true
if [[ -s /tmp/discord.deb ]]; then
  DEBIAN_FRONTEND=noninteractive apt-get install -y /tmp/discord.deb || apt-get install -f -y
  rm -f /tmp/discord.deb
fi

echo "[AuraOS Hook] Installiere WhiteSur macOS GTK & Icon Theme..."
git clone --depth=1 https://github.com/vinceliuice/WhiteSur-gtk-theme.git /tmp/WhiteSur-gtk-theme
/tmp/WhiteSur-gtk-theme/install.sh -d /usr/share/themes -c Dark -c Light -o normal || true
rm -rf /tmp/WhiteSur-gtk-theme

git clone --depth=1 https://github.com/vinceliuice/WhiteSur-icon-theme.git /tmp/WhiteSur-icon-theme
/tmp/WhiteSur-icon-theme/install.sh -d /usr/share/icons || true
rm -rf /tmp/WhiteSur-icon-theme

echo "[AuraOS Hook] Setze Standard-Hintergrund (Aura Silk), verstecke Desktop-Icons & aktualisiere dconf..."
mkdir -p /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml
cat <<'XML' > /etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="desktop-icons" type="empty">
    <property name="style" type="int" value="0"/>
  </property>
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
      <property name="monitor0" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/auraos/aura-silk.jpg"/>
          <property name="image-style" type="int" value="5"/>
        </property>
      </property>
      <property name="monitorVirtual1" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/auraos/aura-silk.jpg"/>
          <property name="image-style" type="int" value="5"/>
        </property>
      </property>
      <property name="monitorVirtual-1" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/auraos/aura-silk.jpg"/>
          <property name="image-style" type="int" value="5"/>
        </property>
      </property>
      <property name="monitorVGA-1" type="empty">
        <property name="workspace0" type="empty">
          <property name="last-image" type="string" value="/usr/share/backgrounds/auraos/aura-silk.jpg"/>
          <property name="image-style" type="int" value="5"/>
        </property>
      </property>
    </property>
  </property>
</channel>
XML

dconf update || true
apt-get clean
EOF
chmod +x config/hooks/live/0100-auraos-setup.hook.chroot

echo "==> [6/6] Baue bootbare ISO-Datei (dauert ca. 10-15 Minuten)..."
lb build

BUILT_ISO="$(find "${BUILD_DIR}" -maxdepth 1 -name "*.iso" | head -n 1)"
if [[ -z "${BUILT_ISO}" ]]; then
  echo "FEHLER: Keine ISO-Datei wurde erzeugt."
  exit 1
fi

mv "${BUILT_ISO}" "${OUT_DIR}/${ISO_NAME}"
echo "=============================================================="
echo "FERTIG! Deine AuraOS ISO liegt hier:"
echo "  ${OUT_DIR}/${ISO_NAME}"
echo "=============================================================="
