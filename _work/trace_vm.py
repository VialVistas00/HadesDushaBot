import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
try:
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX",
              timeout=25, allow_agent=False, look_for_keys=False)
    def run(cmd, t=60):
        _, o, e = c.exec_command(cmd, timeout=t)
        return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
    print("宿主连上了")
    print("\n--- libvirt 虚拟机 ---")
    print(run("virsh list --all 2>/dev/null || sudo virsh list --all 2>/dev/null || echo '(需要权限)'"))
    print("\n--- 虚拟机 IP（ARP/邻居表）---")
    print(run("ip neigh show dev virbr0 2>/dev/null | head -10"))
    print("\n--- DHCP 租约 ---")
    print(run("grep -E '^lease|hardware ethernet|client-hostname' /var/lib/libvirt/dnsmasq/*.leases 2>/dev/null | head -20 || echo '(读不到)'"))
    print("\n--- 22 端口通不通 ---")
    print(run("for ip in 192.168.122.129 192.168.122.130 192.168.122.131; do timeout 2 bash -c \"</dev/tcp/$ip/22\" 2>/dev/null && echo \"$ip:22 通\" || echo \"$ip:22 不通\"; done"))
    c.close()
except Exception as e:
    print("宿主连不上:", type(e).__name__, str(e)[:150])
