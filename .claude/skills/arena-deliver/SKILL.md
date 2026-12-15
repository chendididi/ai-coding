---
name: arena-deliver
description: "Use when finalizing deliverables before submission — organizing files, writing README/API docs, and filling the AI usage log (AI_LOG.md). Triggers: 交付/整理交付件/写README/写API文档/AI日志/提交前准备. Examples: \"整理交付件\", \"写个README\", \"补 AI 日志\""
---

# 交付件整理（赛场版）

## 何时使用

- **最后 30 分钟**，无论功能做到哪一步
- 每完成一个阶段也可以先做一部分

## 核心原则

> **交付件是评委唯一能看到的东西。**
> 功能做到 80% 但交付件齐全，比功能 100% 但交付件混乱得分更高。
> 而且 AI 会话日志是**明确的评分项**，不做等于白丢分。

## 交付件清单（逐项打勾）

### P0 必备（不做直接扣分）

- [ ] `README.md` —— 项目说明 + **启动方式**（评委要能跑起来）
- [ ] `requirements.txt` / `pom.xml` —— 依赖清单
- [ ] `docs/DESIGN.md` —— 设计文档
- [ ] **`docs/AI_LOG.md` —— AI 使用记录 ★评分项**
- [ ] 代码能实际启动（**自己按 README 走一遍**）

### P1 强烈建议

- [ ] `docs/API.md` —— 接口清单
- [ ] `tests/` —— 至少主链路测试
- [ ] `.gitignore`
- [ ] 目录结构清晰

### P2 有余力

- [ ] `docs/CHANGELOG.md`
- [ ] 架构图（mermaid）
- [ ] 已知问题说明

## AI 日志模板（★最关键）

在 `docs/AI_LOG.md` 中记录，**边开发边记，不要最后补**：

```markdown
# AI 辅助研发日志

## 概览

| 项 | 值 |
|---|---|
| 模型 | DeepSeek |
| 工具 | CodeAgent 3.2 |
| 总轮次 | 约 25 轮 |
| 一次性成功率 | 约 85% |
| 主要返工点 | 接口字段约定、前端渲染 |

## 详细记录

| 时间 | Skill | 任务 | 输入摘要 | Token(估) | 产出 | 迭代 |
|---|---|---|---|---|---|---|
| 19:20 | arena-sdd-design | 需求拆解 | 命题全文 | ~2k | DESIGN.md | 1 |
| 19:35 | arena-code-gen | 数据模型 | 模型定义 | ~1k | models.py | 1 |
| 19:50 | arena-code-gen | 用户模块 | service+api | ~4k | user 相关 3 文件 | 2 |
| 20:30 | arena-rule-check | 全量机检 | 本地脚本 | 0 | 修复 2 ERROR | 1 |
| 21:00 | arena-test | 主链路单测 | 7 个用例 | ~1.5k | tests/ | 1 |

## 方法论

1. **SDD 先行**：先出设计文档再写代码，避免方向性返工
2. **Skill 约束**：用 arena-code-gen 约束分层与命名，规范类返工接近 0
3. **机器校验替代模型审查**：用 arena-rule-check 做规范检查，检查环节 0 token
4. **单模块生成**：一次只生成一个文件，避免长输出截断与上下文遗忘

## 反思

- 最有效的实践：_________（写你真实的体会）
- 最耗时的地方：_________
- 如果重来会改进：_________
```

> **为什么这份日志重要**：评分标准明确写了「如使用的模型/skill、token用量、迭代次数/时长」。
> 这份日志直接把这些数据摆给评委看，比让评委自己猜强得多。

## README 模板

```markdown
# <项目名>

一句话说明这个系统做什么。

## 快速开始

### 环境要求
- Python 3.10+

### 安装
```bash
pip install -r requirements.txt
```

### 启动
```bash
python -m app.main
```

### 访问
打开 http://localhost:8080

## 功能说明

| 功能 | 说明 | 入口 |
|---|---|---|
| ... | ... | ... |

## 目录结构

```
app/
├── api/     接口层
├── services/ 业务层
└── models.py 数据模型
docs/        设计文档与 AI 日志
tests/       测试
```

## 文档

- [设计文档](docs/DESIGN.md)
- [接口清单](docs/API.md)
- [AI 辅助研发日志](docs/AI_LOG.md)

## 已知限制

- ...
```

## API 文档模板

```markdown
# 接口清单

统一响应：`{"code": 0, "message": "ok", "data": {}}`

| 方法 | 路径 | 说明 | 入参 | 出参 |
|---|---|---|---|---|
| GET | /api/xxx | 查询列表 | `page`,`size` | `{items:[], total}` |
| POST | /api/xxx | 创建 | `{name}` | `{id}` |

## 错误码

| code | 含义 |
|---|---|
| 0 | 成功 |
| 400 | 参数错误 |
| 404 | 资源不存在 |
| 500 | 服务异常 |
```

## 提交前最终检查

- [ ] 按 README 命令**实际跑通**一遍
- [ ] 机检 0 ERROR
- [ ] `docs/` 四件套齐全（DESIGN / API / AI_LOG / README）
- [ ] 无 `.env`、密钥、临时文件
- [ ] 无 TODO 残留
- [ ] 打包提交