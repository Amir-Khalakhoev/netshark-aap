import sys

import pygame

from netshark.handbook import SECTIONS, available_commands
from netshark.notifications import AchievementNotifications
from netshark.terminal.book import draw_book
from netshark.terminal.engine import TerminalEngine
from netshark.terminal.eye import draw as draw_eye
from netshark.terminal.gui import TerminalGUI
from netshark.world import GameState


def _eye_openness(elapsed: float) -> float:
    """Рассчитывает фазу моргания.

    Args:
        elapsed: Время с начала заставки в секундах.

    Returns:
        Степень открытия глаза от нуля до единицы.
    """
    cycle = elapsed % 3.2
    if cycle < 0.45:
        return cycle / 0.45
    if cycle < 2.45:
        return 1.0
    if cycle < 2.65:
        return 1.0 - (cycle - 2.45) / 0.2
    return min(1.0, (cycle - 2.65) / 0.35)


def _new_canvas(screen: pygame.Surface) -> pygame.Surface:
    """Создаёт холст с пропорциями экрана.

    Args:
        screen: Поверхность окна игры.

    Returns:
        Поверхность для отрисовки кадра.
    """
    logical_height = 640
    logical_width = round(
        logical_height * screen.get_width() / screen.get_height()
    )
    return pygame.Surface((logical_width, logical_height))


def _present(canvas: pygame.Surface, screen: pygame.Surface) -> None:
    """Масштабирует и выводит кадр.

    Args:
        canvas: Исходный холст кадра.
        screen: Поверхность окна игры.
    """
    scale = screen.get_height() / canvas.get_height()
    size = (round(canvas.get_width() * scale), screen.get_height())
    scaled = pygame.transform.smoothscale(canvas, size)
    screen.fill((0, 0, 0))
    screen.blit(scaled, ((screen.get_width() - size[0]) // 2, 0))


def main():
    """Запускает заставку и цикл обработки событий игры."""
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("NetShark")
    clock = pygame.time.Clock()
    canvas = _new_canvas(screen)

    state = GameState()
    terminal = TerminalGUI(TerminalEngine(state), font_size=20)
    terminal.open()
    notifications = AchievementNotifications()
    splash_size = None

    view = "splash"
    book_origin = "start"
    selected_section = 0
    selected_page = 0
    splash_elapsed = 0.0
    fullscreen = True
    running = True

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        if view == "splash":
            splash_elapsed += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if (
                view == "book"
                and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):
                scale = min(
                    screen.get_width() / 960, screen.get_height() / 640
                )
                x = (event.pos[0] - screen.get_width() / 2) / scale + 480
                y = (event.pos[1] - screen.get_height() / 2) / scale + 320
                if 8 <= x <= 181 and 154 <= y < 154 + 59 * len(SECTIONS):
                    selected_section = int((y - 154) // 59)
                    selected_page = 0
                    continue
                if 422 <= x <= 698 and 574 <= y <= 621:
                    view = "terminal"
                    continue
                if 475 <= y <= 525 and (210 <= x <= 270 or 842 <= x <= 900):
                    key = pygame.K_LEFT if x < 560 else pygame.K_RIGHT
                    event = pygame.event.Event(pygame.KEYDOWN, key=key, mod=0)
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_F11:
                fullscreen = not fullscreen
                if fullscreen:
                    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    screen = pygame.display.set_mode((960, 640))
                canvas = _new_canvas(screen)
                continue

            if view == "splash":
                view = "book"
                book_origin = "start"
                continue

            ctrl_book = event.mod & pygame.KMOD_CTRL and event.key in (
                pygame.K_b,
                pygame.K_i,
            )
            if ctrl_book:
                if view == "terminal":
                    view = "book"
                    book_origin = "terminal"
                else:
                    view = "terminal"
                continue

            if view == "book":
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected_section = (selected_section - 1) % len(SECTIONS)
                    selected_page = 0
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected_section = (selected_section + 1) % len(SECTIONS)
                    selected_page = 0
                elif event.key in (
                    pygame.K_LEFT,
                    pygame.K_PAGEUP,
                    pygame.K_RIGHT,
                    pygame.K_PAGEDOWN,
                ):
                    spreads = [
                        (index, page)
                        for index, section in enumerate(SECTIONS)
                        for page in range(
                            max(
                                1,
                                len(
                                    available_commands(
                                        section, state.mission_stage
                                    )
                                ),
                            )
                        )
                    ]
                    pos = spreads.index((selected_section, selected_page))
                    step = (
                        -1
                        if event.key in (pygame.K_LEFT, pygame.K_PAGEUP)
                        else 1
                    )
                    selected_section, selected_page = spreads[
                        (pos + step) % len(spreads)
                    ]
                elif event.key in (
                    pygame.K_t,
                    pygame.K_e,
                    pygame.K_RETURN,
                    pygame.K_KP_ENTER,
                ):
                    view = "terminal"
                elif event.key == pygame.K_ESCAPE:
                    if book_origin == "terminal":
                        view = "terminal"
                    else:
                        running = False
                continue

            if view == "terminal":
                terminal.handle_event(event)
                if not terminal.is_open:
                    running = False

        if view == "splash":
            if splash_size != screen.get_size():
                splash_size = screen.get_size()
                scale = min(
                    screen.get_height() / 640, screen.get_width() / 540
                )
                eye_font = pygame.font.SysFont(
                    "dejavusansmono", max(6, round(12 * scale))
                )
                logo_font = pygame.font.Font(None, round(28 * scale))
                prompt_font = pygame.font.SysFont(
                    "dejavusans", round(15 * scale)
                )
            draw_eye(screen, eye_font, _eye_openness(splash_elapsed))
            logo = logo_font.render("NetShark", True, (220, 230, 220))
            prompt = prompt_font.render(
                "Нажмите любую клавишу", True, (145, 165, 155)
            )
            screen.blit(
                logo,
                logo.get_rect(
                    center=(
                        screen.get_width() // 2,
                        screen.get_height() // 2 + round(160 * scale),
                    )
                ),
            )
            screen.blit(
                prompt,
                prompt.get_rect(
                    center=(
                        screen.get_width() // 2,
                        screen.get_height() // 2 + round(202 * scale),
                    )
                ),
            )
        elif view == "book":
            pages = available_commands(
                SECTIONS[selected_section], state.mission_stage
            )
            selected_page %= max(1, len(pages))
            draw_book(
                canvas,
                selected_section,
                selected_page,
                state.level,
                state.mission_stage,
            )
        elif view == "terminal":
            terminal.update(dt)
            if not terminal.is_open:
                running = False
            else:
                terminal.draw(canvas)

        notifications.update(state, dt)
        notifications.draw(canvas)

        if running:
            if view != "splash":
                _present(canvas, screen)
            pygame.display.flip()

    pygame.quit()
    sys.exit()


def run() -> int:
    """Запускает игру и сообщает об ошибках Pygame в консоли.

    Returns:
        Код завершения программы для операционной системы.
    """
    try:
        main()
    except pygame.error as error:
        print(f"Ошибка Pygame: {error}", file=sys.stderr)
        return 1
    except SystemExit as exit_event:
        return exit_event.code or 0
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    finally:
        pygame.quit()
