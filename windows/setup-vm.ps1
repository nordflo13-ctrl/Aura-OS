<#
.SYNOPSIS
    Erstellt und startet eine VirtualBox-VM zum Testen von AuraOS (.iso).
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\windows\setup-vm.ps1 -IsoPath ".\output\AuraOS-1.0-amd64.iso"
#>
param(
    [Parameter(Mandatory=$false)]
    [string]$IsoPath = "",

    [string]$VmName = "AuraOS-Test",
    [int]$MemoryMB = 4096,
    [int]$CpuCount = 2,
    [int]$DiskSizeMB = 30720
)

$ErrorActionPreference = "Stop"

Write-Host "=== AuraOS VirtualBox VM Setup ===" -ForegroundColor Cyan

# 1. VirtualBox suchen oder über winget installieren
$vboxManage = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
if (-not (Test-Path $vboxManage)) {
    $cmd = Get-Command VBoxManage -ErrorAction SilentlyContinue
    if ($cmd) {
        $vboxManage = $cmd.Source
    } else {
        Write-Host "VirtualBox wurde nicht gefunden." -ForegroundColor Yellow
        $answer = Read-Host "Soll VirtualBox jetzt automatisch über winget installiert werden? (j/n)"
        if ($answer -match "^[jJyY]") {
            Write-Host "Installiere Oracle VirtualBox via winget..." -ForegroundColor Cyan
            winget install --id Oracle.VirtualBox --accept-package-agreements --accept-source-agreements
            if (-not (Test-Path $vboxManage)) {
                Write-Host "Bitte schließe dieses Fenster nach der VirtualBox-Installation und starte das Skript erneut." -ForegroundColor Yellow
                exit 0
            }
        } else {
            Write-Host "Abgebrochen. Bitte installiere VirtualBox manuell von https://www.virtualbox.org/" -ForegroundColor Red
            exit 1
        }
    }
}

# 2. ISO-Datei prüfen
if ([string]::IsNullOrWhiteSpace($IsoPath)) {
    $defaultIso = Join-Path (Split-Path $PSScriptRoot -Parent) "output\AuraOS-1.0-amd64.iso"
    if (Test-Path $defaultIso) {
        $IsoPath = $defaultIso
    } else {
        Write-Host "Keine ISO-Datei angegeben und output\AuraOS-1.0-amd64.iso existiert noch nicht." -ForegroundColor Yellow
        Write-Host "Baue zuerst die ISO (siehe README.md) oder gib den Pfad an:" -ForegroundColor Yellow
        Write-Host "  .\windows\setup-vm.ps1 -IsoPath 'C:\Pfad\zur\AuraOS-1.0-amd64.iso'" -ForegroundColor White
        exit 1
    }
}

$IsoFullPath = (Resolve-Path $IsoPath).Path
Write-Host "Verwende ISO: $IsoFullPath" -ForegroundColor Green

# 3. Bestehende VM prüfen
$existingVms = & $vboxManage list vms
if ($existingVms -match "`"$VmName`"") {
    Write-Host "VM '$VmName' existiert bereits. Lege ISO ein und starte..." -ForegroundColor Green
    & $vboxManage storageattach $VmName --storagectl "IDE Controller" --port 0 --device 0 --type dvddrive --medium $IsoFullPath
    & $vboxManage startvm $VmName --type gui
    exit 0
}

# 4. Neue VM erstellen & konfigurieren
Write-Host "Erstelle VM '$VmName' ($MemoryMB MB RAM, $CpuCount CPUs, $($DiskSizeMB / 1024) GB Festplatte)..." -ForegroundColor Cyan

$vmBaseFolder = Join-Path $env:USERPROFILE "VirtualBox VMs\$VmName"
$vdiPath = Join-Path $vmBaseFolder "$VmName.vdi"

& $vboxManage createvm --name $VmName --ostype "Debian_64" --register
& $vboxManage modifyvm $VmName `
    --memory $MemoryMB `
    --cpus $CpuCount `
    --vram 128 `
    --graphicscontroller vmsvga `
    --accelerate3d on `
    --audio-driver dsound `
    --audio-out on `
    --nic1 nat `
    --boot1 dvd --boot2 disk --boot3 none --boot4 none `
    --clipboard-mode bidirectional

# Virtuelle Festplatte & SATA/IDE-Controller
& $vboxManage createmedium disk --filename $vdiPath --size $DiskSizeMB --format VDI
& $vboxManage storagectl $VmName --name "SATA Controller" --add sata --controller IntelAhci
& $vboxManage storageattach $VmName --storagectl "SATA Controller" --port 0 --device 0 --type hdd --medium $vdiPath

& $vboxManage storagectl $VmName --name "IDE Controller" --add ide
& $vboxManage storageattach $VmName --storagectl "IDE Controller" --port 0 --device 0 --type dvddrive --medium $IsoFullPath

Write-Host "Fertig! Starte AuraOS in VirtualBox..." -ForegroundColor Green
& $vboxManage startvm $VmName --type gui
