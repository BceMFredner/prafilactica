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

from config.settings import FPS, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT, FULLSCREEN
from scenes.base_scene import BaseScene
from scenes.menu_scene import MenuScene
from scenes.level_scene import LevelScene
from scenes.authors_scene import AuthorsScene


class Game:
    """
    Основной класс игры, управляющий циклом и сценами.

    Attributes:
        screen: Поверхность для отрисовки (фактическое разрешение окна)
        virtual_screen: Виртуальная поверхность для рендеринга (1920x1080)
        clock: Объект для контроля FPS
        running: Флаг активного состояния игры
        scenes: Словарь зарегистрированных сцен
        current_scene: Текущая активная сцена
    """

    def __init__(self) -> None:
        """Инициализация игры."""
        pygame.init()

        # Виртуальное разрешение для рендеринга (фиксированное 1920x1080)
        self.virtual_width: int = VIRTUAL_WIDTH
        self.virtual_height: int = VIRTUAL_HEIGHT

        # Создаем виртуальную поверхность для рендеринга
        self.virtual_screen = pygame.Surface((self.virtual_width, self.virtual_height))

        # Определяем фактическое разрешение окна
        if FULLSCREEN:
            # Полноэкранный режим - используем нативное разрешение монитора
            info = pygame.display.Info()
            self.screen_width: int = info.current_w
            self.screen_height: int = info.current_h
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.FULLSCREEN)
        else:
            # Оконный режим - используем настройки из settings.py
            self.screen_width: int = SCREEN_WIDTH
            self.screen_height: int = SCREEN_HEIGHT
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

            # Масштабирование виртуального экрана на реальное разрешение
            scaled_surface = pygame.transform.scale(self.virtual_screen, (self.screen_width, self.screen_height))
            self.screen.blit(scaled_surface, (0, 0))

            # Обновление экрана
            pygame.display.flip()
        
        pygame.quit()

    @property
    def delta_time(self) -> float:
        """Получить время последнего кадра в секундах."""
        return self.clock.get_time() / 1000.0

    def get_virtual_mouse_pos(self) -> tuple[int, int]:
        """
        Получить позицию мыши в виртуальных координатах (1920x1080).

        Returns:
            Кортеж (x, y) координат мыши в виртуальном разрешении
        """
        real_x, real_y = pygame.mouse.get_pos()

        # Масштабируем координаты из реального разрешения в виртуальное
        virtual_x = int(real_x * self.virtual_width / self.screen_width)
        virtual_y = int(real_y * self.virtual_height / self.screen_height)

        return (virtual_x, virtual_y)