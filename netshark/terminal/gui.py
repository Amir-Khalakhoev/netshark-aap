"""Интерфейс игрового терминала NetShark."""

import warnings

import pygame

from netshark.terminal.engine import TerminalEngine


class TerminalGUI:
    """Обрабатывает ввод команд и показывает ответы движка.

    Attributes:
        engine: Движок игрового терминала.
        is_open: Принимает ли терминал ввод с клавиатуры.
        input_text: Текущая строка ввода.
        history: Список введённых команд и строк ответа.
        _output: Итератор ответа или None, если вывод не идёт.
        _time_left: Время до следующей строки в секундах.
        _font_size: Размер шрифта истории в пикселях.
        _input_font: Шрифт ввода или None до первой отрисовки.
        _text_font: Шрифт истории или None до первой отрисовки.
    """

    def __init__(self, engine: TerminalEngine, font_size: int = 20):
        """Создаёт закрытый терминал с начальными подсказками.

        Args:
            engine: Движок для выполнения команд.
            font_size: Размер шрифта истории в пикселях.
        """
        self.engine = engine
        self.is_open = False
        self.input_text = ""
        self.history: list[str] = [
            "NetShark — учебная лаборатория. Введите help для списка команд.",
            "Ctrl+B — открыть справочник.",
        ]

        self._output = None
        self._time_left = 0.0

        self._font_size = font_size
        self._input_font = None
        self._text_font = None

    def open(self):
        """Открывает терминал и очищает строку ввода."""
        self.is_open = True
        self.input_text = ""

    def close(self):
        """Закрывает терминал, очищает ввод и останавливает вывод."""
        self.is_open = False
        self.input_text = ""
        self._output = None
        self._time_left = 0.0

    def handle_event(self, event: pygame.event.Event):
        """Обрабатывает нажатия клавиш в открытом терминале.

        Args:
            event: Событие из очереди Pygame.
        """
        if not self.is_open or event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_ESCAPE:
            self.close()
        elif event.key == pygame.K_RETURN:
            self._submit()
        elif event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
        elif event.unicode and event.unicode.isprintable():
            self.input_text += event.unicode

    def _submit(self):
        """Отправляет непустую команду движку и начинает вывод ответа."""
        command = self.input_text
        self.input_text = ""
        if not command.strip():
            return

        self.history.append(f"$ {command}")
        self._output = self.engine.start_command(command)
        self._time_left = 0.0
        self.update(0.0)

    def update(self, dt: float):
        """Выводит строки ответа с учётом задержек между ними.

        Args:
            dt: Время с прошлого кадра в секундах.
        """
        if self._output is None:
            return

        self._time_left -= dt
        while self._time_left <= 0:
            try:
                line = next(self._output)
            except StopIteration:
                self._output = None
                return
            except ValueError as error:
                self.history.append(f"Ошибка команды: {error}")
                self._output = None
                return

            if line.text == "__CLEAR__":
                self.history.clear()
            elif line.text == "__EXIT__":
                self.close()
                return
            else:
                self.history.append(line.text)
                # Если кадр опоздал, учитываем это в следующей паузе.
                self._time_left += line.delay

    def _wrap_line(self, text: str, max_width: int) -> list[str]:
        """Переносит текст по границам слов.

        Args:
            text: Одна запись из истории терминала.
            max_width: Доступная ширина строки в пикселях.

        Returns:
            Список строк для вывода. Пустая запись занимает одну строку.
        """
        lines = []
        current_line = ""

        for word in text.split():
            candidate = (current_line + " " + word).strip()
            width = self._text_font.size(candidate)[0]

            if current_line and width > max_width:
                lines.append(current_line)
                current_line = word
            else:
                current_line = candidate

        lines.append(current_line)
        return lines

    def _draw_history(self, canvas, margin, line_height):
        """Рисует последние строки истории над полем ввода.

        Args:
            canvas: Поверхность Pygame для рисования.
            margin: Отступ от края в пикселях.
            line_height: Высота строки в пикселях.
        """
        max_width = canvas.get_width() - 2 * margin
        # Оставляем снизу две строки для разделителя и поля ввода.
        history_height = canvas.get_height() - 2 * margin - 2 * line_height
        max_lines = max(1, history_height // line_height)

        lines = []
        for entry in self.history:
            lines.extend(self._wrap_line(entry, max_width))

        y = margin
        for line in lines[-max_lines:]:
            image = self._text_font.render(line, True, (200, 230, 200))
            canvas.blit(image, (margin, y))
            y += line_height

    def _draw_prompt(self, canvas, margin, line_height):
        """Рисует разделитель, уровень игрока и строку ввода.

        Args:
            canvas: Поверхность Pygame для рисования.
            margin: Отступ от края в пикселях.
            line_height: Высота строки в пикселях.
        """
        y = canvas.get_height() - margin - line_height
        start = (margin, y - 6)
        end = (canvas.get_width() - margin, y - 6)
        pygame.draw.line(canvas, (80, 140, 120), start, end)

        level = self.engine.state.level
        level_image = self._text_font.render(
            f"ур. {level}", True, (140, 180, 140)
        )
        canvas.blit(level_image, (margin, y + 4))

        input_x = margin + level_image.get_width() + 10
        prompt = f"$ {self.input_text}_"
        input_image = self._input_font.render(prompt, True, (230, 255, 200))
        canvas.blit(input_image, (input_x, y))

    def draw(self, canvas: pygame.Surface):
        """Рисует историю и строку ввода терминала.

        Args:
            canvas: Поверхность Pygame для текущего кадра.
        """
        if self._input_font is None:
            try:
                self._text_font = pygame.font.Font(None, self._font_size)
                self._input_font = pygame.font.Font(None, self._font_size + 4)
            except (pygame.error, OSError) as error:
                warnings.warn(f"Не удалось загрузить шрифт терминала: {error}")
                return

        margin = 40
        line_height = 24
        canvas.fill((10, 16, 18))
        self._draw_history(canvas, margin, line_height)
        self._draw_prompt(canvas, margin, line_height)
