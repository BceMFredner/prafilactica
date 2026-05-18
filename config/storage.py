"""
Модуль для сохранения и загрузки настроек пользователя.
Использует JSON для хранения данных.
"""

import json
import pygame
from pathlib import Path
from typing import Dict, Any


class SettingsStorage:
    """Класс для сохранения и загрузки настроек пользователя."""

    SETTINGS_FILE: str = "./config/user_settings.json"

    DEFAULT_SETTINGS: Dict[str, Any] = {
        "fullscreen_enabled": True,
        "resolution_index": 0,
        "music_volume": 0.7,
        "voice_volume": 0.7,
    }

    def __init__(self):
        """Инициализация хранилища настроек."""
        self.settings_path = Path(self.SETTINGS_FILE)
        self._ensure_config_dir()

    def _ensure_config_dir(self) -> None:
        """Убедиться, что директория для настроек существует."""
        config_dir = self.settings_path.parent
        if not config_dir.exists():
            config_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> Dict[str, Any]:
        """
        Загрузка настроек из файла.

        Returns:
            Словарь с настройками или настройки по умолчанию
        """
        if not self.settings_path.exists():
            return self.DEFAULT_SETTINGS.copy()

        try:
            with open(self.settings_path, 'r', encoding='utf-8') as f:
                settings = json.load(f)

            # Объединяем с дефолтными настройками на случай добавления новых
            result = self.DEFAULT_SETTINGS.copy()
            result.update(settings)
            return result
        except (json.JSONDecodeError, IOError) as e:
            print(f"Ошибка загрузки настроек: {e}")
            return self.DEFAULT_SETTINGS.copy()

    def save(self, settings: Dict[str, Any]) -> bool:
        """
        Сохранение настроек в файл.

        Args:
            settings: Словарь с настройками для сохранения

        Returns:
            True если сохранение успешно, иначе False
        """
        try:
            with open(self.settings_path, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=4, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Ошибка сохранения настроек: {e}")
            return False

    def get_setting(self, key: str, default: Any = None) -> Any:
        """
        Получение конкретной настройки.

        Args:
            key: Ключ настройки
            default: Значение по умолчанию если ключ не найден

        Returns:
            Значение настройки или default
        """
        settings = self.load()
        return settings.get(key, default if default is not None else self.DEFAULT_SETTINGS.get(key))

    def set_setting(self, key: str, value: Any) -> None:
        """
        Установка и сохранение конкретной настройки.

        Args:
            key: Ключ настройки
            value: Значение настройки
        """
        settings = self.load()
        settings[key] = value
        self.save(settings)