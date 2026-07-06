"""Pantalla principal de juego: lógica de la partida, pausa y renderizado del tablero."""

from typing import Optional

import pygame

from src.ai.snake_agent import SnakeAgent
from src.models import Direction, Food, Snake
from src.screens.base_screen import Screen
from src.utils import colors, ui
from src.utils.config import (
    BOARD_OFFSET_X,
    BOARD_OFFSET_Y,
    BOARD_SIZE,
    CELL_SIZE,
    INITIAL_SPEED_MS,
    MIN_SPEED_MS,
    MOVE_EVENT,
    SPEED_STEP,
)

_KEY_TO_DIRECTION = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}


class GameScreen(Screen):
    """Contiene la partida en curso, incluyendo el estado de pausa."""

    def __init__(self, game) -> None:
        super().__init__(game)
        self.snake = Snake()
        self.food = Food(self.snake)
        self.score = 0
        self.speed_ms = INITIAL_SPEED_MS
        self.paused = False
        self._frame = 0
        self.agent = SnakeAgent()
        self.ai_mode = False
        self.debug_mode = False

    # --------------------------------------------------------------------- #
    #  Ciclo de vida de la pantalla
    # --------------------------------------------------------------------- #
    def on_enter(self, **kwargs) -> None:
        """Se llama al entrar a esta pantalla: siempre inicia una partida nueva."""
        self.snake.reset()
        self.food.respawn(self.snake)
        self.score = 0
        self.speed_ms = INITIAL_SPEED_MS
        self.paused = False
        self._frame = 0
        self.ai_mode = False
        self.debug_mode = False
        pygame.time.set_timer(MOVE_EVENT, self.speed_ms)

    # --------------------------------------------------------------------- #
    #  Eventos y lógica
    # --------------------------------------------------------------------- #
    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.time.set_timer(MOVE_EVENT, 0)
                return "menu"

            if event.key == pygame.K_p:
                self.paused = not self.paused

            elif event.key == pygame.K_t and (event.mod & pygame.KMOD_SHIFT):
                self.ai_mode = not self.ai_mode
                if not self.ai_mode:
                    # El modo debug solo tiene sentido mientras la IA controla la serpiente
                    self.debug_mode = False

            elif self.ai_mode and event.key == pygame.K_d:
                self.debug_mode = not self.debug_mode

            elif not self.paused and not self.ai_mode and event.key in _KEY_TO_DIRECTION:
                self.snake.set_direction(_KEY_TO_DIRECTION[event.key])

        elif event.type == MOVE_EVENT and not self.paused:
            return self._step()

        return None

    def _step(self) -> Optional[str]:
        """Avanza un turno de la partida. Devuelve "game_over" si la serpiente murió."""
        if self.ai_mode:
            direction = self.agent.next_direction(self.snake, self.food)
            if direction is not None:
                self.snake.set_direction(direction)

        self.snake.move()

        if self.snake.is_dead():
            pygame.time.set_timer(MOVE_EVENT, 0)
            is_new_record = self.game.score_manager.update_if_higher(self.score)
            self.game.last_score = self.score
            self.game.last_score_is_record = is_new_record
            return "game_over"

        if self.snake.head == self.food.position:
            self.snake.grow(1)
            self.score += 1
            self.food.respawn(self.snake)
            self._update_speed()

        return None

    def _update_speed(self) -> None:
        self.speed_ms = max(MIN_SPEED_MS, INITIAL_SPEED_MS - self.score * SPEED_STEP)
        pygame.time.set_timer(MOVE_EVENT, self.speed_ms)

    def _speed_level(self) -> int:
        span = INITIAL_SPEED_MS - MIN_SPEED_MS
        ratio = (INITIAL_SPEED_MS - self.speed_ms) / span if span else 0
        return 1 + int(ratio * 9)

    # --------------------------------------------------------------------- #
    #  Renderizado
    # --------------------------------------------------------------------- #
    def draw(self, surface: pygame.Surface) -> None:
        self._frame += 1
        surface.fill(colors.BACKGROUND)
        ui.draw_board_frame(surface)
        ui.draw_checkered_grid(surface)
        self._draw_food(surface)
        if self.ai_mode and self.debug_mode:
            self._draw_debug_path(surface)
        self._draw_snake(surface)
        self._draw_side_panel(surface)

        if self.paused:
            self._draw_pause_overlay(surface)

    def _cell_center(self, x: int, y: int) -> tuple[int, int]:
        """Convierte una coordenada de cuadrícula al punto central en píxeles."""
        return (
            x * CELL_SIZE + CELL_SIZE // 2 + BOARD_OFFSET_X,
            y * CELL_SIZE + CELL_SIZE // 2 + BOARD_OFFSET_Y,
        )

    @staticmethod
    def _lerp_color(c1, c2, t: float = 0.5) -> tuple[int, int, int]:
        """Interpola linealmente entre dos colores RGB (t=0 -> c1, t=1 -> c2)."""
        return tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))

    def _draw_snake(self, surface: pygame.Surface) -> None:
        """Dibuja la serpiente como una figura continua (tipo "tubo"/cápsula).

        En vez de un cuadrado independiente por celda, se dibuja una línea
        gruesa entre los centros de cada par de celdas consecutivas más un
        círculo sobre cada celda. Como los giros del cuerpo son siempre de
        90°, un círculo en cada vértice basta para redondear perfectamente
        cada unión, dando la apariencia de un único polígono continuo en
        lugar de una fila de cuadrados pegados.
        """
        body = self.snake.body
        n = len(body)
        points = [self._cell_center(x, y) for x, y in body]

        base_radius = (CELL_SIZE - 6) // 2
        outline_width = 2
        tail_taper = min(3, max(0, n - 2))  # nº de segmentos finales que se afinan hacia la cola

        def radius_at(i: int) -> int:
            if tail_taper > 0 and i >= n - tail_taper:
                step = i - (n - tail_taper)
                t = (step + 1) / tail_taper
                ratio = 1 - t * 0.5  # llega hasta la mitad del radio base en la punta de la cola
                return max(4, int(base_radius * ratio))
            return base_radius

        def color_at(i: int) -> tuple[int, int, int]:
            if i == 0:
                return colors.SNAKE_HEAD
            fade = min(30, i)
            return tuple(max(0, c - fade) for c in colors.SNAKE_BODY)

        radii = [radius_at(i) for i in range(n)]
        fill_colors = [color_at(i) for i in range(n)]

        # 1) Capa de contorno: une toda la figura en un solo trazo, sin costuras internas
        for i in range(n - 1):
            r = (radii[i] + radii[i + 1]) // 2 + outline_width
            pygame.draw.line(surface, colors.SNAKE_OUTLINE, points[i], points[i + 1], r * 2)
        for i in range(n):
            pygame.draw.circle(surface, colors.SNAKE_OUTLINE, points[i], radii[i] + outline_width)

        # 2) Capa de relleno: colores del cuerpo con degradado continuo entre segmentos
        for i in range(n - 1):
            r = (radii[i] + radii[i + 1]) // 2
            line_color = self._lerp_color(fill_colors[i], fill_colors[i + 1])
            pygame.draw.line(surface, line_color, points[i], points[i + 1], max(2, r * 2))
        for i in range(n):
            pygame.draw.circle(surface, fill_colors[i], points[i], radii[i])

        # Ojos en la cabeza, orientados según la dirección de movimiento
        cx, cy = points[0]
        dx, dy = self.snake.direction.dx, self.snake.direction.dy
        eye_offset = CELL_SIZE // 4
        perp = (-dy, dx)
        for sign in (-1, 1):
            ex = cx + dx * eye_offset + perp[0] * eye_offset * sign
            ey = cy + dy * eye_offset + perp[1] * eye_offset * sign
            pygame.draw.circle(surface, (20, 20, 20), (int(ex), int(ey)), 2)

    def _draw_food(self, surface: pygame.Surface) -> None:
        if self.food.position is None:
            return
        x, y = self.food.position
        rect = pygame.Rect(
            x * CELL_SIZE + BOARD_OFFSET_X, y * CELL_SIZE + BOARD_OFFSET_Y, CELL_SIZE, CELL_SIZE
        )
        pulse = 2 + int(2 * abs((self._frame % 30) - 15) / 15)
        pygame.draw.ellipse(surface, colors.FOOD_GLOW, rect.inflate(pulse, pulse))
        pygame.draw.ellipse(surface, colors.FOOD, rect.inflate(-4, -4))

    def _draw_debug_path(self, surface: pygame.Surface) -> None:
        """Visualiza en tiempo real cómo razona el agente de IA.

        - Si encontró un camino seguro hacia la comida: resalta en azul las
          celdas del camino y dibuja una línea conectando sus centros.
        - Si comer ahora no es seguro y persigue su propia cola: resalta en
          naranja el camino hacia la cola.
        - Si ni siquiera puede alcanzar la cola (modo supervivencia): resalta
          en morado el área libre alcanzable considerada para elegir el
          movimiento más seguro.
        """
        mode = self.agent.last_mode
        if mode == "path_to_food" and self.agent.last_path:
            self._draw_debug_cells(surface, self.agent.last_path, colors.DEBUG_PATH_CELL)
            self._draw_debug_line(surface, self.agent.last_path, colors.DEBUG_PATH_LINE)
        elif mode == "chase_tail" and self.agent.last_path:
            self._draw_debug_cells(surface, self.agent.last_path, colors.DEBUG_TAIL_CELL)
            self._draw_debug_line(surface, self.agent.last_path, colors.DEBUG_TAIL_LINE)
        elif mode == "survival" and self.agent.last_reachable:
            self._draw_debug_cells(surface, self.agent.last_reachable, colors.DEBUG_REACHABLE_CELL)

    def _draw_debug_cells(self, surface: pygame.Surface, cells, color) -> None:
        overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        overlay.fill((*color, 90))
        for x, y in cells:
            surface.blit(overlay, (x * CELL_SIZE + BOARD_OFFSET_X, y * CELL_SIZE + BOARD_OFFSET_Y))

    def _draw_debug_line(self, surface: pygame.Surface, path, color) -> None:
        points = [self._cell_center(x, y) for x, y in path]
        if len(points) >= 2:
            pygame.draw.lines(surface, color, False, points, 3)
        for point in points:
            pygame.draw.circle(surface, color, point, 4)
        # Resalta la celda objetivo (comida o cola) con un anillo
        pygame.draw.circle(surface, color, points[-1], 9, width=2)

    def _draw_side_panel(self, surface: pygame.Surface) -> None:
        """Dibuja el HUD (puntos, récord, nivel) en el panel negro a la derecha del tablero."""
        fonts = self.game.fonts
        panel_x = BOARD_SIZE + 24
        y = 28

        score_surf = fonts.medium.render(f"Puntos: {self.score}", True, colors.TEXT)
        surface.blit(score_surf, (panel_x, y))
        y += score_surf.get_height() + 18

        high_surf = fonts.small.render(
            f"Récord: {self.game.score_manager.high_score}", True, colors.TEXT_DIM
        )
        surface.blit(high_surf, (panel_x, y))
        y += high_surf.get_height() + 12

        level_surf = fonts.small.render(f"Nivel: {self._speed_level()}/10", True, colors.TEXT_DIM)
        surface.blit(level_surf, (panel_x, y))

    def _draw_pause_overlay(self, surface: pygame.Surface) -> None:
        ui.draw_overlay(surface)
        fonts = self.game.fonts
        lines = [
            fonts.big.render("PAUSA", True, colors.TEXT),
            fonts.small.render("Presiona P para continuar", True, colors.TEXT_DIM),
        ]
        ui.draw_centered_lines(surface, lines)
