from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterator

from netshark.achievements import unlock_for_artifact
from netshark.progression import (
    MISSIONS,
    complete_current_mission,
    current_mission,
)
from netshark.terminal.targets import TARGETS, find_target
from netshark.world import GameState


class CommandError(ValueError):
    """Ошибка ввода или доступа в игровом терминале."""


@dataclass(frozen=True)
class OutputLine:
    """Описывает строку вывода.

    Attributes:
        text: Текст или управляющая метка.
        delay: Задержка до следующей строки в секундах.
    """

    text: str
    delay: float


@dataclass(frozen=True)
class CommandContext:
    """Передаёт обработчику контекст игры.

    Attributes:
        state: Общее состояние игрока.
    """

    state: GameState


@dataclass(frozen=True)
class CommandSpec:
    """Описывает команду терминала.

    Attributes:
        name: Имя команды.
        description: Текст справки.
        usage: Формат ввода.
        required_level: Минимальный уровень.
        fields: Поля ответа и задержки вывода в секундах.
        handler: Функция обработки команды.
        category: Глава справочника.
        mission_stage: Этап открытия или None для общих команд.
    """

    name: str
    description: str
    usage: str
    required_level: int = 1
    fields: dict[str, float] = field(default_factory=dict)
    handler: (
        Callable[[list[str], CommandContext], Iterator[OutputLine]] | None
    ) = None
    category: str = "Разведка"
    mission_stage: int | None = None


def _mission(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Показывает условия текущей миссии.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if args:
        raise CommandError("Использование: mission")
    mission = current_mission(ctx.state)
    if mission is None:
        yield OutputLine(
            "Кампания завершена. Все учебные этапы пройдены.", 0.0
        )
        return
    yield OutputLine(
        f"КАМПАНИЯ · ЗАДАНИЕ {ctx.state.mission_stage + 1}/{len(MISSIONS)}:"
        f" {mission.title}",
        0.0,
    )
    yield OutputLine(mission.briefing, 0.1)
    target = find_target(mission.target)
    yield OutputLine(f"Учебный стенд — {target.hosts[0]} ({target.name})", 0.1)
    yield OutputLine(f"Цель: {mission.objective}", 0.1)
    yield OutputLine(
        f"Учебный материал: глава «{mission.handbook}» в хендбуке (Ctrl+B).",
        0.1,
    )


def _curl(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Выдаёт подготовленный HTTP-ответ учебного стенда.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    headers_only = args[:1] == ["-I"]
    if headers_only:
        args = args[1:]
    if len(args) != 1:
        raise CommandError("Использование: curl [-I] <url>")
    url = args[0].removeprefix("http://").removeprefix("https://")
    host, _, path = url.partition("/")
    path = "/" + path
    target = find_target(host)
    mission = current_mission(ctx.state)
    if target is None or mission is None or target.name != mission.target:
        raise CommandError("Проверь адрес учебного сайта в mission.")

    stage = ctx.state.mission_stage
    bodies = {
        "/": (f"<html><title>{target.name}</title></html>",),
        "/robots.txt": target.data.get("robots", ()),
    }
    body = bodies.get(path)
    yield OutputLine(
        f"[*] {'HEAD' if headers_only else 'GET'} {path} → {host} (симуляция)",
        0.1,
    )
    if not body:
        yield OutputLine("HTTP/1.1 404 Not Found", 0.1)
        return
    if headers_only:
        yield OutputLine("HTTP/1.1 200 OK", 0.1)
        content_type = "text/html" if path == "/" else "text/plain"
        yield OutputLine(f"Content-Type: {content_type}", 0.1)
        if stage == 0 and path == "/":
            ctx.state.http_headers_seen = True
            if ctx.state.http_body_seen:
                complete_current_mission(ctx.state)
                yield OutputLine(
                    "Урок завершён. Ты увидел и заголовки, и тело ответа."
                    " Следующая цель доступна через mission.",
                    0.1,
                )
            else:
                yield OutputLine(
                    "200 означает, что запрос успешен. Теперь получи тело"
                    " ответа на тот же адрес.",
                    0.1,
                )
        return
    for row in body:
        yield OutputLine(row, 0.1)
    if stage == 0 and path == "/":
        ctx.state.http_body_seen = True
        if not ctx.state.http_headers_seen:
            yield OutputLine(
                "Это тело ответа. Проверь статус и тип содержимого отдельным"
                " запросом с -I.",
                0.1,
            )
            return
    elif stage != 1 or path != "/robots.txt":
        return
    if stage == 0:
        yield OutputLine(
            "В заголовках был тип документа, а в теле — сам документ. В"
            " следующем задании применишь это на другом сайте.",
            0.1,
        )
    else:
        yield OutputLine(
            "Disallow — просьба к поисковому роботу. Эта строка сама по себе"
            " не закрывает доступ.",
            0.1,
        )
    complete_current_mission(ctx.state)
    yield OutputLine(
        "[+] Задание выполнено. Следующая цель доступна через mission.", 0.1
    )


def _wfuzz(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Выводит заранее сохранённые результаты игрового задания.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if len(args) < 2:
        raise CommandError("Использование: wfuzz -w <словарь> <url с FUZZ>")
    if ctx.state.mission_stage != 5:
        raise CommandError("Сначала выполни текущее задание. Введи mission.")
    mission = current_mission(ctx.state)
    target = find_target(mission.target)
    yield OutputLine(
        f"[*] Wfuzz: перебор путей на {target.name} (симуляция)", 0.2
    )
    for row in target.data.get("fuzz_paths", ()):
        yield OutputLine(row, 0.18)
    complete_current_mission(ctx.state)
    yield OutputLine(
        "[+] Словарный поиск завершён. Metasploit открыт для финального"
        " этапа.",
        0.1,
    )


def _metasploit(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Выводит результат финальной игровой симуляции.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if len(args) != 1:
        raise CommandError("Использование: metasploit <ip>")
    if ctx.state.mission_stage != 6:
        raise CommandError("Сначала выполни текущее задание. Введи mission.")
    target = find_target(args[0])
    if target is None or target.name != current_mission(ctx.state).target:
        raise CommandError(f"Учебная цель не найдена: {args[0]}")
    yield OutputLine(
        "[*] Инициализация Metasploit Framework (симуляция)...", 0.35
    )
    yield OutputLine(
        f"[*] Выбран подготовленный сценарий для {target.hosts[0]}...", 0.45
    )
    yield OutputLine(
        "[*] Выполнение в изолированной игровой лаборатории...", 0.5
    )
    ctx.state.compromised_targets.add(target.name)
    complete_current_mission(ctx.state)
    yield OutputLine("[+] Сценарий пройден. Кампания завершена.", 0.1)


def _help(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Показывает доступные команды или справку по одной команде.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if len(args) == 1:
        spec = COMMANDS.get(args[0].lower())
        if spec is None or (
            spec.mission_stage is not None
            and ctx.state.mission_stage != spec.mission_stage
            and not (spec.name == "curl" and ctx.state.mission_stage == 1)
        ):
            raise CommandError(f"Команда не открыта: {args[0]}")
        yield OutputLine(f"{spec.name} — {spec.description}", 0.0)
        yield OutputLine(f"Использование: {spec.usage}", 0.05)
        return
    if args:
        raise CommandError("Использование: help [команда]")
    yield OutputLine("Доступные команды:", 0.0)
    for spec in COMMANDS.values():
        if (
            spec.mission_stage is None
            or ctx.state.mission_stage == spec.mission_stage
            or (spec.name == "curl" and ctx.state.mission_stage == 1)
        ):
            yield OutputLine(f"  {spec.name:<12} {spec.description}", 0.03)
    yield OutputLine(
        "Введи mission, чтобы увидеть единственную текущую цель.", 0.05
    )


def _targets(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Показывает учебную цель текущей миссии.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if args:
        raise CommandError("Использование: targets")
    mission = current_mission(ctx.state)
    target_key = mission.target if mission else "kafka-server"
    target = find_target(target_key)
    yield OutputLine(
        f"Текущий учебный стенд: {target.name} ({target.hosts[0]})", 0.0
    )


def _generic(handler_name: str):
    """Создаёт обработчик ответов из данных стенда.

    Args:
        handler_name: Имя команды в реестре.

    Returns:
        Функция, которая отдаёт строки ответа.
    """

    def run(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
        """Показывает сохранённые данные для выбранного инструмента.

        Args:
            args: Аргументы из строки терминала.
            ctx: Контекст с текущим состоянием игрока.

        Yields:
            Строки результата, подсказку или маркер интерфейса.
        """
        if len(args) != 1:
            raise CommandError(
                f"Использование: {COMMANDS[handler_name].usage}"
            )
        target = find_target(args[0])
        if target is None:
            raise CommandError(f"Учебная цель не найдена: {args[0]}")
        spec = COMMANDS[handler_name]
        mission = current_mission(ctx.state)
        if target.name != mission.target:
            raise CommandError(
                f"Для текущего задания используй цель {mission.target}."
            )
        yield OutputLine(f"[*] {spec.name} -> {target.name} (симуляция)", 0.15)
        for field_name, delay in spec.fields.items():
            for row in target.data.get(field_name, ()):
                unlock_for_artifact(ctx.state, target.name, field_name, row)
                yield OutputLine(f"    {row}", delay)
        complete_current_mission(ctx.state)
        yield OutputLine(
            "[+] Этап выполнен. Введи mission для следующего задания.", 0.1
        )

    return run


def _clear(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Запрашивает очистку истории терминала.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if args:
        raise CommandError("Использование: clear")
    yield OutputLine("__CLEAR__", 0.0)


def _exit(args: list[str], ctx: CommandContext) -> Iterator[OutputLine]:
    """Запрашивает закрытие терминала.

    Args:
        args: Аргументы из строки терминала.
        ctx: Контекст с текущим состоянием игрока.

    Yields:
        Строки результата, подсказку или маркер интерфейса.
    """
    if args:
        raise CommandError("Использование: exit")
    yield OutputLine("__EXIT__", 0.0)


COMMANDS: dict[str, CommandSpec] = {
    "help": CommandSpec(
        "help", "Список открытых команд", "help [команда]", handler=_help
    ),
    "mission": CommandSpec(
        "mission",
        "Показывает текущую цель кампании",
        "mission",
        handler=_mission,
    ),
    "targets": CommandSpec(
        "targets",
        "Показывает текущий учебный стенд",
        "targets",
        handler=_targets,
    ),
    "clear": CommandSpec(
        "clear", "Очищает экран терминала", "clear", handler=_clear
    ),
    "exit": CommandSpec("exit", "Завершает игру", "exit", handler=_exit),
    "curl": CommandSpec(
        "curl",
        "Отправляет HTTP-запрос и показывает ответ сервера. GET получает"
        " содержимое страницы, -I запрашивает только заголовки.",
        "curl <url>",
        handler=_curl,
        category="Разведка",
        mission_stage=0,
    ),
    "feroxbuster": CommandSpec(
        "feroxbuster",
        "Перебирает словарь путей и проверяет, какие каталоги и файлы доступны"
        " на веб-сервере.",
        "feroxbuster <target>",
        fields={"web_paths": 0.3},
        handler=_generic("feroxbuster"),
        category="Разведка",
        mission_stage=2,
    ),
    "nmap": CommandSpec(
        "nmap",
        "Проверяет порты учебного хоста и показывает доступные сетевые службы."
        " В реальном аудите это помогает понять поверхность атаки.",
        "nmap <target>",
        fields={"ports": 0.8, "services": 1.0},
        handler=_generic("nmap"),
        category="Разведка",
        mission_stage=3,
    ),
    "whatweb": CommandSpec(
        "whatweb",
        "Собирает технологический отпечаток сайта: сервер, CMS и другие"
        " компоненты по HTTP-ответам.",
        "whatweb <target>",
        fields={"services": 0.5, "headers": 0.5},
        handler=_generic("whatweb"),
        category="Анализ",
        mission_stage=4,
    ),
    "wfuzz": CommandSpec(
        "wfuzz",
        "Подставляет слова из словаря вместо FUZZ в URL и сравнивает"
        " HTTP-ответы, чтобы находить ресурсы или параметры.",
        "wfuzz -w <словарь> <url с FUZZ>",
        handler=_wfuzz,
        category="Анализ",
        mission_stage=5,
    ),
    "metasploit": CommandSpec(
        "metasploit",
        "Metasploit — модульная платформа для проверки эксплуатации"
        " уязвимостей. Здесь запускается заранее подготовленный сценарий"
        " только на игровом стенде.",
        "metasploit <ip>",
        handler=_metasploit,
        category="Доступ",
        mission_stage=6,
    ),
}
