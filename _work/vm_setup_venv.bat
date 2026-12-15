@echo off
chcp 65001 >nul 2>&1
echo ==== start ==== > D:\venvs\setup.log

echo [1/4] create venv >> D:\venvs\setup.log
C:\Users\HPCT\tools\python\python.exe -m venv D:\venvs\hades-infer >> D:\venvs\setup.log 2>&1
if errorlevel 1 (echo VENV_FAILED >> D:\venvs\setup.log & exit /b 1)

echo [2/4] upgrade pip >> D:\venvs\setup.log
D:\venvs\hades-infer\Scripts\python.exe -m pip install -q --upgrade pip -i https://mirrors.zju.edu.cn/pypi/web/simple >> D:\venvs\setup.log 2>&1

echo [3/4] torch cu124 >> D:\venvs\setup.log
D:\venvs\hades-infer\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cu124 >> D:\venvs\setup.log 2>&1
echo torch_rc=%errorlevel% >> D:\venvs\setup.log

echo [4/4] deps >> D:\venvs\setup.log
D:\venvs\hades-infer\Scripts\python.exe -m pip install -q "transformers>=4.46,<4.48" peft accelerate sentencepiece protobuf -i https://mirrors.zju.edu.cn/pypi/web/simple >> D:\venvs\setup.log 2>&1
echo deps_rc=%errorlevel% >> D:\venvs\setup.log

echo --- versions --- >> D:\venvs\setup.log
D:\venvs\hades-infer\Scripts\python.exe -c "import torch,transformers,peft;print('torch',torch.__version__,'cuda',torch.cuda.is_available());print('tf',transformers.__version__,'peft',peft.__version__)" >> D:\venvs\setup.log 2>&1
echo READY >> D:\venvs\setup.log
