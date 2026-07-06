"""Clase principal que orquesta el bucle del juego y la gestión de pantallas."""

import sys
from typing import Optional

import pygame

from src.screens import GameOverScreen, GameScreen, MenuScreen, Screen
from src.utils.config import FPS, GAME_TITLE, SCREEN_HEIGHT, SCREEN_WIDTH
from src.utils.fonts import Fonts
from src.utils.score_manager import ScoreManager


class Game:
    """Punto central del juego: crea la ventana, el bucle principal y cambia entre pantallas."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        # Recursos compartidos entre pantallas
        self.fonts = Fonts()
        self.score_manager = ScoreManager()

        # Datos compartidos con la pantalla de Game Over
        self.last_score: int = 0
        self.last_score_is_record: bool = False

        # Registro de pantallas disponibles
        self.screens: dict[str, Screen] = {
            "menu": MenuScreen(self),
            "game": GameScreen(self),
            "game_over": GameOverScreen(self),
        }
        self.current_screen_name = "menu"
        self.current_screen: Screen = self.screens[self.current_screen_name]

    def change_screen(self, name: str, **kwargs) -> None:
        """Cambia la pantalla activa y notifica a la nueva pantalla que fue activada."""
        self.current_screen_name = name
        self.current_screen = self.screens[name]
        self.current_screen.on_enter(**kwargs)

    def run(self) -> None:
        """Bucle principal del juego."""
        running = True
        while running:
            next_screen: Optional[str] = None

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue

                result = self.current_screen.handle_event(event)
                if result == "quit":
                    running = False
                elif result is not None:
                    next_screen = result

            if next_screen is not None:
                self.change_screen(next_screen)

            self.current_screen.draw(self.surface)
            pygame.display.flip()
            self.clock.tick(FPS)

        self.score_manager.save()
        pygame.quit()
        sys.exit()
