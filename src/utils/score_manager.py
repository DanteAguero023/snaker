"""Gestión de la persistencia del récord (high score) en disco."""

import json

from src.utils.config import HIGHSCORE_FILE


class ScoreManager:
    """Carga, actualiza y guarda la puntuación más alta entre partidas."""

    def __init__(self) -> None:
        self.high_score: int = self._load()

    def _load(self) -> int:
        try:
            with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return int(data.get("high_score", 0))
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            return 0

    def save(self) -> None:
        try:
            with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
                json.dump({"high_score": self.high_score}, f)
        except OSError:
            pass

    def update_if_higher(self, score: int) -> bool:
        """Actualiza y guarda el récord si `score` lo supera.

        Devuelve True si se estableció un nuevo récord.
        """
        if score > self.high_score:
            self.high_score = score
            self.save()
            return True
        return False
