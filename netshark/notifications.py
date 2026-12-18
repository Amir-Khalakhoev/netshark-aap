"""Всплывающие уведомления о достижениях и выполненных заданиях."""

import warnings

import pygame

from netshark.world import GameState


class AchievementNotifications:
    """Показывает уведомления по очереди.

    Attributes:
        DISPLAY_TIME: Время показа одного уведомления в секундах.
        _active: Пара из заголовка и описания или None, если панель скрыта.
        _time_left: Оставшееся время показа в секундах.
        _title_font: Шрифт заголовка или None до загрузки.
        _body_font: Шрифт описания или None до загрузки.
    """

    DISPLAY_TIME = 4.0

    def __init__(self) -> None:
        """Создаёт панель без активного уведомления."""
        self._active = None
        self._time_left = 0.0
        self._title_font = None
        self._body_font = None

    def update(self, state: GameState, dt: float) -> None:
        """Обновляет таймер и выбирает следующее уведомление.

        Args:
            state: Состояние игры с очередью уведомлений.
            dt: Время с прошлого кадра в секундах.
        """
        self._time_left -= dt
        if self._time_left > 0:
            return

        if state.notifications:
            self._active = state.notifications.pop(0)
            self._time_left = self.DISPLAY_TIME
        else:
            self._active = None
            self._time_left = 0.0

    def draw(self, canvas: pygame.Surface) -> None:
        """Рисует активное уведомление в правом верхнем углу.

        Args:
            canvas: Поверхность Pygame для текущего кадра.
        """
        if self._active is None:
            return

        padding = 16
        gap = 8
        panel_width = 420 + 2 * padding
        available_width = canvas.get_width() - 2 * padding
        width = min(panel_width, available_width)
        text_width = width - 2 * padding
        if text_width <= 0:
            return

        if self._body_font is None:
            try:
                self._title_font = pygame.font.Font(None, 24)
                self._body_font = pygame.font.SysFont("dejavusans", 16)
            except (pygame.error, OSError) as error:
                warnings.warn(f"Ошибка шрифта уведомления: {error}")
                return

        title, description = self._active
        heading = f"ДОСТИЖЕНИЕ: {title}"
        title_image = self._title_font.render(
            heading, True, (244, 215, 143), wraplength=text_width
        )
        body_image = self._body_font.render(
            description, True, (221, 229, 218), wraplength=text_width
        )

        height = (
            2 * padding + title_image.get_height() + gap
            + body_image.get_height()
        )
        x = canvas.get_width() - width - padding
        panel = pygame.Rect(x, padding, width, height)
        pygame.draw.rect(canvas, (29, 42, 43), panel)
        pygame.draw.rect(canvas, (179, 147, 84), panel, 2)

        text_x = panel.x + padding
        title_y = panel.y + padding
        body_y = title_y + title_image.get_height() + gap
        canvas.blit(title_image, (text_x, title_y))
        canvas.blit(body_image, (text_x, body_y))
