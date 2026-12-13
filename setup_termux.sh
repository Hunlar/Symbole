#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
pkg update -y
pkg install -y git python
if [ ! -d "$HOME/BOZKURT-USER-BOT" ]; then
  git clone https://github.com/Hunlar/Symbole.git "$HOME/BOZKURT-USER-BOT"
fi
cd "$HOME/BOZKURT-USER-BOT"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
echo
echo "BOZKURT indirildi ve bağımlılıklar kuruldu."
echo "Ayarlar: nano .env"
echo "Başlat: cd ~/BOZKURT-USER-BOT && python main.py"
