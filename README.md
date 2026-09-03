# UncleKK ReAct Loop · 推理-行动闭环

> 用 ReAct 推理-行动范式让 Agent 边想边做，减少多步调用类任务的幻觉与步骤遗漏；含真实环境校验与禁用红线。
>
> Uses the ReAct (Reasoning + Acting) paradigm so the agent thinks while acting, reducing hallucinations and missed steps in multi-call tasks; includes real-environment validation and hard red lines.

ReAct（推理-行动）范式方法论技能——把"思考"与"行动"交织进行：每步先想清楚要干嘛（Thought），再真实调工具或执行动作（Action），看返回结果（Observation），基于结果决定下一步，直到任务完成（Finish）。解决纯推理易幻觉、纯行动易瞎撞的问题。适用于需要多次工具调用、先看结果再决策、有顺序依赖、或单轮易出错的场景。触发词：多步任务、推理-行动、ReAct、需要调用工具、分步解决、边想边做。

The ReAct (Reasoning + Acting) methodology skill interleaves "thinking" and "acting": at each step, first clarify the intent (Thought), then actually invoke a tool or perform an action (Action), observe the result (Observation), and decide the next step based on it — repeating until the task is finished (Finish). It solves the problems of pure reasoning (prone to hallucination) and pure acting (prone to random flailing). Use it for tasks needing multiple tool calls, decisions based on observed results, sequential dependencies, or single-pass error-proneness. Trigger words: 多步任务 / 推理-行动 / ReAct / 需要调用工具 / 分步解决 / 边想边做.

## 安装 Installation

将此技能克隆到你的 WorkBuddy 技能目录：
Clone this skill into your WorkBuddy skills directory:

```bash
git clone https://github.com/KKWong3614/unclekk-react-loop.git "$HOME/.workbuddy/skills/unclekk-react-loop"
```

或下载 Release 中的 zip，解压到技能目录即可。
Or download the zip from the Release and extract it into your skills directory.

## 快速开始 Quick Start

不用读完文档：**把任务原样发出来，补一句"用 ReAct 分步做"**。

Start without reading everything: **send your task as-is and add "用 ReAct 分步做"** (do it step by step with ReAct).

```
用 ReAct 分步做：先查一下 ~/.workbuddy/skills/ 下有哪些技能，找出名字带 memory 的，再告诉我各自的版本号。
```

## 目录结构 Directory Structure

```
unclekk-react-loop/
├── SKILL.md                      # 技能主文件（含 frontmatter）
├── README.md                     # 本文件
├── LICENSE                       # MIT 许可证
├── CHANGELOG.md                  # 版本变更记录
├── scripts/
│   ├── demo_react_loop.py        # 最小可运行示例（零依赖、可执行的闭环演示）
│   └── validator.py              # 红线合规校验器（Finish 前自检，软约束变可验证报错）
└── references/
    ├── e2e-example.md            # 多步复杂场景完整轨迹（6 步，含 STOP 决策与证据编号）
    ├── anti-patterns.md          # 4 类错误用法的 ❌→✅ 轨迹级对照 + 禁忌清单
    ├── faq-deep.md               # 深度 FAQ 10 题（领域适配/平台兼容/定制化/数据安全/商用授权）
    ├── react_prompt.md           # ReAct 论文原版 few-shot 格式参考
    └── evolution-log.md          # 进化与审计流水
```

## 版本 Version

当前版本：`1.3.4`
Current version: `1.3.4`

## 许可证 License

[MIT](LICENSE) © 2026 KK大叔 (UncleKK)
