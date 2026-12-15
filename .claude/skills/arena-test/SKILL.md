---
name: arena-test
description: "Use when writing or generating unit tests / API tests for the competition code, or when asked to improve test coverage. Triggers: 写测试/单元测试/补测试/覆盖率/pytest. Examples: \"给这个模块写单测\", \"补一下测试\", \"怎么测这个接口\""
---

# 测试生成（赛场版）

## 何时使用

- 核心模块写完后
- 时间有余量时（**优先级：主链路 > 边界 > 覆盖率数字**）

## 核心原则

> **比赛里测试是"证明能跑"的证据，不是 KPI。**
> 5 个高价值测试 > 50 个凑数的 `assert True`。

## 优先级（严格按序，做完一个再下一个）

| 优先级 | 测什么 | 数量建议 |
|---|---|---|
| **P0** | 主链路 happy path：输入 → 输出正确 | 每个核心接口 1 个 |
| **P1** | 关键错误分支：参数非法、资源不存在 | 每个核心接口 1~2 个 |
| **P2** | 边界：空值、极值、超长 | 挑 2~3 个最重要的 |
| **P3** | 其他 | 时间有剩再说 |

题面指定用例优先。结合可用环境选 unittest、pytest 或直接运行样例。预期值从题意独立推导，隔离数据。以下框架、字段、状态码和路径仅作示例，按真实契约替换。

## 测试代码规范

### 1. 命名要说明意图

```python
# 好
def test_get_user_returns_user_when_exists():
def test_get_user_raises_when_not_found():

# 差
def test1():
def test_get_user():
```

### 2. 三段式结构

```python
def test_create_order_with_valid_data():
    # Arrange：准备
    payload = {"user_id": 1, "amount": 100}

    # Act：执行
    resp = client.post("/api/orders", json=payload)

    # Assert：断言
    assert resp.status_code == 200
    assert resp.json()["data"]["amount"] == 100
```

### 3. 断言要具体

```python
# 好：断言具体值和结构
assert resp.json()["code"] == 0
assert len(resp.json()["data"]) == 3

# 差：只断言不报错
assert resp.status_code == 200
```

### 4. 一个测试只测一件事

不要在一个 test 函数里断言 20 条不相关的行为。

## FastAPI 测试模板

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["code"] == 0


def test_create_rejects_missing_name():
    resp = client.post("/api/items", json={})
    assert resp.status_code == 422  # 示例采用默认校验响应
    assert any("name" in error["loc"] for error in resp.json()["detail"])
```

## 纯函数测试模板

```python
import pytest
from app.services.calculator import calc_total


def test_calc_total_with_single_item():
    assert calc_total([{"price": 10, "qty": 2}]) == 20


def test_calc_total_raises_on_negative_qty():
    with pytest.raises(ValueError):
        calc_total([{"price": 10, "qty": -1}])
```

## 执行与留证

先跑题给样例与原有测试，再补针对性反例。用项目实际命令，如 python -m pytest -q 或 python -m unittest discover -s tests。检查实际收集数、失败和跳过，零条不能写通过。不要改坏工作代码或削弱断言。对每个需求编号填写预期、实际、命令、状态。无法执行说明原因。变更后复跑受影响用例，日志按实际记录。

- 数据加工核对列顺序、源表粒度、关联行数、空值、唯一键、合计。算法核对边界与复杂度。
- 财经题按需验证尾差归属、汇总守恒、重复执行、非法状态、失败后回滚。
- 页面题核对实际点击和结果，不以接口成功推断前端通过。手工操作待选手确认。
