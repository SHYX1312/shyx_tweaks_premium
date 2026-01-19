# ============================================
# SHYX TWEAKS PREMIUM - Bootstrap Installer
# Version: 2.1.0
# ============================================

#Requires -RunAsAdministrator

$ErrorActionPreference = "Stop"

# Configuration
$BaseURL = "https://files.shyxtweaks.com/premium/v2"
$WorkingDir = "$env:ProgramData\SHYX_TWEAKS"
$Executable = "shyx-tweaks-premium.exe"
$ConfigFile = "config.json"
$Presets = @("fps-competitive.json", "battle-royale.json", "tactical.json")
$HashFile = "hashes.sha256"

# Colors for output
$Host.UI.RawUI.ForegroundColor = "Cyan"
Write-Host @"

╔══════════════════════════════════════════════════════════╗
║                SHYX TWEAKS PREMIUM                        ║
║           Competitive Gaming Optimization                 ║
╚══════════════════════════════════════════════════════════╝
"@
$Host.UI.RawUI.ForegroundColor = "White"

# Create working directory
Write-Host "[*] Creating working directory..." -ForegroundColor Yellow
if (-not (Test-Path $WorkingDir)) {
    New-Item -Path $WorkingDir -ItemType Directory -Force | Out-Null
}
Set-Location $WorkingDir

# Function to download files with progress
function Download-File {
    param(
        [string]$Url,
        [string]$OutputPath,
        [string]$Description
    )
    
    Write-Host "[*] Downloading $Description..." -ForegroundColor Yellow
    try {
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -Uri $Url -OutFile $OutputPath -UseBasicParsing
        Write-Host "[+] Downloaded: $OutputPath" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "[-] Failed to download $Description" -ForegroundColor Red
        Write-Host "Error: $_" -ForegroundColor Red
        return $false
    }
}

# Download main executable
$exeUrl = "$BaseURL/release/$Executable"
if (-not (Download-File -Url $exeUrl -OutputPath $Executable -Description "Main Application")) {
    exit 1
}

# Download configuration file
$configUrl = "$BaseURL/release/$ConfigFile"
if (-not (Download-File -Url $configUrl -OutputPath $ConfigFile -Description "Configuration")) {
    exit 1
}

# Download preset files
Write-Host "[*] Downloading presets..." -ForegroundColor Yellow
foreach ($preset in $Presets) {
    $presetUrl = "$BaseURL/presets/$preset"
    if (-not (Download-File -Url $presetUrl -OutputPath $preset -Description "Preset: $preset")) {
        Write-Host "[!] Warning: Failed to download preset $preset" -ForegroundColor Yellow
    }
}

# Download hash file for verification
$hashUrl = "$BaseURL/release/$HashFile"
if (Download-File -Url $hashUrl -OutputPath $HashFile -Description "Hash Verification")) {
    Write-Host "[*] Verifying file integrity..." -ForegroundColor Yellow
    
    # Read hash file
    $hashes = Get-Content $HashFile
    $allValid = $true
    
    foreach ($line in $hashes) {
        $expectedHash, $file = $line -split '\s+', 2
        if (Test-Path $file) {
            $actualHash = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower()
            if ($actualHash -eq $expectedHash.ToLower()) {
                Write-Host "[+] Verified: $file" -ForegroundColor Green
            }
            else {
                Write-Host "[-] Hash mismatch: $file" -ForegroundColor Red
                $allValid = $false
            }
        }
    }
    
    if (-not $allValid) {
        Write-Host "[-] Integrity check failed. Aborting." -ForegroundColor Red
        exit 1
    }
    Write-Host "[+] All files verified successfully" -ForegroundColor Green
}

# Launch application
Write-Host "[*] Launching SHYX TWEAKS PREMIUM..." -ForegroundColor Yellow
Write-Host "[!] Note: No tweaks will be applied automatically." -ForegroundColor Cyan
Write-Host "[!] You must manually select and apply tweaks in the GUI." -ForegroundColor Cyan
Write-Host ""

try {
    Start-Process -FilePath ".\$Executable" -Wait
    Write-Host "[+] Application closed." -ForegroundColor Green
}
catch {
    Write-Host "[-] Failed to launch application: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Working directory: $WorkingDir" -ForegroundColor Gray
Write-Host "To run again, execute: .\$Executable" -ForegroundColor Gray
Write-Host ""
pause