import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== stdout 里所有含 loss 的行 ===")
print(run("tr '\\r' '\\n' < ~/hades/train/slurm-555.log 2>/dev/null | grep -iE \"loss|epoch|it/s\" | tail -12") or "(无)")
print("\n=== stdout 总行数 ===")
print(run("wc -l < ~/hades/train/slurm-555.log"))
print("\n=== 最新 6 行（原样）===")
print(run("tail -c 900 ~/hades/train/slurm-555.log 2>/dev/null"))
c.close()
