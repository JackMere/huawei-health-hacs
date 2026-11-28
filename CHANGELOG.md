# 更新记录

## v1.0.9 — 2026-11-29

基于上游 [and7ey/huawei_health](https://github.com/and7ey/huawei_health) v1.0.8 的本地增强版。
上游文件未做重构，改动可以逐条对照。

### 新增

- **智能体脂秤支持**（`body.py`）
  - 读取 `getHealthData(..., typeId=8)` 的 `WEIGHT_BODYFAT_BROAD` 采样点；
  - 按 10 天分段请求（云端单次窗口上限，超出返回 `1001`）；
  - 同日多次称重取 `startTime` 最大的一条；
  - 只有体重、没有阻抗的记录（`conflictFlag: 2`）也会保留体重；
  - 结果沿用 7 天，真实测量日期通过 `date` 属性暴露。
- **17 个体脂秤传感器**：体重、体脂率、脂肪量、BMI、内脏脂肪等级、肌肉量、骨骼肌量、
  骨盐量、基础代谢、身体得分、身体年龄、蛋白质率、水分率、水分量、阻抗、身高、称重时心率。
  （后 7 个默认关闭，可在实体设置里打开。）
- **中文翻译** `translations/zh-Hans.json`：全部实体名 + 配置向导说明（含手机模式登录的图文步骤）。
- **中文单位**：步 / 分 / 级 / 岁 / 天 / 次。

### 修复

- `sensor.py` 里 `calories`、`last_activity_calories` 的 `state_class` 从 `measurement`
  改为 `total`。HA 2026.11 起 `energy` 设备类不允许 `measurement`，否则每次启动刷两条告警。

### 兼容性

- 实测 Home Assistant **2026.11.2**、Python 3.13；
- 华为运动健康 App `16.1.6.320` 的云端接口（`healthcommon-drru.things.dbankcloud.ru` /
  `healthdata.dbankcloud.cn`）；
- 上游已有的实体、选项、令牌刷新逻辑全部保留，升级不需要删除配置条目。
