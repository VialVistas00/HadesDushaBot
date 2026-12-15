# -*- coding: utf-8 -*-
"""在虚拟机上跑 GGUF 转换：base -> f16 -> q4_k_m，再转 LoRA。
用 subprocess.Popen 后台跑，日志落盘，不被 SSH 断开影响。
"""
import os, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PY = r'C:\Users\HPCT\tools\python\python.exe'
WORK = r'D:\models\gguf'
MODEL = r'D:\models\Qwen2.5-7B-Instruct'
ADAPTER = r'D:\models\hades-lora-v3'
LLAMA = r'C:\Users\HPCT\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe'

INNER = r'''
import os, subprocess, sys, time
PY = r"{PY}"
WORK = r"{WORK}"
MODEL = r"{MODEL}"
ADAPTER = r"{ADAPTER}"
LLAMA = r"{LLAMA}"
LOG = os.path.join(WORK, "convert.log")

def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(m + "\n")
    print(m, flush=True)

def run(args, t=3600):
    log("  $ " + " ".join(args[:3]) + " ...")
    r = subprocess.run(args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=t)
    tail = ((r.stdout or "") + (r.stderr or ""))[-800:]
    log("  rc=%d" % r.returncode)
    log("  " + tail.replace("\n", "\n  "))
    return r.returncode

log("=== start %s ===" % time.strftime("%H:%M:%S"))

f16 = os.path.join(WORK, "base-f16.gguf")
q4 = os.path.join(WORK, "base-q4km.gguf")
lora_f16 = os.path.join(WORK, "hades-lora-f16.gguf")
lora_q8 = os.path.join(WORK, "hades-lora-q8.gguf")

if not os.path.exists(f16) and not os.path.exists(q4):
    log("[1] base -> f16 GGUF（15G，最久）")
    rc = run([PY, os.path.join(WORK, "convert_hf_to_gguf.py"), MODEL,
              "--outfile", f16, "--outtype", "f16"])
    if rc != 0:
        log("!!! f16 转换失败，终止"); sys.exit(1)
    log("  f16 = %.1f GB" % (os.path.getsize(f16) / 2**30))
else:
    log("[1] 跳过（已存在）")

if not os.path.exists(q4):
    log("[2] 量化到 Q4_K_M")
    run([os.path.join(LLAMA, "llama-quantize.exe"), f16, q4, "Q4_K_M"])
    if os.path.exists(q4):
        log("  q4 = %.2f GB" % (os.path.getsize(q4) / 2**30))
        log("  删掉 f16 省空间")
        os.remove(f16)
else:
    log("[2] 跳过（已存在）")

if not os.path.exists(lora_q8):
    log("[3] LoRA -> GGUF")
    rc = run([PY, os.path.join(WORK, "convert_lora_to_gguf.py"), ADAPTER,
              "--base", MODEL, "--outfile", lora_f16])
    if rc == 0 and os.path.exists(lora_f16):
        log("[4] LoRA 量化 Q8_0")
        run([os.path.join(LLAMA, "llama-quantize.exe"), lora_f16, lora_q8, "Q8_0"])
        if os.path.exists(lora_q8):
            log("  lora q8 = %.1f MB" % (os.path.getsize(lora_q8) / 1048576))
            os.remove(lora_f16)
else:
    log("[3] 跳过（已存在）")

log("=== 产物 ===")
for f in (q4, lora_q8):
    log("  %s  %s" % ("OK " if os.path.exists(f) else "缺 ", f))
log("READY")
'''.format(PY=PY, WORK=WORK, MODEL=MODEL, ADAPTER=ADAPTER, LLAMA=LLAMA)

script_path = os.path.join(WORK, 'do_convert.py')
with open(script_path, 'w', encoding='utf-8') as f:
    f.write(INNER)

# 清旧日志
lp = os.path.join(WORK, 'convert.log')
if os.path.exists(lp):
    os.remove(lp)

# 后台启动
DETACHED = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
p = subprocess.Popen([PY, script_path], cwd=WORK,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=DETACHED)
print('已后台启动 pid=%d，日志 %s' % (p.pid, lp))
