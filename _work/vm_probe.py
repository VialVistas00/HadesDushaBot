# -*- coding: utf-8 -*-
import sys, os, platform, ctypes

print('python', sys.version.split()[0], platform.machine())

for m in ('torch', 'faiss', 'sentence_transformers', 'transformers', 'numpy'):
    try:
        mod = __import__(m)
        print(m, getattr(mod, '__version__', '?'))
    except Exception as e:
        print(m, 'MISSING', type(e).__name__)

try:
    import torch
    print('cuda', torch.cuda.is_available(),
          torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')
except Exception:
    pass


class MEMSTAT(ctypes.Structure):
    _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong),
                ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]


m = MEMSTAT()
m.dwLength = ctypes.sizeof(MEMSTAT)
ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
print(f'RAM total={m.ullTotalPhys/2**30:.1f}G avail={m.ullAvailPhys/2**30:.1f}G load={m.dwMemoryLoad}%')

for d in (r'D:\hades-kb', r'D:\hades-kb\index', r'D:\hades-kb\tools'):
    try:
        print(d, '->', sorted(os.listdir(d))[:20])
    except Exception as e:
        print(d, 'ERR', e)

print('python exe:', sys.executable)
