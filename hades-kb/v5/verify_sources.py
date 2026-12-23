from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
bad=[]
for f,want in json.loads((root/'sources.json').read_text(encoding='utf8')).items():
    path=root.parent/'raw'/f
    if not path.exists() or hashlib.sha256(path.read_text(encoding='utf-8-sig').encode('utf8')).hexdigest()!=want:bad.append(f)
if bad:raise ValueError(bad)
print('Source snapshot matches.')
