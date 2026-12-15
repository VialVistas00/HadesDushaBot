# -*- coding: utf-8 -*-
"""把 Intern AI（Token Plan）加成 DSH 的 provider，并把默认模型切过去。

- 备份 profile / bridge config
- providers 段插入 intern 块（与 deepseek 同级）
- agent-default-model -> intern / deepseek-v4.1-flash-1017
- bridge config: dsh.provider / dsh.model 同步
- 设置用户级环境变量 INTERN_API_KEY（DSH 启动时继承）

只改文件，不重启任何进程。用法：python r32_patch_provider.py [--apply]
"""
import os, io, sys, re, json, shutil, time, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KEY = 'sk-PLACEHOLDER'
BASE = 'https://discovery-api.intern-ai.org.cn/v1'
MODEL = 'deepseek-v4.1-flash-1017'
PROFILE = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
BRIDGE_CFG = r'C:\qq-bridge\config.json'
APPLY = '--apply' in sys.argv
TS = time.strftime('%Y%m%d-%H%M%S')

MODELS = ['deepseek-v4.1-flash-1017', 'deepseek-v4-pro-0813', 'deepseek-v4-flash-0731',
          'qwen3.8-27b', 'glm-5.3', 'kimi-k3.1-pro', 'intern-s2']

text = open(PROFILE, encoding='utf-8').read()

print('=== 原 providers 段 ==="')
i = text.find('providers:')
print(text[i - 20:i + 780])

# ---- 1) 插入 intern 块 ----
m = re.match(r'providers:\s*\n', text[i:])
line_start = text.rfind('\n', 0, i) + 1
ind_prov = text[line_start:i]          # providers: 前面的缩进（4 空格）
ind_provider = ind_prov + '  '         # 与 deepseek 同级（6 空格）
ind_field = ind_provider + '  '

models_yaml = '\n'.join(
    f'{ind_field}  - id: {mm}\n{ind_field}    name: {mm}' for mm in MODELS
)
intern_block = (
    f'{ind_provider}intern:\n'
    f'{ind_field}displayName: Intern AI（Token Plan）\n'
    f'{ind_field}apiKeyEnv: INTERN_API_KEY\n'
    f'{ind_field}api: openai-completions\n'
    f'{ind_field}baseURL: {BASE}\n'
    f'{ind_field}models:\n{models_yaml}\n'
)

if 'intern:' in text[i:i + 2000]:
    print('\n[跳过] providers 段里已有 intern')
else:
    # 插到 providers: 下一行之前（即 deepseek 块之前）
    insert_at = i + len(m.group(0)) if m else i + len('providers:\n')
    new_text = text[:insert_at] + intern_block + text[insert_at:]
    print('\n=== 插入后的 providers 段（前 900 字符）===')
    j = new_text.find('providers:')
    print(new_text[j - 20:j + 900])
    text = new_text

# ---- 2) 默认模型 ----
old_default = re.search(r'(agent-default-model[\s\S]{0,300}?provider:\s*)([\w-]+)(\s*\n\s*model:\s*)([\w.\-]+)', text)
if old_default:
    print(f'\n[默认模型] 现在 = {old_default.group(2)} / {old_default.group(4)}')
    text = text[:old_default.start(2)] + 'intern' + text[old_default.end(2):]
    # 重新定位 model 值
    old_default = re.search(r'(agent-default-model[\s\S]{0,300}?provider:\s*)([\w-]+)(\s*\n\s*model:\s*)([\w.\-]+)', text)
    text = text[:old_default.start(4)] + MODEL + text[old_default.end(4):]
    print(f'[默认模型] 改为 = intern / {MODEL}')

# ---- 3) bridge config ----
cfg = json.load(open(BRIDGE_CFG, encoding='utf-8'))
print(f'\n[bridge] 现在 dsh.provider={cfg.get("dsh", {}).get("provider")!r} model={cfg.get("dsh", {}).get("model")!r}')
cfg.setdefault('dsh', {})
cfg['dsh']['provider'] = 'intern'
cfg['dsh']['model'] = MODEL

if APPLY:
    shutil.copy2(PROFILE, PROFILE + f'.bak-intern-{TS}')
    shutil.copy2(BRIDGE_CFG, BRIDGE_CFG + f'.bak-intern-{TS}')
    open(PROFILE, 'w', encoding='utf-8').write(text)
    json.dump(cfg, open(BRIDGE_CFG, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'\n[WRITE] profile / bridge config 已写入（备份后缀 .bak-intern-{TS}）')

    # 用户级环境变量
    try:
        subprocess.run(['powershell', '-NoProfile', '-Command',
                        f'[Environment]::SetEnvironmentVariable("INTERN_API_KEY","{KEY}","User")'],
                       capture_output=True, timeout=30)
        r = subprocess.run(['powershell', '-NoProfile', '-Command',
                            '[Environment]::GetEnvironmentVariable("INTERN_API_KEY","User")'],
                           capture_output=True, timeout=20)
        got = (r.stdout or b'').decode('utf-8', 'replace').strip()
        print(f'[ENV] INTERN_API_KEY 用户级已设置：{got[:6]}…（{len(got)} 字符）')
    except Exception as e:
        print('[ENV] 设置失败', e)
else:
    print('\n（干跑，未写盘；加 --apply 应用）')
