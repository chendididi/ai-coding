---
name: arena-rule-check
description: "Use when checking code against coding standards before submission, or when asked to review code quality/规范/军规/合规. Triggers: 检查规范/代码审查/提交前检查/跑校验/lint. Examples: \"帮我检查代码规不规范\", \"提交前跑一遍检查\", \"有没有硬编码\""
---

# 编码规范机检（赛场版）

## 何时使用

- 每写完一个模块，提交前跑一遍
- 最后一次提交前**必须**跑完整套

## 为什么用它而不是"让 AI 看看"

| 方式 | 可靠性 | 成本 |
|---|---|---|
| 让 AI 审查 | 不稳定，会漏，会幻觉 | 每次几千 token |
| **规则机检** | **确定性，100% 执行** | **0 token** |

> **这是省 token 最直接的手段。**把"检查"从 LLM 转成脚本，省下的 token 可以留给真正需要模型的地方。

## 执行流程

### 第 1 步：运行机检脚本

```bash
python .claude/skills/arena-rule-check/check.py <项目根目录>
```

输出示例：

```
[ERROR] app/main.py:42  RULE_NO_HARDCODE  疑似硬编码密码
[WARN ] app/services/user.py:18  RULE_BARE_EXCEPT  裸 except
[INFO ] 共检查 12 个文件，2 个错误，1 个警告
```

### 第 2 步：按严重级别处理

| 级别 | 含义 | 处理 |
|---|---|---|
| **ERROR** | 一票否决项（安全类） | **必须修** |
| **WARN** | 规范问题 | 全修，时间不够至少修主链路 |
| **INFO** | 建议 | 有余力再改 |

### 第 3 步：记录到 AI 日志

在 `docs/AI_LOG.md` 里记一行：

```
| 21:30 | 本地脚本 | arena-rule-check | 全量机检 | 0 | 修复 2 个 ERROR | 1轮 |
```

## 规则总览（从企业规范提炼）

| rule_id | 类别 | 级别 | 说明 |
|---|---|---|---|
| RULE_NO_HARDCODE | 安全 | ERROR | 禁止硬编码密码/IP/密钥 |
| RULE_SQL_INJECTION | 安全 | ERROR | SQL 必须参数化，禁止 f-string 拼 SQL |
| RULE_BARE_EXCEPT | 健壮 | ERROR | 禁止裸 except / except: pass |
| RULE_DROP_IF_EXISTS | 健壮 | ERROR | DROP 必须带 IF EXISTS |
| RULE_UPDATE_WHERE | 安全 | ERROR | UPDATE/DELETE 必须有 WHERE |
| RULE_NO_SELECT_STAR | 规范 | WARN | 禁止 SELECT * |
| RULE_NAMING_FILE | 命名 | WARN | 文件名小写下划线 |
| RULE_NAMING_FUNC | 命名 | WARN | 函数名小写下划线 |
| RULE_DOCSTRING | 可维护 | WARN | 公开函数需 docstring |
| RULE_ADD_COMMENT | 可维护 | INFO | 关键逻辑要有中文注释 |
| RULE_TODO_LEFT | 交付 | WARN | 提交前不能留 TODO/FIXME |
| RULE_PRINT_DEBUG | 规范 | WARN | 用 logging 而非 print 调试 |
| RULE_VERSION_HEADER | 版本 | INFO | 脚本头部维护版本记录 |

## 手工检查项（脚本查不了，但必须过）

- [ ] 所有接口路径都在 `docs/API.md` 里
- [ ] 所有外部依赖都在 `requirements.txt` 里
- [ ] README 里的启动命令**实际能跑通**
- [ ] 没有把 `.env` / 密钥文件提交上去

## 输出约束

- 只输出检查结果表和修复建议
- 不要输出整个文件内容
- 修复时只给 diff 或改动片段