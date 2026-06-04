# 下一任务交接说明：round7_human_review_state_and_persistence

项目：工业认知增强 MVP  
当前工程：`industrial-cognitive-mvp/`  
建议任务：工程师复核状态与持久化  
建议任务编号：`round7_human_review_state_and_persistence`

---

## 1. 当前状态

`industrial-cognitive-mvp/` 已经完成 round6：

```text
独立 FastAPI MVP 工程
-> frozen fixture
-> 事件/报告/证据/Agent/时序 API
-> 静态工程师复核前端
-> 反馈表单
-> 反馈历史
```

当前运行时仍把交互反馈写入：

```text
fixtures/current_snapshot/feedback/interactive_feedback_records.json
```

这不适合长期运行。下一任务需要把用户复核状态与反馈写入独立持久化层。

---

## 2. 必读文件

开始前请读取：

```text
industrial-cognitive-mvp/README.md
industrial-cognitive-mvp/docs/mvp_architecture.md
industrial-cognitive-mvp/docs/api_contract.md
industrial-cognitive-mvp/docs/safety_boundaries.md
industrial-cognitive-mvp/docs/migration_log.md
industrial-cognitive-mvp/docs/round7_human_review_state_and_persistence_plan.md
```

---

## 3. round7 目标

实现：

```text
fixtures 只读
data/review_state.db 持久化用户复核状态、反馈和时间线
```

建议使用：

```text
SQLite
```

暂不引入远程数据库。

---

## 4. 建议实现范围

应完成：

- 新增 `data/review_state.db`。
- 新增 SQLite store。
- 新增 review state service。
- 新增 review state API。
- 新增 timeline API。
- 修改 feedback service，将反馈写入 SQLite。
- 前端增加状态筛选。
- 前端增加状态动作按钮。
- 前端增加时间线展示。
- 保证 `fixtures/current_snapshot/` 不再被运行时写入。

---

## 5. 建议状态模型

```text
unreviewed
viewed
needs_more_evidence
confirmed
rejected
archived
```

建议状态流转：

```text
unreviewed -> viewed
viewed -> needs_more_evidence
viewed -> confirmed
viewed -> rejected
needs_more_evidence -> viewed
needs_more_evidence -> confirmed
needs_more_evidence -> rejected
confirmed -> archived
rejected -> archived
```

---

## 6. 建议新增 API

```text
GET  /api/review-state
GET  /api/review-state/{event_id}
POST /api/events/{event_id}/review-actions
GET  /api/events/{event_id}/timeline
```

保留当前 API：

```text
GET /api/events
GET /api/events/{event_id}
GET /api/events/{event_id}/report
GET /api/events/{event_id}/evidence
GET /api/events/{event_id}/agent-findings
GET /api/timeseries
GET /api/feedback?event_id=...
POST /api/feedback
```

但 `POST /api/feedback` 应改为写 SQLite。

---

## 7. 暂不做事项

- 不接真实 CNC/PLC/SCADA。
- 不做自动停机。
- 不自动修改加工参数。
- 不接 OPC-UA/MQTT。
- 不接 MES/ERP/CMMS。
- 不引入复杂工单系统。
- 不引入复杂权限系统。
- 不引入 LangGraph。
- 不做多用户登录。
- 不做远程数据库。

---

## 8. 验收标准

完成后应满足：

- MVP 可独立启动。
- `fixtures/current_snapshot/` 不再被运行时写入。
- `data/review_state.db` 自动创建。
- 事件状态可初始化、读取、筛选。
- 合法状态流转成功。
- 非法状态流转失败。
- 工程师反馈保存到 SQLite。
- 时间线记录状态动作和反馈提交。
- 前端可查看状态、执行动作、查看时间线。
- `pytest -q` 通过。
- 浏览器验证通过。

---

## 9. 建议启动提示词

下一任务可直接使用：

```text
请读取：
D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\docs\round7_human_review_state_and_persistence_plan.md
D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\docs\next_review_state_handoff.md

然后开始 round7_human_review_state_and_persistence。

目标是在 industrial-cognitive-mvp 中实现工程师复核状态与 SQLite 持久化。

要求 fixtures/current_snapshot 只读，用户产生的复核状态、反馈和时间线写入 data/review_state.db。

继续保持安全边界：不接真实 CNC/PLC/SCADA，不做自动控制，不引入复杂工单系统，暂不引入 LangGraph。
```

