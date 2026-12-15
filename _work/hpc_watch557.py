import sys, time, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

for i in range(14):
    time.sleep(25)
    st = run("squeue -u $USER -h -o '%T'").strip() or "结束"
    log = run("cat ~/hades/train/slurm-557.log 2>/dev/null")
    # 关键行
    keys = [l for l in log.splitlines() if any(k in l for k in
            ("样本:","平均长度","token 化完成","trainable params","Error","error","Traceback"))]
    sp = run("tr '\\r' '\\n' < ~/hades/train/slurm-557.err 2>/dev/null | grep -E '/[0-9]+.*it' | tail -1")
    print("[%3ds] 队列=%s" % ((i+1)*25, st))
    for k in keys[-3:]:
        print("     ", k[:130])
    if sp:
        m = re.search(r'(\d+)/(\d+) \[([\d:]+)<([\d:]+),\s+([\d.]+)s/it\]', sp)
        if m:
            print("      步 %s/%s  剩余 %s  速度 %ss/it" % (m.group(1), m.group(2), m.group(4), m.group(5)))
    if "Traceback" in log or (sp and 's/it' in sp):
        if sp: break
c.close()
