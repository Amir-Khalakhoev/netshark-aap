import pygame
import pytest

import main


@pytest.mark.parametrize("fails", [False, True])
def test_run_reports_graphics_errors(monkeypatch, capsys, fails):
    def launch():
        if fails:
            raise pygame.error("no display")
        raise SystemExit(0)

    monkeypatch.setattr(main, "main", launch)

    assert main.run() == int(fails)
    assert ("no display" in capsys.readouterr().err) == fails
