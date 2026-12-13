from datetime import datetime, timedelta, timezone

from mymem.capture import capture_text

PST = timezone(timedelta(hours=-8))
NOW = datetime(2026, 12, 7, 15, 42, 10, tzinfo=PST)


def test_cap_1_writes_capture_file(tmp_path):
    text = "Functor: a map between categories that preserves composition"
    path = capture_text(text, tmp_path, NOW)
    assert path == tmp_path / "2026-12-07-154210.md"
    assert path.read_text(encoding="utf-8") == (
        "---\n"
        "captured: 2026-12-07T15:42:10-08:00\n"
        "---\n"
        "\n"
        "Functor: a map between categories that preserves composition\n"
    )


def test_cap_2_keeps_text_exactly_as_typed(tmp_path):
    text = "Natural transformation η: F ⇒ G\none morphism η_X for each object X"
    path = capture_text(text, tmp_path, NOW)
    body = path.read_bytes().decode("utf-8").split("---\n\n", 1)[1]
    assert body == text + "\n"


def test_cap_2_text_ending_in_line_break_gets_one_more_newline(tmp_path):
    text = "Morphism: an arrow from one object to another\n"
    path = capture_text(text, tmp_path, NOW)
    assert path.read_text(encoding="utf-8").endswith(text + "\n")
    assert path.read_text(encoding="utf-8").endswith("another\n\n")


def test_cap_2_text_is_not_trimmed(tmp_path):
    text = "  Object: a thing in a category  "
    path = capture_text(text, tmp_path, NOW)
    assert path.read_text(encoding="utf-8").endswith("\n\n" + text + "\n")
