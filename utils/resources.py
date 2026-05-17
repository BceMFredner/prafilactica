import pygame
from pathlib import Path
from typing import Optional, Dict
from config.settings import IMAGES_DIR


class ResourceManager:
    """Менеджер ресурсов с кэшированием."""

    _images: Dict[str, Optional[pygame.Surface]] = {}

    @classmethod
    def load_image(cls, path: str, size: Optional[tuple] = None) -> Optional[pygame.Surface]:
        """Загружает изображение с кэшированием и опциональным масштабированием."""
        if path in cls._images:
            img = cls._images[path]
            return pygame.transform.scale(img, size) if size and img else img

        full_path = Path(path) if Path(path).is_absolute() else IMAGES_DIR / path

        if not full_path.exists():
            cls._images[path] = None
            return None

        try:
            img = pygame.image.load(str(full_path)).convert_alpha()
            if size:
                img = pygame.transform.scale(img, size)
            cls._images[path] = img
            return img
        except pygame.error:
            cls._images[path] = None
            return None

    @classmethod
    def clear_cache(cls) -> None:
        """Очистка кэша изображений."""
        cls._images.clear()