from envcheck.parser import is_empty, is_placeholder, parse_env_text


def test_parse_basic() -> None:
    text = "API_KEY=secret\n# comment\nDB_HOST=localhost\n"
    entries, issues = parse_env_text(text)
    assert len(entries) == 2
    assert entries[0].key == "API_KEY"
    assert issues == []


def test_parse_quoted() -> None:
    entries, _ = parse_env_text('TOKEN="abc def"\n')
    assert entries[0].value == "abc def"


def test_duplicate_key() -> None:
    _, issues = parse_env_text("A=1\nA=2\n")
    assert any(i.kind == "duplicate" for i in issues)


def test_placeholder_detection() -> None:
    assert is_placeholder("your_api_key_here")
    assert not is_placeholder("sk-live-real-key-12345")


def test_empty_value() -> None:
    assert is_empty("")
    assert not is_empty("x")