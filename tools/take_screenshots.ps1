# Saves laptop (1280px) and phone (375px) screenshots of the running app to docs\screenshots.
# Start the server first, then run from the project folder:
#   powershell -ExecutionPolicy Bypass -File tools\take_screenshots.ps1
#
# How it works: headless Microsoft Edge opens each page and saves a PNG.
# Headless Edge cannot make its window narrower than ~500px, so phone shots load the page
# inside a 375px-wide frame and the image is cropped to 375px.
# "Reduced motion" is switched on so pop-in tiles are captured fully visible.
param([string]$OutDir = (Join-Path $PSScriptRoot "..\docs\screenshots"))
$ErrorActionPreference = "Continue"   # Edge prints harmless warnings on stderr
Add-Type -AssemblyName System.Drawing

$edge = @("C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
          "C:\Program Files\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $edge) { Write-Error "Microsoft Edge not found."; exit 1 }
New-Item -ItemType Directory -Force $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
$temp = $env:TEMP
$flags = @("--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-prefers-reduced-motion", "--timeout=3000")

function Save-Shot($name, $url, $width, $height) {
    & $edge @flags "--window-size=$width,$height" "--screenshot=$OutDir\$name" $url 2>$null | Out-Null
}

function Save-PhoneShot($name, $url, $height) {
    $frame = Join-Path $temp "campusproof-phone-$name.html"
    "<!doctype html><html><body style='margin:0;background:#fff'><iframe src='$url' style='border:0;width:375px;height:${height}px;display:block'></iframe></body></html>" |
        Set-Content -Path $frame -Encoding utf8
    $raw = Join-Path $temp "campusproof-raw-$name"
    & $edge @flags "--window-size=600,$height" "--screenshot=$raw" ("file:///" + ($frame -replace '\\', '/')) 2>$null | Out-Null
    $image = [System.Drawing.Image]::FromFile($raw)
    $crop = New-Object System.Drawing.Bitmap 375, $height
    $graphics = [System.Drawing.Graphics]::FromImage($crop)
    $area = New-Object System.Drawing.Rectangle 0, 0, 375, $height
    $graphics.DrawImage($image, $area, $area, [System.Drawing.GraphicsUnit]::Pixel)
    $crop.Save("$OutDir\$name", [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose(); $crop.Dispose(); $image.Dispose()
    Remove-Item $raw, $frame
}

Save-Shot      "home-laptop.png"    "http://127.0.0.1:8000/"                   1280 1250
Save-Shot      "college-laptop.png" "http://127.0.0.1:8000/college/northfield" 1280 3500
Save-PhoneShot "home-phone.png"     "http://127.0.0.1:8000/"                   1850
Save-PhoneShot "college-phone.png"  "http://127.0.0.1:8000/college/northfield" 5450
Get-ChildItem $OutDir -Filter *.png | Select-Object Name, Length
