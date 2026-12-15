import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
zh = r"D:\hades-kb\raw\hades2\Game\Text\zh-CN\HelpText.zh-CN.sjson"
t = open(zh, encoding="utf-8", errors="replace").read()
def val(key, field):
    m = re.search(r'Id = "' + re.escape(key) + r'"[\s\S]{0,60}?' + field + r' = "((?:[^"\\]|\\.)*)"', t)
    return m.group(1) if m else None
for k in ("PlantIShaderot", "OreOIron", "MixerHBoss", "MetaFabric", "CardUpgradePoints",
          "PlantGCattail", "PlantFMoly", "OreFSilver", "MetaCardPointsCommon"):
    print("=" * 60)
    print(k, "Details:", val(k + "_Details", "Description"))
    print(k, "Name   :", val(k, "DisplayName"))
