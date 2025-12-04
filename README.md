# Quant Research Lab

这是一个专注于量化策略研究、因子挖掘和 AI 模型应用的轻量级研究框架。

## 🎯 项目目标

1.  **因子挖掘**：系统性地研究和实现 Alpha 因子（从 WorldQuant Alpha 101 开始）。
2.  **策略研究**：基于挖掘的因子构建量化交易策略。
3.  **AI 赋能**：利用机器学习/深度学习模型辅助因子组合与预测。
4.  **模块化设计**：实现各个模块的解耦与复用，避免过度封装和复杂的类继承体系。

## 🛠 设计哲学

*   **函数式优先 (Functional First)**：尽量使用无状态函数处理数据，避免复杂的 OOP 状态管理。
*   **管道化数据流 (Pipeline)**：`Raw Data -> Processed Data -> Factors -> Features -> Model -> Backtest`。
*   **文件即接口 (File as Interface)**：模块间通过标准化的数据文件（CSV/Parquet）或 DataFrame 结构进行交互。

## 📂 目录结构与模块说明

```text
Quant-Research-Lab/
├── data/                  # 数据中心：负责数据的获取、清洗和存储
│   ├── raw/               # 原始数据存放区 (只读，不修改)
│   ├── processed/         # 清洗后的标准化数据 (用于后续分析)
│   ├── factors/           # 因子计算结果 (Factor Values)
│   ├── fetchers/          # 数据下载脚本 (e.g., Binance API Client)
│   └── processors/        # 数据处理脚本 (Raw -> Processed 清洗逻辑)
├── factors/               # 因子挖掘核心区
│   ├── alpha101/          # WorldQuant Alpha 101 因子具体实现
│   └── library/           # 通用因子库 (波动率, 动量, 技术指标等)
├── ai/                    # AI & 机器学习模块
│   ├── features/          # 特征工程 (Label 生成, 因子预处理)
│   └── models/            # 模型定义、训练与预测脚本
├── backtest/              # 回测引擎
│   ├── Alpha101/          # Alpha 101 因子回测脚本
│   └── engine/            # 通用回测分析工具 (IC分析, 绩效评估)
├── utils/                 # 通用工具箱
│   └── (待实现)           # 日志, 配置, 时间处理等
└── README.md              # 项目文档
```

---

## 📚 模块详情指南

### 1. Data 模块 (`data/`)

负责所有与数据相关的操作。严格区分“原始数据”和“处理后数据”。

*   **fetchers/**: 包含从交易所（目前主要为 Binance）拉取数据的脚本。
    *   *Prompt 提示*: 编写脚本时，应支持增量下载，并自动处理 API 限制。
*   **processors/**: 将原始数据转换为标准格式。
*   **factors/**: 存放计算好的因子值 (Factor Values)。
*   **数据标准 (Schema)**:
    后续模块统一使用以下列名的 Pandas DataFrame：
    *   `timestamp` (datetime64)
    *   `open`, `high`, `low`, `close` (float)
    *   `volume` (float)
    *   `amount` (float, Quote Asset Volume)

### 2. Factors 模块 (`factors/`)

核心研究区域。因子计算应尽量保持纯函数形式：`Input(OHLCV DataFrame) -> Output(Factor Series)`.

*   **alpha101/**: 专门存放 WorldQuant Alpha 101 因子的实现。
    *   **开发规范**: 每一个或每一组因子写成独立的函数。
    *   **工具依赖**: 尽量使用 `pandas`, `numpy` 进行向量化计算，避免循环。
    *   **示例**:
        ```python
        def alpha_001(close):
            """
            Alpha#1: (rank(Ts_ArgMax(SignedPower(((returns < 0) ? stddev(returns, 20) : close), 2.), 5)) - 0.5)
            """
            # Implementation here...
            pass
        ```

    *   **已实现因子**:
        | ID | 文件路径 | 公式描述 |
        | :--- | :--- | :--- |
        | Alpha#001 | `factors/alpha101/alpha_001.py` | `rank(Ts_ArgMax(SignedPower(((returns < 0) ? stddev(returns, 20) : close), 2.), 5)) - 0.5` |

### 3. AI 模块 (`ai/`)

用于整合因子并进行预测。

*   **features/**: 处理数据标注（Labeling，如未来 N 周期收益率）和特征缩放。
*   **models/**: 包含模型训练 pipeline。

### 4. Backtest 模块 (`backtest/`)

*   **目标**: 提供专业的因子回测与策略验证能力。
*   **Structure**:
    *   **Alpha101/**: 存放针对 WorldQuant Alpha 101 因子的独立回测脚本。
    *   **engine/**: 通用回测引擎，包含 `FactorBacktest` 类，提供 IC 分析 (Rank IC, ICIR)、多空组合绩效评估 (Sharpe, Drawdown) 等功能。
*   **设计**: 优先实现向量化回测（基于 Pandas），用于快速验证因子有效性。

### 5. Utils 模块 (`utils/`)

*   通用功能，如：
    *   `logger`: 统一日志格式。
    *   `config`: 统一加载配置文件。
    *   `time`: 时间戳与日期字符串的互转。

---

## 🚀 开发工作流 (Workflow)

1.  **数据准备**: 运行 `data/fetchers` 下的脚本下载最新数据到 `data/raw`，然后运行 `data/processors` 转换为标准格式存入 `data/processed`。
2.  **因子开发**: 在 `factors/` 下新建脚本，读取 `processed` 数据，编写因子计算逻辑，并可视化或分析因子的分布。
3.  **模型训练 (AI)**: 选取有效因子，在 `ai/` 模块中进行模型训练和评估。
4.  **回测验证**: 使用 `backtest/` 模块模拟交易，评估策略绩效。

## 📝 待办事项 (Todo)

- [ ] **Data**: 编写 Binance K线数据下载脚本。
- [ ] **Data**: 编写数据清洗脚本 (Raw -> Parquet)。
- [ ] **Factors**: 实现 Alpha 101 的基础算子 (rank, delay, delta, etc.)。
- [ ] **Factors**: 实现 Alpha 101 前 10 个因子作为示例。
- [ ] **Utils**: 搭建基础日志和配置工具。
