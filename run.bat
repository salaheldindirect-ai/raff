@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo Starting Raff (رفّ المحفوظات) at http://127.0.0.1:8000 ...
.venv\Scripts\python.exe raff.py serve --host 127.0.0.1 --port 8000
