import pygame
from typing import Tuple
from config.settings import Colors


class Button:
    """Интерактивная кнопка с ховер-эффектом."""

    def __init__(
            self,
            x: int, y: int, width: int, height: int,
            text: str,
            color: Tuple[int, int, int],
            hover_color: Tuple[int, int, int],
            font_size: int = 32
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.Font(None, font_size)
        self.border_radius = 10

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка кнопки."""
        mouse_pos = pygame.mouse.get_pos()
        self.current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color

        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, Colors.WHITE, self.rect, 2, border_radius=self.border_radius)

        text_surface = self.font.render(self.text, True, Colors.WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def is_clicked(self, event: pygame.event) -> bool:
        """Проверка клика по кнопке."""
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and
                self.rect.collidepoint(event.pos))

    def is_hovered(self) -> bool:
        """Проверка наведения курсора."""
        return self.rect.collidepoint(pygame.mouse.get_pos())