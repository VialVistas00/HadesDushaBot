import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko, os
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

sftp = c.open_sftp()
for name in ("hpc_fixver.sh", "hpc_download.sh"):
    sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", name), "/home/cyp/" + name)
    sftp.chmod("/home/cyp/" + name, 0o755)
sftp.close()
print("脚本已上传")

# 两件事并行：修版本 + 下模型（互不依赖）
run("cd ~ && (setsid bash hpc_fixver.sh > /dev/null 2>&1 < /dev/null &) ; sleep 1; echo fix_started")
time.sleep(2)
run("cd ~ && (setsid bash hpc_download.sh > /dev/null 2>&1 < /dev/null &) ; sleep 1; echo dl_started")
print("两个后台任务已启动")
time.sleep(5)
print("\n--- 修版本日志 ---")
print(run("tail -3 ~/hades_fix.log 2>/dev/null") or "(还没输出)")
print("\n--- 模型下载日志 ---")
print(run("tail -3 ~/hades_dl.log 2>/dev/null") or "(还没输出)")
c.close()
