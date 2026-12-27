"""Build an anonymous pack from reviewed notes only. Never serialize chat or source IDs."""
from pathlib import Path
import json,hashlib,re,zipfile
root=Path(__file__).resolve().parents[1]/'state/history-local'
batches=sorted((root/'qwen4b-v2').glob('*.json'))
assert [p.stem for p in batches]==[f'{i:04}' for i in range(454)]
selected={i for p in batches for i in json.loads(p.read_text('utf8'))}
cards=[]
for line in (root/'reviewed.txt').read_text('utf8').splitlines():
    ids,game,tags,tip=line.split('|')
    ids=set(map(int,ids.split(',')))
    if not ids & selected or not all(0<=n<37595 for n in ids):raise ValueError(ids)
    if re.search(r'[@<>\[\]{}]|\d{5}|https?:|微信|密码|群号|指令|昵称|QQ',tags+tip) or len(tip)>125:raise ValueError(ids)
    cards.append(dict(game=int(game),tags=tags.split(),tip=tip))
assert len(set(c['tip'] for c in cards))==len(cards)
data=json.dumps(dict(schema=1,cards=cards),ensure_ascii=False).encode()
with zipfile.ZipFile(root/'experience.zip','w',zipfile.ZIP_DEFLATED) as z:z.writestr('experience.json',data)
print(len(batches),len(selected),len(cards),sum(c['game']==1 for c in cards),len(data),hashlib.sha256(data).hexdigest())
