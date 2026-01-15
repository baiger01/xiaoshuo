@echo off
chcp 65001 >nul
title AI小说生成器
cd /d "%~dp0"
call venv\Scripts\activate.bat
python main.py
pause
