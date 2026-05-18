import pygame
from typing import Tuple, Optional
from config.settings import Colors


class Button:
    """Интерактивная кнопка с ховер-эффектом."""

    def __init__(
            self,
            x: int, y: int, width: int, height: int,
            text: str,
            color: Tuple[int, int, int],
            hover_color: Tuple[int, int, int],
            font_size: int = 60
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.Font(None, font_size)
        self.border_radius = 10
        self.game = None  # Ссылка на объект игры для масштабирования мыши

    def set_game(self, game) -> None:
        """Установить ссылку на игру для корректной работы мыши."""
        self.game = game

    def _get_mouse_pos(self) -> Tuple[int, int]:
        """Получить позицию мыши в виртуальных координатах."""
        if self.game:
            return self.game.get_virtual_mouse_pos()
        return pygame.mouse.get_pos()

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка кнопки."""
        mouse_pos = self._get_mouse_pos()

        # Если кнопка неактивна (enabled=False), всегда используем обычный цвет
        if hasattr(self, 'enabled') and not self.enabled:
            self.current_color = self.color
        else:
            self.current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color

        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, Colors.WHITE, self.rect, 2, border_radius=self.border_radius)

        text_surface = self.font.render(self.text, True, Colors.WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def is_clicked(self, event: pygame.event) -> bool:
        """Проверка клика по кнопке."""
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False

        # Для кликов используем event.pos, но масштабируем его если есть game
        if self.game and hasattr(event, 'pos'):
            virtual_pos = self.game.get_virtual_mouse_pos()
            return self.rect.collidepoint(virtual_pos)

        return self.rect.collidepoint(event.pos)

    def is_hovered(self) -> bool:
        """Проверка наведения курсора."""
        return self.rect.collidepoint(self._get_mouse_pos())

    def update(self, mouse_x: int, mouse_y: int) -> None:
        """Обновление состояния кнопки (для ховер эффекта)."""
        # Метод может быть вызван из update сцены для принудительного обновления ховера
        # Ховер обрабатывается в draw(), но этот метод позволяет явно обновить состояние
        pass