"""Достижения за обнаружение данных на учебных стендах."""

from dataclasses import dataclass

from netshark.world import GameState


@dataclass(frozen=True)
class Achievement:
    """Описывает условие получения достижения.

    Attributes:
        id: Уникальный идентификатор.
        title: Заголовок уведомления.
        description: Текст уведомления.
        target: Имя стенда.
        field: Поле результата.
        artifact: Значение, которое нужно обнаружить.
        level: Минимальный уровень после награды.
    """

    id: str
    title: str
    description: str
    target: str
    field: str
    artifact: str
    level: int


ACHIEVEMENTS = (
    Achievement(
        "domain_profile",
        "Профиль цели",
        "Собраны открытые сведения о домене.",
        "kafka-server",
        "whois",
        "Organization: Kafka Research Lab",
        1,
    ),
    Achievement(
        "dns_footprint",
        "След в DNS",
        "Обнаружена DNS-запись учебного домена.",
        "kafka-server",
        "dns",
        "kafka.local A 10.0.0.12",
        1,
    ),
    Achievement(
        "first_service",
        "Первая служба",
        "Определены службы на открытых портах.",
        "kafka-server",
        "services",
        "kafka 2.0.01",
        2,
    ),
    Achievement(
        "web_fingerprint",
        "Отпечаток веб-сервера",
        "Собраны HTTP-заголовки стенда.",
        "kafka-server",
        "headers",
        "Server: nginx/1.18.0",
        2,
    ),
    Achievement(
        "first_footprint",
        "Первый след",
        "Найден первый скрытый путь.",
        "kafka-server",
        "web_paths",
        "/robots.txt [200]",
        3,
    ),
    Achievement(
        "exposed_config",
        "Открытая конфигурация",
        "Обнаружен файл конфигурации.",
        "kafka-server",
        "web_paths",
        "/.git/config [200]",
        4,
    ),
    Achievement(
        "admin_contact",
        "Контакт администратора",
        "Найден адрес администратора стенда.",
        "kafka-server",
        "contact_data",
        "admin@kafka.local",
        5,
    ),
)


def unlock_for_artifact(
    state: GameState,
    target: str,
    field: str,
    artifact: str,
) -> Achievement | None:
    """Выдаёт достижение при первом обнаружении артефакта.

    Args:
        state: Изменяемое состояние игрока.
        target: Имя учебного стенда.
        field: Поле с найденными данными.
        artifact: Найденное значение.

    Returns:
        Новое достижение или None, если награды нет.
    """
    for achievement in ACHIEVEMENTS:
        if (
            achievement.id not in state.achievements
            and achievement.target == target
            and achievement.field == field
            and achievement.artifact == artifact
        ):
            state.achievements.add(achievement.id)
            state.level = max(state.level, achievement.level)
            message = f"{achievement.description} Уровень: {state.level}."
            state.notifications.append((achievement.title, message))
            return achievement
    return None
