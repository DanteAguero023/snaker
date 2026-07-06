"""Funciones de ayuda para dibujar elementos comunes de la interfaz (HUD, menús, overlays)."""

import pygame

from src.utils import colors
from src.utils.config import (
    BOARD_OFFSET_X,
    BOARD_OFFSET_Y,
    BOARD_SIZE,
    BORDER_SIZE,
    CELL_SIZE,
    GRID_HEIGHT,
    GRID_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)


def draw_board_frame(surface: pygame.Surface) -> None:
    """Dibuja el marco blanco (grosor de una casilla) alrededor del tablero de juego.

    Todo lo que queda fuera de este cuadrado (el panel lateral, gracias a la
    resolución horizontal) permanece en negro, ya que es el color de fondo
    con el que se rellena la pantalla antes de llamar a esta función.
    """
    frame_rect = pygame.Rect(0, 0, BOARD_SIZE, BOARD_SIZE)
    pygame.draw.rect(surface, colors.BOARD_BORDER, frame_rect, width=BORDER_SIZE)


def draw_checkered_grid(surface: pygame.Surface) -> None:
    """Dibuja el patrón de cuadrícula a rayas del tablero de juego."""
    for x in range(GRID_WIDTH):
        for y in range(GRID_HEIGHT):
            if (x + y) % 2 == 0:
                rect = pygame.Rect(
                    x * CELL_SIZE + BOARD_OFFSET_X,
                    y * CELL_SIZE + BOARD_OFFSET_Y,
                    CELL_SIZE,
                    CELL_SIZE,
                )
                pygame.draw.rect(surface, colors.GRID_CELL, rect)


def draw_centered_lines(surface: pygame.Surface, lines: list[pygame.Surface], spacing: int = 10) -> None:
    """Dibuja una lista de superficies de texto centradas horizontal y verticalmente."""
    total_height = sum(line.get_height() + spacing for line in lines)
    y = (SCREEN_HEIGHT - total_height) // 2
    for line in lines:
        rect = line.get_rect(centerx=SCREEN_WIDTH // 2, y=y)
        surface.blit(line, rect)
        y += line.get_height() + spacing


def draw_overlay(surface: pygame.Surface, alpha: int = 160) -> None:
    """Dibuja una capa semitransparente sobre toda la pantalla (pausa / game over)."""
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, alpha))
    surface.blit(overlay, (0, 0))
