import json
from pathlib import Path

from envcheck.cli import main


def test_doctor_all_env(tmp_path: Path, capsys) -> None:
    (tmp_path / ".env.example").write_text("SHARED=\nA=\n")
    (tmp_path / ".env").write_text("SHARED=ok\nA=1\n")
    (tmp_path / ".env.local").write_text("SHARED=ok\nB=extra\n")

    main(["doctor", str(tmp_path), "--all-env"])
    captured = capsys.readouterr()
    assert ".env" in captured.out
    assert ".env.local" in captured.out


def test_doctor_all_env_json(tmp_path: Path, capsys) -> None:
    (tmp_path / ".env.example").write_text("X=\n")
    (tmp_path / ".env").write_text("X=1\n")
    (tmp_path / ".env.production").write_text("X=prod\n")

    code = main(["doctor", str(tmp_path), "--all-env", "--json"])
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert len(data["profiles"]) == 2
    assert code == 0