"""Clase base abstracta para todas las pantallas (screens) del juego."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

import pygame

if TYPE_CHECKING:
    from src.game import Game


class Screen(ABC):
    """Contrato común que deben cumplir todas las pantallas: Menú, Juego, Game Over...

    Cada pantalla recibe eventos y decide, si corresponde, a qué otra pantalla
    debe transicionar el juego devolviendo su nombre (ej. "menu", "game").
    Devolver None significa que la pantalla actual permanece activa.
    """

    def __init__(self, game: "Game") -> None:
        self.game = game

    def on_enter(self, **kwargs) -> None:
        """Se ejecuta cada vez que esta pantalla pasa a estar activa. Opcional de sobreescribir."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Procesa un evento de Pygame. Devuelve el nombre de la siguiente pantalla o None."""

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja el contenido de la pantalla sobre la superficie indicada."""
