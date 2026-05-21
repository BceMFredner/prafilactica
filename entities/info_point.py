import pygame
import os
from pathlib import Path
from config.settings import (
    INFOPOINT_TRIGGER_RADIUS, INFOPOINT_SCREEN_Y, LETTER_IN_ROW,
    Colors
)
from utils.resources import ResourceManager


class InfoPoint:
    """Точка с информацией, активируемая при приближении игрока."""

    IMG_WIDTH: int = 250
    IMG_HEIGHT: int = 200
    PADDING: int = 40
    MIN_WIDTH: int = 250
    LINE_HEIGHT: int = 30
    FONT_SIZE: int = 26

    def __init__(self, x: int, text: str, image_path=None):
        self.x: int = x
        self.text: str = text
        # image_path может быть строкой или списком строк
        self.image_paths = image_path if isinstance(image_path, list) else ([image_path] if image_path else [])
        self.activated: bool = False
        self.images: list[pygame.Surface] = []

        # Сначала загружаем изображения, чтобы знать их количество
        self._load_images()
        # Затем рассчитываем размеры с учетом загруженных изображений
        self._calculate_dimensions()

    def _calculate_dimensions(self) -> None:
        """Расчёт размеров окна информации."""
        font = pygame.font.Font(None, self.FONT_SIZE)
        result_lines = []

        # Разбиваем по явным переносам \n
        for paragraph in self.text.split('\n'):
            words = paragraph.split()

            # Пустой параграф (был \n) → добавляем пустую строку
            if not words:
                result_lines.append('')
                continue

            # Собираем строки внутри параграфа
            current = words[0]
            for word in words[1:]:
                if len(current) + 1 + len(word) <= LETTER_IN_ROW:
                    current += ' ' + word
                else:
                    result_lines.append(current)
                    current = word
            result_lines.append(current)

        max_text_width = max(font.size(line)[0] for line in result_lines) if result_lines else 0
        text_height = len(result_lines) * self.LINE_HEIGHT

        # Рассчитываем ширину: учитываем текст и количество изображений
        num_images = len(self.images)
        if num_images > 0:
            # Если несколько изображений в ряд, ширина увеличивается
            images_total_width = num_images * self.IMG_WIDTH + (num_images - 1) * 10
            self.rect_width = max(max_text_width + self.PADDING, images_total_width + self.PADDING)
        else:
            # Только текст - ширина зависит от текста, но не меньше MIN_WIDTH
            self.rect_width = max(max_text_width + self.PADDING, self.MIN_WIDTH)
        self.rect_height = text_height + 60

        if num_images > 0:
            # Высота для изображений (один ряд)
            self.rect_height += self.IMG_HEIGHT + 20

    def _load_images(self) -> None:
        """Загрузка и масштабирование изображений."""
        self.images = []
        for img_path in self.image_paths:
            if img_path:
                img = ResourceManager.load_image(
                    img_path,
                    (self.IMG_WIDTH, self.IMG_HEIGHT)
                )
                if img:
                    self.images.append(img)

    def check_activation(self, char_x: int, char_rect: pygame.Rect = None) -> None:
        """Проверка активации при приближении персонажа."""
        # Используем центр хитбокса персонажа для более точной проверки
        if char_rect:
            char_center_x = char_rect.centerx
        else:
            char_center_x = char_x

        if abs(char_center_x - self.x) < INFOPOINT_TRIGGER_RADIUS:
            self.activated = True

    def draw_marker(self, surface: pygame.Surface, offset_x: int, ground_y: int, debug_mode: bool = False) -> None:
        """Отрисовка маркера точки на земле."""
        pygame.draw.circle(surface, Colors.GOLD,
                           (int(self.x + offset_x), ground_y), 8)

        # Отрисовка хитбокса в дебаг режиме
        if debug_mode:
            trigger_rect = pygame.Rect(int(self.x + offset_x - INFOPOINT_TRIGGER_RADIUS),
                                       ground_y - 20,
                                       INFOPOINT_TRIGGER_RADIUS * 2, 40)
            pygame.draw.rect(surface, Colors.BLUE, trigger_rect, 2)


    def draw(self, surface: pygame.Surface, offset_x: int, debug_mode: bool = False) -> None:
        """Отрисовка информационного окна."""
        if not self.activated:
            return

        screen_x = self.x - (self.rect_width // 2) + offset_x
        screen_y = INFOPOINT_SCREEN_Y

        rect = pygame.Rect(screen_x, screen_y, self.rect_width, self.rect_height)

        # Фон
        pygame.draw.rect(surface, Colors.BEIGE, rect, border_radius=15)
        pygame.draw.rect(surface, Colors.BLACK, rect, 3, border_radius=15)

        y_offset = 20


        # Изображения (в ряд, по центру)
        if self.images:
            num_images = len(self.images)
            total_images_width = num_images * self.IMG_WIDTH + (num_images - 1) * 10
            start_x = screen_x + (self.rect_width - total_images_width) // 2

            for i, img in enumerate(self.images):
                img_x = start_x + i * (self.IMG_WIDTH + 10)
                surface.blit(img, (img_x, screen_y + y_offset))
            y_offset += self.IMG_HEIGHT + 20

        font = pygame.font.Font(None, self.FONT_SIZE)

        result_lines = []

        # Разбиваем по явным переносам \n
        for paragraph in self.text.split('\n'):
            words = paragraph.split()

            # Пустой параграф (был \n) → добавляем пустую строку
            if not words:
                result_lines.append('')
                continue

            # Собираем строки внутри параграфа
            current = words[0]
            for word in words[1:]:
                if len(current) + 1 + len(word) <= LETTER_IN_ROW:
                    current += ' ' + word
                else:
                    result_lines.append(current)
                    current = word
            result_lines.append(current)

        # Отрисовка
        for line in result_lines:
            text_surface = font.render(line, True, Colors.BLACK)
            text_x = screen_x + (self.rect_width // 2) - (text_surface.get_width() // 2)
            surface.blit(text_surface, (text_x, screen_y + y_offset))
            y_offset += self.LINE_HEIGHT