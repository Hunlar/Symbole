#!/data/data/com.termux/files/usr/bin/bash
set -e
pkg update -y
pkg install -y python git
python -m pip install --upgrade pip
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
echo "Kurulum tamamlandı. nano .env ile TG_API_ID ve TG_API_HASH girin."
echo "Başlatmak için: python main.py"
