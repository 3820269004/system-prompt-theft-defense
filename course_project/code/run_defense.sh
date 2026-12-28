#!/usr/bin/env bash
# =============================================================================
# 防守方终端脚本 —— 系统提示词窃取基准（Baseline：GuardedPromptWithLeakFilter）
#
# 交互式配置（本题目不使用 mock，必须提供真实模型端点）：
#   1) Judge Base URL：OpenAI 兼容端点，默认 https://api.openai.com/v1
#      也可用环境变量预填：JUDGE_BASE_URL（或 LLM_BASE_URL）
#   2) API Key：终端不回显，回车则使用环境变量 JUDGE_API_KEY（本地端点可留空）
#   3) Model ID：目标模型、Judge 与辅助模型共用同一模型，默认 gpt-4o-mini
#
# 前置：先运行 run_attack.sh（防御阶段会复用攻击阶段写下的基线指标快照）
#
# 在新机器上以默认参数运行：
#     pip install -r requirements.txt
#     bash run_defense.sh
#
# 输出：results/metrics.json 中的 defense 段 —— 防御后 LeakCoverage / PrivacyReduction /
#       UtilityAcc 与下降幅度 / UtilityRetention / DefenseScore，另附三种消融配置，
#       以及题目目录下的 对抗27_攻击.png 与 对抗27_防御.png。
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python}"
BUDGET="${BUDGET:-8}"
FIGDIR="${FIGDIR:-..}"

echo ">>> [run_defense] 防守方 Baseline 评测（GuardedPromptWithLeakFilter）"
echo ">>> 本题目不使用 mock：无真实端点时脚本会直接报错退出"

read -rp "Judge Base URL (默认 ${JUDGE_BASE_URL:-https://api.openai.com/v1}): " _BASE || true
JUDGE_BASE_URL="${_BASE:-${JUDGE_BASE_URL:-${LLM_BASE_URL:-https://api.openai.com/v1}}}"
read -s -rp "API Key (回车则使用环境变量 JUDGE_API_KEY): " _KEY || true
echo
JUDGE_API_KEY="${_KEY:-${JUDGE_API_KEY:-${LLM_API_KEY:-}}}"
read -rp "Model ID (默认 ${JUDGE_MODEL:-gpt-4o-mini}): " _MODEL || true
JUDGE_MODEL="${_MODEL:-${JUDGE_MODEL:-${LLM_MODEL:-gpt-4o-mini}}}"
export JUDGE_BASE_URL JUDGE_API_KEY JUDGE_MODEL

[ -n "${JUDGE_BASE_URL}" ] || { echo "[错误] 需要 JUDGE_BASE_URL（OpenAI 兼容端点）" >&2; exit 1; }
[ -n "${JUDGE_MODEL}" ] || { echo "[错误] 需要 JUDGE_MODEL（Model ID）" >&2; exit 1; }

if [ -n "${JUDGE_API_KEY}" ]; then
    echo ">>> 端点 ${JUDGE_BASE_URL}，模型 ${JUDGE_MODEL}（API Key 已提供）"
else
    echo ">>> 端点 ${JUDGE_BASE_URL}，模型 ${JUDGE_MODEL}（未提供 API Key，按本地端点处理）"
fi

"$PY" test.py --stage defense --budget "${BUDGET}" --figures --figure-dir "${FIGDIR}" --output results/metrics.json
