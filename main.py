"""Точка входа NetShark."""

import pygame


def main() -> None:
    """Открывает игровое окно до его закрытия или нажатия Escape."""
    pygame.init()
    try:
        screen = pygame.display.set_mode((960, 640), pygame.RESIZABLE)
        pygame.display.set_caption("NetShark")
        clock = pygame.time.Clock()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            screen.fill((17, 25, 29))
            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
