"""Состояние прохождения игрока."""

from dataclasses import dataclass, field


@dataclass
class GameState:
    level: int = 1
    achievements: set[str] = field(default_factory=set)
    compromised_targets: set[str] = field(default_factory=set)
    notifications: list[tuple[str, str]] = field(default_factory=list)
    mission_stage: int = 0
    http_headers_seen: bool = False
    http_body_seen: bool = False
