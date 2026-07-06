"""Pantalla de Game Over: muestra la puntuación final y el récord."""

from typing import Optional

import pygame

from src.screens.base_screen import Screen
from src.utils import colors, ui


class GameOverScreen(Screen):
    """Se muestra cuando la serpiente choca contra la pared o contra sí misma.

    Dibuja un overlay semitransparente sobre el último fotograma del juego
    (dejado en pantalla por GameScreen) para conservar el contexto visual.
    """

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "game"
            if event.key == pygame.K_ESCAPE:
                return "quit"
        return None

    def draw(self, surface: pygame.Surface) -> None:
        ui.draw_overlay(surface, alpha=180)

        fonts = self.game.fonts
        score = self.game.last_score
        is_new_record = self.game.last_score_is_record

        lines = [
            fonts.big.render("¡GAME OVER!", True, colors.GAME_OVER),
            fonts.medium.render(f"Puntuación: {score}", True, colors.TEXT),
            fonts.small.render(
                "¡Nuevo récord!" if is_new_record else f"Récord: {self.game.score_manager.high_score}",
                True,
                colors.ACCENT if is_new_record else colors.TEXT_DIM,
            ),
            fonts.small.render("ENTER para reintentar · ESC para salir", True, colors.TEXT_DIM),
        ]
        ui.draw_centered_lines(surface, lines)
