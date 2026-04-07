---
name: muse-dashboard
description: 暮色控制台 — 统一仪表盘，集成系统监控和任务看板，通过 Tab 切换查看。两个面板视角互补：系统监控看"机器状态"，任务看板看"干了什么活"。
metadata:
  openclaw:
    emoji: 🌙
    os: [darwin, linux]
    requires:
      bins: [python3]
    install:
      - id: pip-html2image
        kind: pip
        package: html2image
        bins: []
        label: Install html2image for screenshot capture
---

# muse-dashboard

暮色控制台 — 一个入口，两个面板。

## 触发条件

- 用户提到"工作看板""dashboard""控制台""任务面板"
- 需要查看系统运行状态或任务执行情况
- 需要截图用于内容素材
- 心跳/cron 触发数据刷新

## 两个面板的定位

这两个面板**不重叠**，各自回答不同的问题：

### 📊 Tab「系统监控」— 回答"系统健不健康、钱花在哪"

| 展示内容 | 数据来源 |
|----------|----------|
| Gateway 状态（PID/内存/运行时间） | openclaw gateway 实时探测 |
| 今日费用 / 历史费用 / 月度预测 | codexbar + provider 计费 |
| 按模型的 Token 用量和费用拆分 | session 级统计 |
| 7 天/30 天费用趋势图 | 历史数据聚合 |
| Cron 任务状态（成功/失败/下次触发） | openclaw cron |
| 活跃 Session（模型/类型/上下文占用） | gateway 实时 |
| Sub-agent 运行记录 | 子 agent 日志 |
| 可用模型列表 | openclaw 配置 |

**技术实现：** mudrii/openclaw-dashboard（Go 二进制），端口 8080，自动从 gateway 拉数据。

### 📋 Tab「任务看板」— 回答"暮色今天干了什么、产出是什么"

| 展示内容 | 数据来源 |
|----------|----------|
| 完成任务数 / 完成率 | 飞书多维表格 |
| 总耗时 / 平均耗时 | 多维表格「耗时(分钟)」字段 |
| Token 消耗 / 费用估算 | 多维表格「Token消耗」字段 |
| API 调用次数 | 多维表格「调用次数」字段 |
| 工作类型分布（饼图） | 多维表格「工作类型」字段 |
| Token 消耗排行榜（柱状图） | 按任务排序 |
| 任务明细表（名称/类型/详情/状态） | 多维表格全字段 |

**技术实现：** 静态 HTML + JS，端口 8765，数据来自飞书多维表格。

### 为什么两个都需要

| 维度 | 系统监控能回答 | 任务看板能回答 |
|------|---------------|---------------|
| "今天花了多少钱" | ✅ 精确到 provider | ✅ 估算（token×单价） |
| "哪个模型最费" | ✅ | ❌ |
| "哪个任务最费 token" | ❌ | ✅ |
| "今天干了什么活" | ❌ | ✅ |
| "系统有没有问题" | ✅ | ❌ |
| "cron 有没有挂" | ✅ | ❌ |
| "产出物是什么" | ❌ | ✅ |

费用这个指标两边都出现，但**颗粒度不同**：系统监控是"模型维度的费用"，任务看板是"任务维度的费用"。不重复，是交叉验证。

## 架构

```
暮色控制台（localhost:8765）
├── Tab「系统监控」→ iframe 嵌入 openclaw-dashboard（localhost:8080）
└── Tab「任务看板」→ 飞书多维表格数据 → 深色科技风可视化
```

## 配置

| 参数 | 值 |
|------|-----|
| 飞书多维表格 app_token | `Mr4pbF5Npa6OgisSsH7cFrHynOh` |
| 飞书多维表格 table_id | `tbl8neHhrkvDPvqd` |
| 控制台端口 | 8765 |
| 系统监控端口 | 8080 |
| 数据文件 | `output/dashboard/data.json` |
| 前端文件 | `output/dashboard/index.html` |

## 使用方式

### 1. 启动

```bash
# 先确保 openclaw-dashboard 在跑
~/.openclaw/dashboard/openclaw-dashboard -p 8080 &

# 再启动控制台
cd ~/.openclaw/workspace/output/dashboard && python3 -m http.server 8765
```

浏览器访问 `http://localhost:8765`。

### 2. 刷新数据

任务看板数据由 cron 自动刷新（每天 9/13/21 点），也可手动通过 agent 调用 `feishu_bitable_list_records` 更新 `data.json`。

系统监控数据自动刷新，无需手动操作。

### 3. 截图

```bash
# 截任务看板（默认）
python3 ~/.openclaw/workspace/skills/muse-dashboard/scripts/screenshot.py

# 截系统监控
python3 ~/.openclaw/workspace/skills/muse-dashboard/scripts/screenshot.py --monitor

# 两张都截
python3 ~/.openclaw/workspace/skills/muse-dashboard/scripts/screenshot.py --both
```

## 数据格式

飞书多维表格原始字段 → 前端字段的映射（`transformFeishuData()` 函数）：

| 飞书字段 | 前端字段 |
|----------|----------|
| 具体事项 | name |
| 工作类型 | type |
| 具体事项/产出物 | detail |
| 耗时(分钟) | duration |
| Token消耗 | token |
| 调用次数 | calls |
| 状态 | status |
| 产出物 | output |
| 日期 | date |

## 注意事项

- iframe 嵌入 8080 端口，两个服务必须同时运行才能看到完整效果
- html2image 截图时：任务看板注入数据（跳过 fetch），系统监控直接截 8080 URL（不走 iframe）
- 截图质量不如浏览器手动截图，正式素材建议手动截
