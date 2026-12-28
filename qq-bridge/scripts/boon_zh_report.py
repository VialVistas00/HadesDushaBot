"""An aggregate Chinese summary. Contains no file names from QQ or chat records."""
from pathlib import Path
import json

def render(folder,audit):
 c=audit['summary'];b=audit['backfill'];v=audit['validation'];h=audit['hammer_check'];rows=audit['templates']
 def names(seq):return '、'.join(seq)
 lines=[
  '# Hades 一代祝福与武器强化图标中文复核',
  '',
  '## 核对依据',
  '',
  '按本机 Steam 安装版复核。中文名称取自 HelpText.zh-CN.sjson 的 DisplayName，沿 InheritFrom 回溯。TraitData.lua 提供词条 ID、槽位与 Icon，UIScripts.lua 第 1607 行起定义大小图标选择。按 GUIAnimations.sjson 的小图路径到 GUI.pkg_manifest 定位图集，读取 GUI.pkg 后在内存重算特征。未按中间文字的次序对齐左侧图标。',
  '',
  '当前安装与项目已有 HelpText.zh-CN.sjson、TraitData.lua、LootData.lua 的内容一致。复核 JSON 记录文件校验值、逐项候选 ID、标识名、中文行号、动画继承与引用位置。',
  '',
  f"原 {c['old_features_verified']} 组普通图标与 {c['old_pin_features_verified']} 组高亮特征逐项一致。原 {c['old_labels_in_sources']} 个标签均能在对应图标的中文候选中找到。已启用标签直接改名 {c['renamed_previously_enabled']} 个。审核的是词条对应关系，不能据此断言每张截图都识别正确。",
  '',
  '## 同图异名与新增模板',
  '',
  f"共 {c['templates']} 个模板，实际启用 {c['enabled']} 个，含 LootData.lua 的 WeaponUpgrade.Traits 中全部 {c['enabled_hammers']} 个武器强化。{c['multiple_names']} 个图标对应多个中文名。只在可选池和可见槽位能消除歧义时允许返回。原先屏蔽中有 {c['unblocked']} 个恢复使用。",
  '',
  '新增 '+names(x['name']for x in rows if x['previous']is None)+'。致命齐射和烈酒入喉原来因缩进漏读。罕见收获与醇香美酒从消耗品名称继承。石之心只保留显示名，不判定隐藏的具体增益。',
  '',
  '以下原先已拒判的标签只是词条排序中的首项，现按实际可用锤子选择。此前的自动识别没有使用这些错误候选。',
  '',
  '| 原占位名称 | 可选强化 | 词条 ID | 中文行号 |',
  '|---|---|---|---|']
 for x in rows:
  if x['previous'] is not None and x['name']!=x['previous']:
   loc=next(t['localizationLine'] for t in x['candidates']if t['trait']==x['trait'])
   lines.append(f"| {x['previous']} | {x['name']} | {x['trait']} | {loc} |")
 lines+=['','## 拒判范围','']
 for reason,desc in [('cast-variant','不同投弹形态共用图标'),('ambiguous','同槽位多名且都能出现'),('not-in-pool','未在本版可选池中确认'),('not-boon','非配装状态或会员卡')]:
  key=[x for x in rows if x['blocked']==reason]
  lines.append(f"- {desc}（{len(key)} 组） "+'、'.join('／'.join(dict.fromkeys(t['name']for t in x['candidates']if t['sources'] or reason in ('not-in-pool','not-boon'))) for x in key))
 lines+=['','「天外飞仙」是 GodModeTrait。HelpText.zh-CN.sjson 第 9516 至 9518 行给出名称和说明，RoomManager.lua 第 2272 至 2278 行按 EasyMode 设置添加或移除，故不计入祝福。冥王信物赋予的哈迪斯之援则是可用的援助，予以保留。',
 '',
 '## 留出验证与历史回填','',
 f"留出 {v['screens']} 张，识别成功 {v['accepted']} 张。{v['reviewed_supported']} 个可支持的已复核标签中命中 {v['recovered']} 个。{v['highlighted']} 个高亮候选中 {v['highlight_verified']} 个与标注相符。{v['negative_images']} 张负例误收 {v['false_accept']} 张。普通图标没有完整的人工标注，不能从高亮子集推断整体准确率。",
 '',
 f"原 {b['original_rows']} 局、{b['original_labels']} 个标签。复核后 {b['accepted']} 局、{b['labels']} 个标签，新增 {b['added_labels']} 个、删除 {b['removed_labels']} 个。删除项为"+names(f'{k} {n} 个' for k,n in b['removed'].items())+'。',
 '',
 f"已知武器的 {h['checked']} 个锤子标签中，武器类别不一致 {h['mismatch']} 个。另有 {h['unavailable']} 个缺少武器标注，未计入这个交叉检查。",
 '',
 '## 用法','',
 '本机复核执行 python -B -X utf8 qq-bridge/scripts/boon_zh_audit.py。脚本读取现有模型、复核标注和本地游戏文件，不修改原图、原模型或原回填。部署时应替换此前自动补充的图标结果，不覆盖人工核对的截图字段。']
 (folder/'boon-zh-report.md').write_text('\n'.join(lines)+'\n','utf8')

if __name__=='__main__':
 d=Path(__file__).resolve().parents[1]/'state/revision'
 render(d,json.loads((d/'boon-zh-audit.json').read_text('utf8')))
