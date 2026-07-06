"""Modelo de la serpiente: cuerpo, movimiento, crecimiento y colisiones.

Esta clase contiene únicamente lógica (coordenadas de cuadrícula) y no depende
de Pygame para dibujar; el renderizado se realiza desde las pantallas (screens).
"""

from src.models.direction import Direction
from src.utils.config import GRID_HEIGHT, GRID_WIDTH


class Snake:
    """Representa a la serpiente y todas sus reglas de movimiento."""

    INITIAL_LENGTH = 3

    def __init__(self) -> None:
        self.body: list[tuple[int, int]] = []
        self.direction: Direction = Direction.RIGHT
        self._pending_direction: Direction = Direction.RIGHT
        self._grow_pending: int = 0
        self.reset()

    def reset(self) -> None:
        """Reinicia la serpiente a su estado y posición inicial, centrada en el tablero."""
        cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
        self.body = [(cx - i, cy) for i in range(self.INITIAL_LENGTH)]
        self.direction = Direction.RIGHT
        self._pending_direction = Direction.RIGHT
        self._grow_pending = 0

    def set_direction(self, new_direction: Direction) -> None:
        """Cambia la dirección de movimiento, ignorando giros de 180° (chocarían consigo misma)."""
        if new_direction.opposite != self.direction:
            self._pending_direction = new_direction

    def move(self) -> None:
        """Avanza la serpiente una celda en la dirección pendiente."""
        self.direction = self._pending_direction
        head_x, head_y = self.head
        new_head = (head_x + self.direction.dx, head_y + self.direction.dy)
        self.body.insert(0, new_head)
        if self._grow_pending > 0:
            self._grow_pending -= 1
        else:
            self.body.pop()

    def grow(self, amount: int = 1) -> None:
        """Marca a la serpiente para crecer en los próximos `amount` movimientos."""
        self._grow_pending += amount

    @property
    def head(self) -> tuple[int, int]:
        return self.body[0]

    @property
    def length(self) -> int:
        return len(self.body)

    def collides_with_wall(self) -> bool:
        x, y = self.head
        return x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT

    def collides_with_self(self) -> bool:
        return self.head in self.body[1:]

    def is_dead(self) -> bool:
        """Devuelve True si la serpiente chocó contra la pared o contra sí misma."""
        return self.collides_with_wall() or self.collides_with_self()

    def occupies(self, position: tuple[int, int]) -> bool:
        return position in self.body
