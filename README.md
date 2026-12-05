# AuraOS — Clean macOS-Style Linux mit iPhone-Customizations

AuraOS ist ein extrem leichtgewichtiges Linux-Betriebssystem auf **Debian 12 (Bookworm) + XFCE**-Basis, designed für schwächere Laptops (~450–550 MB RAM im Leerlauf).

## Highlights
- **macOS-Look (Clean & Minimal):** Transluzente obere Menüleiste, schwebendes Dock (Plank), Fenster-Buttons links (Schließen/Minimieren/Maximieren), Spotlight-Suche (`Alt+Space` / `Super+Space`).
- **iPhone-Customizations („Aura Customize“ App):**
  - Lockscreen-Uhr (Schriftart, Farbe, Position) & Wallpaper anpassen
  - Light / Dark Mode & iOS-Akzentfarben
  - Dock-Größe, Zoom & Auto-Hide
  - **Fokus-Modi:** *Gaming-Modus* (deaktiviert Effekte für max. FPS + aktiviert GameMode), *Nicht stören*, *Energiesparmodus*
- **Gaming & Alltag direkt dabei:** Steam (inkl. 32-Bit-Support & GameMode), Discord, Firefox, PipeWire Audio & breite Laptop-WLAN-Treiber.
- **Bootbare `.iso`-Datei** mit grafischem Installer (**Calamares**) — perfekt zum Testen in einer VM (VirtualBox) und später per USB-Stick auf dem Test-Laptop!

---

## Schnellstart: So bekommst du deine `.iso` & startest die VM

### Schritt 1: Die `.iso`-Datei bauen (2 einfache Wege)

#### Weg A (Am einfachsten auf Windows — ohne Linux-Installation): GitHub Actions
1. Erstelle ein kostenloses Repository auf [github.com](https://github.com) und lade diesen Ordner hoch.
2. Öffne im Repository den Tab **Actions** → wähle **Build AuraOS ISO** → klicke **Run workflow**.
3. Nach ca. 10–15 Minuten kannst du die fertige `AuraOS-1.0-amd64.iso` direkt unter **Artifacts** herunterladen.

#### Weg B (Lokal auf Windows mit WSL2):
1. Öffne PowerShell als Administrator und führe aus:
   ```powershell
   wsl --install -d Debian
   ```
   (Danach PC einmal neu starten und Benutzername/Passwort in Debian vergeben.)
2. Starte Debian im Startmenü und führe aus:
   ```bash
   cd /mnt/c/Users/nordf/.gemini/antigravity/scratch/aura-os
   chmod +x build-iso.sh
   sudo ./build-iso.sh
   ```
3. Die fertige ISO liegt danach im Ordner `output/AuraOS-1.0-amd64.iso`.

---

### Schritt 2: In einer VM testen (VirtualBox)

Führe einfach das mitgelieferte PowerShell-Skript aus — es installiert auf Wunsch VirtualBox und richtet die komplette VM automatisch für dich ein:

```powershell
powershell -ExecutionPolicy Bypass -File .\windows\setup-vm.ps1 -IsoPath ".\output\AuraOS-1.0-amd64.iso"
```

Das Skript erstellt eine VM namens **AuraOS-Test** (4 GB RAM, 2–4 CPU-Kerne, 30 GB virtuelle Festplatte, 128 MB Grafikspeicher) und startet sie direkt von deiner `.iso`-Datei.

---

### Schritt 3: Später auf dem echten Test-Laptop installieren
1. Lade **Rufus** oder **Ventoy** herunter.
2. Schreibe `AuraOS-1.0-amd64.iso` auf einen USB-Stick (mind. 4 GB).
3. Starte den Laptop vom USB-Stick, teste AuraOS im Live-Modus und klicke auf dem Desktop auf **„AuraOS installieren“**.
