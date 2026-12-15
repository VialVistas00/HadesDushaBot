import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "vm_verify_v2.py"), "/home/cyp/hades/train/verify_v2.py")
sftp.close()
import re
for i in range(10):
    time.sleep(45)
    sp = run("tr '\\r' '\\n' < ~/hades/train/slurm-v2-558.err 2>/dev/null | grep -E '/2543|s/it' | tail -1")
    st = run("squeue -u $USER -h -o '%T'").strip() or "结束"
    m = re.search(r'(\d+)/(\d+) \[([\d:]+)<([\d:]+),\s+([\d.]+)s/it\]', sp or "")
    if m:
        print("[%dm] 步 %s/%s 剩余 %s 速度 %ss/it" % ((i+1)*45//60+1, m.group(1), m.group(2), m.group(4), m.group(5)))
    else:
        print("[%ds] 队列=%s  %s" % ((i+1)*45, st, (sp or "")[-70:]))
    if st == "结束": break
c.close()
