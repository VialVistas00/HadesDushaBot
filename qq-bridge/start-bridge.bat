@echo off
cd /d C:\qq-bridge
set NODE_PATH=C:\qq-bridge\node_modules
"C:\Program Files\nodejs\node.exe" src\bridge.js > C:\qq-bridge\logs\bridge.out 2>&1
