# round7_human_review_state_and_persistence_plan

## 1. 背景

`round6_mvp_project_scaffold` 已经完成：`industrial-cognitive-mvp/` 可以独立运行，读取 frozen fixture，恢复 round5 的工程师交互复核能力。

当前 MVP 已具备：

- 事件列表。
- 长时序曲线。
- 异常窗口高亮和聚焦。
- 报告查看和导出。
- 证据链查看。
- Agent 分析链查看。
- Agent evidence_id 联动证据。
- 工程师反馈表单。
- 反馈历史展示。
- 独立 API contract。

但当前反馈和复核状态仍然写在 fixture 目录中：

```text
fixtures/current_snapshot/feedback/interactive_feedback_records.json
```

这适合演示，不适合后续持续复核。round7 的目标是把 MVP 从“可交互展示和反馈”升级为“有复核状态、有历史、有持久化”的工程师复核工作台。

## 2. round7 目标

任务名称：

```text
工程师复核状态与持久化
```

建议任务编号：

```text
round7_human_review_state_and_persistence
```

目标：

```text
把用户产生的复核状态、反馈记录和时间线从 fixture 中拆出来，写入独立持久化层。
```

第一版建议使用：

```text
FastAPI + SQLite + 静态前端
```

暂不引入复杂工作流引擎。

## 3. 核心原则

### 3.1 Fixture 只读

`fixtures/current_snapshot/` 应成为只读诊断包：

```text
fixtures/current_snapshot/
  events/
  reports/
  feedback/
  llm/
  timeseries/
```

后续运行时不再写入该目录。

### 3.2 用户数据独立

新建运行数据目录：

```text
data/
  review_state.db
```

该数据库保存：

- 当前事件复核状态。
- 工程师反馈。
- 状态变更历史。
- 操作时间线。

### 3.3 PoC 诊断包与 MVP 复核状态分离

诊断包回答：

```text
系统检测到了什么？
系统为什么这么分析？
系统引用了哪些证据？
```

复核状态回答：

```text
工程师看过了吗？
是否认可？
还缺什么证据？
最终怎么处理？
何时由谁确认？
```

## 4. Review State Model

建议状态：

```text
unreviewed
viewed
needs_more_evidence
confirmed
rejected
archived
```

含义：

```text
unreviewed
= 事件尚未被工程师查看

viewed
= 工程师已查看事件和报告，但尚未给出结论

needs_more_evidence
= 工程师认为需要补充现场证据或数据

confirmed
= 工程师确认 AI 分析基本成立，并完成必要人工确认

rejected
= 工程师不采纳本次 AI 分析

archived
= 事件复核结束并归档
```

## 5. 状态流转

建议允许的状态流转：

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

不建议允许：

```text
archived -> 任意状态
confirmed -> rejected
rejected -> confirmed
```

如果后续确实需要修改已确认/已拒绝结论，应通过“重新打开复核”动作，并记录审计日志。round7 第一版暂不做该能力。

## 6. 建议 SQLite 数据表

### 6.1 review_states

保存事件当前复核状态。

```sql
CREATE TABLE review_states (
  event_id TEXT PRIMARY KEY,
  current_status TEXT NOT NULL,
  assigned_engineer TEXT,
  updated_at TEXT NOT NULL,
  created_at TEXT NOT NULL
);
```

### 6.2 review_feedback

保存工程师反馈记录。

```sql
CREATE TABLE review_feedback (
  feedback_id TEXT PRIMARY KEY,
  event_id TEXT NOT NULL,
  report_id TEXT NOT NULL,
  review_status TEXT NOT NULL,
  is_ai_assessment_correct INTEGER,
  actual_cause TEXT,
  final_action TEXT,
  should_add_to_case_base INTEGER NOT NULL DEFAULT 0,
  engineer_notes TEXT,
  human_confirmation INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
```

### 6.3 review_timeline

保存事件复核时间线。

```sql
CREATE TABLE review_timeline (
  timeline_id TEXT PRIMARY KEY,
  event_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  from_status TEXT,
  to_status TEXT,
  summary TEXT NOT NULL,
  created_at TEXT NOT NULL
);
```

`event_type` 可选：

```text
event_imported
event_viewed
status_changed
feedback_submitted
human_confirmed
archived
```

## 7. API Contract 增量

当前已有：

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

round7 建议新增：

```text
GET  /api/review-state
GET  /api/review-state/{event_id}
POST /api/events/{event_id}/review-actions
GET  /api/events/{event_id}/timeline
```

### 7.1 GET /api/review-state

返回全部事件的当前复核状态。

支持查询：

```text
?status=unreviewed
?status=needs_more_evidence
```

### 7.2 GET /api/review-state/{event_id}

返回单个事件的当前复核状态。

### 7.3 POST /api/events/{event_id}/review-actions

统一提交状态动作。

示例请求：

```json
{
  "action": "mark_viewed",
  "target_status": "viewed",
  "summary": "工程师已查看报告和证据链"
}
```

建议 action：

```text
mark_viewed
request_more_evidence
confirm_assessment
reject_assessment
archive_event
```

### 7.4 GET /api/events/{event_id}/timeline

返回事件复核时间线。

## 8. 前端改造建议

### 8.1 事件列表增加筛选

新增状态筛选：

```text
全部
未复核
已查看
需补证
已确认
不采纳
已归档
```

事件卡片显示当前复核状态。

### 8.2 详情区增加复核动作按钮

建议按钮：

```text
标记已查看
需要补充证据
确认 AI 分析
不采纳 AI 分析
归档事件
```

按钮可根据当前状态禁用不合法动作。

### 8.3 反馈表单与状态动作解耦

当前反馈表单同时承担“写反馈”和“改状态”。round7 建议拆开：

```text
状态动作
= 改变事件复核状态

反馈表单
= 记录工程师说明、现场原因、最终动作
```

提交反馈后可自动写入 timeline，但不一定自动改变状态。是否改变状态由显式动作决定。

### 8.4 增加时间线面板

新增 tab：

```text
时间线
```

展示：

- 事件导入。
- 首次查看。
- 状态变更。
- 反馈提交。
- 人工确认。
- 归档。

## 9. 后端改造建议

新增：

```text
backend/app/services/review_state_service.py
backend/app/adapters/sqlite_review_store.py
backend/app/api/routes_review_state.py
backend/app/schemas/review_state.py
```

职责：

```text
sqlite_review_store.py
= SQLite 建表、读写、事务

review_state_service.py
= 状态流转校验、timeline 写入

routes_review_state.py
= API endpoint

review_state.py
= DTO / action schema
```

## 10. 数据初始化策略

首次启动时：

1. 读取 fixture events。
2. 对每个事件初始化 `review_states`。
3. 若事件没有状态，则写入：

```text
current_status = unreviewed
```

4. 写入 timeline：

```text
event_imported
```

不要把 fixture 中旧 feedback 自动当作当前状态来源。旧 feedback 可作为历史展示或迁移参考，但 round7 起应以 SQLite 为准。

## 11. 暂不做事项

round7 第一版不做：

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
- 不实现 archived 后重新打开。

## 12. 为什么暂不引入 LangGraph

当前 round7 目标是单机 MVP 的复核状态持久化。

SQLite + 明确状态机足够表达：

```text
事件状态
反馈记录
状态变更
时间线
```

LangGraph 更适合后续：

- 人审 interrupt/resume。
- 多 Agent 多轮任务编排。
- 工单流转。
- 跨会话恢复。
- 多人协作状态。

建议等 round8 或更后续再评估。

## 13. 验收标准

round7 完成时应满足：

- `fixtures/current_snapshot/` 不再被运行时写入。
- 新增 `data/review_state.db`。
- 首次启动可自动初始化事件状态。
- 事件列表可显示并筛选复核状态。
- 工程师可执行合法状态动作。
- 非法状态流转被后端拒绝。
- 工程师反馈保存到 SQLite。
- 单事件时间线可查看。
- 测试覆盖：
  - DB 初始化。
  - 状态流转成功。
  - 非法状态流转失败。
  - 反馈保存。
  - 时间线生成。
- 浏览器验证通过。

## 14. 后续 round8 方向

round7 完成后，下一阶段可考虑：

```text
round8_review_workflow_and_case_learning
```

可能内容：

- 多轮复核。
- 复核结论沉淀为案例。
- 轻量案例库维护。
- 工程师角色。
- 是否引入 LangGraph interrupt/resume。

