"""Agente autónomo ("piloto automático") que decide los movimientos de la serpiente.

Estrategia de 3 niveles, inspirada en el algoritmo de búsqueda en grafo del
proyecto chuyangliu/snake (https://github.com/chuyangliu/snake), que documenta
una tasa de éxito del 94% (longitud media 35.86/36 en un tablero 6x6):

    1. Camino más corto y SEGURO hacia la comida (A* + verificación por
       simulación): se calcula el camino más corto con A* y, antes de
       comprometerse a seguirlo, se SIMULA comer la comida y se comprueba
       que la serpiente todavía podrá alcanzar su propia cola después. Si
       comer ahora la dejaría encerrada sin salida hacia la cola, se
       descarta ese camino aunque sea el más corto. Esta verificación es la
       mejora clave: sin ella, un agente "greedy" que siempre va directo a
       la comida termina atrapándose a sí mismo con frecuencia.

    2. Perseguir la propia cola: si comer ahora no es seguro, moverse hacia
       la cola es la estrategia estándar de supervivencia en agentes de
       Snake, ya que mantiene el máximo espacio de maniobra disponible
       (la cola siempre se libera, por lo que perseguirla nunca encierra
       más a la serpiente de lo que ya está).

    3. Maximizar espacio libre (flood-fill): si ni siquiera se puede
       alcanzar la propia cola, se elige entre los movimientos válidos el
       que deja más celdas libres alcanzables, para sobrevivir el mayor
       tiempo posible. Como desempate entre direcciones igual de seguras,
       se prefiere alejarse de la comida (dejarla "en reserva" hasta que
       exista un camino seguro), tal como describe el proyecto de referencia.

    4. Si ningún movimiento es válido, la muerte es inevitable: se devuelve None.
"""

import random
from collections import deque
from typing import Optional

from src.ai.pathfinding import astar_path, manhattan_distance
from src.models.direction import Direction
from src.models.food import Food
from src.models.snake import Snake
from src.utils.config import GRID_HEIGHT, GRID_WIDTH

Coord = tuple[int, int]

_ALL_DIRECTIONS = list(Direction)
_NEIGHBOR_DELTAS = ((0, -1), (0, 1), (-1, 0), (1, 0))


class SnakeAgent:
    """Calcula la próxima dirección de movimiento de forma completamente autónoma."""

    def __init__(self) -> None:
        # Información de depuración sobre la última decisión tomada, útil para
        # visualizar en pantalla cómo "piensa" el agente (ver modo debug en GameScreen).
        self.last_path: Optional[list[Coord]] = None
        self.last_mode: str = "none"  # "path_to_food" | "chase_tail" | "survival" | "none"
        self.last_reachable: Optional[set[Coord]] = None

    def next_direction(self, snake: Snake, food: Food) -> Optional[Direction]:
        """Devuelve la dirección elegida para el próximo movimiento, o None si no hay ninguna válida."""
        self.last_path = None
        self.last_mode = "none"
        self.last_reachable = None

        # 1. Camino más corto y seguro hacia la comida
        if food.position is not None:
            direction = self._safe_direction_towards_food(snake, food.position)
            if direction is not None:
                self.last_mode = "path_to_food"
                return direction

        # 2. Comer ahora no es seguro (o no hay comida): perseguir la propia cola
        direction = self._direction_towards_tail(snake)
        if direction is not None:
            self.last_mode = "chase_tail"
            return direction

        # 3. Ni siquiera se puede alcanzar la cola: maximizar espacio libre
        direction = self._safest_direction(snake, food.position)
        if direction is not None:
            self.last_mode = "survival"
        return direction

    # ------------------------------------------------------------------ #
    #  1. Comida con verificación de seguridad (look-ahead por simulación)
    # ------------------------------------------------------------------ #
    def _safe_direction_towards_food(self, snake: Snake, food_position: Coord) -> Optional[Direction]:
        # La cola se excluye de los obstáculos para el cálculo del camino: para
        # cuando la serpiente llegue ahí, esa celda ya estará libre.
        blocked = set(snake.body[:-1])
        path = astar_path(snake.head, food_position, blocked, GRID_WIDTH, GRID_HEIGHT)

        if not path or len(path) < 2:
            return None

        # Verificación de seguridad: simular la serpiente tras comer y comprobar
        # que aún podrá alcanzar su propia cola. Si no, comer ahora la encerraría.
        simulated_body = self._simulate_path(snake.body, path)
        if not self._can_reach_tail(simulated_body):
            return None

        self.last_path = path
        return self._direction_between(snake.head, path[1])

    def _simulate_path(self, body: list[Coord], path: list[Coord]) -> list[Coord]:
        """Simula el cuerpo resultante tras recorrer `path` completo desde la cabeza actual.

        Cada celda intermedia mueve la serpiente normalmente (la cola avanza).
        En la última celda (la comida) la serpiente crece: la cabeza avanza
        pero la cola NO se recorta.
        """
        new_body = deque(body)
        for cell in path[1:-1]:
            new_body.appendleft(cell)
            new_body.pop()
        new_body.appendleft(path[-1])  # último paso: come y crece, sin recortar la cola
        return list(new_body)

    def _can_reach_tail(self, body: list[Coord]) -> bool:
        """Comprueba si, en el estado de cuerpo dado, la cabeza puede alcanzar la cola.

        Es una comprobación conservadora de seguridad ampliamente usada en
        agentes de Snake: si la cabeza puede llegar hasta la cola evitando el
        resto del cuerpo, es una señal fuerte de que la serpiente no quedará
        completamente encerrada tras el movimiento simulado.
        """
        head, tail = body[0], body[-1]
        if head == tail:
            return True
        blocked = set(body[1:-1])  # cuerpo sin cabeza ni cola (la cola es el objetivo)
        return astar_path(head, tail, blocked, GRID_WIDTH, GRID_HEIGHT) is not None

    def _direction_between(self, current: Coord, nxt: Coord) -> Optional[Direction]:
        dx, dy = nxt[0] - current[0], nxt[1] - current[1]
        for d in _ALL_DIRECTIONS:
            if d.dx == dx and d.dy == dy:
                return d
        return None

    # ------------------------------------------------------------------ #
    #  2. Perseguir la propia cola (cuando comer ahora no es seguro)
    # ------------------------------------------------------------------ #
    def _direction_towards_tail(self, snake: Snake) -> Optional[Direction]:
        head, tail = snake.head, snake.body[-1]
        if head == tail:
            return None

        blocked = set(snake.body[1:-1])  # cuerpo sin cabeza ni cola
        path = astar_path(head, tail, blocked, GRID_WIDTH, GRID_HEIGHT)
        if not path or len(path) < 2:
            return None

        self.last_path = path
        return self._direction_between(head, path[1])

    # ------------------------------------------------------------------ #
    #  3. Movimiento "más seguro" cuando ni la comida ni la cola son alcanzables
    # ------------------------------------------------------------------ #
    def _valid_directions(self, snake: Snake) -> list[Direction]:
        """Direcciones que no chocan de inmediato contra pared, cuerpo o la dirección opuesta."""
        blocked = set(snake.body[:-1])  # la cola se libera en el siguiente movimiento
        valid = []
        for d in _ALL_DIRECTIONS:
            if d == snake.direction.opposite:
                continue
            hx, hy = snake.head
            nxt = (hx + d.dx, hy + d.dy)
            nx, ny = nxt
            if not (0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT):
                continue
            if nxt in blocked:
                continue
            valid.append(d)
        return valid

    def _reachable_cells(self, start: Coord, blocked: set[Coord]) -> set[Coord]:
        """Devuelve el conjunto de celdas alcanzables desde `start` mediante flood-fill (BFS)."""
        seen = {start}
        queue = deque([start])
        while queue:
            cx, cy = queue.popleft()
            for dx, dy in _NEIGHBOR_DELTAS:
                nxt = (cx + dx, cy + dy)
                nx, ny = nxt
                if not (0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT):
                    continue
                if nxt in blocked or nxt in seen:
                    continue
                seen.add(nxt)
                queue.append(nxt)
        return seen

    def _safest_direction(self, snake: Snake, food_position: Optional[Coord]) -> Optional[Direction]:
        """De entre los movimientos válidos, elige el que maximiza el espacio libre accesible.

        Como desempate entre direcciones igual de seguras, prefiere la que se
        aleja más de la comida: así "la reserva" para cuando exista un camino
        seguro, en vez de arriesgarse a acercarse sin necesidad.
        """
        candidates = self._valid_directions(snake)
        if not candidates:
            return None

        blocked = set(snake.body[:-1])
        hx, hy = snake.head

        reachable_by_dir = {
            d: self._reachable_cells((hx + d.dx, hy + d.dy), blocked) for d in candidates
        }
        best_area = max(len(cells) for cells in reachable_by_dir.values())
        best_candidates = [d for d, cells in reachable_by_dir.items() if len(cells) == best_area]

        if len(best_candidates) > 1 and food_position is not None:
            best_candidates.sort(
                key=lambda d: manhattan_distance((hx + d.dx, hy + d.dy), food_position),
                reverse=True,
            )
            chosen = best_candidates[0]
        else:
            chosen = random.choice(best_candidates)

        self.last_reachable = reachable_by_dir[chosen]
        return chosen

