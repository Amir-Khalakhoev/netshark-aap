"""Полевой справочник. Закладки и разворот в координатах 960 × 640."""

from functools import lru_cache
from random import Random

import pygame as pg

from netshark.handbook import SECTIONS, available_commands

INK = (44, 32, 29)
RUST = (144, 56, 36)
FADE = (111, 81, 57)
PAPER = (255, 246, 220)
LIGHT = (250, 229, 187)


@lru_cache(None)
def font(size, bold=False):
    """Возвращает шрифт из кэша.

    Args:
        size: Размер шрифта.
        bold: Использовать полужирное начертание.

    Returns:
        Объект шрифта Pygame.
    """
    return pg.font.SysFont("dejavusansmono", size, bold)


def label(s, value, x, y, size=15, color=INK, bold=False, center=False):
    """Рисует строку текста.

    Args:
        s: Поверхность назначения.
        value: Текст строки.
        x: Горизонтальная координата.
        y: Вертикальная координата.
        size: Размер шрифта.
        color: Цвет текста RGB.
        bold: Использовать полужирное начертание.
        center: Считать x координатой центра строки.
    """
    img = font(size, bold).render(value, size < 18, color)
    s.blit(img, (x - (img.get_width() // 2 if center else 0), y))


def block(s, value, x, y, color=INK, size=16):
    """Рисует текст с переносами.

    Args:
        s: Поверхность назначения.
        value: Текст блока.
        x: Левая координата.
        y: Верхняя координата.
        color: Цвет текста RGB.
        size: Размер шрифта.

    Returns:
        Координата следующей строки после блока.
    """
    f = font(size)
    line = ""
    for word in value.split():
        trial = (line + " " + word).strip()
        if f.size(trial)[0] > 306:
            if line:
                label(s, line, x, y, size, color)
                y += 22
            while f.size(word)[0] > 306:
                n = 306 // f.size("M")[0]
                label(s, word[:n], x, y, size, color)
                y += 22
                word = word[n:]
            line = word
        else:
            line = trial
    label(s, line, x, y, size, color)
    return y + 22


def panel(s, rect, colors):
    """Рисует рамку из вложенных слоёв.

    Args:
        s: Поверхность назначения.
        rect: Прямоугольник внешнего слоя.
        colors: Цвета слоёв от внешнего к внутреннему.
    """
    r = pg.Rect(rect)
    for i, color in enumerate(colors):
        cut = max(2, 10 - 2 * i)
        x, y, w, h = r
        pg.draw.rect(s, color, (x + cut, y, w - 2 * cut, h))
        pg.draw.rect(s, color, (x, y + cut, w, h - 2 * cut))
        pg.draw.rect(s, color, r.inflate(-cut, -cut))
        r.inflate_ip(-6, -6)


@lru_cache(None)
def background():
    """Создаёт и кэширует фон разворота.

    Returns:
        Поверхность с основой книги.
    """
    s = pg.Surface((960, 640))
    rng = Random(31)
    for y in range(0, 640, 8):
        for x in range(0, 960, 8):
            v = rng.randrange(4) + min(y, 640 - y) // 28
            pg.draw.rect(s, (15 + v, 23 + v, 27 + v), (x, y, 8, 8))
    panel(s, (177, 42, 768, 526), [(9, 13, 16)])
    panel(
        s,
        (176, 30, 768, 526),
        [
            (35, 16, 14),
            (83, 34, 22),
            (167, 73, 43),
            (126, 49, 29),
            (99, 41, 26),
            (70, 32, 21),
        ],
    )
    for side in (-1, 1):
        x = 560 + side * 363

        def strip(a, y, w, h, color):
            """Рисует полосу на текущей половине книги.

            Args:
                a: Отступ от внешнего края страницы.
                y: Верхняя координата.
                w: Ширина полосы.
                h: Высота полосы.
                color: Цвет RGB.
            """
            pg.draw.rect(
                s, color, (x - side * a - (w if side == 1 else 0), y, w, h)
            )

        for i, c in enumerate(
            ((156, 105, 66), (245, 216, 157), (191, 150, 99), (250, 229, 182))
        ):
            strip(i * 2 - 5, 57 - i * 2, 363, 480, c)
        for i in range(0, 360, 3):
            depth = max(0, 22 - i, (i - 326) * 2)
            offset = max(0, 12 - i) // 3 * 3 + max(0, i - 334) // 7 * 2
            strip(
                i,
                48 + offset,
                3,
                482 - offset,
                (255 - depth // 2, 246 - depth, 220 - depth),
            )
        for i in range(210):
            strip(
                rng.randrange(355),
                rng.randrange(62, 526),
                rng.choice((2, 4, 6)),
                2,
                (248, 233, 200),
            )
        for i in range(9):
            strip(i * 3, 530 - (9 - i) * 3, 3, (9 - i) * 3, (207, 166, 110))
            if i < 7:
                strip(
                    i * 3, 530 - (9 - i) * 3, 3, (7 - i) * 3, (244, 216, 161)
                )
        for y in range(78, 516, 34):
            strip(346, y, 5, 7, (120, 70, 44))
            strip(347, y, 16, 5, (133, 36, 24))
            strip(348, y, 13, 2, (228, 83, 43))
    pg.draw.rect(s, (93, 46, 27), (558, 53, 4, 479))
    for y in range(78, 516, 34):
        pg.draw.rect(s, (186, 50, 27), (556, y, 8, 5))
    # Тканевая закладка.
    pg.draw.polygon(
        s,
        (150, 42, 30),
        [(841, 32), (867, 32), (867, 90), (854, 80), (841, 90)],
    )
    pg.draw.line(s, (211, 85, 51), (845, 33), (845, 82), 2)
    return s


def draw_book(surface, selected, selected_page, level, mission_stage=0):
    """Рисует текущий разворот и навигацию.

    Args:
        surface: Поверхность кадра.
        selected: Индекс выбранной главы.
        selected_page: Индекс страницы в главе.
        level: Текущий уровень игрока.
        mission_stage: Индекс текущей миссии.
    """
    s = background().copy()
    selected = max(0, min(selected, len(SECTIONS) - 1))
    section = SECTIONS[selected]
    label(s, "NETSHARK", 26, 78, 22, LIGHT, True)
    label(s, "СОДЕРЖАНИЕ", 26, 119, 14, (171, 194, 185), True)
    for i, item in enumerate(SECTIONS):
        active = i == selected
        y = 154 + i * 59
        x = 8 if active else 18
        panel(
            s,
            (x, y, 181 - x, 51),
            [
                (36, 22, 18),
                (176, 84, 47) if active else (99, 63, 45),
                (139, 49, 32) if active else (64, 47, 39),
            ],
        )
        label(
            s,
            item.title,
            x + 12,
            y + 16,
            14,
            LIGHT if active else (221, 201, 170),
            active,
        )
        if active:
            pg.draw.rect(s, (247, 183, 92), (x + 3, y + 10, 4, 31))
    label(s, f"Уровень {level}", 27, 481, 15, LIGHT)
    commands = available_commands(section, mission_stage)
    cmd = commands[selected_page % len(commands)] if commands else None
    number = 1 + 2 * sum(
        max(1, len(available_commands(a, mission_stage)))
        for a in SECTIONS[:selected]
    )
    if commands:
        number += 2 * (selected_page % len(commands))
    for x, num in ((222, number), (592, number + 1)):
        label(s, f"Стр. {num}", x, 77, 14, FADE)
        pg.draw.rect(s, (210, 174, 121), (x, 145, 302, 2))
    label(s, cmd.name if cmd else section.title, 222, 106, 23, INK, True)
    label(
        s,
        (
            "Как применять"
            if cmd
            else ("Первые шаги" if selected == 0 else "На практике")
        ),
        592,
        106,
        22,
        INK,
        True,
    )
    if cmd:
        label(s, "Назначение", 222, 170, 16, RUST, True)
        y = block(s, cmd.description, 222, 205)
        block(
            s,
            "В игре вывод подготовлен заранее. Внешних запросов нет.",
            222,
            y + 20,
            FADE,
            15,
        )
        label(s, "Формат", 592, 170, 16, RUST, True)
        y = block(s, cmd.usage, 592, 201, size=15)
        example = {
            "curl": "Пример: curl -I http://kafka.local/",
            "feroxbuster": "Пример: feroxbuster wordpress-blog",
            "nmap": "Пример: nmap kafka-server",
            "whatweb": "Пример: whatweb wordpress-blog",
            "wfuzz": (
                "Пример: wfuzz -w common.txt http://blog.example.com/FUZZ"
            ),
            "metasploit": "Пример: metasploit 10.0.0.12",
        }.get(cmd.name, "")

        if example:
            y = block(s, example, 592, y + 12, RUST, 15)
        label(s, "Как читать результат", 592, y + 23, 16, RUST, True)
        detail = {
            "curl": (
                "Без -I curl выводит тело ответа. С -I видны статус и"
                " заголовки. Код 200 означает успех. Путь / ведёт на главную"
                " страницу. robots.txt обычно лежит в корне сайта."
            ),
            "feroxbuster": (
                "Найденные URL и коды ответа, например 200, 301 или 403."
            ),
            "nmap": "Открытые порты и названия служб.",
            "whatweb": "Веб-сервер, CMS и технологии сайта.",
            "wfuzz": "Совпавшие пути и различия в кодах ответа.",
            "metasploit": (
                "В этой игре отображается результат заранее заданного"
                " сценария, а не реальная атака."
            ),
        }.get(cmd.name, "Сопоставь результаты с целью текущего задания.")

        block(s, detail, 592, y + 53)
    elif section.commands:
        block(s, "Глава пока закрыта.", 222, 177)
        block(
            s,
            "Продолжай кампанию. Здесь появятся заметки по новому"
            " инструменту.",
            592,
            177,
        )
    else:
        split = (len(section.paragraphs) + 1) // 2
        for x, paragraphs in (
            (222, section.paragraphs[:split]),
            (592, section.paragraphs[split:]),
        ):
            y = 170
            for para in paragraphs:
                y = block(s, para, x, y) + 17
    for x, d in ((246, -1), (874, 1)):
        for i in range(4):
            pg.draw.rect(s, RUST, (x - d * i * 4, 498 - i * 3, 5, 6 + i * 6))
        pg.draw.rect(s, RUST, (x - 28 if d == 1 else x, 499, 29, 4))
    label(s, "↑ ↓  Главы", 28, 588, 15, LIGHT)
    label(s, "← →  Листать", 226, 588, 15, LIGHT)
    panel(s, (422, 574, 276, 47), [(7, 12, 15), (151, 166, 164), (66, 79, 81)])
    label(s, "T   В терминал", 560, 586, 17, (255, 247, 221), True, True)
    label(s, "Ctrl+B  Книга", 766, 588, 15, LIGHT)
    surface.fill((17, 25, 29))
    k = min(surface.get_width() / 960, surface.get_height() / 640)
    if k != 1:
        s = pg.transform.scale(s, (round(960 * k), round(640 * k)))
    surface.blit(s, s.get_rect(center=surface.get_rect().center))
