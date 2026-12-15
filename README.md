# AI Coding 大赛 · Skill 工具包

> 从 reportagent（企业级 AI 研发平台）的工程实践中提炼，针对 3 小时封闭命题赛改制。

## 快速开始

```bash
# 1. 把这个目录复制到你的比赛项目根目录
cp -r .claude /path/to/your/project/

# 2. CodeAgent 会自动加载 .claude/skills/ 下的 skill
# 3. 开赛后第一句话：
#    "使用 arena-coding 流程，先用 arena-sdd-design 帮我拆解需求"
```

## Skill 清单

| Skill | 作用 | 关键产出 |
|---|---|---|
| **arena-coding** | **总控入口**：节奏表、skill 路由、铁律 | 作战计划 |
| arena-sdd-design | 需求拆解 → 设计文档 | `docs/DESIGN.md` |
| arena-code-gen | 分层/命名/安全规范下生成代码 | 可运行代码 |
| arena-rule-check | **可运行**的规范机检脚本（0 token） | 违规清单 |
| arena-test | 按优先级生成测试 | `tests/` |
| arena-dfx | 五维 DFx 自检 | 自检报告 |
| arena-deliver | 交付件整理 + **AI 日志** | `README`/`API`/`AI_LOG` |

## 从 reportagent 提炼了什么

| 来源（reportagent） | 提炼为 | 说明 |
|---|---|---|
| `StepId` 环节化的 skill 绑定机制 | 按开发阶段拆 skill | 每个阶段一个 skill，用哪个读哪个 |
| `skill_template.py` 模板驱动章节 | `arena-sdd-design/template.md` | 模板即评分点，章节不可增删 |
| `regulations/*.json` 三种检查类型 | `arena-rule-check/check.py` | forbid / require_when / require_each 落地为可执行脚本 |
| `llm_trace.py` / `event_log.py` | `AI_LOG.md` 模板 | 对应"token用量、迭代次数"评分项 |
| 分层纪律（Controller 不碰 DAO） | `arena-code-gen` 分层表 | 搬入比赛的轻量版 |
| `DegenGuardMiddleware` 防退化 | 省 token 实操手段 | 单模块生成、及时开新会话 |
| `doc/` 十七份文档的组织法 | `arena-deliver` 交付件清单 | hub→detail、清单不两处维护 |

## 机检脚本

```bash
python .claude/skills/arena-rule-check/check.py .           # 人工可读
python .claude/skills/arena-rule-check/check.py . --json    # 机器可读
python .claude/skills/arena-rule-check/check.py . --strict  # WARN 也算失败
```

11 条规则，覆盖安全 / 健壮 / 规范 / 命名 / 可维护 / 交付 六类，零第三方依赖。

## 时间线（3 小时）

```
19:00  读题 7min
19:07  SDD 设计 15min        ← arena-sdd-design
19:22  搭骨架 8min
19:30  主功能 70min          ← arena-code-gen
20:40  补功能/边界 20min
21:00  机检+修复 15min       ← arena-rule-check
21:15  核心测试 15min        ← arena-test
21:30  DFx 自检 15min        ← arena-dfx
21:45  交付件整理 15min      ← arena-deliver
22:00  提交
```

**时间不够时的降级路径**：空壳跑通 → 主链路能演示 → 补文档和日志 → 提交。
宁可少做一个功能，也要保证「能跑 + 有文档 + 有日志」。

## 三条最容易丢分的

1. **AI 日志最后才补** → 边做边记，每阶段一行
2. **沉迷技术选型** → 15 分钟定死，之后不改
3. **一直加功能不整理** → 21:30 必须停手