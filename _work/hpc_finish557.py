import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

for i in range(16):
    time.sleep(30)
    st = run("squeue -u $USER -h -o '%T'").strip() or "结束"
    sp = run("tr '\\r' '\\n' < ~/hades/train/slurm-557.err 2>/dev/null | grep -E '/189.*it' | tail -1")
    print("[%3ds] 队列=%s  %s" % ((i+1)*30, st, sp[-60:] if sp else ""))
    if st == "结束":
        break

print("\n=== 训练输出（loss + 推理验证）===")
print(run("cat ~/hades/train/slurm-557.log 2>/dev/null | tail -50")[:3000])
c.close()
