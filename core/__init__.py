# Экспортируем только Camera чтобы избежать циклического импорта
# Game импортируется напрямую из core.game при необходимости
from .camera import Camera

__all__ = ["Camera"]