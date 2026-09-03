# Changelog

## [1.3.4] - 2026-09-01

### 评测优化：软约束 -> 可验证硬门禁

- **新增 `scripts/validator.py`（红线合规校验器）**：把轨迹写成 JSON 跑一遍，输出 PASS/WARN/FAIL 的具体报错，覆盖步数上限、一步多 Action、Observation 空/泛泛/与 Thought 复述（编造启发式）、错误原样记录、禁用红线命令（rm -rf 等）、连续无进展、Finish 是否有 Observation 背书；退出码有 FAIL 为 1，可作 CI / 脚本门禁。
- **SKILL.md 新增「结构化轨迹与红线校验器」章节**：规定每步维护结构化 JSON 产出，Finish 前必跑校验器，出现 FAIL 不得 Finish、须修正后重跑；把"文档提醒"升级为"运行后可定位的具体报错"，直接回应评测"软约束靠自觉 / 像说明书"的痛点。
- **验证清单新增校验器必跑项**。
- **诚实边界**：校验器对"编造"仅启发式检测，无法 100% 证明没编；宿主层 max_turns/wall-clock/无进展硬停仍需调用方配置，校验器不替代。
- **版本号统一**：五处版本引用 bump 到 `1.3.4`。

## [1.3.3] - 2026-09-01

### 发布确认 + 收尾修复

- **LICENSE 本地重建**：发布流程临时移出 LICENSE 后未恢复，本地一度缺失；已按标准 MIT 模板重建（版权人 KK，2026），技能目录恢复完整。注：SkillHub 服务端仍拒绝 LICENSE 上传，云端包不含 LICENSE，`license: MIT` 由 frontmatter 声明。
- **README 目录结构修正**：`references/e2e-example.md` 描述由残留的"7 步"更正为"6 步"，与正文轨迹一致。
- **版本号统一**：五处版本引用（SKILL / README / CHANGELOG / _meta / _skillhub_meta）全部对齐到 `1.3.3`。

## [1.3.2] - 2026-09-01

### 评测反馈改进（版本号统一 / 半截文档修复 / 开箱即用提升）

- **版本号统一**：修复 `_meta.json` 与 `_skillhub_meta.json` 停留在 `1.1.6` 的混乱，全部对齐到 `1.3.2`。
- **半截文档修复**：`references/e2e-example.md` 轨迹实际为 6 个 Action，但原文档误标"7 步"且 Finish 引用"7 号 Observation"（越界）、4 条依据编号全错位；已重做 Observation 显式编号 `[1]`~`[6]`，Finish 4 条依据与标注段步号全部对齐。同步修正 SKILL.md 中"7 步全轨迹""第 8 步收敛"两处步数引用。
- **开箱即用度提升**：「快速开始」新增"开箱即用 3 步路径"与"深入了解索引（references 地图）"，明确"全文 600+ 行是给作者/评测者备查，使用者只读关键几节即可"；「变更记录」标注"初次使用者可跳过"，降低初次阅读负担。

## [1.3.1] - 2026-08-31

### Minimal runnable example (addresses "lacking runnable script examples" feedback)

- **New `scripts/demo_react_loop.py`**: a zero-dependency, self-contained demo that truly executes the Thought→Action→Observation→Finish loop against a mock tool env (or `--real` to scan the actual `~/.workbuddy/skills/`). It embeds the skill's red lines — real Observation only (no fabrication), one Action per step, 10-step cap, verbatim error recording, and no-progress stop.
- Wired the script entry into「快速开始」and「最小可运行示例」in SKILL.md; synced README directory structure and version to `1.3.1`.
- unclekk-react-loop is a methodology skill, so previously only text trajectories + test-prompts existed; this adds the executable, code-level demo.

## [1.3.0] - 2026-08-30

### TRACE self-check remediation (skill-trace-checker, 20 sub-items — 16 below 5.0 at first pass)

- **Quick start + document map (fixes C progressive disclosure, E out-of-box)**: new「快速开始（30 秒上手）」with 3 ready-to-copy openers and a jump-to-section navigation table.
- **Capability boundaries (fixes T boundary transparency, A boundary definition, R fallback)**: new「能力边界说明」— ✅ 5 strong cases / ⚠️ 4 need-input cases / ❌ 6 out-of-scope items each with an alternative.
- **Audience (fixes A audience breadth)**: new「受众说明」covering 5 user types (individual user / framework author / team / skill author / evaluator) with the sections each should read.
- **Customization (fixes A customization)**: new「场景参数（用户可覆盖）」table — 7 overridable params (step cap / retries / language / trace verbosity / tool allowlist / evidence strictness / mid-course confirmation), overridable by a sentence in the request.
- **Trigger precision (fixes A trigger precision)**: new input→document routing table (7 input types → target section or reference file).
- **Data safety (fixes T data privacy)**: new「数据安全与脱敏」with 5 principles (no credentials in trajectory / redact before persisting / no unauthorized outbound / injection defense / minimal collection) + FAQ #7.
- **Error & vague-input handling (fixes R error handling, R stability)**: new「异常与信息不足的处理规范」— verbatim error recording, retry worthiness, assumed-version degradation instead of empty reply or vague ask-back, mandated missing-item prompt format, 4-level multi-task priority.
- **No-progress made operational (fixes R completeness, E content completeness)**: 3 concrete criteria (Observation fingerprint / substantively repeated Action / no new facts) replacing "judge by feel"; plus a structured Finish template.
- **Structure clarity (fixes C structure clarity)**: the loop diagram moved from「运行时硬保障」into「循环结构」where it belongs; T1/T2 promoted to a standalone「验证测试」section and T3 (multi-step complex) added.
- **Anti-patterns (fixes C anti-patterns)**: new `references/anti-patterns.md` — 4 error classes (fabricated Observation / multi-action step / no-progress spin / distorted convergence) each with ❌→✅ trajectory comparison, plus an 8-item taboo list and a 30-second self-check.
- **Deep FAQ (fixes C FAQ depth)**: new `references/faq-deep.md` — 10 questions covering domain adaptation, platform compatibility, customization, data safety, and MIT commercial licensing.
- **T3 validated live**: real-environment multi-step run (60 installed skills → 24 with references / 4 with LICENSE / 10 SKILL.md >400 lines), 3 Actions, all real Observations, recorded in the test-record table.

## [1.2.0] - 2026-08-30

### Optimization (from SkillHub official evaluation report, skillId 105635, evaluated at v1.1.6)

- **Trigger paths (fixes `adaptability.trigger` 4.3 — lowest scored item)**: new「触发方式与调用入口」section — three explicit trigger paths (user-explicit / agent-autonomous / caller-integration), a trigger decision rule (≥2 tool calls → trigger; single-step → no), and a clear statement that matching belongs to the host dispatch layer.
- **Runtime preconditions formalized (fixes `adaptability.boundary` 4.8)**: the host-execution-layer prerequisite promoted from a footnote to a formal section「运行前提与约束参数（硬性前置条件）」; new consolidated constraint quick table (10 steps / 2 retries / 2 stalled rounds / max_turns ≥12 / 600s / 3-round no-progress) as the single authoritative source of limit values.
- **FAQ (fixes `convention.antiPatternFaq` 4.8)**: new「常见问题 FAQ」section with 6 Q&A (ReAct vs pure reasoning / step overrun / Action format choice / when to upgrade to Reflexion or ToT / Finish self-check / Observation injection).
- **Single Action format rule (fixes `effectiveness.accuracy` 4.9)**: the two parallel format rules merged into one evaluation order — host tool first (`工具名[参数]`), full command line only when shell is the only option, never mixed.
- **Host config snippets + flow diagram (fixes `effectiveness.usability` 4.8)**: new「宿主配置参考片段」(generic pseudocode + WorkBuddy specifics) and「一图看懂循环」ASCII diagram; degradation note when hard guarantees are unconfigured (mitigates `reliability.stability` 4.5).
- **Combination guidance (fixes `effectiveness.completeness` 4.9)**: added Reflexion / ToT / multi-agent parallel ReAct entries.
- **End-to-end example (fixes `convention.docQuality` 4.8)**: new `references/e2e-example.md` — 7-step multi-tool trajectory with STOP decisions, error tolerance, and evidence-numbered Finish.
- **LICENSE added (official summary improvement #1)**: MIT license file now present, matching the README declaration.

## [1.1.5] - 初始发布

- 从 unclekk 技能生态导出，按 GitHub 发布标准打包。
- 规范化 SKILL.md frontmatter（slug / displayName / version / summary / license）。
- 补齐 README / LICENSE / .gitignore。
