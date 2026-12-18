import pygame
import pytest

from netshark.handbook import SECTIONS, available_commands
from netshark.terminal import book


@pytest.mark.parametrize("stage", [0, 1])
def test_curl_is_available_during_both_http_lessons(stage):
    section = next(
        section for section in SECTIONS
        if any(command.name == "curl" for command in section.commands)
    )

    names = {command.name for command in available_commands(section, stage)}
    assert "curl" in names
    assert "feroxbuster" not in names


def test_curl_is_hidden_after_http_lessons():
    section = next(
        section for section in SECTIONS
        if any(command.name == "curl" for command in section.commands)
    )

    assert "curl" not in {cmd.name for cmd in available_commands(section, 2)}


@pytest.mark.parametrize(
    ("text", "lines"),
    [("Короткий текст", 1), ("слово " * 20, 4), ("M" * 100, 4)],
)
def test_block_wraps_text_within_page(monkeypatch, text, lines):
    class FixedWidthFont:
        def size(self, value):
            return len(value) * 10, 16

    monkeypatch.setattr(book, "font", lambda size: FixedWidthFont())
    rendered = []

    def record(surface, value, x, y, *style):
        rendered.append((value, y))

    monkeypatch.setattr(book, "label", record)
    surface = pygame.Surface((960, 640))

    end = book.block(surface, text, 20, 30)
    assert end == 30 + 22 * lines
    assert [y for _, y in rendered] == list(range(30, end, 22))
    assert all(book.font(16).size(line)[0] <= 306 for line, _ in rendered)
    assert "".join("".join(line.split()) for line, _ in rendered) == (
        "".join(text.split())
    )


@pytest.mark.parametrize(
    ("selected", "expected"), [(1, 1), (-5, 0), (999, len(SECTIONS) - 1)]
)
def test_draw_book_clamps_section_index(monkeypatch, selected, expected):
    pygame.font.init()
    titles = []

    def record(surface, value, x, y, *style):
        if (x, y) == (222, 106):
            titles.append(value)

    monkeypatch.setattr(book, "label", record)
    surface = pygame.Surface((960, 640))
    book.draw_book(surface, selected, 0, level=1)

    assert titles == [SECTIONS[expected].title]
