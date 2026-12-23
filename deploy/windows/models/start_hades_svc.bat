@echo off
chcp 65001 >nul 2>&1
cd /d D:\models
D:\venvs\hades-infer\Scripts\python.exe hades_service.py > D:\models\service.log 2>&1
