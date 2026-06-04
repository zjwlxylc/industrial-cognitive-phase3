# Project FAQ

## Phase 3 和 Phase 4 有什么区别？

Phase 3 是治理和发布准备阶段，回答的是：

```text
当前系统、文档、测试、边界、证据是否已经整理清楚？
哪些事还不能做？
哪些事要审批？
```

Phase 4 是下一轮入口审批和候选工作流阶段，回答的是：

```text
在这些边界下，下一轮到底允许推进哪一类事情？
需要谁审批？
哪些仍然只能规划不能实现？
```

| 阶段 | 本质 | 做了什么 | 没做什么 |
| --- | --- | --- | --- |
| Phase 3 | governance/readiness（治理/准备）闭环 | release evidence、governance gate、deferred decisions register、final handoff、workspace naming cleanup | 不批准真实 provider 扩展，不接工业系统，不证明 production safety（生产安全） |
| Phase 4 | entry criteria（入口标准）和 governance kickoff（治理启动） | 从 Phase 3.7 deferred decisions（延期决策）里挑可进入下一步的事项，先做入口标准和审批路径 | 不能默认开始真实 provider、OPC-UA/MQTT、MES/ERP/CMMS、CNC/PLC/SCADA |

简短说：

```text
Phase 3 是“证明我们准备得怎么样”。
Phase 4 是“决定下一步能不能开始做什么”。
```

Phase 3 的 release evidence（发布证据）不等于 approval（批准）。
Phase 4 的第一步是防止把 evidence 误当成 approval。

因此 Phase 4.0 不应直接开始接真实设备或扩展 provider adapter，而应先做
Phase 4 Entry Criteria And Governance Kickoff，明确 retries、rate limits、
provider security、retention、metrics、roles/permissions、real provider
expansion 等事项中哪些可以进入规划，哪些必须先有 approval record（审批记录）。

