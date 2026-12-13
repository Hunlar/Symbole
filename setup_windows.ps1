$ErrorActionPreference = "Stop"
$Root = Join-Path $HOME "BOZKURT-USER-BOT"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git bulunamadı. Git for Windows kurup bu dosyayı yeniden çalıştırın."
}
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python bulunamadı. Python 3.10+ kurup bu dosyayı yeniden çalıştırın."
}
if (-not (Test-Path $Root)) {
    git clone https://github.com/Hunlar/Symbole.git $Root
}
Set-Location $Root
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }
Write-Host "Kurulum tamamlandı. .env dosyasını düzenleyin, ardından py main.py çalıştırın."
