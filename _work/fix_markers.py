import io, re
p = r"D:\数据文件\项目\Hades杜莎bot\hades-kb\tools\scan_gaps.py"
s = open(p, encoding="utf-8").read()

# 1) 「您」太宽泛（几乎每条都有），从杜莎标志里去掉
s = s.replace(
 'DUSA_MARKERS = ["殿下", "呃…", "呃……", "噢…", "哎呀", "那个…", "我翻", "账册",\n'
 '                "我这就", "包在我", "您", "唔…"]',
 'DUSA_MARKERS = ["殿下", "呃…", "呃……", "噢…", "哎呀", "那个…", "我翻", "账册",\n'
 '                "我这就", "包在我", "唔…", "我查着了", "翻到了", "我再翻", "说不准"]')

# 2) 只看最近 10 条，避免被历史旧发言拖累
s = s.replace(
 '    if len(msgs) < 3:\n        return None\n    dusa =',
 '    msgs = msgs[-10:]          # 只看最近 10 条：人格刚切换时，历史旧发言不该一直拉低比例\n'
 '    if len(msgs) < 3:\n        return None\n    dusa =')

open(p, "w", encoding="utf-8", newline="\n").write(s)
import ast; ast.parse(s)
print("改完，语法 OK")
print("DUSA_MARKERS 行:", [l for l in s.splitlines() if l.startswith("DUSA_MARKERS")][0][:120])
print("取最近10条:", "msgs = msgs[-10:]" in s)
