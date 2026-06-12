# 快速开始指南

本文档介绍如何快速上手量化交易工具箱。

---

## 📋 前置条件

- Python 3.8+
- Git
- （可选）虚拟环境工具（venv, conda 等）

---

## 🚀 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/y1y3z9q51214280/quant-trading-toolkit.git
cd quant-trading-toolkit
```

### 2. 创建虚拟环境（推荐）

```bash
# 使用 venv
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

---

## 📊 使用示例

### 示例 1：下载数据

```bash
python main.py --mode download
```

这将根据 `config/config.yaml` 中的配置下载数据。

### 示例 2：运行回测

```bash
python main.py --mode backtest
```

这将使用双均线策略对配置中的标的进行回测。

### 示例 3：使用 Jupyter Notebook

```bash
jupyter notebook notebooks/quick_start.ipynb
```

打开 `quick_start.ipynb` 可以按照交互式教程学习。

---

## 📁 项目结构说明

```
quant-trading-toolkit/
├── config/                     # 配置文件
├── data/                       # 数据目录
├── strategies/                 # 策略模块
├── scripts/                    # 工具脚本
├── backtest/                   # 回测结果
├── notebooks/                  # Jupyter notebooks
├── main.py                     # 主程序入口
└── requirements.txt            # 依赖清单
```

详细结构请参考 [README.md](../README.md)。

---

## ⚙️ 配置修改

编辑 `config/config.yaml` 来修改配置：

```yaml
# 修改数据源
DATA_SOURCE:
  symbols:
    - "AAPL"    # 添加你想要交易的标的
    - "GOOGL"

# 修改策略参数
STRATEGY:
  params:
    short_window: 10   # 短期均线窗口
    long_window: 30    # 长期均线窗口
```

---

## 🛠️ 开发新策略

1. 在 `strategies/` 目录下创建新策略文件
2. 继承 `BaseStrategy` 类
3. 实现 `generate_signals()` 和 `calculate_position()` 方法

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

## 📈 查看回测结果

回测完成后，结果会：

1. **终端输出**：显示关键指标（收益率、夏普比率、最大回撤等）
2. **文件保存**：保存到 `backtest/results/` 目录

---

## 📝 日志

日志文件保存在 `logs/trading.log`，可在 `config.yaml` 中配置：

```yaml
LOGGING:
  level: "INFO"          # 日志级别
  save_to_file: true     # 是否保存到文件
  file_path: "logs/trading.log"
```

---

## ❓ 常见问题

### Q1: 数据下载失败怎么办？

**A:** 检查网络连接，确保可以访问 Yahoo Finance。如需使用中国A股数据，修改 `config.yaml` 中的数据源为 `akshare`。

### Q2: 回测结果不准确怎么办？

**A:** 检查手续费和滑点设置，确保数据质量，避免未来函数。

### Q3: 如何优化策略参数？

**A:** 可以使用网格搜索或机器学习方法优化参数，参考 `notebooks/parameter_optimization.ipynb`（待创建）。

---

## 📧 联系

如有问题，请提交 Issue 或联系项目维护者。

---

**下一步：** 阅读 [策略开发文档](strategy_development.md) 学习如何开发新策略。
