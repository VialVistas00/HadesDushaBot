@echo off
chcp 65001 >nul 2>&1
REM 杜莎推理服务（llama.cpp server + LoRA）
set LLAMA=C:\Users\HPCT\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe
set MODEL=D:\models\gguf\base-q4km.gguf
set LORA=D:\models\gguf\hades-lora-q8.gguf

echo ==== 启动 $(date) ==== > D:\models\llama.log

REM 4090 全部 offload（-ngl 99），上下文 4096，OpenAI 兼容接口
"%LLAMA%\llama-server.exe" ^
  --model "%MODEL%" ^
  --lora "%LORA%" ^
  -ngl 99 ^
  -c 4096 ^
  --host 0.0.0.0 ^
  --port 8090 ^
  --threads 16 ^
  --jinja ^
  >> D:\models\llama.log 2>&1
