import pygame
from pathlib import Path
from typing import Optional, Dict
from config.settings import IMAGES_DIR


class ResourceManager:
    """Менеджер ресурсов с кэшированием."""

    _images: Dict[str, Optional[pygame.Surface]] = {}

    @classmethod
    def load_image(cls, path: str, size: Optional[tuple] = None,
                   width: Optional[int] = None, height: Optional[int] = None) -> Optional[pygame.Surface]:
        """Загружает изображение с кэшированием и опциональным масштабированием.

        Args:
            path: Путь к изображению
            size: Кортеж (width, height) для масштабирования
            width: Ширина для масштабирования (если height указан, пропорции сохраняются)
            height: Высота для масштабирования (если width указан, пропорции сохраняются)
        """
        # Ключ кэша должен учитывать параметры масштабирования
        cache_key = f"{path}_{size}_{width}_{height}"
        if cache_key in cls._images:
            img = cls._images[cache_key]
            return pygame.transform.scale(img, size) if size and img else img

        full_path = Path(path) if Path(path).is_absolute() else IMAGES_DIR / path

        if not full_path.exists():
            cls._images[cache_key] = None
            return None

        try:
            img = pygame.image.load(str(full_path)).convert_alpha()

            # Определяем целевой размер
            if size:
                img = pygame.transform.scale(img, size)
            elif width or height:
                original_width, original_height = img.get_width(), img.get_height()

                if width and height:
                    new_width, new_height = width, height
                elif width:
                    scale = width / original_width
                    new_width = width
                    new_height = int(original_height * scale)
                elif height:
                    scale = height / original_height
                    new_height = height
                    new_width = int(original_width * scale)
                else:
                    new_width, new_height = original_width, original_height

                img = pygame.transform.scale(img, (new_width, new_height))

            cls._images[cache_key] = img
            return img
        except pygame.error:
            cls._images[cache_key] = None
            return None

    @classmethod
    def clear_cache(cls) -> None:
        """Очистка кэша изображений."""
        cls._images.clear()