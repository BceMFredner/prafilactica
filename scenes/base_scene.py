import pygame
from abc import ABC, abstractmethod
from typing import List


class BaseScene(ABC):
    """Абстрактный базовый класс сцены."""

    def __init__(self, game):
        self.game = game
        self.screen = game.virtual_screen

    @abstractmethod
    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий pygame."""
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        """Логика обновления сцены."""
        pass

    @abstractmethod
    def draw(self) -> None:
        """Отрисовка сцены."""
        pass

    def on_enter(self) -> None:
        """Вызывается при переходе на сцену."""
        pass

    def on_exit(self) -> None:
        """Вызывается при уходе со сцены."""
        pass