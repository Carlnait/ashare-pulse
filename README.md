# 📈 AShare Pulse

专注于 **上海 / 深圳 A 股** 的每日自动选股、多源行情聚合、AI 决策分析与邮件推送系统。

本项目从零成本云端自动化场景出发，在设计上专注服务 **沪深两市（主板 / 创业板 / 科创板）** 的日常选股与复盘需求，免服务器部署，可通过 GitHub Actions 每日自动完成「选股 → 行情抓取 → 新闻检索 → AI 研判 → 邮件送达 → 历史回测」完整闭环。

---

## ✨ 核心功能

1. **沪深多源动态选股（[`scripts/update_stock_list.py`](scripts/update_stock_list.py)）**
   - **筛选规则**：覆盖沪市（`60` / `68`）与深市（`00` / `30`），默认筛选股价 `<= 30` 元、成交额 `>= 3000` 万元的活跃标的，自动排除 `ST` / `*ST` / 退市警示股（`退`）及刚上市新股（`N` / `C` 开头），并按行业去重选取涨幅前 6 名（参数均可通过命令行灵活调整）。
   - **多源容错切换**：按 `新浪财经 JSON API → AkShare 新浪 → 腾讯财经 (qt.gtimg.cn) + Baostock → 通达信直连 (pytdx) + Baostock` 顺序自动降级，并由 Baostock 补全行业分类；若全部选股接口异常，则自动回退使用预设自选股 `STOCK_LIST`。

2. **A 股多源行情与技术面分析**
   - 整合腾讯、通达信（`pytdx`）、Baostock、AkShare、Efinance（及可选的 Tushare / TickPlus / TickFlow）数据源，自动故障切换。
   - 计算均线排列、MACD、RSI、乖离率、量比、换手率等技术指标（可选开启筹码分布分析）。

3. **大盘复盘与板块跟踪**
   - 每个交易日自动汇总上证指数、深证成指、上证50、沪深300等核心指数表现、行业/概念板块涨跌排行及市场热点资讯，生成独立的大盘复盘报告。

4. **AI 决策仪表盘与多策略推演**
   - 接入 Gemini 及多模型故障自动回退链，结合 Tavily 等搜索引擎抓取个股最新公告、新闻与风险排查信息。
   - 内置 20 套交易战法策略（[`strategies/`](strategies/)）与多 Agent 协同分析能力，输出结构化决策仪表盘：核心结论、综合评分、趋势研判、精确买卖狙击点位、风险警报与操作检查清单。

5. **历史信号持久化与自动回测**
   - 使用 SQLite（`data/stock_analysis.db`）记录每日分析结论与目标点位，并在云端工作流中通过 GitHub Actions Cache 跨天持久化，自动追踪历史信号的后续收益与胜率表现。

6. **云端自动化与邮件送达**
   - 通过 [`.github/workflows/00-daily-analysis.yml`](.github/workflows/00-daily-analysis.yml) 支持每日定时执行与手动按模式触发（`full` 完整分析 / `market-only` 仅大盘复盘 / `stocks-only` 仅个股分析）。
   - 自动渲染美观的 HTML 邮件报告并发送（自动识别 163、QQ、126、Gmail 等主流邮箱 SMTP 服务）。

---

## 📁 项目结构

```text
.
├── .github/workflows/
│   ├── 00-daily-analysis.yml   # 每日自动选股、分析与邮件推送工作流
│   └── ci.yml                  # 语法、导入冒烟与单元测试 CI
├── data_provider/              # A 股多数据源适配器（腾讯、通达信、Baostock、AkShare 等）
├── scripts/
│   └── update_stock_list.py    # 沪深动态选股脚本
├── src/
│   ├── agent/                  # 多策略 Agent 分析与工具集
│   ├── core/                   # 分析流水线、交易日历、大盘复盘与回测引擎
│   ├── llm/                    # 大模型传输与多模型回退调度
│   ├── notification_sender/    # 邮件等通知发送器
│   ├── repositories/           # SQLite 数据仓储层
│   ├── services/               # 情报、上下文、报告渲染等核心服务
│   └── storage.py              # ORM 模型与数据库管理
├── strategies/                 # 内置 20 套 A 股策略 YAML 定义
├── templates/                  # 邮件与 Markdown 报告模板
├── tests/                      # 选股脚本单元测试
├── main.py                     # 主程序 CLI 入口
└── requirements.txt            # 运行依赖清单
```

---

## 🚀 快速部署（GitHub Actions）

### 1. 配置 Secrets

进入仓库 `Settings → Secrets and variables → Actions → Repository secrets`，添加以下密钥：

| 名称 | 说明 | 必填 |
| --- | --- | :---: |
| `GEMINI_API_KEY` | Gemini API Key（或配置其他兼容 LLM 密钥） | ✅ |
| `TAVILY_API_KEYS` | Tavily 新闻搜索 API Key（推荐配置以获取实时新闻） | 推荐 |
| `EMAIL_SENDER` | 发件邮箱地址（如 `xxx@163.com` / `xxx@qq.com`） | ✅ |
| `EMAIL_PASSWORD` | 邮箱 SMTP 授权码（非登录密码） | ✅ |
| `EMAIL_RECEIVERS` | 收件邮箱（可选，留空则默认发送给 `EMAIL_SENDER`） | 可选 |
| `STOCK_LIST` | 动态选股全部失败时的兜底自选股代码，逗号分隔 | 可选 |

### 2. 配置 Variables（可选）

进入 `Settings → Secrets and variables → Actions → Repository variables`，按需调整模型与运行参数：

- **模型配置**：`GEMINI_MODEL`、`GEMINI_MODEL_FALLBACK`、`LITELLM_MODEL`、`LITELLM_FALLBACK_MODELS`
- **数据源优先级**：`REALTIME_SOURCE_PRIORITY`（如 `tencent,akshare_sina`）
- **运行控制**：`ANALYSIS_TIMEOUT_MINUTES`（默认 `45`）、`MAX_WORKERS`（默认 `2`）、`ENABLE_CHIP_DISTRIBUTION`（默认 `false`）

### 3. 本地命令行用法（可选）

```bash
# 安装依赖
pip install -r requirements.txt

# 仅测试动态选股（不触发工作流）
python scripts/update_stock_list.py --dry-run --max-price 30 --min-amount 30000000 --top-n 6

# 运行诊断检查
python main.py --doctor

# 分析指定股票 / 仅大盘复盘
python main.py --stocks 600519,000001
python main.py --market-review
```

---

## 🙏 致谢与协议

- 项目的核心分析引擎、决策仪表盘模板与多策略 Agent 架构借鉴并衍生自开源项目 [ZhuLinsen/daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis)，在此基础上聚焦沪深 A 股场景进行了结构精简、数据源适配与云端自动化整合。
- 本项目遵循 [MIT License](LICENSE) 开源。
