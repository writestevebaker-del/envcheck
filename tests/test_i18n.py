from envcheck.cli import main
from envcheck.i18n import set_locale, t


def test_russian_locale(tmp_path, capsys, monkeypatch) -> None:
    monkeypatch.setenv("LANG", "ru_RU.UTF-8")
    (tmp_path / ".env.example").write_text("KEY=\n")
    (tmp_path / ".env").write_text("KEY=value\n")
    set_locale("ru")
    main(["doctor", str(tmp_path)])
    captured = capsys.readouterr()
    assert "отчёт" in captured.out.lower() or "Оценка" in captured.out


def test_lang_flag_en(tmp_path, capsys) -> None:
    (tmp_path / ".env").write_text("A=1\n")
    main(["doctor", str(tmp_path), "--lang", "en"])
    captured = capsys.readouterr()
    assert "Health Score" in captured.out or "Health" in captured.out


def test_t_finding_messages() -> None:
    set_locale("en")
    assert "example" in t("finding.missing").lower()
    set_locale("ru")
    assert len(t("finding.missing")) > 5