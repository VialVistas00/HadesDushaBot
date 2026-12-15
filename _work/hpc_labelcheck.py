import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 立刻停掉 556（避免继续空转）===")
print(run("scancel 556 2>&1; sleep 3; squeue -u $USER -h -o '%T' || echo '队列空'"))

print("\n=== 验证 labels 是否真的全 -100 ===")
script = '''
import json, os
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("/home/cyp/models/Qwen2.5-7B-Instruct")
persona = open("/home/cyp/hades/train/persona.txt", encoding="utf-8").read().strip()
rec = json.loads(open("/home/cyp/hades/train/train_clean.jsonl", encoding="utf-8").readline())
msgs = [{"role":"system","content":persona},
        {"role":"user","content":rec["question"]},
        {"role":"assistant","content":rec["answer"]}]
full = tok.apply_chat_template(msgs, tokenize=False)
prompt = tok.apply_chat_template(msgs[:2], tokenize=False, add_generation_prompt=True)
MAX=1536
ids = tok(full, truncation=True, max_length=MAX)["input_ids"]
pids = tok(prompt, truncation=True, max_length=MAX)["input_ids"]
labels = [-100]*len(pids) + ids[len(pids):]
print("persona 字符:", len(persona))
print("prompt token（未截断）:", len(tok(prompt)["input_ids"]))
print("full   token（未截断）:", len(tok(full)["input_ids"]))
print("截断后 ids:", len(ids), " pids:", len(pids))
print("labels 长度:", len(labels))
trained = sum(1 for x in labels if x != -100)
print("有梯度的 label 数:", trained, "  <<< 0 就是全空转")
'''
open("/tmp/chk.py","w").write(script)
print(run("cd ~ && source ~/.venv-hades/bin/activate && python /tmp/chk.py 2>&1 | tail -12"))
c.close()
