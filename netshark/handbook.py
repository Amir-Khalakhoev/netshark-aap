"""Текстовые вводные страницы и разделы, собранные из реестра команд."""

from dataclasses import dataclass

from netshark.terminal.commands import COMMANDS, CommandSpec


@dataclass(frozen=True)
class Section:
    """Описывает главу справочника.

    Attributes:
        title: Название главы.
        required_level: Уровень доступа.
        paragraphs: Текст главы.
        commands: Инструменты, описанные в главе.
    """

    title: str
    required_level: int
    paragraphs: tuple[str, ...] = ()
    commands: tuple[CommandSpec, ...] = ()


INTRO_SECTIONS = (
    Section(
        "Старт",
        1,
        paragraphs=(
            (
                "Ты в команде NetShark. Первая смена начинается с разведки"
                " учебного сайта."
            ),
            (
                "В главе «Разведка» найди curl. Слева описано назначение"
                " инструмента, справа — пример и разбор ответа."
            ),
            "Все стенды работают внутри игры.",
            (
                "Нажми T и введи mission. В терминале появятся условия первого"
                " задания."
            ),
            (
                "Если понадобится подсказка, нажми Ctrl+B. Книга откроется на"
                " том же развороте."
            ),
        ),
    ),
    Section(
        "Полевые заметки",
        1,
        paragraphs=(
            (
                "Команда mission показывает брифинг и цель текущего этапа, но"
                " не подставляет готовое решение. Подсказка указывает главу"
                " хендбука."
            ),
            (
                "Enter запускает команду. help показывает команды, help"
                " <command> — назначение и синтаксис выбранной команды."
            ),
            (
                "Ctrl+B открывает этот хендбук из терминала. Стрелки вверх и"
                " вниз выбирают главу, влево и вправо листают разворот. T"
                " возвращает в терминал."
            ),
            (
                "Достижения за находки повышают уровень и открывают новые"
                " инструменты и стенды. F11 переключает режим окна."
            ),
        ),
    ),
)


# Порядок глав соответствует ходу учебного расследования.
CATEGORY_ORDER = ("Разведка", "Анализ", "Доступ")

sections = list(INTRO_SECTIONS)
for category in CATEGORY_ORDER:
    commands = tuple(
        spec
        for spec in COMMANDS.values()
        if spec.category == category and spec.mission_stage is not None
    )
    if not commands:
        continue

    level = min(spec.required_level for spec in commands)
    sections.append(Section(category, level, commands=commands))

# Уровень главы определяется минимальным уровнем доступной в ней команды.
SECTIONS = tuple(sections)


def available_commands(
    section: Section, mission_stage: int
) -> tuple[CommandSpec, ...]:
    """Подбирает инструменты главы для текущего задания.

    Args:
        section: Выбранная глава.
        mission_stage: Индекс текущей миссии.

    Returns:
        Кортеж доступных инструментов.
    """
    return tuple(
        command
        for command in section.commands
        if command.mission_stage is None
        or command.mission_stage == mission_stage
        or (command.name == "curl" and mission_stage == 1)
    )
