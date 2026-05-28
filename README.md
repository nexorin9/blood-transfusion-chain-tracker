# 输血反应溯源追踪系统

输血全过程事件溯源系统，对血库发出→运送→病房签收→输血开始→输血结束进行完整时间线追踪，当发生输血反应时可快速重构事件链并标出可疑环节，输出符合医务科要求的事故调查报告。

## 功能特性

- **事件溯源**：完整记录输血全流程各节点事件
- **时间线重构**：将离散事件按时间顺序重组成输血链
- **断点检测**：自动标记时间异常节点（如发出到签收超过30分钟）
- **反应分析**：关联输血反应记录与事件链，分析可能原因
- **告警引擎**：可配置规则自动检测异常
- **报告生成**：输出符合医务科格式的事故调查报告
- **统计分析**：按科室/时间维度的输血业务统计
- **数据导出**：支持 CSV/JSON/Markdown 导出

## 技术栈

- Python 3.10+
- SQLite（本地数据库）
- Rich（CLI 美化输出）
- Jinja2（报告模板渲染）
- python-dateutil（日期处理）

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 生成示例数据

```bash
python -m src.sample_data
```

### 查看输血链

```bash
python -m src.cli list-chains
python -m src.cli view-chain --bag-id BT20240501001
```

### 查询事件

```bash
python -m src.cli search --date-from 2024-05-01 --date-to 2024-05-31
```

### 生成统计报表

```bash
python -m src.cli stats --period month
```

### 输血反应专项分析

```bash
python -m src.cli reaction-report
```

## 命令参考

| 命令 | 说明 |
|------|------|
| list-chains | 列出所有输血链摘要 |
| view-chain | 查看指定血袋的完整时间线 |
| search | 多条件组合查询事件 |
| stats | 生成输血业务统计报表 |
| reaction-report | 输血反应专项分析视图 |
| dept-stats | 按科室统计输血指标 |
| trend | 输血业务时间趋势分析 |
| import | 从 CSV/JSON 导入事件数据 |
| batch-import | 批量导入多个文件 |
| alert | 扫描并输出告警信息 |

## 配置说明

系统支持通过 `config.yaml` 配置文件设置：

- 事件间隔阈值（默认30分钟）
- 告警规则
- 科室映射关系

使用 `--init-config` 可生成默认配置文件。

## 项目结构

```
blood-transfusion-chain-tracker/
├── src/                    # 源代码
│   ├── models.py          # 数据模型
│   ├── database.py        # 数据库操作
│   ├── timeline.py        # 时间线重构引擎
│   ├── reaction_analyzer.py # 输血反应分析器
│   ├── rules_engine.py     # 告警规则引擎
│   ├── query.py           # 查询构建器
│   ├── cli.py              # CLI 主程序
│   ├── exporter.py        # 数据导出
│   ├── validator.py       # 数据验证器
│   ├── config.py          # 配置管理
│   ├── trend.py           # 趋势分析
│   └── alerter.py         # 告警管理
├── templates/              # 报告模板
│   ├── report_template.html
│   └── timeline_template.html
├── tests/                 # 测试文件
├── data/                   # 数据目录（运行时创建）
└── requirements.txt       # 依赖清单
```

## 数据说明

示例数据已脱敏，仅供演示使用。实际部署时需对接医院信息系统。

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |