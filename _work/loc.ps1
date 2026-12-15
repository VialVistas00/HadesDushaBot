$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$test = @"
import json
d=json.load(open(r'D:\hades-kb\index\recipe_lib.json',encoding='utf-8'))
for g in d:
    for rid,r in d[g].items():
        s=json.dumps(r,ensure_ascii=False)
        for w in ['月石之弓','冥河之剑','埃癸斯之盾','马尔丰之拳','伊格尼斯炮']:
            if w in s:
                print(g, rid, '->', w)
                for k,v in r.items():
                    if w in json.dumps(v,ensure_ascii=False):
                        print('   字段:', k, '=', json.dumps(v,ensure_ascii=False)[:300])
"@
$test | Set-Content "C:\Users\HPCT\loc.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\loc.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\loc.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
