import sys, os, time, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "vm_verify_v3.py"), "/home/cyp/hades/train/verify_v3.py")
sftp.close()
for i in range(20):
    time.sleep(60)
    st = run("squeue -u $USER -h -o '%T'").strip() or "结束"
    sp = run("tr '\\r' '\\n' < ~/hades/train/slurm-v3-559.err 2>/dev/null | grep -E '/1018|s/it' | tail -1")
    m = re.search(r'(\d+)/(\d+) \[([\d:]+)<([\d:]+),\s+([\d.]+)s/it\]', sp or "")
    if m:
        print("[%2dm] 步 %s/%s 剩余 %s 速度 %ss/it" % (i+1, m.group(1), m.group(2), m.group(4), m.group(5)))
    else:
        print("[%2dm] 队列=%s %s" % (i+1, st, (sp or "")[-60:]))
    if st == "结束": break
print("\n=== 训练尾部 ===")
print(run("tail -20 ~/hades/train/slurm-v3-559.log 2>/dev/null")[:1800])
c.close()
