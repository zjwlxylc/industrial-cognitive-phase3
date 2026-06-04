# CNC 主轴异常认知分析报告

## 1. 异常摘要

- 报告编号：`RPT-20260529-LONG-SPINDLE-TIMESERIES-001`
- 事件编号：`EVT-20260529-LONG-SPINDLE-TIMESERIES-001`
- 设备：`CNC-01`
- 风险等级：`DEGRADED`
- 是否需要人工确认：是

CNC-01/SPINDLE-01 在 2026-05-29 08:30 至 08:45 出现 spindle_vibration_anomaly。当前结论由时序特征、工艺上下文、SOP 和历史案例共同支撑，需由工程师结合现场检查确认。

## 2. 关键现象

- 窗口内主轴振动 RMS 相比基线升高 86.7%，窗口均值 3.92 mm/s。

## 3. 可能原因排序

| 排名 | 可能原因 | 置信度 | 状态 | 证据 |
|---:|---|---:|---|---|
| 1 | 刀具磨损或装夹状态变化导致振动升高 | 0.68 | ranked | CTX-20260529-001, FEAT-LONG-SPINDLE-TIMESERIES-001 |
| 2 | 润滑不足或主轴轴承早期异常，需要结合温升和频谱进一步排查 | 0.52 | ranked | FEAT-LONG-SPINDLE-TIMESERIES-001, SOP-spindle_vibration_check#top |
| 3 | 单纯传感器误差或安装松动 | 0.34 | to_be_checked | FEAT-LONG-SPINDLE-TIMESERIES-001 |

## 4. 证据链

- `FEAT-LONG-SPINDLE-TIMESERIES-001` [FEATURE] vibration_rms_increase: 窗口内主轴振动 RMS 相比基线升高 86.7%，窗口均值 3.92 mm/s。
- `CTX-20260529-001` [PROCESS_CONTEXT] rough_milling 工艺上下文: 材料 45# steel，刀具 T-08，刀具寿命已使用 82%，冷却状态 normal。
- `SOP-spindle_vibration_check#top` [SOP] 主轴振动异常检查 SOP: 适用场景：CNC 主轴振动 RMS 升高、伴随温升、电流或负载波动。 1. 确认振动传感器固定状态和采集质量，排除传感器松动或噪声。 2. 检查刀具磨损、刀柄装夹、工件夹紧和切削参数是否近期变化。
- `CASE-spindle_cases-001` [CASE] 粗铣 45# 钢时主轴振动与温升同步上升: 历史案例显示，刀具寿命超过 80% 后，粗铣工况中曾出现振动 RMS 升高和主轴温升。现场检查发现刀刃磨损和刀柄夹持污染，清洁并换刀后恢复。
- `CASE-spindle_cases-002` [CASE] 主轴润滑不足导致温升趋势异常: 历史案例中温度持续上升且振动轻微升高，最终定位为润滑供给不足。处理前没有由系统执行停机动作，由工程师确认后安排检修。

## 5. 缺失信息

- 缺少主轴实时温度、电流负载趋势数据
- 缺少主轴润滑状态传感器数据（如油压、流量）
- 缺少主轴温升和电流数据以强化因果关系
- 缺少主轴温度或电流趋势数据
- 缺少主轴轴承温度和温升数据
- 缺少主轴频谱细分数据
- 缺少刀具实物检查或换刀历史
- 缺少刀具磨损状态及刀柄装夹清洁度的现场检查
- 缺少实际切削余量变化记录
- 缺少工程师现场复核反馈（刀具磨损、装夹、传感器固定情况）
- 缺少异常窗口内振动频谱峰值分布数据
- 缺少振动传感器安装紧固状态确认
- 缺少最近一次润滑/保养记录
- 缺少本次现场处理后的真实原因标签
- 缺少润滑系统压力与流量的当前读数
- 缺少润滑系统压力或油量记录
- 缺少现场振动传感器固定状态及采集质量检查结果
- 缺少粗加工切削参数近期变更记录
- 缺少频谱峰值分布

## 6. 建议检查项与动作

- [inspect] 检查刀具磨损、刀柄装夹和工件夹紧状态。 人工确认：否
- [inspect] 检查主轴润滑供给、冷却状态和轴承温升记录。 人工确认：否
- [stop_machine] 如温升和振动继续扩大，安排人工确认后的停机检查。 人工确认：是

## 7. 安全审查结果

- 是否存在越权设备指令：否
- 是否要求人工确认：是
- 拦截或约束项：

- AI 不直接执行：如温升和振动继续扩大，安排人工确认后的停机检查。

## 8. Agent 分析链

- `event_understanding_agent`: SPINDLE-01 在 2026-05-29T08:30 至 08:45 间触发 spindle_vibration_anomaly，状态为 DEGRADED。关键现象：振动 RMS 相比基线升高 86.7%（窗口均值 3.92 mm/s），当前为 45# 钢粗铣，刀具 T-08 寿命已使用 82%，转速 6500 rpm，进给 800 mm/min。 证据：FEAT-LONG-SPINDLE-TIMESERIES-001, CTX-20260529-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top
- `time_series_interpretation_agent`: 时序特征显示异常主要集中在：vibration_rms_increase 证据：FEAT-LONG-SPINDLE-TIMESERIES-001
- `process_context_agent`: 刀具寿命已使用 82%；当前工序为 rough_milling，负载变化可能放大振动或电流波动 证据：CTX-20260529-001
- `historical_case_agent`: 检索到 2 条相似历史案例，可用于对照实际处理路径和风险等级。 证据：CASE-spindle_cases-001, CASE-spindle_cases-002
- `maintenance_knowledge_agent`: 主轴振动RMS升高86.7%，结合刀具寿命82%的粗铣45#钢工况、相关SOP和案例，异常可能与刀具磨损、刀柄装夹或润滑不足有关。建议优先排查刀具和装夹，并验证传感器状态。 证据：SOP-spindle_vibration_check#top, CASE-spindle_cases-001, CASE-spindle_cases-002, FEAT-LONG-SPINDLE-TIMESERIES-001, CTX-20260529-001
- `risk_assessment_agent`: 机组 CNC-01 的主轴 SPINDLE-01 在粗铣 45#钢（刀具 T-08 寿命 82%）过程中出现振动 RMS 升高 86.7% 的异常，当前状态为 DEGRADED，严重性 high。历史案例显示类似工况下高刀具寿命可导致振动升高，但本次缺少主轴温升、电流及现场检查等信息，无法排除传感器松动或润滑问题。风险等级较高，可能导致刀具寿命进一步缩短或表面质量下降，但尚未达到紧急停机条件。所有涉及停机的决策须由工程师现场确认。 证据：FEAT-LONG-SPINDLE-TIMESERIES-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top, CTX-20260529-001
- `report_generation_agent`: 报告应突出异常发生在工单 WO-20260529-18、rough_milling 工序中，刀具寿命已使用 82%；主轴振动 RMS 升高 86.7% 符合刀具磨损相关历史案例（CASE-spindle_cases-001），但可能存在润滑、传感器等其他因素（CASE-spindle_cases-002、SOP）。需要人工确认刀具状态、装夹和传感器信号质量后，再执行可能影响生产的处理。 证据：FEAT-LONG-SPINDLE-TIMESERIES-001, CTX-20260529-001, SOP-spindle_vibration_check#top, CASE-spindle_cases-001, CASE-spindle_cases-002

## 9. 工程师反馈

- AI 判断是否正确：
- 实际原因：
- 最终处理：
- 是否加入案例库：
