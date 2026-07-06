"""Algoritmo de búsqueda A* sobre una cuadrícula (usado por el agente autónomo).

Misma idea que `astar_agent.py` del proyecto de referencia nlxntz/snake_ia:
búsqueda informada con heurística de distancia Manhattan para encontrar el
camino más corto entre dos celdas, evitando obstáculos (el cuerpo de la serpiente).
"""

from heapq import heappop, heappush
from typing import Optional

Coord = tuple[int, int]

_NEIGHBOR_DELTAS = ((0, -1), (0, 1), (-1, 0), (1, 0))


def manhattan_distance(a: Coord, b: Coord) -> int:
    """Distancia Manhattan entre dos coordenadas: |x1-x2| + |y1-y2|.

    Es la heurística admisible estándar para búsquedas en cuadrícula sin
    movimientos diagonales, ya que nunca sobreestima el costo real.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar_path(
    start: Coord,
    goal: Coord,
    blocked: set[Coord],
    grid_width: int,
    grid_height: int,
) -> Optional[list[Coord]]:
    """Busca el camino más corto de `start` a `goal` evitando las celdas en `blocked`.

    Args:
        start: Celda de partida (normalmente la cabeza de la serpiente).
        goal: Celda objetivo (normalmente la comida).
        blocked: Conjunto de celdas ocupadas que no se pueden atravesar.
        grid_width, grid_height: Dimensiones del tablero.

    Returns:
        Lista de coordenadas del camino (incluyendo `start` y `goal`), o
        None si no existe ningún camino posible.
    """
    if start == goal:
        return [start]

    open_set: list[tuple[int, int, Coord]] = []
    heappush(open_set, (manhattan_distance(start, goal), 0, start))

    came_from: dict[Coord, Coord] = {}
    g_score: dict[Coord, int] = {start: 0}
    visited: set[Coord] = set()

    while open_set:
        _, g, current = heappop(open_set)

        if current in visited:
            continue
        visited.add(current)

        if current == goal:
            return _reconstruct_path(came_from, current, start)

        cx, cy = current
        for dx, dy in _NEIGHBOR_DELTAS:
            neighbor = (cx + dx, cy + dy)
            nx, ny = neighbor

            if not (0 <= nx < grid_width and 0 <= ny < grid_height):
                continue
            if neighbor in blocked:
                continue

            tentative_g = g + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                heappush(
                    open_set,
                    (tentative_g + manhattan_distance(neighbor, goal), tentative_g, neighbor),
                )

    return None


def _reconstruct_path(came_from: dict[Coord, Coord], current: Coord, start: Coord) -> list[Coord]:
    """Reconstruye el camino recorriendo `came_from` desde el objetivo hasta el inicio."""
    path = [current]
    while current != start:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path
