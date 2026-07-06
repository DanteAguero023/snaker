"""Pantalla de menú principal: título, instrucciones y récord actual."""

from typing import Optional

import pygame

from src.screens.base_screen import Screen
from src.utils import colors, ui


class MenuScreen(Screen):
    """Primera pantalla que ve el jugador; permite iniciar la partida o salir."""

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "game"
            if event.key == pygame.K_ESCAPE:
                return "quit"
        return None

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(colors.BACKGROUND)
        ui.draw_board_frame(surface)
        ui.draw_checkered_grid(surface)

        fonts = self.game.fonts
        lines = [
            fonts.big.render("SNAKE", True, colors.ACCENT),
            fonts.medium.render("Presiona ENTER para jugar", True, colors.TEXT),
            fonts.small.render("Flechas / WASD para moverte", True, colors.TEXT_DIM),
            fonts.small.render("P para pausar · ESC para salir", True, colors.TEXT_DIM),
            fonts.small.render(
                f"Récord actual: {self.game.score_manager.high_score}", True, colors.TEXT_DIM
            ),
        ]
        ui.draw_centered_lines(surface, lines)
