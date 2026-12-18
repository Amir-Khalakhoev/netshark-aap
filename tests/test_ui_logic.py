import pygame
import pytest

from netshark.notifications import AchievementNotifications
from netshark.terminal.engine import TerminalEngine
from netshark.terminal.gui import TerminalGUI
from netshark.world import GameState


@pytest.fixture
def terminal():
    return TerminalGUI(TerminalEngine(GameState()))


def test_keyboard_input_respects_terminal_state(terminal):
    letter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h, unicode="h")
    terminal.handle_event(letter)
    assert terminal.input_text == ""
    terminal.open()
    terminal.handle_event(letter)
    assert terminal.input_text == "h"
    terminal.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_BACKSPACE))
    assert terminal.input_text == ""


def test_submit_and_drain_output(terminal):
    terminal.open()
    previous = terminal.history.copy()
    terminal.input_text = " "
    terminal.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RETURN))
    assert terminal.history == previous
    terminal.input_text = "help"
    terminal.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RETURN))
    for _ in range(30):
        terminal.update(1)
    assert terminal.input_text == ""
    assert "$ help" in terminal.history
    assert len(terminal.history) > len(previous)


def test_notification_queue_waits_until_current_message_expires():
    pygame.font.init()
    state = GameState()
    queue = AchievementNotifications()
    queue.update(state, 1)
    first, second = ("Первое", "Текст"), ("Второе", "Текст")
    state.notifications.extend([first, second])
    queue.update(state, 0)
    assert state.notifications == [second]
    queue.update(state, 0.1)
    assert state.notifications == [second]
    queue.update(state, queue.DISPLAY_TIME)
    assert state.notifications == []


@pytest.mark.parametrize("command", ["clear", "exit"])
def test_terminal_processes_control_commands(terminal, command):
    terminal.open()
    terminal.input_text = command
    terminal.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RETURN))
    terminal.update(1)
    if command == "clear":
        assert terminal.history == []
        assert terminal.is_open
    else:
        assert not terminal.is_open
        assert terminal.input_text == ""


def test_escape_clears_input_and_allows_reopening(terminal):
    terminal.open()
    terminal.input_text = "help"
    terminal.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert not terminal.is_open
    terminal.open()
    assert terminal.is_open
    assert terminal.input_text == ""


def test_terminal_wraps_output_by_font_width(terminal):
    pygame.font.init()
    terminal.draw(pygame.Surface((960, 640)))
    width = terminal._text_font.size("first second")[0]
    assert terminal._wrap_line("", width) == [""]
    assert terminal._wrap_line("first second third", width) == [
        "first second", "third",
    ]
