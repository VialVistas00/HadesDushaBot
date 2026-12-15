# -*- coding: utf-8 -*-
"""在 Linux 宿主起一个多线程 HTTP 服务，把模型目录暴露给虚拟机（内网直传）。"""
import http.server, os, socketserver, sys, threading, functools

os.chdir('/home/cyp/models')
PORT = 8899
BIND = '192.168.122.1'


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # 只记大文件，别刷屏
        if args and isinstance(args[0], str) and '.safetensors' in args[0]:
            sys.stderr.write('%s - %s\n' % (self.address_string(), args[0]))
            sys.stderr.flush()


class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    srv = ThreadingServer((BIND, PORT), Handler)
    print('serving %s on http://%s:%d' % (os.getcwd(), BIND, PORT), flush=True)
    srv.serve_forever()
