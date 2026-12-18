import pytest

from netshark.handbook import SECTIONS, available_commands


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
