# UncleKK ReAct Loop

> 用 ReAct 推理-行动范式让 Agent 边想边做，减少多步调用类任务的幻觉与步骤遗漏；含真实环境校验与禁用红线。

ReAct（推理-行动）范式方法论技能——把"思考"与"行动"交织进行：每步先想清楚要干嘛（Thought），再真实调工具或执行动作（Action），看返回结果（Observation），基于结果决定下一步，直到任务完成（Finish）。解决纯推理易幻觉、纯行动易瞎撞的问题。适用于需要多次工具调用、先看结果再决策、有顺序依赖、或单轮易出错的场景。触发词：多步任务、推理-行动、ReAct、需要调用工具、分步解决、边想边做。 Guide for the ReAct (Reasoning + Acting) paradigm: interleave chain-of-thought reasoning with concrete tool/action invocations, observe the result, and iterate until the task is solved. Use when a task needs multiple tool calls, requires deciding between thinking and acting, or cannot be finished in a single step.

## 安装

将此技能克隆到你的 WorkBuddy 技能目录：

```bash
git clone https://github.com/KKWong3614/unclekk-react-loop.git "$HOME/.workbuddy/skills/unclekk-react-loop"
```

或下载 Release 中的 zip，解压到技能目录即可。

## 目录结构

```
unclekk-react-loop/
├── SKILL.md      # 技能主文件（含 frontmatter）
├── README.md     # 本文件
├── LICENSE       # MIT 许可证
├── references/   # 参考文档（如有）
├── scripts/      # 可执行脚本（如有）
└── templates/    # 模板（如有）
```

## 版本

当前版本：`1.1.5`

## 许可证

[MIT](LICENSE) © 2026 KK大叔 (UncleKK)
