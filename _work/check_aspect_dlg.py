import json
import os
import base64

KB = r"D:\hades-kb"
DLG = os.path.join(KB, "index", "dialogs.json")
d = json.loads(open(DLG, encoding="utf-8").read())

lines = []
# 六个第四形态的揭示对话
ASPECTS = {
    "SwordConsecrationTrait": "NyxRevealsArthurAspect01",
    "SpearSpinTravel": "AchillesRevealsGuanYuAspect01",
    "GunLoadedGrenadeTrait": "ZeusRevealsLuciferAspect01",
    "BowBondTrait": "ArtemisRevealsRamaAspect01",
    "ShieldLoadAmmoTrait": "ChaosRevealsBeowulfAspect01",
    "FistDetonateTrait": "HadesRevealsGilgameshAspect01",
}

for trait, ev in ASPECTS.items():
    lines.append(f"=== {trait}  ->  {ev} ===")
    items = d.get(ev)
    if not items:
        lines.append("  (对话库里没有这段)")
    else:
        lines.append(f"  共 {len(items)} 条台词")
        for it in items[:4]:
            lines.append(f"    {it.get('speaker')}: {it.get('text','')[:100]}")
    lines.append("")

# 统计：对话库里有多少 Event
lines.append(f"=== 对话库总计 {len(d)} 个 Event ===")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
