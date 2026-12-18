# WorkHelper · WorkLog CLI

[![CI](https://github.com/mjianqing/WorkHelper/actions/workflows/ci.yml/badge.svg)](https://github.com/mjianqing/WorkHelper/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)

从 git commits 自动生成工作日志的 Python CLI。把技术性的 commit 记录整理成自然、可读的日报或周报，支持终端输出、复制到剪贴板和推送到 Webhook。

![WorkHelper 终端输出示例](docs/demo.png)

*终端输出示例：未配置 API Key 时自动降级为原始 commit 记录*

## 特性

- 从多个 git 仓库提取指定日期或本周的提交（含所有分支，忽略 merge commit）
- 按仓库分组，交给 OpenAI / Anthropic 兼容接口整理成工作日志
- 没有 API Key 或 LLM 不可用时自动降级，输出结构化的原始 commit 记录
- 支持 `today` / `week` / `day <YYYY-MM-DD>` / `push` 等命令
- 支持自定义日志模板与提示词

## 安装

需要 Python 3.11+ 和 Git。

### 从 Release 安装（推荐）

```bash
pip install https://github.com/mjianqing/WorkHelper/releases/download/v1.0.0/worklog_cli-1.0.0-py3-none-any.whl
```

也可以从 [Releases](https://github.com/mjianqing/WorkHelper/releases/latest) 下载 `.whl` 后执行 `pip install worklog_cli-1.0.0-py3-none-any.whl`。

### 从源码安装

```bash
pip install git+https://github.com/mjianqing/WorkHelper.git
```

如果提示 `externally-managed-environment`，先创建虚拟环境：

```bash
python3 -m venv ~/.worklog-venv
source ~/.worklog-venv/bin/activate
pip install git+https://github.com/mjianqing/WorkHelper.git
```

<details>
<summary>Windows 安装</summary>

前提：已安装 [Python 3.11+](https://www.python.org/downloads/) 和 [Git](https://git-scm.com/download/win)。

```powershell
pip install git+https://github.com/mjianqing/WorkHelper.git
```

如果提示权限问题，使用虚拟环境：

```powershell
python -m venv %USERPROFILE%\.worklog-venv
%USERPROFILE%\.worklog-venv\Scripts\activate
pip install git+https://github.com/mjianqing/WorkHelper.git
```

</details>

## 配置

### 1. 设置 API 密钥

优先读取 `WORKLOG_API_KEY`，未设置时按服务商回退到 `OPENAI_API_KEY` 或 `ANTHROPIC_API_KEY`。

macOS / Linux：

```bash
export WORKLOG_API_KEY="你的API密钥"
```

Windows PowerShell：

```powershell
[Environment]::SetEnvironmentVariable("WORKLOG_API_KEY", "你的API密钥", "User")
```

### 2. 创建配置文件

默认读取 `~/.worklog.toml`（Windows 为 `C:\Users\你的用户名\.worklog.toml`）：

```toml
[general]
llm_provider = "openai"
llm_endpoint = "https://api.openai.com/v1"
llm_model = "gpt-4o-mini"

[repos]
paths = [
  "~/code/project-a",
  "~/code/project-b",
]

[style]
tone = "professional"
language = "zh-CN"

[push]
webhook_url = ""
```

`paths` 支持 `~` 展开；Windows 路径建议使用正斜杠：

```toml
[repos]
paths = [
  "C:/Users/你的用户名/code/project-a",
  "D:/work/project-b",
]
```

## 使用

```bash
worklog today                 # 生成今日工作日志
worklog week                  # 生成本周工作日志
worklog day 2026-05-20        # 生成指定日期的工作日志
worklog push                  # 生成并复制到剪贴板
worklog push --webhook        # 生成并推送到 Webhook
worklog --version             # 查看版本
```

配置也可以放在其他位置：`-c` 是子命令选项，例如 `worklog day 2026-12-18 -c path/to/config.toml`、`worklog today -c path/to/config.toml`。

### 示例输出

配置好 API Key 且 LLM 可用时，输出类似：

```text
- 修了登录页重复提交的问题，之前弱网下会连续触发两次请求
- 补了 iOS 震动反馈工具，支持选择不同的反馈强度
```

没有配置 API Key 或 LLM 调用失败时，会降级为原始 commit 记录：

```text
# 工作日志（原始记录）

## project-a
- feat: 增加 iOS 震动反馈工具
- fix: 修复登录页重复提交问题

---
*注：LLM 服务不可用，以上为原始 commit 记录*
```

## 配置说明

| 字段 | 说明 | 可选值 / 默认值 |
|------|------|----------------|
| `general.llm_provider` | LLM 服务商 | `openai` / `anthropic`，默认 `openai` |
| `general.llm_endpoint` | API 地址 | 任意兼容接口，默认 `https://api.openai.com/v1` |
| `general.llm_model` | 模型名称 | 取决于服务商，默认 `gpt-4o-mini` |
| `general.template_path` | 日志模板路径 | 可选；同目录下的 `.prompt.md` 可覆盖提示词 |
| `repos.paths` | Git 仓库路径列表 | 支持 `~` 展开；为空时使用当前目录 |
| `style.tone` | 整理风格 | `professional` / `casual` |
| `style.language` | 输出语言 | `zh-CN` / `en` 等 |
| `push.webhook_url` | Webhook 地址 | 可选，供 `worklog push --webhook` 使用 |

## 工作原理

1. 从配置的 git 仓库提取指定日期范围内的 commits（所有分支，忽略 merge）
2. 按仓库名称分组
3. 发送给 LLM，整理成工作日志
4. 输出到终端、剪贴板或 Webhook

## 开发与测试

```bash
git clone https://github.com/mjianqing/WorkHelper.git
cd WorkHelper
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

CI 会在 Ubuntu、macOS、Windows 上测试 Python 3.11 和 3.13。

## 许可

[MIT](LICENSE) © 见青