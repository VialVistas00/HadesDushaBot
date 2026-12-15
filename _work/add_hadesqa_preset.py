# -*- coding: utf-8 -*-
"""把 hades-qa 加进生成器的 PRESETS，并重新生成它的 patch。

背景：DSH 0.1.7 不扫目录，只认 bundle patch：
  源   C:\\qq-bridge\\dsh\\agent-presets\\hades-qa\\{preset.yml,agent.cordis.yml}
  产物 C:\\qq-bridge\\plugins\\qq-agent-presets\\presets\\hades-qa.patch.yml
       （经 node_modules junction 被 ~/.dsh/profiles 看到）
现有 hades-qa.patch.yml 停在 11-25 13:28，早于我们所有修改 —— 所以 bot 一直用旧 prompt。
"""
import sys, io, os, shutil, datetime, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BS = r"C:\qq-bridge\scripts\build-agent-preset-patches.mjs"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

src = open(BS, encoding="utf-8").read()
old = "export const PRESETS = ['qq-chat', 'qq-chat-v2'];"
new = "export const PRESETS = ['qq-chat', 'qq-chat-v2', 'hades-qa'];"
n = src.count(old)
print("PRESETS 行匹配次数:", n)
if n != 1:
    print("[FAIL] 未唯一匹配，中止")
    sys.exit(1)

bak = BS + ".bak-hadesqa-" + TS
shutil.copy2(BS, bak)
open(BS, "w", encoding="utf-8").write(src.replace(old, new))
print("[OK] 已把 hades-qa 加进 PRESETS | 备份", os.path.basename(bak))

print()
print("=" * 76)
print("跑生成器")
print("=" * 76)
node = r"C:\Program Files\nodejs\node.exe"
p = subprocess.run([node, BS], cwd=r"C:\qq-bridge", capture_output=True)
print(p.stdout.decode("utf-8", errors="replace").strip())
err = p.stderr.decode("utf-8", errors="replace").strip()
if err:
    print("[stderr]", err[:600])
print("exit:", p.returncode)
