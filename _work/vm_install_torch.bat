@echo off
chcp 65001 >nul 2>&1
REM 只装 torch（CUDA 版）+ 推理依赖，后台跑，不受 SSH 断开影响
set PY=D:\venvs\hades-infer\Scripts\python.exe
set LOG=D:\venvs\torch.log

echo ==== start ==== > %LOG%

echo [1/2] torch 2.6.0+cu124 (约 2.5G，慢，耐心等) >> %LOG%
%PY% -m pip install torch --index-url https://download.pytorch.org/whl/cu124 >> %LOG% 2>&1
echo torch_rc=%errorlevel% >> %LOG%

echo [2/2] transformers / peft / accelerate / fastapi / uvicorn >> %LOG%
%PY% -m pip install -q "transformers>=4.46,<4.48" peft accelerate sentencepiece protobuf fastapi uvicorn -i https://mirrors.zju.edu.cn/pypi/web/simple >> %LOG% 2>&1
echo deps_rc=%errorlevel% >> %LOG%

echo --- verify --- >> %LOG%
%PY% -c "import torch,transformers,peft,fastapi;print('torch',torch.__version__);print('cuda',torch.cuda.is_available());print('dev',torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-');print('vram',round(torch.cuda.get_device_properties(0).total_memory/2**30,1) if torch.cuda.is_available() else 0);print('tf',transformers.__version__,'peft',peft.__version__)" >> %LOG% 2>&1
echo READY >> %LOG%
