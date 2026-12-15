# AI Coding 大赛 · Skill 工具包

> 从 reportagent（企业级 AI 研发平台）的工程实践中提炼，针对 3 小时封闭命题赛改制。

## 从这里开始

打开 [初赛现场手册](docs/PLAYBOOK.md)。按现场规则使用，比赛期间仅使用 CodeAgent 3.2 + DeepSeek。赛前用模拟题确认 Skill 能加载，其他资料和本地脚本按赛方许可使用。以下为工具包建议，题面、指定模板与现场规则优先。

1. 复制本仓库的 `.claude/skills/arena-*` 到工作目录对应位置，保留已有设置。手册供选手阅读，不必复制进答题目录。
2. 验证 CodeAgent 能否读到 `.claude/skills/arena-coding/SKILL.md`。未识别时使用手册 A 的直接读取方式。
3. 先提供整卷、附件和评分要求，发送 01。核对卷面后用 02 建表，按题型选 03 设计、04 算法或数据、05 全栈，逐题重复。06–10 是全局收尾。A–E 用于应急。
4. Windows PowerShell 可在工具包根目录执行以下命令。把目标换成实际路径。若发现同名目录，先看差异再合并。

```powershell
$target = 'D:\exam\.claude\skills'
New-Item -ItemType Directory -Path $target -Force | Out-Null
Get-ChildItem -Directory .claude/skills/arena-* | ForEach-Object {
    if (Test-Path (Join-Path $target $_.Name)) { Write-Warning "已存在，跳过 $($_.Name)" }
    else { Copy-Item -LiteralPath $_.FullName -Destination $target -Recurse }
}
```

**第一条短提示词**

> 使用 arena-coding。先读全部赛题、附件和评分要求，只做整卷排程，不写代码。列每题及子问的分值、必交物、最小可验收样例、依赖、预算和切题时刻。分值未知留空。21:45 开始复跑交付副本，21:55 留给我提交。指出首题、关键假设与读不到的材料。

## Skill 清单

| Skill | 作用 | 关键产出 |
|---|---|---|
| **arena-coding** | **总控入口**：节奏表、skill 路由、铁律 | 作战计划 |
| arena-sdd-design | 需求拆解 → 设计文档 | `docs/DESIGN.md` |
| arena-code-gen | 分层/命名/安全规范下生成代码 | 可运行代码 |
| arena-rule-check | **可运行**的规范机检脚本（脚本本身不调用模型） | 违规清单 |
| arena-test | 按优先级生成测试 | `tests/` |
| arena-dfx | 五维 DFx 自检 | 自检报告 |
| arena-deliver | 交付副本复跑 + **AI 日志摘要** | `README`/`API`/`AI_LOG` |

## 从 reportagent 提炼了什么

| 来源（reportagent） | 提炼为 | 说明 |
|---|---|---|
| `StepId` 环节化的 skill 绑定机制 | 按开发阶段拆 skill | 每个阶段一个 skill，用哪个读哪个 |
| `skill_template.py` 模板驱动章节 | `arena-sdd-design/template.md` | 按原题裁剪，需求与验收证据同表 |
| `regulations/*.json` 三种检查类型 | `arena-rule-check/check.py` | 本地规则扫描，按覆盖范围复核 |
| `llm_trace.py` / `event_log.py` | `AI_LOG.md` 模板 | 对应"token用量、迭代次数"评分项 |
| 分层纪律（Controller 不碰 DAO） | `arena-code-gen` 分层表 | 搬入比赛的轻量版 |
| `DegenGuardMiddleware` 防退化 | 省 token 实操手段 | 按需读文件，只在必要时换会话 |
| `doc/` 十七份文档的组织法 | `arena-deliver` 交付件清单 | hub→detail、清单不两处维护 |

## 机检脚本

```bash
python .claude/skills/arena-rule-check/check.py .           # 人工可读
python .claude/skills/arena-rule-check/check.py . --json    # 机器可读
python .claude/skills/arena-rule-check/check.py . --strict  # WARN 也算失败
```

11 条规则，覆盖安全 / 健壮 / 规范 / 命名 / 可维护 / 交付 六类，零第三方依赖。

退出码 0 为未触发失败条件，1 为规则触发失败，2 为无有效扫描范围（含 0 个文件）。JSON 模式也要看退出码。目标应指向实际答题源码。脚本跳过 .claude，不扫描 Java，不能代替原题验收。详见 [规则及限制](.claude/skills/arena-rule-check/SKILL.md)。

## 180 分钟怎样分

| 时间 | 目标 |
|---|---|
| 19:00–19:22 | 全卷排程，标识必做项和预期结果 |
| 19:22–20:40 | 按题切换，先完成各题可验收的版本 |
| 20:40–21:00 | 补遗漏子问及关键边界 |
| 21:00–21:30 | 规范检查、原题样例和独立回归 |
| 21:30–21:45 | 冻结新功能，检查财经口径及 DFx |
| 21:45–21:55 | 核对交付清单，从副本复跑 |
| 21:55–22:00 | 选手上传并核对回执 |

## 这版的关键取舍

- 多题累加。先给每题定切题时刻，保留全部明确要求。相同问题连续两轮卡住就记录复现和可运行版本，转下一项。
- 默认用设计文档内一张表维护需求、任务、预期、实现和证据，结合题目格式裁剪。用独立样例核对金额、尾差、重复入账和关联粒度。
- 原始会话按要求保留。阶段摘要记录实际工具、模型、Skill、时间、轮次及可见 Token。缺失值标明未提供。脚本运行与模型解读成本分开。
- 进入决赛后可用真实记录准备 10 分钟讲解。1 分钟讲题目与取舍，4 分钟演示主流程和异常，2 分钟讲设计及财经规则，2 分钟讲 AI 协作与验证证据，1 分钟讲限制。
