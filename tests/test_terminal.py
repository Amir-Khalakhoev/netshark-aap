import pytest

from netshark.terminal.engine import TerminalEngine
from netshark.terminal.targets import find_target
from netshark.world import GameState


def output(engine, command):
    return "\n".join(line.text for line in engine.start_command(command))


def test_target_accepts_alias_and_rejects_unknown_host():
    assert find_target("KAFKA.LOCAL") == find_target("kafka-server")
    assert find_target("unknown.invalid") is None


@pytest.mark.parametrize(
    "first,second",
    [
        ("curl -I kafka.local", "curl kafka.local"),
        ("curl kafka.local", "curl -I kafka.local"),
    ],
)
def test_http_lesson_requires_headers_and_body(first, second):
    state = GameState()
    engine = TerminalEngine(state)
    output(engine, first)
    assert state.mission_stage == 0
    output(engine, second)
    assert state.mission_stage == 1


def test_missing_http_resource_does_not_count():
    state = GameState()
    result = output(TerminalEngine(state), "curl kafka.local/missing")
    assert "404" in result
    assert state.mission_stage == 0


@pytest.mark.parametrize(
    "command", ["help", "mission", "targets", "clear", "exit"]
)
def test_builtin_commands_handle_valid_and_invalid_arguments(command):
    engine = TerminalEngine(GameState())
    assert len(list(engine.start_command(command))) >= 2
    assert "Использование" in output(engine, f"{command} extra extra")


def test_unknown_and_blank_commands():
    engine = TerminalEngine(GameState())
    assert list(engine.start_command(" ")) == []
    assert "не найдена" in output(engine, "unknown-command")


@pytest.mark.parametrize(
    "command", ["curl", "curl -I", "curl kafka.local extra"]
)
def test_curl_rejects_bad_argument_count(command):
    state = GameState()
    assert "Использование" in output(TerminalEngine(state), command)
    assert not state.http_headers_seen
    assert not state.http_body_seen


@pytest.mark.parametrize("host", ["unknown.invalid", "blog.example.com"])
def test_curl_rejects_wrong_host_for_active_mission(host):
    state = GameState()
    assert "Проверь адрес" in output(TerminalEngine(state), f"curl -I {host}")
    assert not state.http_headers_seen


def test_http_headers_and_body_have_distinct_output():
    engine = TerminalEngine(GameState())
    headers = output(engine, "curl -I https://kafka.local/")
    body = output(engine, "curl http://kafka.local/")
    assert "HEAD / →" in headers
    assert "Content-Type: text/html" in headers
    assert "<html>" not in headers
    assert "GET / →" in body
    assert "<html>" in body


@pytest.mark.parametrize(
    "command",
    [
        "curl -I blog.example.com/robots.txt",
        "curl blog.example.com/",
    ],
)
def test_second_mission_requires_body_of_robots_file(command):
    state = GameState(level=2, mission_stage=1)
    output(TerminalEngine(state), command)
    assert state.mission_stage == 1
    assert not state.notifications


def test_second_mission_updates_active_target():
    state = GameState(level=2, mission_stage=1)
    engine = TerminalEngine(state)
    assert "blog.example.com" in output(engine, "mission")
    assert "blog.example.com" in output(engine, "targets")
    assert "Disallow:" in output(engine, "curl blog.example.com/robots.txt")
    assert state.mission_stage == 2
    assert len(state.notifications) == 1


def test_detailed_help_reports_usage_and_unknown_command():
    engine = TerminalEngine(GameState())
    assert "Использование: curl" in output(engine, "help curl")
    assert "Команда не открыта" in output(engine, "help unknown-command")


def test_locked_command_reports_error_and_preserves_progress():
    state = GameState()
    engine = TerminalEngine(state)

    result = output(engine, "nmap kafka-server")

    assert "пока закрыта" in result
    assert state.mission_stage == 0
    assert not state.notifications


def test_bad_arguments_raise_in_handler_and_are_rendered_by_engine():
    from netshark.terminal.commands import (
        COMMANDS,
        CommandContext,
        CommandError,
    )

    state = GameState()
    with pytest.raises(CommandError, match="Использование"):
        list(COMMANDS["mission"].handler(["extra"], CommandContext(state)))

    assert "Использование: mission" in output(
        TerminalEngine(state), "mission extra"
    )
