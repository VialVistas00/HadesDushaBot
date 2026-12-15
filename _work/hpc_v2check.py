import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\hades-kb\train", "train_v2.jsonl"), "/home/cyp/hades/train/train_v2.jsonl")
sftp.close()
print("v2 数据已上传")
print(run("wc -l ~/hades/train/train_v2.jsonl"))
print("\n=== 估一下样本长度（决定 epochs）===")
print(run("cd ~ && source ~/.venv-hades/bin/activate && python - <<PY 2>&1 | tail -6\n"
          "import json\n"
          "from transformers import AutoTokenizer\n"
          "tok = AutoTokenizer.from_pretrained('/home/cyp/models/Qwen2.5-7B-Instruct')\n"
          "rows=[json.loads(l) for l in open('/home/cyp/hades/train/train_v2.jsonl',encoding='utf-8')]\n"
          "import random; random.seed(1); s=random.sample(rows,200)\n"
          "L=[]\n"
          "for r in s:\n"
          "    ms=[{'role':'user','content':r['question']},{'role':'assistant','content':r['answer']}]\n"
          "    L.append(len(tok(tok.apply_chat_template(ms,tokenize=False))['input_ids']))\n"
          "L.sort(); print('样本数',len(rows),'  平均',sum(L)//len(L),'  中位',L[len(L)//2],'  P90',L[int(len(L)*0.9)],'  最大',L[-1])\n"
          "PY"))
c.close()
