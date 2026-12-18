from datetime import datetime
from unittest.mock import patch

from click.testing import CliRunner

from worklog.cli import main
from worklog.config import Config
from worklog.git_parser import Commit
from worklog.llm_formatter import _build_prompt, format_commits


def _sample_commits():
    return {
        "project-a": [
            Commit("abc12345", "fix: race condition", "dev", datetime(2026, 5, 20, 10), "project-a"),
            Commit("def67890", "feat: add auth", "dev", datetime(2026, 5, 22, 11), "project-a"),
        ]
    }


def test_anthropic_api_key_fallback(monkeypatch):
    monkeypatch.delenv("WORKLOG_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    cfg = Config(llm_provider="anthropic")
    assert cfg.api_key == "sk-ant-test"


def test_anthropic_ignores_openai_key(monkeypatch):
    monkeypatch.delenv("WORKLOG_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-test")
    cfg = Config(llm_provider="anthropic")
    assert cfg.api_key is None


def test_cli_version():
    result = CliRunner().invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "1.0.0" in result.output


def test_custom_prompt_date_placeholder(tmp_path):
    template = tmp_path / "report.md"
    template.write_text("template", encoding="utf-8")
    prompt_file = tmp_path / "report.prompt.md"
    prompt_file.write_text(
        "{{date}}\n{{language}}\n{{tone}}\n{{commits}}", encoding="utf-8"
    )
    cfg = Config(template_path=str(template), language="zh-CN", tone="casual")
    prompt = _build_prompt(_sample_commits(), cfg, "")
    assert "2026-05-20 ~ 2026-05-22" in prompt
    assert "zh-CN" in prompt
    assert "casual" in prompt
    assert "feat: add auth" in prompt


@patch("worklog.llm_formatter._call_llm", return_value="   ")
def test_empty_llm_response_falls_back(mock_llm, monkeypatch):
    monkeypatch.setenv("WORKLOG_API_KEY", "sk-test")
    result = format_commits(_sample_commits(), Config())
    assert "LLM 服务不可用" in result
    assert "race condition" in result