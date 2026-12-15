import io
import sys
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib["hades1"]

# 1) 删掉重复的 aspect_shield2 / aspect_shield3（Trait 条目已经覆盖）
for k in ("aspect_shield2", "aspect_shield3"):
    if k in h1:
        del h1[k]
        print("deleted dup:", k)

# 2) 给 slang_shield2/3 补上（社区黑话口径），指向同一条目
#    直接在 Trait 条目里加黑话别名即可，不需要重复条目

# 3) 确保 slang_shield4 的别名不要抢走「卡俄斯」
r = h1.get("slang_shield4")
if r:
    al = [a for a in (r.get("aliases") or []) if a != "卡俄斯"]
    r["aliases"] = al

# 4) 全库扫描：还有没有条目把其它形态名当别名
NAMES = {
    "扎格列欧斯形态", "涅墨西斯形态", "波塞冬形态", "亚瑟形态",
    "阿喀琉斯形态", "哈迪斯形态", "关羽形态",
    "卡俄斯形态", "宙斯形态", "贝奥武夫形态",
    "喀戎形态", "赫拉形态", "罗摩形态",
    "塔罗斯形态", "得墨忒尔形态", "吉尔伽美什形态",
    "厄里斯形态", "赫斯提亚形态", "路西法形态",
}
bad = 0
for rid, rr in h1.items():
    if not isinstance(rr, dict):
        continue
    t = rr.get("title") or ""
    al = rr.get("aliases") or []
    keep = []
    for a in al:
        if a in NAMES and a not in t:
            bad += 1
            print("  清理 %s 的错别名: %s" % (rid, a))
            continue
        keep.append(a)
    rr["aliases"] = keep

open(LIB, "w", encoding="utf-8").write(json.dumps(lib, ensure_ascii=False))
print("清理错别名:", bad)
print("hades1:", len(h1), "条")
