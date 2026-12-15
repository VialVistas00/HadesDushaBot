$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\fixwrong.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

# 1) 修正 community_faq.json 里吉尔伽美什揭示者的错误
$p = "D:\hades-kb\data\community_faq.json"
$c = Get-Content $p -Raw -Encoding UTF8
$c = $c.Replace("听过哈迪斯揭示该形态的对话 HadesRevealsGilgameshAspect01", "听过弥诺陶洛斯揭示该形态的对话（原话：「我见到你征服了荒野，与死亡谈笑风生。」）")
[System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
$lines += "community_faq 修正"

# 2) 全局替换残留的旧武器名
$fix = @"
import json, re
LIB = r'D:\hades-kb\index\recipe_lib.json'
lib = json.loads(open(LIB, encoding='utf-8').read())
FIX = {'月石之弓':'索心弓','冥河之剑':'冥界之刃','埃癸斯之盾':'混沌之盾','马尔丰之拳':'双子之拳','伊格尼斯炮':'狮鹫坚炮'}
n = 0
for g in lib:
    for rid, r in lib[g].items():
        s = json.dumps(r, ensure_ascii=False)
        o = s
        for k, v in FIX.items():
            s = s.replace(k, v)
        if s != o:
            lib[g][rid] = json.loads(s)
            n += 1
open(LIB, 'w', encoding='utf-8').write(json.dumps(lib, ensure_ascii=False))
print('[OK] 全量武器名修正 %d 个条目' % n)
"@
$fix | Set-Content "C:\Users\HPCT\fixw.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\fixw.py" 2>&1)

# 3) 重新合并 faq
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
