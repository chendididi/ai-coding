---
name: arena-rule-check
description: "Use when checking code against coding standards before submission, or when asked to review code quality/规范/军规/合规. Triggers: 检查规范/代码审查/提交前检查/跑校验/lint. Examples: \"帮我检查代码规不规范\", \"提交前跑一遍检查\", \"有没有硬编码\""
---

# 编码规范机检（赛场版）

## 使用范围

规则允许时，在工程根目录执行 `python .claude/skills/arena-rule-check/check.py .`。也可替换最后的点为目标目录。需要核对覆盖文件数时使用默认文本模式。脚本扫描不调用模型，模型解读仍有成本。

退出码 0 表示未触发失败条件，1 表示有 ERROR 或严格模式存在 WARN，2 表示目录无效或没有可扫描文件。扫描 .py、.sql、.sh、.js、.ts、.html，跳过依赖、.claude 及超过 2 MiB 的文件。不含 Java。正则检查有漏报和误报，未覆盖项需手工核对，不能替代运行及业务验收。

先核实扫描目录和文件数，再复核 ERROR、WARN。按文件实情判断，不要为消除告警破坏题目规定的标准输出。修复后复测，简要记录工具、真实覆盖范围和遗留问题。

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
| RULE_DOCSTRING | 可维护 | WARN | 公开函数需 docstring |
| RULE_TODO_LEFT | 交付 | WARN | 提交前不能留 TODO/FIXME |
| RULE_PRINT_DEBUG | 规范 | WARN | 用 logging 而非 print 调试 |
| RULE_VERSION_HEADER | 版本 | INFO | 脚本头部维护版本记录 |

## 手工检查项（脚本查不了，但必须过）

- [ ] 适用的接口说明与代码一致
- [ ] 实际依赖均已声明
- [ ] README 里的启动命令**实际能跑通**
- [ ] 没有把 `.env` / 密钥文件提交上去

## 输出约束

- 只输出检查结果表和修复建议
- 不要输出整个文件内容
- 修复时只给 diff 或改动片段
