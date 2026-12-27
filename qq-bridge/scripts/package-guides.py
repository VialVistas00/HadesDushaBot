"""Merge only sanitized guide segments and audited Hall data. No images or original file names."""
from pathlib import Path
import hashlib,json,re
r=Path(__file__).resolve().parents[1]/'state/materials'
def read(name):return json.loads((r/name).read_text('utf8'))
guides=read('ocr.json')+read('documents.json')
for item in guides:
 if set(item)!={'game','title','section','text','obsolete'} or item['game'] not in (1,2) or not isinstance(item['obsolete'],bool):raise ValueError('guide schema')
for name,records in [('guides',guides),('hall',read('hall.json'))]:
 blob=json.dumps(records,ensure_ascii=False,separators=(',',':'))
 if re.search(r'https?://|\d{7,}|微信|群号|QQ号|加群|@[a-zA-Z0-9]|[A-Za-z]:\\\\|\[CQ:',blob,re.I):raise ValueError(name+' privacy review required')
 f=r/(name+'-ready.json')
 f.write_bytes(blob.encode('utf8'))
 print(name,len(blob),hashlib.sha256(f.read_bytes()).hexdigest())
print(len(guides),sum(i['obsolete'] for i in guides))
