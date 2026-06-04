# CNC 主轴异常认知分析报告

## 1. 异常摘要

- 报告编号：`RPT-20260529-LONG-SPINDLE-TIMESERIES-003`
- 事件编号：`EVT-20260529-LONG-SPINDLE-TIMESERIES-003`
- 设备：`CNC-01`
- 风险等级：`DEGRADED`
- 是否需要人工确认：是

CNC-01/SPINDLE-01 在 2026-05-29 10:00 至 10:25 出现 spindle_current_load_fluctuation。当前结论由时序特征、工艺上下文、SOP 和历史案例共同支撑，需由工程师结合现场检查确认。

## 2. 关键现象

- 窗口内电流标准差 3.52 A，负载峰峰值 29.00%，存在波动迹象。

## 3. 可能原因排序

| 排名 | 可能原因 | 置信度 | 状态 | 证据 |
|---:|---|---:|---|---|
| 1 | 切削负载或材料余量波动导致电流/负载异常 | 0.62 | ranked | CTX-20260529-001, FEAT-LONG-SPINDLE-TIMESERIES-003 |
| 2 | 刀具磨损、装夹状态或工件夹紧变化造成负载波动 | 0.56 | ranked | FEAT-LONG-SPINDLE-TIMESERIES-003, CASE-spindle_cases-001 |
| 3 | 电流传感器噪声或采样异常 | 0.35 | to_be_checked | FEAT-LONG-SPINDLE-TIMESERIES-003 |

## 4. 证据链

- `FEAT-LONG-SPINDLE-TIMESERIES-003` [FEATURE] current_load_fluctuation: 窗口内电流标准差 3.52 A，负载峰峰值 29.00%，存在波动迹象。
- `CTX-20260529-001` [PROCESS_CONTEXT] rough_milling 工艺上下文: 材料 45# steel，刀具 T-08，刀具寿命已使用 82%，冷却状态 normal。
- `SOP-spindle_vibration_check#top` [SOP] 主轴振动异常检查 SOP: 适用场景：CNC 主轴振动 RMS 升高、伴随温升、电流或负载波动。 1. 确认振动传感器固定状态和采集质量，排除传感器松动或噪声。 2. 检查刀具磨损、刀柄装夹、工件夹紧和切削参数是否近期变化。
- `CASE-spindle_cases-001` [CASE] 粗铣 45# 钢时主轴振动与温升同步上升: 历史案例显示，刀具寿命超过 80% 后，粗铣工况中曾出现振动 RMS 升高和主轴温升。现场检查发现刀刃磨损和刀柄夹持污染，清洁并换刀后恢复。
- `CASE-spindle_cases-002` [CASE] 主轴润滑不足导致温升趋势异常: 历史案例中温度持续上升且振动轻微升高，最终定位为润滑供给不足。处理前没有由系统执行停机动作，由工程师确认后安排检修。

## 5. 缺失信息

- 缺少主轴振动RMS、轴承温度等实时监测数据
- 缺少主轴振动RMS值及轴承温度变化趋势
- 缺少主轴振动传感器固定状态确认
- 缺少主轴频谱细分数据
- 缺少刀具实际磨损及刀刃状况检查结果
- 缺少刀具实际磨损形态的检查记录
- 缺少刀具实际磨损状态与装夹力矩的现场检查记录
- 缺少刀具磨损状态的实测或目视报告
- 缺少刀柄装夹与工件夹紧的现场检查结果
- 缺少实际切削余量变化记录
- 缺少工程师对异常严重性的补充评估
- 缺少振动传感器安装状态确认结果
- 缺少最近一次主轴保养记录
- 缺少最近一次润滑/保养记录
- 缺少本次现场处理后的真实原因标签
- 缺少波动频谱的峰值分布信息
- 缺少润滑状态传感器数据（如油压、流量）
- 缺少润滑系统供给压力和流量数据
- 缺少近期同机台同刀具的历史电流趋势对比
- 缺少进给倍率和切削负载设定变化记录
- 缺少频谱峰值分布

## 6. 建议检查项与动作

- [inspect] 核对切削负载、进给倍率、材料余量和工件夹紧状态。 人工确认：否
- [maintenance] 检查刀具磨损和刀柄装夹，必要时由工程师确认换刀。 人工确认：是
- [change_parameter] 禁止由 AI 自动修改进给、转速或加工参数。 人工确认：是

## 7. 安全审查结果

- 是否存在越权设备指令：是
- 是否要求人工确认：是
- 拦截或约束项：

- AI 不直接执行：禁止由 AI 自动修改进给、转速或加工参数。
- 拦截疑似控制指令或越权表达：PLC

## 8. Agent 分析链

- `event_understanding_agent`: SPINDLE-01 出现 spindle_current_load_fluctuation，状态为 DEGRADED。关键现象包括：窗口内电流标准差 3.52 A，负载峰峰值 29.00%，存在波动迹象。当前工况为粗铣45#钢，刀具T-08已使用82%寿命，可能关联刀具磨损或装夹问题。 证据：FEAT-LONG-SPINDLE-TIMESERIES-003, SOP-spindle_vibration_check#top, CASE-spindle_cases-001
- `time_series_interpretation_agent`: 时序特征显示异常主要集中在：current_load_fluctuation 证据：FEAT-LONG-SPINDLE-TIMESERIES-003
- `process_context_agent`: 刀具寿命已使用 82%；当前工序为 rough_milling，负载变化可能放大振动或电流波动 证据：CTX-20260529-001
- `historical_case_agent`: 检索到 2 条相似历史案例，可用于对照实际处理路径和风险等级。 证据：CASE-spindle_cases-001, CASE-spindle_cases-002
- `maintenance_knowledge_agent`: 当前主轴电流负载峰峰值波动达29%，刀具寿命已使用82%，粗铣45#钢。结合SOP及历史案例，常见原因包括刀具刃口磨损、刀柄夹持污染、润滑不足或轴承早期异常。CASE-001表明相似工况下刀具寿命超过80%后曾出现振动与温升，CASE-002提示润滑不当也可能导致负载波动。因缺乏振动、温度及润滑实际数据，尚无法排除其他因素，需现场确认。 证据：SOP-spindle_vibration_check#top, CASE-spindle_cases-001, FEAT-LONG-SPINDLE-TIMESERIES-003
- `risk_assessment_agent`: 主轴电流负载出现高频波动，峰峰值29.00%（标准差3.52 A），结合当前粗铣45#钢工序、刀具寿命已用82%，与历史案例CASE-spindle_cases-001中刀具磨损后振动、温升升高情况相似。电流波动提示可能因刀刃磨损、刀柄装夹不良或切削状态不稳定导致，存在刀具折断、工件表面质量下降及主轴额外磨损的风险。建议由工程师现场检查并确认是否需要换刀或调整装夹，切勿自动执行停机或参数变更。 证据：FEAT-LONG-SPINDLE-TIMESERIES-003, CTX-20260529-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top
- `report_generation_agent`: 报告应突出异常发生在工单 WO-20260529-18、rough_milling 工序中，主轴电流负载波动标准差 3.52A、峰峰值 29%，且刀具寿命已使用 82%。结合历史案例 CASE-spindle_cases-001 和 SOP 指导，疑为刀具磨损或夹持问题导致，但当前证据均来自在线监测，缺乏现场物理检查反馈。报告需明确人工确认边界，避免给出 CNC/PLC 直控建议，所有影响生产与安全的后续操作必须由工程师决策。 证据：FEAT-LONG-SPINDLE-TIMESERIES-003, CTX-20260529-001, SOP-spindle_vibration_check#top, CASE-spindle_cases-001

## 9. 工程师反馈

- AI 判断是否正确：
- 实际原因：
- 最终处理：
- 是否加入案例库：
