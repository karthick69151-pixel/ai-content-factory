@echo off
cd /d D:\cline\content-factory
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
pause