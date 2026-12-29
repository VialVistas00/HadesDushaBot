"""Recreate the development layout in a temporary directory. No learner state is used."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
LAYOUT={'pipeline37.py': 'v37/pipeline37.py', 'prefetch37.py': 'v37/prefetch37.py', 'fullvideo.py': 'v38/fullvideo38.py', 'gate38.mjs': 'v38/gate38.mjs', 'manifest38.json': 'v38/manifest38.json', 'decoding37.py': 'v38/prefetchdecode38.py', 'repair38.py': 'v38/repair38.py', 'extract38.py': 'v38/strategy39.py', 'studyfull.py': 'v38/study38b.py', 'coach39.py': 'v39/coach39.py', 'continuous.py': 'v39/continuous39.py', 'ground39.py': 'v39/ground39.py', 'worker.py': 'v39/learning39.py', 'mine39.py': 'v39/mine39.py', 'qa39.mjs': 'v39/qa39.mjs', 'review39.py': 'v39/review39.py'}
with tempfile.TemporaryDirectory() as tmp:
    bridge=Path(tmp)/'qq-bridge'
    for source,target in LAYOUT.items():
        dst=bridge/'state'/target
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(HERE/source,dst)
    shutil.copytree(HERE/'tests',bridge/'scripts')
    shutil.copytree(HERE.parent/'src',bridge/'src')
    shutil.copyfile(HERE.parent/'package.json',bridge/'package.json')
    kb=Path(tmp)/'hades-kb/v5'
    kb.mkdir(parents=True)
    shutil.copyfile(HERE.parents[1]/'hades-kb/v5/expand_kb.py',kb/'expand_kb.py')
    result=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','discover','-s','scripts'],cwd=bridge)
    raise SystemExit(result.returncode)
