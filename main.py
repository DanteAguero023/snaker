"""Punto de entrada del juego Snake.

Ejecutar con:
    python main.py
"""

from src.game import Game


def main() -> None:
    Game().run()

if __name__ == "__main__":
    main()