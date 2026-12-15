import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
sftp = c.open_sftp()
sftp.put(os.path.join(r"D:\数据文件\项目\Hades杜莎bot\_work", "hpc_http_srv.py"), "/home/cyp/hades/hpc_http_srv.py")
sftp.close()
# 用 setsid + 完全脱离，避免 SSH 断开被清理
run("pkill -f hpc_http_srv 2>/dev/null; sleep 1; "
    "cd ~/hades && (setsid nohup python3 hpc_http_srv.py > /tmp/httpsrv.log 2>&1 < /dev/null &) ; sleep 2; echo started")
time.sleep(3)
print("=== 服务状态 ===")
print(run("ps aux | grep '[h]pc_http_srv' | head -2"))
print(run("cat /tmp/httpsrv.log 2>/dev/null | head -3"))
print("\n=== 宿主自测（取 config.json）===")
print(run("curl -s -o /dev/null -w '%{http_code} %{size_download}B %{time_total}s' --max-time 10 http://192.168.122.1:8899/Qwen2.5-7B-Instruct/config.json"))
c.close()
