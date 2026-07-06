"""Modelo de la comida: posición y reaparición aleatoria en el tablero."""

import random

from src.models.snake import Snake
from src.utils.config import GRID_HEIGHT, GRID_WIDTH


class Food:
    """Representa la comida que la serpiente debe comer para crecer y sumar puntos."""

    def __init__(self, snake: Snake) -> None:
        self.position: tuple[int, int] | None = None
        self.respawn(snake)

    def respawn(self, snake: Snake) -> None:
        """Coloca la comida en una celda libre aleatoria (que no ocupe la serpiente)."""
        available = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if not snake.occupies((x, y))
        ]
        self.position = random.choice(available) if available else None
