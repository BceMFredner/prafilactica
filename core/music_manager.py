"""
Менеджер музыки для игры.
Отвечает за воспроизведение фоновой музыки с настройками громкости.
"""

import pygame
from pathlib import Path
from typing import Optional, Dict


class MusicManager:
    """Менеджер фоновой музыки."""
    
    # Пути к музыкальным файлам для каждой сцены/уровня
    # Вы можете заменить названия файлов на свои собственные .mp3 файлы
    MUSIC_TRACKS: Dict[str, str] = {
        "menu": "./assets/sounds/background.mp3",                 # Музыка для главного меню
        "pellicle": "./assets/sounds/background.mp3",         # Музыка для уровня "Пелликула"
        "plaque": "./assets/sounds/background.mp3",             # Музыка для уровня "Налет"
        "biofilm": "./assets/sounds/background.mp3",           # Музыка для уровня "Бляшка"
        "supragingival": "./assets/sounds/background.mp3", # Музыка для уровня "Наддесневой камень"
        "subgingival": "./assets/sounds/background.mp3",   # Музыка для уровня "Поддесневой камень"
        "quiz": "./assets/sounds/background.mp3",                 # Музыка для викторины
        # Настройки и авторы используют ту же музыку, что и меню
        "settings": "./assets/sounds/background.mp3",             # Та же музыка, что и в меню
        "authors": "./assets/sounds/background.mp3",              # Та же музыка, что и в меню
    }
    
    # Дефолтный трек (используется если файл не найден) - тоже menu.mp3
    DEFAULT_TRACK: str = "./assets/sounds/background.mp3"
    
    def __init__(self):
        """Инициализация менеджера музыки."""
        self.current_track: Optional[str] = None
        self.music_volume: float = 0.7
        self._initialized: bool = False
        
        # Проверяем доступность микшера
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._initialized = True
        except pygame.error:
            self._initialized = False
    
    def set_volume(self, volume: float) -> None:
        """
        Установка громкости музыки.
        
        Args:
            volume: Громкость от 0.0 до 1.0
        """
        self.music_volume = max(0.0, min(1.0, volume))
        if self._initialized:
            pygame.mixer.music.set_volume(self.music_volume)
    
    def play(self, track_name: str, loops: int = -1) -> None:
        """
        Воспроизведение указанного трека.
        
        Args:
            track_name: Имя трека (ключ из MUSIC_TRACKS)
            loops: Количество повторений (-1 для бесконечного цикла)
        """
        if not self._initialized:
            return
        
        track_path = self.MUSIC_TRACKS.get(track_name)
        
        # Если трек не найден или файл не существует, используем дефолтный
        if not track_path or not Path(track_path).exists():
            track_path = self.DEFAULT_TRACK
            if not Path(track_path).exists():
                return

        # Проверяем, играет ли уже этот же трек (по пути к файлу)
        current_playing_track_path = self.MUSIC_TRACKS.get(self.current_track)
        if current_playing_track_path == track_path and pygame.mixer.music.get_busy():
            return
        
        try:
            pygame.mixer.music.load(track_path)
            pygame.mixer.music.play(loops=loops)
            pygame.mixer.music.set_volume(self.music_volume)
            self.current_track = track_name
        except pygame.error as e:
            print(f"Ошибка воспроизведения музыки {track_path}: {e}")
    
    def stop(self) -> None:
        """Остановка воспроизведения музыки."""
        if self._initialized:
            pygame.mixer.music.stop()
            self.current_track = None
    
    def pause(self) -> None:
        """Пауза воспроизведения музыки."""
        if self._initialized:
            pygame.mixer.music.pause()
    
    def unpause(self) -> None:
        """Возобновление воспроизведения музыки после паузы."""
        if self._initialized:
            pygame.mixer.music.unpause()
    
    def is_playing(self) -> bool:
        """Проверка, играет ли музыка."""
        if not self._initialized:
            return False
        return pygame.mixer.music.get_busy()
    
    def fadeout(self, time: int = 1000) -> None:
        """
        Плавное затухание музыки.
        
        Args:
            time: Время затухания в миллисекундах
        """
        if self._initialized:
            pygame.mixer.music.fadeout(time)
            self.current_track = None
