# 📈 AShare Pulse — 沪深 A 股每日智能分析系统

专注于 **上海 / 深圳 A 股** 的每日自动选股、行情聚合、AI 决策仪表盘分析与邮件/Telegram 推送，基于 [ZhuLinsen/daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis) 裁剪构建为独立非 Fork 仓库，以确保 GitHub Actions 原生 `schedule` 每日定时稳定触发。

## 核心特性

- **全云端免费动态选股**（[`scripts/update_stock_list.py`](scripts/update_stock_list.py)）
  - 筛选范围：沪深 A 股（`60` / `68` / `00` / `30`），股价 `<= 30` 元，成交额 `>= 3000` 万元，排除 `ST` / `*ST` / `退` / 新股（`N`/`C` 开头），按行业去重取涨幅前 10。
  - 无东方财富依赖的免费多源链路：`Sina JSON API → AkShare Sina → 腾讯财经 (qt.gtimg.cn) + Baostock → 通达信 (pytdx) + Baostock`；全源异常时自动回退至 `STOCK_LIST` Secret。
- **去东财卡顿的 A 股行情链路**
  - 默认历史 K 线优先级：`TencentFetcher(0) → PytdxFetcher(1) → BaostockFetcher(2) → AkshareFetcher(3) → EfinanceFetcher(9)`。
- **AI 决策仪表盘 + 新闻情报 + 策略推演**
  - 支持 Gemini / LiteLLM 多模型自动故障回退、Tavily 等新闻搜索、大盘复盘、买卖狙击点位与检查清单。
- **历史回测持久化**
  - 通过 GitHub Actions Cache 持久化 `data/` 目录下的 SQLite 数据库，支持跨天自动回测。
- **定时调度**：`.github/workflows/00-daily-analysis.yml` 每日北京时间 `07:17`（UTC `23:17`）自动触发，支持 `workflow_dispatch` 手动触发。

## GitHub Actions 配置

### Secrets（`Settings → Secrets and variables → Actions → Secrets`）

| 名称 | 说明 |
| --- | --- |
| `GEMINI_API_KEY` | Gemini API Key（或配置其他 LLM Key） |
| `TAVILY_API_KEYS` | Tavily 新闻搜索 API Key |
| `EMAIL_SENDER` | 发件邮箱（如 QQ 邮箱） |
| `EMAIL_PASSWORD` | 邮箱授权码 |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token（可选） |
| `TELEGRAM_CHAT_ID` | Telegram Chat ID（可选） |
| `STOCK_LIST` | 动态选股全部失败时的兜底自选股列表（可选） |

### Variables（`Settings → Secrets and variables → Actions → Variables`）

- `GEMINI_MODEL`、`GEMINI_MODEL_FALLBACK`、`LITELLM_MODEL`、`LITELLM_FALLBACK_MODELS`
- `REALTIME_SOURCE_PRIORITY`（推荐 `tencent,akshare_sina`）
- `ANALYSIS_TIMEOUT_MINUTES`（推荐 `45`）、`MAX_WORKERS`（推荐 `2`）
