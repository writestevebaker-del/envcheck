from pathlib import Path

from envcheck.compare import list_env_files


def test_list_env_files_order(tmp_path: Path) -> None:
    (tmp_path / ".env.production").write_text("X=1\n")
    (tmp_path / ".env").write_text("Y=2\n")
    names = [p.name for p in list_env_files(tmp_path)]
    assert names == [".env", ".env.production"]