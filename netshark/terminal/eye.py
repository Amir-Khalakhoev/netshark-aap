"""Короткая ASCII-анимация глаза при запуске терминала."""

import math

import pygame


def draw(
    surface: pygame.Surface, font: pygame.font.Font, openness: float
) -> None:
    """Рисует кадр заставки.

    Args:
        surface: Поверхность кадра.
        font: Моноширинный шрифт заставки.
        openness: Текущая степень открытия глаза.
    """
    surface.fill((10, 16, 18))
    rows = []

    for y in range(-8, 9):
        row = []
        for x in range(-28, 29):
            curve = 1 - (x / 28) ** 2
            upper = (2 - 8 * openness) * curve
            lower = (2 + 4 * openness) * curve
            radius = math.sqrt((x / 2.1) ** 2 + y**2)
            char, color = " ", (190, 205, 198)

            if y == round(upper):
                char = "#" if openness > 0.05 else "-"
            elif y == round(lower):
                char = "#"
            elif upper < y < lower:
                if radius < 2.6:
                    char = " " if radius < 1.5 else "@"
                    color = (222, 92, 82)
                elif radius < 5.4:
                    char = "O"

            row.append((char, color))
        rows.append(row)

    char_width = font.size("M")[0]
    line_height = font.get_linesize()
    start_x = (surface.get_width() - char_width * 57) // 2
    start_y = (surface.get_height() - line_height * len(rows)) // 2

    for row_index, row in enumerate(rows):
        segments = []
        for char, color in row:
            if segments and segments[-1][0] == color:
                segments[-1][1] += char
            else:
                segments.append([color, char])
        x = start_x
        for color, value in segments:
            if value.strip():
                surface.blit(
                    font.render(value, True, color),
                    (x, start_y + row_index * line_height),
                )
            x += char_width * len(value)
