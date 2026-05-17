"""
Модуль управления игровым циклом и сценами.

Этот модуль содержит основной класс Game, который отвечает за:
- Инициализацию Pygame
- Управление игровым циклом
- Переключение между сценами
- Обработку событий уровня приложения
"""

import pygame
from typing import Dict, Optional, Any

from config.settings import FPS
from scenes.base_scene import BaseScene
from scenes.menu_scene import MenuScene
from scenes.level_scene import LevelScene
from scenes.authors_scene import AuthorsScene


class Game:
    """
    Основной класс игры, управляющий циклом и сценами.
    
    Attributes:
        screen: Поверхность для отрисовки
        clock: Объект для контроля FPS
        running: Флаг активного состояния игры
        scenes: Словарь зарегистрированных сцен
        current_scene: Текущая активная сцена
    """

    def __init__(self) -> None:
        """Инициализация игры."""
        pygame.init()
        
        # Инициализация экрана
        self.screen_width: int = 1920
        self.screen_height: int = 1080
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Стоматологические отложения")
        
        # Тайминг
        self.clock = pygame.time.Clock()
        self.running: bool = True
        
        # Сцены
        self.scenes: Dict[str, BaseScene] = {}
        self.current_scene: Optional[BaseScene] = None
        
        self._setup_scenes()

    def _setup_scenes(self) -> None:
        """Регистрация всех сцен игры."""
        self.scenes = {
            "menu": MenuScene(self),
            "level": LevelScene(self),
            "authors": AuthorsScene(self),
        }
        self.switch_scene("menu")

    def switch_scene(self, scene_name: str, **kwargs: Any) -> None:
        """
        Переключение на указанную сцену.
        
        Args:
            scene_name: Имя сцены для переключения
            **kwargs: Параметры для передачи в on_enter() сцены
            
        Raises:
            KeyError: Если сцена с указанным именем не найдена
        """
        if scene_name not in self.scenes:
            raise KeyError(f"Сцена '{scene_name}' не найдена. Доступные: {list(self.scenes.keys())}")
        
        # Уведомляем текущую сцену о выходе
        if self.current_scene:
            self.current_scene.on_exit()
        
        # Переключаемся на новую сцену
        self.current_scene = self.scenes[scene_name]
        
        # Уведомляем новую сцену о входе
        if hasattr(self.current_scene, 'on_enter') and callable(self.current_scene.on_enter):
            self.current_scene.on_enter(**kwargs)

    def run(self) -> None:
        """
        Главный игровой цикл.
        
        Обрабатывает события, обновляет логику и отрисовывает кадры
        до тех пор, пока флаг running не станет False.
        """
        while self.running:
            # Контроль FPS и расчёт delta time
            dt = self.clock.tick(FPS) / 1000.0
            
            # Получение всех событий
            events = pygame.event.get()
            
            # Обработка системных событий
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    break
            
            if not self.running:
                break
            
            # Обновление текущей сцены
            if self.current_scene:
                self.current_scene.handle_events(events)
                self.current_scene.update(dt)
                self.current_scene.draw()
            
            # Обновление экрана
            pygame.display.flip()
        
        pygame.quit()

    @property
    def delta_time(self) -> float:
        """Получить время последнего кадра в секундах."""
        return self.clock.get_time() / 1000.0