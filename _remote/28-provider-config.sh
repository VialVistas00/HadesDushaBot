# 步骤 28：写入端砚 API provider 配置到 DSH profile

set -uo pipefail

PATCH=/root/.dsh/profiles/web/cordis.patch.yml

echo "=== 1. 备份原文件 ==="
cp "$PATCH" "$PATCH.bak-$(date +%Y%m%d-%H%M%S)"

echo "=== 2. 写入端砚 provider ==="
cat > "$PATCH" <<'YAML'
# DSH profile patch — 端砚（Intern InkStone）TokenPlan 接入
# 协议：Anthropic Messages（端砚 /v1 同时兼容 OpenAI 与 Anthropic）
# 模型目录由 /v1/models 实测确认（2026-11-25）

- id: deepseek-api-key
  config:
    baseURL: https://discovery-api.intern-ai.org.cn
    apiKeyEnv: INKSTONE_API_KEY
    models:
      - id: deepseek-v4.1-flash-1017
        name: DeepSeek V4.1 Flash（端砚）
        contextWindow: 1000000
        inputModalities: [text, image]
        systemPromptUpdate: in-history
        toolUpdate: addition-only
      - id: glm-5.3
        name: GLM 5.3（端砚）
        contextWindow: 1000000
        inputModalities: [text]
        systemPromptUpdate: in-history
        toolUpdate: addition-only
      - id: kimi-k3.1-pro
        name: Kimi K3.1 Pro（端砚）
        contextWindow: 1000000
        inputModalities: [text, image]
        systemPromptUpdate: in-history
        toolUpdate: addition-only
      - id: qwen3.8-27b
        name: Qwen 3.8 27B（端砚）
        contextWindow: 262144
        inputModalities: [text, image]
        systemPromptUpdate: in-history
        toolUpdate: addition-only
      - id: Sage-S2.1-Flash
        name: Sage S2.1 Flash（端砚）
        contextWindow: 524288
        inputModalities: [text, image]
        systemPromptUpdate: in-history
        toolUpdate: addition-only
YAML

echo "=== 3. 写入 API Key 到环境 ==="
grep -q "INKSTONE_API_KEY" /root/.bashrc || echo 'export INKSTONE_API_KEY=''REDACTED_PLACEHOLDER' >> /root/.bashrc
echo "已写入 ~/.bashrc"

echo "=== 4. 设置默认模型 ==="
ls /usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/ | grep agent-default-model
cat /usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-agent-default-model/cordis.patch.yml 2>/dev/null | head -25

echo
echo "=== 5. 当前 patch 文件 ==="
cat "$PATCH"
