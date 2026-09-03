# 端到端示例：多步复杂场景完整轨迹 (End-to-End Example: Full Multi-Step Trajectory)

> 本示例展示 ReAct 在**多步、多工具、组合技能、中途换策略**的复杂场景下的完整执行轨迹（含 STOP 决策、报错容错、约束参数生效）。
> 轨迹为教学演示（Observation 为示意值），跑你自己的任务时以真实返回为准。
> This example shows a full ReAct trajectory in a **multi-step, multi-tool, skill-combined, mid-course strategy-switch** scenario (STOP decisions, error tolerance, constraint parameters in effect).
> The trajectory is a teaching demo (Observations are illustrative); in your own tasks, real returns prevail.

**任务**：评估 `~/projects/api-server` 这个仓库能否把测试套件在 30 分钟内跑完，给出依据。

**Task**: Assess whether the `~/projects/api-server` repo's test suite can finish within 30 minutes, with evidence.

触发判定：预估 ≥2 次工具调用（读目录、查测试规模、跑计时）→ 满足触发路径 2，采用 ReAct。

```
Thought: 目标是给出"能否 30 分钟内跑完"的结论。证据链需要：测试数量、单测平均耗时、串行/并行模式。第 1 步先看仓库结构和测试目录。
Action:  ls ~/projects/api-server/
Observation[1]: README.md  pyproject.toml  src/  tests/  Makefile

Thought: 返回里没有直接的耗时数据。tests/ 是证据源头，先数测试文件和用例量级。
Action:  ls ~/projects/api-server/tests/
Observation[2]: test_auth.py  test_billing.py  test_io.py  test_router.py  conftest.py

Thought: 4 个测试模块。数量级未知，用 grep 数测试函数。这里宿主没有专门的"计数"工具，按 Action 格式决策规则第 2 条走 shell 命令行。
Action:  grep -c "def test_" ~/projects/api-server/tests/*.py
Observation[3]: test_auth.py:18  test_billing.py:22  test_io.py:35  test_router.py:14

Thought: 合计 89 个用例。STOP? 否——还缺"平均单测耗时"。最可靠的方式是实际跑一小批计时，而不是拍脑袋估算（避免纯推理幻觉）。
Action:  cd ~/projects/api-server && timeout 300 python -m pytest tests/test_auth.py -k "login" --durations=5 -q
Observation[4]: ...... 6 passed in 3.42s
==== 5 slowest durations ====
0.9s call test_login_lockout_after_5_failures
0.8s call test_login_rate_limit
0.6s call ...

Thought: 6 个 login 相关用例 3.42s，但 durations 显示存在约 1s 级慢用例（lockout/rate_limit 带等待）。89 个用例若含较多此类 IO 等待型用例，串行可能超 30 分钟。STOP? 否——需要确认慢用例占比，看全量用例名单里有多少 rate/lockout/wait/sleep 类。
Action:  grep -n "sleep\|rate_limit\|lockout\|wait" ~/projects/api-server/tests/*.py | wc -l
Observation[5]: 41

Thought: 41 处等待型逻辑，占比不低。证据方向：串行大概率超时，并行（pytest -n auto）是关键变量。查 pyproject 是否已配 pytest-xdist。
Action:  grep -n "xdist\|addopts" ~/projects/api-server/pyproject.toml
Observation[6]: (无输出，grep 退出码 1)

Thought: 报错原文：无输出、退出码 1 = 没有匹配行，即未配置 xdist、也没有 addopts。这不是工具故障，是"确认不存在"的有效证据，按禁用清单第 6 条原样记录，无需重试。结论方向修正：默认串行 + 41 处等待 → 30 分钟内跑不完；装 xdist 后可行但当前不可验证。
Finish: 结论——按当前配置大概率跑不完 30 分钟。依据：① 89 个用例（Observation[3]）；② 存在秒级等待型慢用例（Observation[4] durations）；③ 41 处 sleep/rate_limit/lockout 等待逻辑（Observation[5]）；④ 仓库未配置 pytest-xdist 并行（Observation[6]，grep 无匹配 + 退出码 1）。证据缺口：未实测全量串行耗时（预计超 30 分钟故不实跑），全量并行耗时需先安装 xdist。建议：装 pytest-xdist 后用 `pytest -n auto --durations=10` 实测复核。
```

## 轨迹要点标注 (Trajectory Annotations)

- **步数**：共 **6** 步 Action（ls / ls / grep 计数 / pytest / grep 慢用例 / grep xdist），在 10 步软上限内收敛
- **Thought 回指**：每个 Thought 都引用了上一步 Observation 的具体内容（如"4 个测试模块""41 处等待型逻辑"）
- **STOP 决策**：第 3、5 步 Action 后的 Thought 显式做了 STOP 判定（否 → 继续）
- **报错容错**：第 6 步 grep 退出码 1 被识别为"有效的不存在证据"而非故障，未盲目重试，也未静默吞掉（对应禁用清单第 6 条）
- **Action 格式**：本示例 6 步均走完整 shell 命令行（宿主无对应的专用工具），且一次只放一条
- **防幻觉**：耗时结论没有靠估算拍脑袋，而是实测一小批 + 采证慢用例占比；无法实测的部分在 Finish 中写明证据缺口
- **Finish 背书**：4 条结论逐一编号对应 Observation[3]~Observation[6]，缺口（全量实跑）明确说明

## 与 T1/T2 的关系 (Relation to T1/T2)

- T1（单步失败）/ T2（容错报错）验证的是**单点纪律**；本示例验证的是**多步全链路**：分支决策、中途修正结论方向、约束参数生效、Finish 证据编号
- 三者组合覆盖 SKILL.md「验证跑通的检查清单」全部 10 项
