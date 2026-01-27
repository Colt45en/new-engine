@echo off
set PYTHONPATH=C:\Users\colte\new-engine;C:\Users\colte\new-engine\backend
py -3.12 -m uvicorn app.main:app --host 127.0.0.1 --port 8010 > uvicorn.log 2>&1
