@echo off
cd /d C:\qq-bridge
"C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" web --port 3080 --host 127.0.0.1 --no-open > C:\qq-bridge\logs\dshweb.out 2>&1
