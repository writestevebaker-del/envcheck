from pathlib import Path

from envcheck.cli import main


def test_init_from_env(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("API_KEY=secret\nPORT=8080\n")
    assert main(["init", str(tmp_path)]) == 0
    example = tmp_path / ".env.example"
    assert example.is_file()
    text = example.read_text()
    assert "API_KEY=" in text
    assert "PORT=" in text
    assert "secret" not in text