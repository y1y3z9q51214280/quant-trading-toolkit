# 量化交易工具箱 (Quant Trading Toolkit)

Python 量化交易策略研究与回测框架。

---

## 📁 项目结构

```
quant-trading-toolkit/
├── config/                     # 配置文件
│   └── config.yaml             # 主配置文件
├── data/                       # 数据目录
│   ├── raw/                   # 原始数据
│   ├── processed/             # 处理后的数据
│   └── external/              # 外部数据
├── strategies/                 # 策略模块
│   ├── __init__.py
│   ├── base_strategy.py       # 策略基类
│   ├── mean_reversion/        # 均值回归策略
│   │   ├── __init__.py
│   │   └── dual_ma.py         # 双均线策略
│   ├── momentum/              # 动量策略
│   └── arbitrage/             # 套利策略
├── scripts/                    # 工具脚本
│   ├── data_downloader.py     # 数据下载器
│   └── backtest_engine.py     # 回测引擎
├── backtest/                   # 回测结果
│   ├── results/               # 回测结果数据
│   └── reports/              # 回测报告
├── notebooks/                  # Jupyter notebooks
├── tests/                      # 单元测试
├── logs/                       # 日志文件
├── docs/                       # 文档
├── main.py                     # 主程序入口
├── requirements.txt            # 依赖清单
├── README.md                   # 项目说明
└── .gitignore                # Git 忽略文件

```

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 下载数据

```bash
python main.py --mode download
```

### 3. 运行回测

```bash
python main.py --mode backtest
```

### 4. 查看回测结果

回测完成后，结果会显示在终端，并保存到 `backtest/results/` 目录。

---

## 📊 策略列表

| 策略名称 | 描述 | 状态 |
|---------|------|------|
| **双均线策略** | 短期均线上穿长期均线买入，下穿卖出 | ✅ 已实现 |
| **RSI 策略** | RSI 超买超卖策略 | 🚧 开发中 |
| **布林带策略** | 基于布林带的均值回归策略 | 🚧 开发中 |
| **动量策略** | 基于动量的趋势跟踪策略 | 🚧 开发中 |

---

## ⚙️ 配置说明

编辑 `config/config.yaml` 来修改配置：

```yaml
# 数据源配置
DATA_SOURCE:
  provider: "yfinance"          # 数据提供商
  start_date: "2020-01-01"    # 开始日期
  end_date: "2024-12-31"      # 结束日期
  symbols:                     # 交易标的
    - "AAPL"
    - "GOOGL"

# 回测配置
BACKTEST:
  initial_capital: 100000      # 初始资金
  commission: 0.001            # 手续费率
  slippage: 0.001              # 滑点率

# 策略配置
STRATEGY:
  name: "dual_ma"              # 策略名称
  params:
    short_window: 20            # 短期均线窗口
    long_window: 50             # 长期均线窗口
```

---

## 📈 回测指标

回测结果包含以下指标：

- **总收益率** (Total Return)
- **夏普比率** (Sharpe Ratio)
- **最大回撤** (Max Drawdown)
- **胜率** (Win Rate)
- **交易次数** (Number of Trades)

---

## 🛠️ 开发新策略

1. 在 `strategies/` 目录下创建新策略文件
2. 继承 `BaseStrategy` 类
3. 实现 `generate_signals()` 和 `calculate_position()` 方法
4. 在 `main.py` 中注册新策略

示例：

```python
from strategies.base_strategy import BaseStrategy

class MyStrategy(BaseStrategy):
    def generate_signals(self, data):
        # 实现信号生成逻辑
        pass
    
    def calculate_position(self, signal):
        # 实现仓位计算逻辑
        pass
```

---

## 📝 日志

日志文件保存在 `logs/trading.log`，可在 `config.yaml` 中配置日志级别。

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 License

MIT License

---

## 📧 联系

如有问题，请提交 Issue 或联系项目维护者。

---

**⚠️ 免责声明：** 本工具仅供学习和研究使用，不构成任何投资建议。交易有风险，投资需谨慎。
