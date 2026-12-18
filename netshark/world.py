"""Состояние прохождения игрока."""

from dataclasses import dataclass, field


@dataclass
class GameState:
    """Хранит состояние игровой сессии.

    Attributes:
        level: Уровень игрока.
        achievements: Идентификаторы полученных достижений.
        compromised_targets: Названия стендов с отметкой симуляции.
        notifications: Очередь пар из заголовка и текста.
        mission_stage: Индекс активного задания.
        http_headers_seen: Игрок получил заголовки в первом задании.
        http_body_seen: Игрок получил тело ответа в первом задании.
    """
    level: int = 1
    achievements: set[str] = field(default_factory=set)
    compromised_targets: set[str] = field(default_factory=set)
    notifications: list[tuple[str, str]] = field(default_factory=list)
    mission_stage: int = 0
    http_headers_seen: bool = False
    http_body_seen: bool = False
