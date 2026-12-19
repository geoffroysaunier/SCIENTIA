from scientia.ingest.normalize import normalize_text


def test_normalize_replaces_ligatures():
    assert normalize_text("\ufb01eld \ufb02ow o\ufb03ce") == "field flow office"


def test_normalize_joins_hyphenated_line_breaks():
    assert normalize_text("particu-\nlar case") == "particular case"


def test_normalize_keeps_hyphen_before_capital_or_digit():
    assert normalize_text("COVID-\nNineteen") == "COVID-\nNineteen"
    assert normalize_text("page x-\n5") == "page x-\n5"


def test_normalize_keeps_math_symbols():
    text = "(\u2212\u03b2\u2206F) et |0\u27e9"
    assert normalize_text(text) == text
