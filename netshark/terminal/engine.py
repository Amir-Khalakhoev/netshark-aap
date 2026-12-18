from __future__ import annotations

from typing import Iterator

from netshark.terminal.commands import (
    COMMANDS,
    CommandContext,
    CommandError,
    CommandSpec,
    OutputLine,
)
from netshark.world import GameState

__all__ = ["TerminalEngine", "OutputLine"]


class CommandUnavailable(CommandError):
    """Сигнализирует, что команду нельзя запустить."""


class TerminalEngine:
    """Выбирает обработчики и передаёт их вывод интерфейсу терминала.

    Attributes:
        state: Текущее состояние игрока.
    """

    def __init__(self, state: GameState):
        """Сохраняет состояние игрока.

        Args:
            state: Общее состояние текущей партии.
        """
        self.state = state

    def start_command(self, raw: str) -> Iterator[OutputLine]:
        """Разбирает ввод и передаёт строки результата или ошибки.

        Args:
            raw: Строка из поля ввода терминала.

        Yields:
            Строки вывода с задержкой показа.
        """
        stripped = raw.strip()
        if not stripped:
            return

        yield OutputLine(f"> {raw}", 0.0)
        parts = stripped.split()
        name, args = parts[0].lower(), parts[1:]

        try:
            spec = self._find_command(name)
            ctx = CommandContext(state=self.state)
            yield from spec.handler(args, ctx)
        except CommandError as error:
            yield OutputLine(str(error), 0.1)

    def _find_command(self, name: str) -> CommandSpec:
        """Возвращает обработчик команды, доступной игроку.

        Args:
            name: Нормализованное имя команды.

        Returns:
            Спецификация найденной команды.

        Raises:
            CommandUnavailable: Команда неизвестна или ещё не открылась.
        """
        spec = COMMANDS.get(name)
        if spec is None or spec.handler is None:
            raise CommandUnavailable(f"Команда не найдена: {name}")

        stage_ok = (
            spec.mission_stage is None
            or self.state.mission_stage == spec.mission_stage
            or (spec.name == "curl" and self.state.mission_stage == 1)
        )
        if not stage_ok:
            raise CommandUnavailable(
                f"Команда «{spec.name}» пока закрыта. "
                "Выполни текущее задание: mission."
            )
        if self.state.level < spec.required_level:
            raise CommandUnavailable(
                f"Доступ к команде «{spec.name}» открывается "
                f"с уровня {spec.required_level}."
            )
        return spec
