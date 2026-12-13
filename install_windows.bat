@echo off
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
if not exist .env copy .env.example .env
echo Kurulum tamamlandi. .env dosyasina TG_API_ID ve TG_API_HASH girin.
echo Baslatmak icin: py main.py
pause
