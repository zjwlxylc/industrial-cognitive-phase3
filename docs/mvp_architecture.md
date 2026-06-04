# MVP 架构说明

## 目标

把 round5 的交互复核能力从 PoC 中拆出，形成独立可运行的工程师复核 MVP。

## 分层

```text
backend/app/main.py
-> api routes
-> services
-> adapters
-> fixtures/current_snapshot
```

### API 层

位置：

```text
backend/app/api/
```

职责：

- 暴露稳定 MVP API contract。
- 不把 PoC 原始 JSON 直接无包装地暴露给前端。

### Service 层

位置：

```text
backend/app/services/
```

职责：

- 把 fixture 中的 PoC 输出转换为 MVP DTO。
- 管理反馈记录。
- 保留安全边界信息。

### Adapter 层

位置：

```text
backend/app/adapters/
```

职责：

- 读取 frozen fixture。
- 隔离 PoC 文件结构。

### Static 前端

位置：

```text
backend/app/static/
```

职责：

- 提供工程师复核界面。
- 展示事件、曲线、报告、证据、Agent finding。
- 提交反馈。

## 当前不做

- 不连接真实设备。
- 不运行 PoC pipeline。
- 不调用 live LLM。
- 不使用数据库。
- 不引入工单系统。
