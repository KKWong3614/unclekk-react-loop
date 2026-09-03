#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
demo_react_loop.py — unclekk-react-loop 最小可运行示例 (Minimal Runnable Example)

一个**自带伪工具环境、零依赖**的演示脚本，用来直观展示 ReAct 的
Thought -> Action -> Observation -> Finish 闭环与纪律。无需联网、无需 LLM。

运行方式 (Run):
    python scripts/demo_react_loop.py            # 默认: 伪工具环境演示
    python scripts/demo_react_loop.py --real     # 真实模式: 扫描 ~/.workbuddy/skills/

它刻意体现本技能的几条红线 (red lines):
    1. 每步 Action 后必须贴回真实 Observation (禁止编造)
    2. 一个 Action 只做一件事
    3. 步数上限 10 步, 超了强制 Finish
    4. 工具报错原文进入 Observation, 不静默吞错
    5. 连续无推进则转 Finish
"""

import os
import sys

# ---- 纪律常量 (与 SKILL.md 约束参数速查表一致) ----
MAX_STEPS = 10            # 循环步数上限 (软约束 soft)
MAX_RETRIES = 2           # 单步重试上限 (软约束 soft)
NO_PROGRESS_LIMIT = 3     # 连续无推进轮数 -> 终止 (硬停 hard)


# ---------------------------------------------------------------------------
# 工具层 (Tool layer)
# ---------------------------------------------------------------------------

# 伪工具环境: 一组固定的技能名, 用于无外部依赖的演示
_MOCK_SKILLS = [
    "cross-agent-memory", "openhuman-memory-fix", "skill-router",
    "unclekk-react-loop", "memory-toolkit", "wechat-article-rules",
]


def list_skills(real=False):
    """列出已安装技能。real=True 时扫真实目录, 否则返回伪环境。"""
    if real:
        base = os.path.expanduser("~/.workbuddy/skills")
        try:
            return sorted(
                d for d in os.listdir(base)
                if os.path.isdir(os.path.join(base, d))
            )
        except FileNotFoundError as exc:
            return "ERROR: %s" % exc
    return list(_MOCK_SKILLS)


def filter_by(needle, items):
    """在清单里按子串筛选。"""
    if not isinstance(items, list):
        return []
    return [s for s in items if needle.lower() in s.lower()]


def frobnicate():
    """故意不存在的工具, 用于演示报错容错。"""
    raise RuntimeError("ToolNotFound: 'frobnicate' is not a registered tool")


# ---------------------------------------------------------------------------
# 极简控制器 (rule-based): 让 Observation / 状态真正驱动下一步
# ---------------------------------------------------------------------------

def run(task, real=False):
    print("=" * 64)
    print("TASK: %s" % task)
    print("=" * 64)

    state = {"phase": "list", "items": None, "result": None}
    steps = 0
    no_progress = 0
    last_obs_repr = None

    while steps < MAX_STEPS:
        steps += 1
        print("\n--- Step %d ---" % steps)

        if state["phase"] == "list":
            print("Thought: 我需要先列出已安装的 skill, 才能筛选名字带 memory 的。")
            obs = list_skills(real=real)
            print("Action:   list_skills()")
            print("Observation: %r" % (obs,))
            if isinstance(obs, str) and obs.startswith("ERROR"):
                print("Finish: 列出技能失败 -> %s" % obs)
                return
            state["items"] = obs
            state["phase"] = "filter"
            no_progress = 0

        elif state["phase"] == "filter":
            print("Thought: 引用上一步的 Observation(技能清单), 用 filter_by('memory') 精确筛选。")
            obs = filter_by("memory", state["items"])
            print("Action:   filter_by('memory', <上一步清单>)")
            print("Observation: %r" % (obs,))
            state["result"] = obs
            state["phase"] = "finish"
            no_progress = 0

        elif state["phase"] == "finish":
            print("Thought: 筛选结果已出, 信息足够, 可以收敛到 Finish。")
            result = state["result"] or []
            print("Finish:")
            print("  结论: 名字带 'memory' 的 skill 共 %d 个: %s" % (len(result), result))
            print("  依据: <- filter 步 Observation (filter_by 返回)")
            return

        # 无进展检测: Observation 指纹无变化连续 N 轮 -> 终止
        obs_repr = repr(state.get("items")) + repr(state.get("result"))
        if obs_repr == last_obs_repr:
            no_progress += 1
        else:
            no_progress = 0
        last_obs_repr = obs_repr
        if no_progress >= NO_PROGRESS_LIMIT:
            print("\n[STOP] 连续 %d 轮 Observation 无变化, 转 Finish 说明限制。" % NO_PROGRESS_LIMIT)
            print("Finish: 陷入原地打转, 需人工调整策略或补充信息。")
            return

    print("\n[STOP] 已达步数上限 %d, 强制 Finish 并说明卡点。" % MAX_STEPS)
    print("Finish: 未能在限定步数内收敛, 需人工介入。")


def demo_error():
    """演示: 工具报错原文进入 Observation, 不静默吞错、不编造。"""
    print("\n" + "=" * 64)
    print("DEMO: 调用不存在的工具 (报错容错 error tolerance)")
    print("=" * 64)
    print("\n--- Step 1 ---")
    print("Thought: 我尝试调用一个工具 frobnicate() 看看结果。")
    print("Action:   frobnicate()")
    try:
        frobnicate()
    except RuntimeError as exc:
        # 报错原文原样进入 Observation
        print("Observation: ERROR: %s" % exc)
    print("Thought: 该工具未注册, 重试无意义, 按容错规则转 Finish。")
    print("Finish: 因 ToolNotFound 该步未能完成 (已原样记录报错, 未编造成功)。")


if __name__ == "__main__":
    real_mode = "--real" in sys.argv
    run("找出名字带 'memory' 的已安装 skill", real=real_mode)
    demo_error()
