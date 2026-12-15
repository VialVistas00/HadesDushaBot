# -*- coding: utf-8 -*-
"""通过超算宿主做 SSH 跳板，连到 Windows 虚拟机。
本机 -> 10.61.190.8:9446 -> 192.168.122.129:22
"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST = '10.61.190.8'
HPORT = 9446
HUSER = 'cyp'
HPASS = 'xxxx8XXXX'
VM_IP = '192.168.122.129'
VM_USER = 'HPCT'
KEY = os.path.expanduser('~/.ssh/hades_kb_ed25519')


def make_vm_client():
    host = paramiko.SSHClient()
    host.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    host.connect(HOST, port=HPORT, username=HUSER, password=HPASS,
                 timeout=25, allow_agent=False, look_for_keys=False)
    tr = host.get_transport()
    # 开一条到虚拟机 22 端口的转发通道
    chan = tr.open_channel('direct-tcpip', (VM_IP, 22), ('127.0.0.1', 0), timeout=20)
    vm = paramiko.SSHClient()
    vm.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    vm.connect(VM_IP, port=22, username=VM_USER, sock=chan,
               key_filename=KEY, timeout=25, allow_agent=False, look_for_keys=False)
    return host, vm


if __name__ == '__main__':
    host, vm = make_vm_client()
    print('跳板打通')

    def vrun(cmd, t=120):
        _, o, e = vm.exec_command(cmd, timeout=t)
        return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()

    print('\n=== 虚拟机身份 ===')
    print(vrun('hostname'))
    print('\n=== Hades 相关计划任务 ===')
    print(vrun('schtasks /query /fo TABLE 2>nul | findstr /i "Hades"') or '(没找到)')
    vm.close()
    host.close()
