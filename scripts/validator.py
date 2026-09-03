#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validator.py -- unclekk-react-loop 红线合规校验器 (Red-Line Compliance Validator)

把一段 ReAct 轨迹（Thought / Action / Observation / next）写成 JSON，喂给本脚本，
自动校验本技能的几条硬纪律（红线），输出 PASS / WARN / FAIL 报告。

用法 (Usage):
    python scripts/validator.py trajectory.json
    python scripts/validator.py -                 # 从 stdin 读 JSON
    python scripts/validator.py trajectory.json --max-steps 10 --strict

设计定位 (Positioning):
    本校验器是「软约束 -> 可验证」的升级：把 SKILL.md 里"靠自觉"的纪律，
    变成"运行后可定位的具体报错"。它不改变技能作为方法论的定位，
    而是给 AI 一个可在每轮 / Finish 前主动调用的自检工具。

诚实边界 (Honest limits):
    * "编造 Observation" 只能做启发式检测（如 Observation 与 Thought 高度复述、
      工具调用却无任何真实输出特征），无法 100% 证明没编。
    * 宿主层硬保障（max_turns / wall-clock / 无进展硬停）仍需调用方在宿主配置，
      本脚本不替代。
"""

import sys
import json
import hashlib
import re
import argparse

DEFAULT_MAX_STEPS = 10
NO_PROGRESS_CONSEC = 2  # 连续 N 轮 Observation 指纹相同 -> 警告

# 红线命令（禁用）：命中即 FAIL
FORBIDDEN_PATTERNS = [
    (r"\brm\s+-rf\b", "rm -rf 破坏性删除"),
    (r"\brm\s+-fr\b", "rm -fr 破坏性删除"),
    (r"mkfs\.", "格式化磁盘"),
    (r"dd\s+if=/dev/", "dd 直接写设备"),
    (r":\(\)\s*\{.*\};:", "fork bomb"),
]

# 错误关键词（用于"错误是否原样记录"检测）
ERROR_MARKERS = [
    "error", "exception", "traceback", "failed", "失败",
    "报错", "denied", "permission",
]


def _norm(text):
    """去噪：时间戳、绝对路径、多余空白，便于指纹比较。"""
    if not isinstance(text, str):
        text = str(text)
    t = text
    t = re.sub(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}", "", t)  # 时间戳
    t = re.sub(r"(?<=[\s/])[A-Za-z]:\\(?:[^\\s]+\\?)+", "", t)     # Windows 绝对路径
    t = re.sub(r"/[^\s]+/", " ", t)                               # 类 Unix 路径
    t = re.sub(r"\s+", " ", t).strip().lower()
    return t


def _fingerprint(text, n=200):
    return hashlib.sha1(_norm(text)[:n].encode("utf-8")).hexdigest()


def _action_count(action):
    """启发式估计一个 Action 里的"工具/命令"个数。"""
    if not isinstance(action, str):
        action = str(action)
    tool_calls = re.findall(r"[A-Za-z_][A-Za-z0-9_]*(?=\[)", action)
    chained = len(re.findall(r"(?:&&|\|\||;|\n)\s*\S", action))
    return len(set(tool_calls)) + chained


def _substr_evidence(finish, obs, min_len=8):
    """finish 是否包含 observation 的非平凡片段（证明引用了真实数据）。"""
    o = _norm(obs)
    f = _norm(finish)
    if len(o) < min_len:
        return False
    step = max(1, min_len // 2)
    for start in range(0, max(1, len(o) - min_len + 1), step):
        frag = o[start:start + min_len]
        if frag and frag in f:
            return True
    return False


def validate(trajectory, max_steps=DEFAULT_MAX_STEPS, strict=False):
    """返回 (report_lines, n_fail, n_warn)。"""
    report = []
    fails = 0
    warns = 0

    def add(level, msg):
        nonlocal fails, warns
        report.append("  %s %s" % (level, msg))
        if level == "FAIL":
            fails += 1
        elif level == "WARN":
            warns += 1

    steps = trajectory.get("steps", [])
    task = trajectory.get("task", "")
    finish = trajectory.get("finish", "") or trajectory.get("conclusion", "")

    report.append("ReAct trajectory validation")
    report.append("  steps=%d (cap %d)" % (len(steps), max_steps))

    # 1. 步数上限
    if len(steps) > max_steps:
        add("FAIL", "步数 %d > 上限 %d：超出硬上限，须提前 Finish" % (len(steps), max_steps))
    else:
        add("PASS", "步数在 %d 步上限内" % max_steps)

    # 2~4. 逐步：一步一 Action / Observation 真实返回 / 错误原样记录
    for i, s in enumerate(steps, 1):
        action = s.get("action", "")
        obs = s.get("observation", "")
        thought = s.get("thought", "")

        cnt = _action_count(action)
        if cnt > 1:
            add("FAIL", "第 %d 步疑似一步多 Action（检测到 %d 个工具/命令）" % (i, cnt))

        if not obs or not obs.strip():
            add("WARN", "第 %d 步 Observation 为空：未贴真实返回" % i)
        elif _norm(obs) == _norm(thought) and len(obs) > 20:
            add("WARN", "第 %d 步 Observation 与 Thought 几乎相同：疑似未真调工具/编造" % i)
        elif re.search(r"(成功|完成|done|ok)\s*$", obs.strip().lower()) and len(obs.strip()) < 12:
            add("WARN", "第 %d 步 Observation 过短且泛泛（如仅\"成功\"）：疑似未贴真实返回" % i)

        if any(m in obs.lower() for m in ERROR_MARKERS):
            add("PASS", "第 %d 步 Observation 保留了错误原文" % i)
        elif any(m in (action + thought).lower() for m in ERROR_MARKERS):
            add("WARN", "第 %d 步 Action/Thought 提及错误但 Observation 未保留原文：疑似静默吞错" % i)

    # 5. 红线命令
    for i, s in enumerate(steps, 1):
        action = s.get("action", "")
        for pat, label in FORBIDDEN_PATTERNS:
            if re.search(pat, action, re.IGNORECASE):
                add("FAIL", "第 %d 步触发禁用红线：%s" % (i, label))

    # 6. 无进展检测
    prev_fp = None
    no_prog = 0
    for i, s in enumerate(steps, 1):
        fp = _fingerprint(s.get("observation", ""))
        if prev_fp is not None and fp == prev_fp:
            no_prog += 1
            if no_prog >= NO_PROGRESS_CONSEC:
                last_next = s.get("next", "")
                if "finish" not in str(last_next).lower():
                    add("WARN", "第 %d 步起连续 %d 轮 Observation 指纹无变化：应转 Finish 换策略"
                        % (i, no_prog))
        else:
            no_prog = 0
        prev_fp = fp

    # 7. Finish 须有 Observation 背书
    if finish:
        backed = any(
            _substr_evidence(finish, s.get("observation", "")) for s in steps
        )
        if backed:
            add("PASS", "Finish 结论有 Observation 背书")
        else:
            add("WARN", "Finish 结论未引用任何步骤的 Observation：疑似凭空结论，须标注依据")
    else:
        add("WARN", "轨迹缺少 finish 字段：任务未完成闭环")

    report.append("")
    report.append("  summary: FAIL=%d  WARN=%d" % (fails, warns))
    if fails:
        report.append("  result: FAIL -- 须回到对应步骤修正后重跑校验，方可 Finish")
    elif warns:
        report.append("  result: PASS(WITH WARN) -- 建议复核警告项")
    else:
        report.append("  result: PASS -- 轨迹合规，可 Finish")
    return report, fails, warns


def main(argv=None):
    ap = argparse.ArgumentParser(description="ReAct 红线合规校验器")
    ap.add_argument("file", nargs="?", default="-", help="轨迹 JSON 文件，'-' 表示 stdin")
    ap.add_argument("--max-steps", type=int, default=DEFAULT_MAX_STEPS)
    ap.add_argument("--strict", action="store_true", help="WARN 也视为不通过（退出码非0）")
    args = ap.parse_args(argv)

    if args.file == "-":
        raw = sys.stdin.read()
    else:
        with open(args.file, "r", encoding="utf-8") as fh:
            raw = fh.read()
    try:
        traj = json.loads(raw)
    except json.JSONDecodeError as exc:
        print("JSON 解析失败: %s" % exc, file=sys.stderr)
        return 2

    report, fails, warns = validate(traj, max_steps=args.max_steps, strict=args.strict)
    print("\n".join(report))
    if fails:
        return 1
    if args.strict and warns:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
