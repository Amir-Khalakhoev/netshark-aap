from __future__ import annotations

from typing import Iterator

from netshark.achievements import unlock_for_artifact
from netshark.terminal.commands import (
    COMMANDS,
    CommandContext,
    CommandSpec,
    OutputLine,
)
from netshark.terminal.targets import find_target
from netshark.world import GameState

__all__ = ["TerminalEngine", "OutputLine"]


class TerminalEngine:
    def __init__(self, state: GameState):
        self.state = state

    def start_command(self, raw: str) -> Iterator[OutputLine]:
        stripped = raw.strip()
        if not stripped:
            return

        yield OutputLine(f"> {raw}", 0.0)
        parts = stripped.split()
        name, args = parts[0].lower(), parts[1:]

        spec = COMMANDS.get(name)
        if spec is None:
            yield OutputLine(f"Команда не найдена: {name}", 0.1)
            return

        stage_ok = (
            spec.mission_stage is None
            or self.state.mission_stage == spec.mission_stage
            or (spec.name == "curl" and self.state.mission_stage == 1)
        )
        if not stage_ok:
            yield OutputLine(
                f"Команда «{spec.name}» пока закрыта. Выполни текущее задание: mission.",
                0.1,
            )
            return

        if self.state.level < spec.required_level:
            yield OutputLine(
                f"Доступ к команде «{spec.name}» открывается с уровня {spec.required_level}.",
                0.1,
            )
            return

        if spec.handler is not None:
            ctx = CommandContext(state=self.state)
            yield from spec.handler(args, ctx)
            return

        yield from self._run(spec, args)

    def _run(self, spec: CommandSpec, args: list[str]) -> Iterator[OutputLine]:
        if not args:
            yield OutputLine(f"Использование: {spec.usage}", 0.1)
            return

        target = find_target(args[0])
        if target is None:
            yield OutputLine(f"Учебная цель не найдена: {args[0]}", 0.1)
            return

        yield OutputLine(f"[*] {spec.name} -> {target.name} ({target.hosts[0]})", 0.2)

        for field_name, delay in spec.fields.items():
            rows = target.data.get(field_name, ())
            if not rows:
                continue
            yield OutputLine(f"[*] Сбор '{field_name}'...", 0.15)
            for row in rows:
                unlock_for_artifact(self.state, target.name, field_name, row)
                yield OutputLine(f"    {row}", delay)

        yield OutputLine("[*] Готово.", 0.1)
