"""Constantes de configuración globales del juego.

Centralizar aquí todos los valores facilita ajustar el tamaño del tablero,
la dificultad o las rutas de archivos sin tener que tocar la lógica del juego.
"""

from pathlib import Path

import pygame

# --------------------------------------------------------------------------- #
#  Tablero de juego
# --------------------------------------------------------------------------- #
CELL_SIZE = 40
GRID_WIDTH = 12
GRID_HEIGHT = 12

PLAY_WIDTH = CELL_SIZE * GRID_WIDTH
PLAY_HEIGHT = CELL_SIZE * GRID_HEIGHT

# --------------------------------------------------------------------------- #
#  Marco del tablero
# --------------------------------------------------------------------------- #
# El tablero se dibuja como un cuadrado con un borde blanco cuyo grosor es
# igual al tamaño de una casilla. Todo lo que quede fuera de ese cuadrado
# (el panel lateral, debido a la resolución horizontal) se deja en negro.
BORDER_SIZE = CELL_SIZE
BOARD_OFFSET_X = BORDER_SIZE
BOARD_OFFSET_Y = BORDER_SIZE
BOARD_SIZE = PLAY_WIDTH + BORDER_SIZE * 2  # el tablero es cuadrado: ancho == alto

# --------------------------------------------------------------------------- #
#  Ventana (resolución horizontal / apaisada)
# --------------------------------------------------------------------------- #
SIDE_PANEL_WIDTH = 260  # panel negro a la derecha del tablero, para el HUD

SCREEN_WIDTH = BOARD_SIZE + SIDE_PANEL_WIDTH
SCREEN_HEIGHT = BOARD_SIZE

FPS = 60
GAME_TITLE = "Snake · Python + Pygame"

# --------------------------------------------------------------------------- #
#  Dificultad / velocidad
# --------------------------------------------------------------------------- #
INITIAL_SPEED_MS = 150   # Milisegundos entre movimientos al iniciar
MIN_SPEED_MS = 70        # Velocidad máxima (intervalo mínimo entre movimientos)
SPEED_STEP = 4           # Cuánto se reduce el intervalo por cada punto anotado

# --------------------------------------------------------------------------- #
#  Persistencia
# --------------------------------------------------------------------------- #
HIGHSCORE_FILE = Path(__file__).resolve().parent.parent.parent / "highscore.json"

# --------------------------------------------------------------------------- #
#  Eventos personalizados de Pygame
# --------------------------------------------------------------------------- #
MOVE_EVENT = pygame.USEREVENT + 1
