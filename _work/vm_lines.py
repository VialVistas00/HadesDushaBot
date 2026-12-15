import io
p = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
for i in range(118, min(150, len(lines))):
    print(f'{i+1:4d}: {lines[i][:160]}')
