import subprocess
from datetime import date

from worklog.git_parser import parse_commits


def test_relative_dot_repo_uses_directory_name(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=tmp_path, check=True)
    (tmp_path / "a.txt").write_text("hi", encoding="utf-8")
    subprocess.run(["git", "add", "a.txt"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "feat: test"], cwd=tmp_path, check=True)

    monkeypatch.chdir(tmp_path)
    result = parse_commits(["."], date.today())
    assert tmp_path.name in result
    assert result[tmp_path.name][0].repo_name == tmp_path.name