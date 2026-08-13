# ReAct 原版提示词格式参考

摘自 ReAct 论文（Yao et al., 2022, arXiv 2210.03629）的 few-shot 骨架。
需要严格对齐"思考-行动-观察"格式时直接套用。

> **使用说明**：本文件为 ReAct 论文**原版 few-shot 参考**，保留论文原始格式（含 `Action: Finish[{answer}]`）。
> 实际落地格式以 `SKILL.md` 为准：本技能将 `Finish` 作为**独立终止标记** `Finish: <...>`，而非 `Action: Finish[...]`；Thought/Action/Observation 三段格式两者一致。

## 基础模板

```
任务：{task_description}

Thought: {reason about what to do next}
Action: {tool_name}[{argument}]
Observation: {result of the action}
Thought: {reason with the observation}
Action: {tool_name}[{argument}]
Observation: {result}
...
Thought: {I now have enough information}
Action: Finish[{final answer}]
```

## 可用动作约定（按场景自定义）

- `Search[query]` —— 检索外部信息
- `Lookup[keyword]` —— 在已检索内容里定位
- `Calculate[expr]` —— 计算
- `Read[path]` / `Bash[cmd]` —— 本地操作
- `Finish[answer]` —— 收敛答案

## 关键纪律（原版强调）

1. 一次只能有一个 Action，且必须等到 Observation 返回再继续
2. Thought 要显式说明"为什么选这个 Action、预期得到什么"
3. 若 Observation 不符合预期，下一轮 Thought 必须解释偏差并调整策略
4. 禁止虚构 Observation；拿不到就换 Action 或 Finish 说明限制

## 与 Reflexion / ToT 的关系（对比用）

- **ReAct**：单线程 想→做→看 循环，最朴素稳健
- **Reflexion**：在 ReAct 之外加一层"反思总结"，把失败经验写进记忆再重试
- **ToT**：把 Thought 展开成树，多分支搜索后择优，适合需要审慎决策的任务

三者不是替代关系，是复杂度递增：ReAct 打底，Reflexion 加记忆，ToT 加搜索。
