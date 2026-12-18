"""Последовательная кампания учебного стенда."""

from dataclasses import dataclass

from netshark.world import GameState


@dataclass(frozen=True)
class Mission:
    """Описывает одно задание кампании.

    Attributes:
        title: Название задания.
        briefing: Вводная для игрока.
        objective: Результат, который требуется получить.
        target: Имя учебного стенда.
        handbook: Название нужного раздела.
        reward: Сообщение о награде.
    """

    title: str
    briefing: str
    objective: str
    target: str
    handbook: str
    reward: str


MISSIONS = (
    Mission(
        "Практика: HTTP-запрос",
        "Команда получила разрешение изучить учебный сайт Kafka Research Lab.",
        "Посмотри статус и тип документа в заголовках главной страницы. Затем"
        " получи сам документ и сравни ответы.",
        "kafka-server",
        "Разведка",
        "Открывается задание по robots.txt",
    ),
    Mission(
        "Найди robots.txt",
        "На сайте может быть файл с правилами для поисковых роботов и"
        " подсказками о структуре.",
        "Найди robots.txt на сайте и выясни, какие пути в нём упомянуты.",
        "wordpress-blog",
        "Разведка",
        "Открывается Feroxbuster",
    ),
    Mission(
        "Скрытые пути",
        "Теперь проверь, какие каталоги и файлы доступны на сайте.",
        "Найди несколько доступных путей на wordpress-blog.",
        "wordpress-blog",
        "Разведка",
        "Открывается Nmap",
    ),
    Mission(
        "Сетевой периметр",
        "Перед анализом веб-приложения изучи доступные сетевые службы.",
        "Определи открытые порты и службы учебного стенда.",
        "kafka-server",
        "Разведка",
        "Открывается WhatWeb",
    ),
    Mission(
        "Технологии сайта",
        "Уточни, какой веб-сервер и какие технологии использует приложение.",
        "Собери технологический отпечаток сайта wordpress-blog.",
        "wordpress-blog",
        "Анализ",
        "Открывается Wfuzz",
    ),
    Mission(
        "Поиск ресурсов",
        "Попробуй найти дополнительные веб-ресурсы с помощью словарного"
        " перебора.",
        "Найди скрытые пути на wordpress-blog и сравни коды ответов.",
        "wordpress-blog",
        "Анализ",
        "Открывается финальная проверка",
    ),
    Mission(
        "Финальная проверка",
        "Ты собрал достаточно сведений для подготовленного учебного сценария.",
        "Запусти симуляцию проверки доступа на стенде Kafka Research Lab.",
        "kafka-server",
        "Доступ",
        "Кампания завершена",
    ),
)


def current_mission(state: GameState) -> Mission | None:
    """Находит текущее задание.

    Args:
        state: Состояние игрока.

    Returns:
        Текущая миссия или None, если кампания завершена.
    """
    if state.mission_stage >= len(MISSIONS):
        return None
    return MISSIONS[state.mission_stage]


def complete_current_mission(state: GameState) -> Mission | None:
    """Засчитывает задание, обновляет уровень и ставит уведомление в очередь.

    Args:
        state: Изменяемое состояние игрока.

    Returns:
        Завершённая миссия или None, если кампания уже закончилась.
    """
    mission = current_mission(state)
    if mission is None:
        return None
    state.mission_stage += 1
    state.level = max(state.level, state.mission_stage + 1)
    state.notifications.append(
        (f"Задание выполнено: {mission.title}", mission.reward)
    )
    return mission
