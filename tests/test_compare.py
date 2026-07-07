from pathlib import Path

from envcheck.compare import compare_env_files, doctor_project


def test_missing_key(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("API_KEY=\nDB_HOST=localhost\n")
    (tmp_path / ".env").write_text("DB_HOST=localhost\n")
    diff = doctor_project(tmp_path)
    assert "API_KEY" in diff.missing
    assert any(f.severity == "critical" for f in diff.findings)


def test_extra_key(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("API_KEY=x\n")
    (tmp_path / ".env").write_text("API_KEY=x\nSECRET=extra\n")
    diff = doctor_project(tmp_path)
    assert "SECRET" in diff.extra


def test_empty_value_critical(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("API_KEY=\n")
    diff = compare_env_files(tmp_path / ".env", None)
    assert "API_KEY" in diff.empty_keys


def test_healthy_project(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("API_KEY=\nPORT=8080\n")
    (tmp_path / ".env").write_text("API_KEY=real-secret-key-123\nPORT=8080\n")
    diff = doctor_project(tmp_path)
    assert not any(f.severity == "critical" for f in diff.findings)


def test_env_local_profile(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text("API_KEY=\n")
    (tmp_path / ".env.local").write_text("API_KEY=dev-local\n")
    diff = doctor_project(tmp_path, env_file=".env.local")
    assert not diff.missing
    assert diff.env_path and diff.env_path.name == ".env.local"