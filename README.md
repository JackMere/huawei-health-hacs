# 华为运动健康 · Home Assistant 集成（中文增强版）

把华为运动健康 App 云端的数据接进 Home Assistant：**步数、距离、卡路里、活动时长、睡眠、
心率、静息心率、压力、运动记录**，再加上上游没有的 **智能体脂秤**——体重、体脂率、BMI、
内脏脂肪、肌肉量、骨骼肌、骨盐量、基础代谢、身体得分、身体年龄、蛋白质率、水分率。

不需要手机、不需要手表开着、不需要 Home Assistant 手机 App：数据由华为云端提供，
集成只做只读拉取。

> 本仓库是 [`and7ey/huawei_health`](https://github.com/and7ey/huawei_health) **v1.0.8** 的中文增强分支，
> 版本号 **1.0.9**。上游代码原样保留（MIT），改动全部集中在
> [体脂秤读数](custom_components/huawei_health/body.py)、`coordinator.py` 的一行合并、
> `sensor.py` 的传感器表与中文单位、以及 `translations/zh-Hans.json`。
> 逐条差异见 [CHANGELOG.md](CHANGELOG.md)，上游俄文说明见 [README-ru.md](README-ru.md)。

---

## 与上游的区别

| | 上游 1.0.8 | 本仓库 1.0.9 |
|---|---|---|
| 步数 / 睡眠 / 心率 / 压力 / 运动 | ✅ | ✅ |
| 智能体脂秤（体重 + 12 项身体成分） | ❌ | ✅ 17 个传感器 |
| 中文实体名 | ❌（仅 en / ru） | ✅ `translations/zh-Hans.json` |
| 中文单位（步 / 分 / 级 / 岁 / 天 / 次） | ❌ | ✅ |
| HA 2026.11 的 `energy` 设备类告警 | ⚠️ 每次启动都刷 | ✅ 已修（`state_class: total`） |

---

## 安装

### 方式一：HACS（推荐）

1. HACS → **集成** → 右上角 ⋮ → **自定义存储库**
2. 仓库地址填 `https://github.com/JackMere/huawei-health-hacs`，类别选 **Integration**
3. 回到 HACS 集成列表，搜索 **华为运动健康** → 下载
4. **重启 Home Assistant**

> 如果提示「已安装」：说明 `custom_components/huawei_health` 目录已经存在（比如手动拷过）。
> 先把它删掉再让 HACS 安装，两者内容一致。

### 方式二：手动

下载 [Release](https://github.com/JackMere/huawei-health-hacs/releases/latest) 里的
`huawei_health.zip`，解压到 `config/custom_components/huawei_health/`，重启 Home Assistant。

要求 **Home Assistant ≥ 2024.12**（已在 2026.11.2 上实测）。

---

## 配置

设置 → 设备与服务 → 添加集成 → **华为运动健康**。

集成会给出一个华为账号登录链接，需要**在浏览器里用手机模式**点「允许」，
然后把控制台里 `hms://redirect_url?code=...` 那一行粘回来。整个流程不需要运动健康 App，
也不需要抓包，详细图文步骤见 [中文向导](custom_components/huawei_health/translations/zh-Hans.json)
（已内置在配置向导的说明里）或 [README-ru.md](README-ru.md) 第 2 节。

授权有效期 **180 天**，到期后 HA 会提示重新认证，重新走一遍即可，历史数据与实体设置都保留。

选项里可以调：轮询间隔（默认 15 分钟）、保留天数、运动记录天数、是否读取健康指标。

---

## 传感器

**日常（20 个默认开启）**

| 实体 | 说明 |
|---|---|
| `sensor.huawei_health_steps` | 今日步数 |
| `sensor.huawei_health_distance` | 今日距离 (km) |
| `sensor.huawei_health_calories` | 今日消耗 (kcal) |
| `sensor.huawei_health_activity_minutes` | 今日活动时长 |
| `sensor.huawei_health_intensity_minutes` | 今日中高强度分钟 |
| `sensor.huawei_health_active_hours` | 今日活动小时数 |
| `sensor.huawei_health_sleep_duration` | 睡眠时长 (min) |
| `sensor.huawei_health_deep_sleep` / `rem_sleep` | 深睡 / REM |
| `sensor.huawei_health_sleep_score` | 睡眠得分 |
| `sensor.huawei_health_heart_rate` / `resting_heart_rate` | 心率 / 静息心率 |
| `sensor.huawei_health_stress` | 压力 |
| `sensor.huawei_health_last_activity` 等 | 最近运动类型 / 时长 / 距离 / 消耗 |
| `sensor.huawei_health_workouts` | 周期内运动次数 |
| `sensor.huawei_health_relogin_days` | 距重新登录剩余天数 |

**体脂秤（新增）**

`weight` 体重 · `body_fat_pct` 体脂率 · `bmi` · `visceral_fat` 内脏脂肪等级 ·
`muscle_mass` 肌肉量 · `skeletal_muscle` 骨骼肌量 · `bmr` 基础代谢 · `body_score` 身体得分 ·
`body_age` 身体年龄 · `water_pct` 水分率 —— 以上默认开启；

`body_fat_kg` 脂肪量 · `bone_salt` 骨盐量 · `protein_pct` 蛋白质率 · `water_kg` 水分量 ·
`impedance` 阻抗 · `height` 身高 · `scale_heart_rate` 称重时心率 —— 默认关闭，需要时在实体设置里打开。

---

## 体脂秤是怎么读出来的

体脂秤的数据不在上游读取的那几族 `getHealthStat` 里，而是另一条接口：

```
getHealthData(start, end, typeId=8)
  └─ data["20261127"][i].samplePoints[]
       ├─ key: "WEIGHT_BODYFAT_BROAD"
       └─ value: "{\"bodyWeight\":93.35,\"bodyFatRate\":29.0,\"bmi\":31.2, ...}"
```

几个坑，都在 `body.py` 里处理了：

- **单次窗口最多 10 天**，超了接口返回 `1001`，所以按 `day_windows()` 分段请求；
- 同一天称多次时，取 `startTime` 最大的那条（最后称的那次）；
- `conflictFlag: 2` 是「只称了体重、没测阻抗」，这种记录没有体脂等指标，但体重仍然有效；
- 秤不是每天都上，所以结果**往后沿用 7 天**，真实测量日期放在实体的 `date` 属性里，
  不会把三天前的体重当成今天的。

---

## 已知限制

- **只有秤/手表/手机同步到华为云之后，HA 才有数据**。凌晨没同步时「今日」类传感器是 `unknown`，
  这是正常的，打开一次华为运动健康 App 就会更新。
- **同一个华为账号只允许一台机器刷新令牌**。令牌刷新会作废旧 `access_token`，
  两台机器同时跑会互相把对方踢下线（表现为间歇性 401）。
- 体脂等指标依赖秤的阻抗测量，穿袜子/脚太干会测不出来，那时只有体重。
- 上游只做了「只读」，本项目不提供写操作（不能反控手表）。

---

## 许可

MIT。上游 © 2026 [and7ey](https://github.com/and7ey)，本分支的修改 © 2026 JackMere。
