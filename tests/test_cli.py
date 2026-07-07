import json
from pathlib import Path

from envcheck.cli import main


def test_doctor_json(tmp_path: Path, capsys) -> None:
    (tmp_path / ".env.example").write_text("NEEDED=\n")
    (tmp_path / ".env").write_text("")
    code = main(["doctor", str(tmp_path), "--json"])
    captured = capsys.readouterr()
    assert code == 1
    data = json.loads(captured.out)
    assert "NEEDED" in data["missing"]


def test_scan_file(tmp_path: Path, capsys) -> None:
    env = tmp_path / "test.env"
    env.write_text("X=1\n")
    code = main(["scan", str(env)])
    captured = capsys.readouterr()
    assert code == 0
    assert "X=1" in captured.out


def test_doctor_healthy(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("A=\n")
    (tmp_path / ".env").write_text("A=production-value\n")
    assert main(["doctor", str(tmp_path)]) == 0


def test_doctor_env_production(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("API_KEY=\n")
    (tmp_path / ".env.production").write_text("API_KEY=prod\n")
    assert main(["doctor", str(tmp_path), "--env-file", ".env.production"]) == 0


def test_list_env_files(tmp_path: Path, capsys) -> None:
    (tmp_path / ".env").write_text("A=1\n")
    (tmp_path / ".env.local").write_text("B=2\n")
    assert main(["list", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert ".env" in out
    assert ".env.local" in out