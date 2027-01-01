# AI Daily Radar

AI 热点雷达：本地 CLI 采集 AI 新闻与 GitHub 涨星仓库，经过去重、分类和热度排序后，生成 Markdown 日报与 JSON 数据文件。

## Features

- GitHub 仓库采集：名称、链接、描述、语言、topic、总 star、周增量估算、最近更新时间。
- RSS 新闻采集：标题、来源、日期、摘要、链接、分类。
- 链接规范化与标题相似度去重。
- 基于关键词的方向分类：模型、Agent、MCP、编码工具、多模态、机器人、安全。
- 输出 Markdown 报告和 JSON 文件，便于后续接入静态站点、仪表盘或消息推送。
- 自动保存本地历史快照，支持新增/移除仓库、star 变化和新闻增量对比。
- 无账号、无数据库要求；API Token 通过环境变量读取。

## MVP Scope

第一版聚焦可离线运行的 CLI：

1. `radar run`：读取配置，采集数据，生成日报并保存快照。
2. `radar trend`：对比两次快照，输出仓库、star 和新闻增量。
3. `radar config init`：生成示例配置文件。
4. JSON + Markdown 两种输出。
5. 本地示例数据模式，方便没有网络或 GitHub Token 时预览报告。

Roadmap 中的 Web 仪表盘、邮件/Webhook 推送、可视化历史趋势图表和仓库健康评分不在当前版本内。

## Project Structure

```text
ai-daily-radar/
├── src/ai_daily_radar/
│   ├── __init__.py
│   ├── cli.py
│   ├── config.py
│   ├── models.py
│   ├── collectors.py
│   ├── classify.py
│   ├── dedupe.py
│   ├── report.py
│   ├── sample_data.py
│   └── trends.py
├── tests/
│   ├── test_classify.py
│   ├── test_cli.py
│   ├── test_dedupe.py
│   ├── test_report.py
│   └── test_trends.py
├── examples/
│   └── sample-config.yaml
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Optional GitHub Token

GitHub 未认证请求有速率限制。可在运行时设置：

```bash
export GITHUB_TOKEN="your_token"
```

不要把 Token 写入配置文件或提交到仓库。

## Usage

生成示例配置：

```bash
ai-radar config init --output radar.yaml
```

运行日报生成：

```bash
ai-radar run --config radar.yaml --output-dir ./out
```

使用本地示例数据预览报告（不访问网络）：

```bash
ai-radar run --sample --output-dir ./out
```

关闭快照保存：

```bash
ai-radar run --config radar.yaml --output-dir ./out --no-snapshot
```

对比最近两次快照，或显式比较两个报告文件：

```bash
ai-radar trend
ai-radar trend --current ./out/report.json --previous ./snapshots/snapshot-old.json
```

## Output

- `report.json`：结构化新闻条目与仓库条目。
- `report.md`：按新闻和项目分组的 Markdown 日报。

## Configuration

见 [`examples/sample-config.yaml`](examples/sample-config.yaml)。配置项包含关注主题、新闻条数、仓库条数、RSS 源、GitHub topic、输出目录和快照目录。

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
