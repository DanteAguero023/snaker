"""Carga centralizada de las fuentes tipográficas usadas en el juego."""

import pygame


class Fonts:
    """Agrupa las distintas fuentes utilizadas por las pantallas del juego."""

    def __init__(self) -> None:
        self.big = pygame.font.SysFont("Consolas", 44, bold=True)
        self.medium = pygame.font.SysFont("Consolas", 26, bold=True)
        self.small = pygame.font.SysFont("Consolas", 18)
