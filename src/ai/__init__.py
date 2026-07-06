"""Módulo de inteligencia artificial: agente autónomo para controlar la serpiente.

Inspirado en el enfoque de búsqueda A* del proyecto educativo
https://github.com/nlxntz/snake_ia, adaptado a la arquitectura de este juego.
"""

from src.ai.pathfinding import astar_path, manhattan_distance
from src.ai.snake_agent import SnakeAgent

__all__ = ["astar_path", "manhattan_distance", "SnakeAgent"]
